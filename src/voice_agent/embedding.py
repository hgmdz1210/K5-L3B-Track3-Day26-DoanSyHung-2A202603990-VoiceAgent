"""Retrieval bằng embedding (bonus A), giữ nguyên interface ``KnowledgeBase.search``.

Tìm từ khoá chỉ khớp khi câu hỏi có chung chữ với tài liệu; embedding đặt các câu cùng
nghĩa gần nhau nên bắt được từ đồng nghĩa ("bot phản hồi chậm" ↔ "độ trễ").

- Chọn bằng ``KB_BACKEND=embedding`` (mặc định ``keyword``: CI chạy với key giả).
- Vector của các mục KB được cache ra ``<file KB>.embeddings.json`` (đã gitignore), chỉ
  embed lại mục nào đổi nội dung hoặc khi đổi model.
- API lỗi (mất mạng, 401, 429) thì quay về tìm từ khoá thay vì để agent im lặng.
"""

from __future__ import annotations

import hashlib
import json
import math
from collections.abc import Callable
from pathlib import Path

from loguru import logger

from .config import AgentConfig
from .knowledge import Entry, Hit, KnowledgeBase, parse_markdown

Embedder = Callable[[list[str]], list[list[float]]]


def cosine(a: list[float], b: list[float]) -> float:
    norm = math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b))
    return sum(x * y for x, y in zip(a, b, strict=True)) / norm if norm else 0.0


def _entry_text(entry: Entry) -> str:
    return f"{entry.question}\n{entry.answer}"


def _digest(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class EmbeddingKnowledgeBase(KnowledgeBase):
    def __init__(
        self,
        entries: list[Entry],
        embedder: Embedder,
        model: str,
        cache_path: Path | None = None,
    ):
        super().__init__(entries)  # giữ chỉ mục từ khoá làm dự phòng
        self._embedder = embedder
        self._vectors = self._load_vectors(model, cache_path)

    def _load_vectors(self, model: str, cache_path: Path | None) -> list[list[float]]:
        cached: dict[str, list[float]] = {}
        if cache_path and cache_path.is_file():
            data = json.loads(cache_path.read_text(encoding="utf-8"))
            if data.get("model") == model:
                cached = data.get("vectors", {})

        keys = [_digest(_entry_text(e)) for e in self.entries]
        missing = [(k, _entry_text(e)) for k, e in zip(keys, self.entries, strict=True)]
        missing = [(k, text) for k, text in missing if k not in cached]
        if missing:
            vectors = self._embedder([text for _, text in missing])
            cached.update({k: v for (k, _), v in zip(missing, vectors, strict=True)})
            if cache_path:
                kept = {k: cached[k] for k in keys}  # bỏ vector của mục đã xoá/sửa
                payload = {"model": model, "vectors": kept}
                cache_path.write_text(json.dumps(payload), encoding="utf-8")
        return [cached[k] for k in keys]

    def search(self, query: str, top_k: int = 3, min_score: float = 0.0) -> list[Hit]:
        if not query.strip():
            return []
        try:
            q = self._embedder([query])[0]
        except Exception as exc:  # mạng / quota / key: vẫn phải trả lời được
            logger.warning("Embedding lỗi ({}), dùng tìm từ khoá", exc.__class__.__name__)
            return super().search(query, top_k, min_score)
        pairs = zip(self._vectors, self.entries, strict=True)
        scored = [(max(0.0, cosine(q, v)), e) for v, e in pairs]
        ranked = sorted(
            (Hit(e, s) for s, e in scored if s > 0 and s >= min_score),
            key=lambda h: h.score,
            reverse=True,
        )
        return ranked[:top_k]


def openai_embedder(api_key: str, model: str) -> Embedder:
    from openai import OpenAI

    # Lỗi nhanh (mặc định SDK chờ tới 600 s, thử lại 2 lần) để quay về tìm từ khoá kịp lượt nói.
    client = OpenAI(api_key=api_key, timeout=5.0, max_retries=1)

    def embed(texts: list[str]) -> list[list[float]]:
        response = client.embeddings.create(model=model, input=texts)
        return [d.embedding for d in sorted(response.data, key=lambda d: d.index)]

    return embed


def build_knowledge_base(cfg: AgentConfig, embedder: Embedder | None = None) -> KnowledgeBase:
    """KB theo ``KB_BACKEND``. Embedding lỗi khi khởi tạo thì dùng tìm từ khoá."""
    if cfg.kb_backend != "embedding":
        return KnowledgeBase.from_file(cfg.knowledge_path)
    entries = parse_markdown(Path(cfg.knowledge_path).read_text(encoding="utf-8"))
    try:
        return EmbeddingKnowledgeBase(
            entries,
            embedder or openai_embedder(cfg.api_key("openai"), cfg.kb_embed_model),
            cfg.kb_embed_model,
            cache_path=cfg.knowledge_path.with_suffix(".embeddings.json"),
        )
    except Exception as exc:
        logger.warning("Không dựng được KB embedding ({}), dùng tìm từ khoá", exc)
        return KnowledgeBase(entries)
