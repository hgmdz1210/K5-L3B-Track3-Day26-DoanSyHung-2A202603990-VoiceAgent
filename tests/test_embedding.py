"""Bonus A: retrieval bằng embedding. Dùng embedder giả, không gọi mạng."""

from __future__ import annotations

import pytest

from voice_agent.config import load_config
from voice_agent.embedding import EmbeddingKnowledgeBase, build_knowledge_base, cosine
from voice_agent.knowledge import Entry, KnowledgeBase, normalize

# Mỗi "khái niệm" là một trục: từ đồng nghĩa ("trễ", "chậm") rơi vào cùng trục,
# giống cách embedding thật đặt câu cùng nghĩa gần nhau.
CONCEPTS = {"tre": 0, "cham": 0, "mo cua": 1}

ENTRIES = [
    Entry("Độ trễ là gì?", "Thời gian chờ bot trả lời."),
    Entry("Giờ mở cửa thư viện?", "Từ 8 giờ sáng."),
]


def make_fake(calls):
    def embed(texts):
        calls.append(len(texts))
        out = []
        for t in texts:
            v = [0.0, 0.0, 0.01]
            for key, i in CONCEPTS.items():
                if key in normalize(t):
                    v[i] += 1
            out.append(v)
        return out

    return embed


def test_cosine():
    assert cosine([1, 0], [1, 0]) == pytest.approx(1.0)
    assert cosine([1, 0], [0, 1]) == pytest.approx(0.0)
    assert cosine([0, 0], [1, 0]) == 0.0


def test_embedding_search_matches_synonym():
    # "chậm" không có trong heading "Độ trễ là gì?" nhưng cùng nghĩa.
    kb = EmbeddingKnowledgeBase(ENTRIES, make_fake([]), "fake")
    hits = kb.search("bot phản hồi chậm quá", top_k=1, min_score=0.4)
    assert hits[0].entry.question == "Độ trễ là gì?"
    assert kb.search("giá vàng hôm nay", min_score=0.4) == []


def test_cache_reuses_vectors(tmp_path):
    cache, calls = tmp_path / "c.json", []
    EmbeddingKnowledgeBase(ENTRIES, make_fake(calls), "fake", cache_path=cache)
    EmbeddingKnowledgeBase(ENTRIES, make_fake(calls), "fake", cache_path=cache)
    assert calls == [2]  # lần hai không embed lại mục nào


def test_cache_invalidated_when_entry_changes(tmp_path):
    cache, calls = tmp_path / "c.json", []
    EmbeddingKnowledgeBase(ENTRIES, make_fake(calls), "fake", cache_path=cache)
    changed = [ENTRIES[0], Entry("Giờ mở cửa thư viện?", "Từ 7 giờ sáng.")]
    EmbeddingKnowledgeBase(changed, make_fake(calls), "fake", cache_path=cache)
    EmbeddingKnowledgeBase(changed, make_fake(calls), "other-model", cache_path=cache)
    assert calls == [2, 1, 2]


def test_query_embedding_failure_falls_back_to_keyword():
    calls = []
    fake = make_fake(calls)

    def flaky(texts):
        if calls:  # lần đầu (embed mục KB) chạy được, sau đó lỗi như mất mạng / 429
            raise RuntimeError("429")
        return fake(texts)

    kb = EmbeddingKnowledgeBase(ENTRIES, flaky, "fake")
    hits = kb.search("gio mo cua thu vien", min_score=0.2)
    assert hits[0].entry.question == "Giờ mở cửa thư viện?"


def test_build_defaults_to_keyword(base_env):
    kb = build_knowledge_base(load_config(base_env))
    assert type(kb) is KnowledgeBase


def test_build_uses_embedding_backend(base_env):
    cfg = load_config({**base_env, "KB_BACKEND": "embedding"})
    kb = build_knowledge_base(cfg, embedder=make_fake([]))
    assert isinstance(kb, EmbeddingKnowledgeBase)
    assert cfg.knowledge_path.with_suffix(".embeddings.json").is_file()


def test_build_falls_back_to_keyword_when_embedding_fails(base_env):
    def broken(texts):
        raise RuntimeError("offline")

    cfg = load_config({**base_env, "KB_BACKEND": "embedding"})
    kb = build_knowledge_base(cfg, embedder=broken)
    assert type(kb) is KnowledgeBase


def test_openai_embedder_fails_fast(monkeypatch):
    # Mạng treo thì phải lỗi nhanh để quay về tìm từ khoá, không bắt người dùng chờ.
    import openai

    from voice_agent.embedding import openai_embedder

    captured = {}

    class FakeClient:
        def __init__(self, **kwargs):
            captured.update(kwargs)

    monkeypatch.setattr(openai, "OpenAI", FakeClient)
    openai_embedder("sk-test", "text-embedding-3-small")
    assert captured["timeout"] <= 10
    assert captured["max_retries"] <= 1
