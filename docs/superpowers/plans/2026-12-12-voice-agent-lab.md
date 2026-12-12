# Day 26 Voice Agent: kế hoạch hoàn thành lab và bonus

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Hoàn thành CP1–CP5 để đạt 100 điểm bắt buộc, cộng bonus bằng các bài nâng cao **C (đo latency tự động)**, **A (retrieval bằng embedding)**, **D (xử lý im lặng)**, tuỳ chọn thêm **B (tool thứ hai)**.

**Architecture:** Giữ nguyên pipeline Pipecat cascade (VAD → STT → LLM + `search_knowledge` → TTS). Mỗi bonus tách logic thuần Python (test offline) khỏi lớp adapter Pipecat mỏng:
- C: `latency.py`, một observer ghi latency mỗi lượt vào transcript JSONL, và lệnh `voice-agent latency`.
- A: `embedding.py` với `EmbeddingKnowledgeBase`, giữ nguyên interface `search`, chọn bằng `KB_BACKEND` (mặc định `keyword` để CI không cần key).
- D: `idle.py` với máy trạng thái hỏi lại rồi chào kết thúc, bật bằng `IDLE_TIMEOUT_SECS`.

Ba bonus C, A, D làm **trước CP4**: C cho số đo tuning tự động; A, D phải nằm trong cấu hình chốt dùng cho đánh giá bằng giọng và video.

**Ước lượng thời gian:** khoảng 4 giờ cho phần bắt buộc, cộng thêm khoảng 3 giờ cho C, A và D. Nếu không kịp trong ngày lab, xin coach gia hạn (tối đa 48 giờ). Thứ tự ưu tiên khi thiếu thời gian: phần bắt buộc, rồi C, A, D, B.

**Tech Stack:** Python 3.12, `pipecat-ai>=1.18,<2`, pytest + pytest-asyncio, ruff, OpenAI (STT `gpt-4o-transcribe`, LLM `gpt-4.1-mini`, TTS `gpt-realtime-2.1-mini`).

**Spec:** `README.md`, `CHECKPOINTS.md`, `RUBRIC.md`, `RULES.md`, `SUBMISSION.md`, `docs/advanced/README.md`.

## Global Constraints

- KB `knowledge/faq.md` ≥ 15 mục `## ...`, không trùng heading; eval ≥ 15 câu, ≥ 3 câu `"expect": null`; `voice-agent eval` ≥ 80%.
- `ARCHITECTURE.md` và `docs/EVALUATION.md` không còn chữ `TODO` ngoài dấu backtick.
- `report/README.md` có link dạng `https://drive.google.com/file/d/...`; video 1–2 phút có: trả lời đúng, từ chối ngoài phạm vi, ngắt lời bot.
- **Không** commit `.env`, API key, file ghi âm/video, file trong `logs/`. Transcript chỉ đưa trích đoạn vào `EVALUATION.md`, xoá thông tin cá nhân.
- **Số liệu latency, transcript, kết quả đánh giá phải đo thật**, AI không được tạo ra. Các bước đánh dấu 🧑 do người làm lab tự thực hiện.
- Kiến thức chỉ nằm trong `knowledge/`, không nhét vào `AGENT_PERSONA`.
- Bonus: code + test mới + cập nhật `ARCHITECTURE.md` + số liệu trước/sau trong `docs/EVALUATION.md`.
- Bonus A giữ nguyên interface `KnowledgeBase.search(query, top_k, min_score) -> list[Hit]`; **không sửa** `tools.py`, `evaluation.py`. CI chạy `voice-agent eval` với key giả nên mặc định phải là `KB_BACKEND=keyword`.
- Mọi tham số mới đọc từ `.env`, có validate trong `config.py`, có dòng mẫu trong `.env.example`.
- Khai báo sử dụng AI (Claude Code) trong `report/README.md`.
- Trước khi push: `ruff check . && pytest -q && voice-agent submission-check`.

## Review Focus

1. **Lượt không có user stop trước đó** (câu chào `AGENT_GREETING` khi vừa kết nối): `BotStartedSpeakingFrame` không có `UserStoppedSpeakingFrame` đi trước → không ghi latency, không crash. Test: `test_bot_start_without_user_stop_is_ignored` (Task 4).
2. **Observer thấy cùng một frame nhiều lần** (frame đi qua nhiều processor): chỉ tính một lần theo `frame.id`. Test: `test_observer_counts_each_frame_once` (Task 6).
3. **API embedding lỗi giữa cuộc gọi** (mất mạng, 401, 429) khi `KB_BACKEND=embedding`: agent không im lặng hay crash mà quay về tìm từ khoá. Test: `test_query_embedding_failure_falls_back_to_keyword` và `test_build_falls_back_to_keyword_when_embedding_fails` (Task 7).
4. **`.env` của máy đặt `KB_BACKEND=embedding` làm test offline gọi API bằng key giả**: test subprocess đặt rõ `KB_BACKEND=keyword`. Test: sửa `test_cli_output_survives_non_utf8_console` (Task 7).
5. **Người dùng trả lời sau câu hỏi "Bạn còn câu hỏi nào không?"**: bộ đếm im lặng reset, lần im lặng sau lại hỏi trước chứ không chào kết thúc ngay. Test: `test_reset_after_user_speaks` (Task 8).

Các trường hợp khác đã có test trong task tương ứng: người dùng ngập ngừng hai lần (`test_latest_user_stop_wins`), PowerShell không tự glob (`test_cli_latency_expands_glob`), transcript không có latency (`test_cli_latency_without_records_fails_cleanly`), cache embedding cũ khi sửa KB (`test_cache_invalidated_when_entry_changes`).

---

### Task 1 (CP1, 30 phút): Cài đặt và chạy baseline

**Files:** tạo `.env` (không commit).

- [ ] **Step 1: Tạo venv và cài đặt** (PowerShell)

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
Copy-Item .env.example .env
```

- [ ] **Step 2: 🧑 Điền `OPENAI_API_KEY` thật vào `.env`**
- [ ] **Step 3: Kiểm tra offline và online**

Run: `ruff check . ; pytest -q ; voice-agent check --online`
Expected: toàn bộ test PASS; dòng `✓ openai: key hợp lệ`.

- [ ] **Step 4: 🧑 Chạy `voice-agent run`, mở http://localhost:7860/client, hỏi 5 câu** (gồm "Voice agent là gì?", "Làm sao giảm độ trễ?", "Giá vàng hôm nay?"). Dùng tai nghe. Ghi lại vấn đề quan sát được (cắt lời, STT sai, chậm) vào một file nháp ngoài repo; ghi chú này dùng cho `EVALUATION.md` mục 4.

---

### Task 2 (CP2, 60 phút): Chọn domain và viết knowledge base

**Files:**
- Modify: `knowledge/faq.md` (thay toàn bộ)
- Modify: `.env`: `AGENT_NAME`, `AGENT_PERSONA`, `AGENT_GREETING`
- Modify: `.env.example`: chỉ 3 biến agent ở trên (giữ `OPENAI_API_KEY=sk-replace_me`)

- [ ] **Step 1: 🧑 Chọn domain có tài liệu thật** (ví dụ: quy chế học vụ VinUni, FAQ ký túc xá, thủ tục hành chính). Không dùng domain "Thư viện" của bài mẫu, không chép KB của người khác.
- [ ] **Step 2: Viết 18–20 mục** (dư so với 15 để chịu được mục bị gộp). Quy tắc: heading chứa từ người dùng hay **nói** (có cả từ đồng nghĩa phổ biến trong heading); mỗi mục một ý, trả lời 1–3 câu; không bảng, không gạch đầu dòng; số viết để đọc lên nghe rõ ("8 giờ sáng", không "8:00"); hai heading không được chia nhiều từ khoá chung.
- [ ] **Step 3: Kiểm tra từng mục bằng câu hỏi diễn đạt khác heading**

Run: `voice-agent ask "<câu văn nói, không dấu>"`
Expected: mục đúng đứng đầu, điểm ≥ `KB_MIN_SCORE` (0.2). Nếu sai: thêm từ khoá vào heading, không hạ ngưỡng vội.

- [ ] **Step 4: Chạy test KB**

Run: `pytest tests/test_knowledge.py -q`
Expected: PASS (đặc biệt `test_project_knowledge_base_is_valid`).

- [ ] **Step 5: Commit**

```bash
git add knowledge/faq.md .env.example
git commit -m "feat(kb): knowledge base cho domain <tên domain>"
```

---

### Task 3 (CP3, 40 phút): Bộ đánh giá retrieval

**Files:** Modify: `eval/questions.json` (thay toàn bộ)

- [ ] **Step 1: Viết 20 câu**: 16 câu trong phạm vi (mỗi loại ít nhất 3 câu: đồng nghĩa, không dấu, văn nói có "ạ/nhỉ/vậy"), 4 câu ngoài phạm vi, trong đó **ít nhất 1 câu "bẫy"** cùng chủ đề domain nhưng KB không có. `expect` phải trùng **chính xác** heading (không có `## `).
- [ ] **Step 2: Chạy eval**

Run: `voice-agent eval`
Expected: `Retrieval accuracy: ≥ 80%`, exit code 0.

- [ ] **Step 3: Sửa câu sai bằng cách cải thiện heading KB, không sửa câu eval cho dễ hơn.** Giữ lại 1–2 câu sai thật (nếu tổng vẫn ≥ 80%) để phân tích ở `EVALUATION.md` mục 4.
- [ ] **Step 4: Run** `pytest tests/test_evaluation.py -q`. Expected: PASS.
- [ ] **Step 5: Commit**: `git commit -am "test(eval): bộ 20 câu đánh giá retrieval"`

---

### Task 4 (Bonus C, phần 1): Logic latency thuần Python

**Files:**
- Create: `src/voice_agent/latency.py`
- Test: `tests/test_latency.py`

**Interfaces:**
- Produces:
  - `class LatencyTracker` với `user_stopped(ts: float) -> None` và `bot_started(ts: float) -> float | None` (trả latency tính bằng giây rồi xoá trạng thái chờ; trả `None` nếu không có stop đang chờ hoặc latency âm).
  - `percentile(values: list[float], pct: float) -> float`: nearest-rank, `values[ceil(pct/100*n) - 1]` trên dãy đã sắp xếp.
  - `summarize(latencies: list[float]) -> dict[str, float]` với các key `count`, `mean`, `p90`, `max`; `ValueError` khi rỗng.
  - `latencies_from_records(records: Iterable[dict]) -> list[float]`: lấy `float(r["latency_s"])` của các dòng có `role == "latency"`.
  - `LATENCY_ROLE = "latency"`

- [ ] **Step 1: Viết test fail**

```python
def test_tracker_measures_stop_to_bot_start():
    t = LatencyTracker(); t.user_stopped(10.0)
    assert t.bot_started(10.8) == pytest.approx(0.8)
    assert t.bot_started(11.0) is None          # đã xoá trạng thái chờ

def test_bot_start_without_user_stop_is_ignored():
    assert LatencyTracker().bot_started(5.0) is None

def test_latest_user_stop_wins():
    t = LatencyTracker(); t.user_stopped(1.0); t.user_stopped(3.0)
    assert t.bot_started(3.5) == pytest.approx(0.5)

def test_percentile_nearest_rank():
    assert percentile([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 90) == 9
    assert percentile([0.7], 90) == 0.7

def test_summarize():
    s = summarize([1.0, 2.0, 3.0])
    assert s == {"count": 3, "mean": pytest.approx(2.0), "p90": 3.0, "max": 3.0}
    with pytest.raises(ValueError):
        summarize([])

def test_latencies_from_records_skips_other_roles():
    rows = [{"role": "user", "text": "hi"}, {"role": "latency", "text": "0.900", "latency_s": 0.9}]
    assert latencies_from_records(rows) == [0.9]
```

- [ ] **Step 2: Run** `pytest tests/test_latency.py -q`. Expected: FAIL (`ModuleNotFoundError: voice_agent.latency`).
- [ ] **Step 3: Implement `src/voice_agent/latency.py`** theo Interfaces; không import Pipecat.
- [ ] **Step 4: Run** `pytest tests/test_latency.py -q ; ruff check .`. Expected: PASS.
- [ ] **Step 5: Commit**: `git commit -m "feat(latency): tracker và thống kê latency mỗi lượt"`

---

### Task 5 (Bonus C, phần 2): Lệnh `voice-agent latency`

**Files:**
- Modify: `src/voice_agent/cli.py` (thêm `cmd_latency` và subparser `latency`)
- Test: `tests/test_latency.py`

**Interfaces:**
- Consumes: `summarize`, `latencies_from_records` (Task 4); `read_transcript(path)` từ `transcript.py`.
- Produces: `cmd_latency(args) -> int`; subparser `latency` với `paths` (`nargs="+"`). Mỗi path được mở rộng bằng `glob.glob`; nếu không khớp file nào thì giữ nguyên path. In đúng một dòng:
  `Số lượt: {count} | Trung bình: {mean:.2f}s | p90: {p90:.2f}s | Max: {max:.2f}s`.
  Không có dòng latency nào → in `✗ Không có dữ liệu latency trong transcript.` và trả 1.

- [ ] **Step 1: Viết test fail** (gọi `voice_agent.cli.main([...])`, dùng `capsys`, transcript giả ghi bằng `TranscriptLogger(..., log_dir=tmp_path)`)

```python
def test_cli_latency_prints_mean_and_p90(tmp_path, capsys):
    log = TranscriptLogger("s1", log_dir=tmp_path)
    for x in (0.5, 1.0, 1.5):
        log.write("latency", f"{x:.3f}", latency_s=x)
    assert main(["latency", str(log.path)]) == 0
    assert "Số lượt: 3 | Trung bình: 1.00s | p90: 1.50s" in capsys.readouterr().out

def test_cli_latency_expands_glob(tmp_path, capsys):
    for sid in ("a", "b"):
        TranscriptLogger(sid, log_dir=tmp_path).write("latency", "1.000", latency_s=1.0)
    assert main(["latency", str(tmp_path / "transcript-*.jsonl")]) == 0
    assert "Số lượt: 2" in capsys.readouterr().out

def test_cli_latency_without_records_fails_cleanly(tmp_path, capsys):
    log = TranscriptLogger("s2", log_dir=tmp_path); log.write("user", "xin chào")
    assert main(["latency", str(log.path)]) == 1
    assert "Không có dữ liệu latency" in capsys.readouterr().out
```

- [ ] **Step 2: Run** `pytest tests/test_latency.py -q`. Expected: 3 test mới FAIL (`invalid choice: 'latency'`).
- [ ] **Step 3: Implement `cmd_latency`** và đăng ký subparser trong `build_parser()`.
- [ ] **Step 4: Run** `pytest -q ; ruff check .`. Expected: PASS toàn bộ.
- [ ] **Step 5: Commit**: `git commit -m "feat(cli): voice-agent latency in trung bình và p90"`

---

### Task 6 (Bonus C, phần 3): Observer Pipecat và gắn vào pipeline

**Files:**
- Create: `src/voice_agent/latency_observer.py`
- Modify: `src/voice_agent/bot.py` (truyền observer vào `PipelineWorker`)
- Test: `tests/test_latency.py`

**Interfaces:**
- Consumes: `LatencyTracker`, `LATENCY_ROLE` (Task 4); `TranscriptLogger.write(role, text, **extra)`.
- Produces: `class LatencyObserver(BaseObserver)` với `__init__(self, transcript: TranscriptLogger, clock: Callable[[], float] = time.monotonic)` và `async def on_push_frame(self, data) -> None`. Chỉ đọc `data.frame`. Bỏ qua frame có `frame.id` đã xử lý. `UserStoppedSpeakingFrame` → `tracker.user_stopped(clock())`; `BotStartedSpeakingFrame` → nếu `bot_started` trả số thì `transcript.write(LATENCY_ROLE, f"{x:.3f}", latency_s=round(x, 3))` và `logger.info("latency={:.3f}s", x)`.

- [ ] **Step 1: Xác minh API Pipecat đã cài** (tên class, tham số `observers`, tên frame)

Run: `python -c "import inspect; from pipecat.observers.base_observer import BaseObserver; print(inspect.signature(BaseObserver.on_push_frame)); from pipecat.pipeline.worker import PipelineWorker; print(inspect.signature(PipelineWorker.__init__)); from pipecat.frames.frames import UserStoppedSpeakingFrame, BotStartedSpeakingFrame"`
Expected: không lỗi import; `PipelineWorker.__init__` có tham số `observers`. Nếu khác (ví dụ chỉ có `VADUserStoppedSpeakingFrame`), dùng đúng tên in ra và ghi lựa chọn đó vào `ARCHITECTURE.md`.

- [ ] **Step 2: Viết test fail** (dùng `types.SimpleNamespace(frame=...)` thay `FramePushed`, đồng hồ giả trả lần lượt các giá trị)

```python
async def test_observer_writes_latency_record(tmp_path):
    log = TranscriptLogger("obs", log_dir=tmp_path)
    ticks = iter([10.0, 10.75])
    obs = LatencyObserver(log, clock=lambda: next(ticks))
    await obs.on_push_frame(SimpleNamespace(frame=UserStoppedSpeakingFrame()))
    await obs.on_push_frame(SimpleNamespace(frame=BotStartedSpeakingFrame()))
    assert latencies_from_records(read_transcript(log.path)) == [0.75]

async def test_observer_counts_each_frame_once(tmp_path):
    log = TranscriptLogger("dup", log_dir=tmp_path)
    ticks = iter([1.0, 2.0])
    obs = LatencyObserver(log, clock=lambda: next(ticks))
    stop, start = UserStoppedSpeakingFrame(), BotStartedSpeakingFrame()
    for f in (stop, stop, start, start):          # cùng frame đi qua nhiều processor
        await obs.on_push_frame(SimpleNamespace(frame=f))
    assert latencies_from_records(read_transcript(log.path)) == [1.0]
```

- [ ] **Step 3: Run** `pytest tests/test_latency.py -q`. Expected: FAIL (`ModuleNotFoundError: voice_agent.latency_observer`).
- [ ] **Step 4: Implement observer; trong `bot.py` tạo `LatencyObserver(transcript)` và truyền `observers=[...]` cho `PipelineWorker`.**
- [ ] **Step 5: Run** `pytest -q ; ruff check .`. Expected: PASS (gồm `test_bot_module_imports`).
- [ ] **Step 6: 🧑 Kiểm tra thật**: `voice-agent run`, hỏi 3 câu, ngắt kết nối, rồi `voice-agent latency logs/transcript-*.jsonl`. Expected: `Số lượt: 3` và số giây hợp lý (0.5–3s). Đối chiếu với tổng TTFB STT+LLM+TTS trong log terminal cho cùng lượt.
- [ ] **Step 7: Commit**: `git commit -m "feat(latency): observer ghi latency mỗi lượt vào transcript"`

---

### Task 7 (Bonus A, ~1,5 giờ): Retrieval bằng embedding

**Files:**
- Create: `src/voice_agent/embedding.py`
- Modify: `src/voice_agent/config.py` (thêm `kb_backend`, `kb_embed_model`, validate, `required_providers`, `summary`)
- Modify: `src/voice_agent/cli.py`, `src/voice_agent/bot.py`: thay `KnowledgeBase.from_file(cfg.knowledge_path)` bằng `build_knowledge_base(cfg)` trong `bot.run_bot`, `cmd_ask`, `cmd_eval`, `submission_checks` (giữ `cmd_check` dùng từ khoá để không gọi API)
- Modify: `.env.example` (thêm `KB_BACKEND=keyword`, `KB_EMBED_MODEL=text-embedding-3-small`, chú thích: khi đổi sang `embedding` phải dò lại `KB_MIN_SCORE`, khởi điểm 0.4), `.gitignore` (thêm `knowledge/*.embeddings.json`)
- Modify: `tests/test_cli_robustness.py`: trong `test_cli_output_survives_non_utf8_console` thêm `"KB_BACKEND": "keyword"` vào `env`
- Test: `tests/test_embedding.py`, `tests/test_config.py`

**Interfaces:**
- Consumes: `Entry`, `Hit`, `KnowledgeBase`, `parse_markdown`, `normalize` từ `knowledge.py`.
- Produces:
  - `Embedder = Callable[[list[str]], list[list[float]]]`
  - `cosine(a: list[float], b: list[float]) -> float` (trả 0.0 nếu một vector có độ dài 0)
  - `class EmbeddingKnowledgeBase(KnowledgeBase)`, `__init__(self, entries: list[Entry], embedder: Embedder, model: str, cache_path: Path | None = None)`. Gọi `super().__init__(entries)` để giữ chỉ mục từ khoá làm dự phòng. Mỗi mục embed chuỗi `f"{question}\n{answer}"`, gọi embedder **một lần** cho mọi mục còn thiếu trong cache.
  - `EmbeddingKnowledgeBase.search(query, top_k=3, min_score=0.0) -> list[Hit]`: điểm là `max(0.0, cosine)`, lọc `>= min_score` và `> 0`, sắp giảm dần, cắt `top_k`. Nếu embedder ném exception khi embed câu hỏi: `logger.warning(...)` rồi trả `super().search(query, top_k, min_score)`.
  - Cache JSON: `{"model": str, "vectors": {sha256(text): list[float]}}`. Model khác thì bỏ toàn bộ cache; ghi lại file sau khi embed thêm.
  - `openai_embedder(api_key: str, model: str) -> Embedder`: import `openai` bên trong hàm, gọi `OpenAI(api_key=...).embeddings.create(model=model, input=texts)`, trả vector theo thứ tự input.
  - `build_knowledge_base(cfg: AgentConfig, embedder: Embedder | None = None) -> KnowledgeBase`: `keyword` thì `KnowledgeBase.from_file`; `embedding` thì `EmbeddingKnowledgeBase(..., cache_path=cfg.knowledge_path.with_suffix(".embeddings.json"))`. Nếu dựng embedding lỗi thì `logger.warning` và trả KB từ khoá.
  - Config: `KB_BACKEND` ∈ (`keyword`, `embedding`), mặc định `keyword`; `KB_EMBED_MODEL` mặc định `text-embedding-3-small`; `required_providers()` thêm `"openai"` khi `kb_backend == "embedding"`.

- [ ] **Step 1: Viết test fail** (`tests/test_embedding.py`, embedder giả không gọi mạng)

```python
CONCEPTS = {"tre": 0, "cham": 0, "mo cua": 1}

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

ENTRIES = [Entry("Độ trễ là gì?", "Thời gian chờ bot trả lời."),
           Entry("Giờ mở cửa thư viện?", "Từ 8 giờ sáng.")]

def test_cosine():
    assert cosine([1, 0], [1, 0]) == pytest.approx(1.0)
    assert cosine([1, 0], [0, 1]) == pytest.approx(0.0)
    assert cosine([0, 0], [1, 0]) == 0.0

def test_embedding_search_matches_synonym():
    kb = EmbeddingKnowledgeBase(ENTRIES, make_fake([]), "fake")
    assert kb.search("bot phản hồi chậm quá", top_k=1, min_score=0.4)[0].entry.question == "Độ trễ là gì?"
    assert kb.search("giá vàng hôm nay", min_score=0.4) == []

def test_cache_reuses_vectors(tmp_path):
    cache, calls = tmp_path / "c.json", []
    EmbeddingKnowledgeBase(ENTRIES, make_fake(calls), "fake", cache_path=cache)
    EmbeddingKnowledgeBase(ENTRIES, make_fake(calls), "fake", cache_path=cache)
    assert calls == [2]                              # lần hai không embed lại mục nào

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
        if calls:                                   # lần đầu (embed mục KB) chạy được, sau đó lỗi
            raise RuntimeError("429")
        return fake(texts)
    kb = EmbeddingKnowledgeBase(ENTRIES, flaky, "fake")
    assert kb.search("gio mo cua thu vien", min_score=0.2)[0].entry.question == "Giờ mở cửa thư viện?"

def test_build_defaults_to_keyword(base_env):
    kb = build_knowledge_base(load_config(base_env))
    assert type(kb) is KnowledgeBase

def test_build_falls_back_to_keyword_when_embedding_fails(base_env):
    def broken(texts):
        raise RuntimeError("offline")
    kb = build_knowledge_base(load_config({**base_env, "KB_BACKEND": "embedding"}), embedder=broken)
    assert type(kb) is KnowledgeBase
```

Thêm vào `tests/test_config.py`:

```python
def test_kb_backend_rejects_unknown(base_env):
    with pytest.raises(ConfigError, match="KB_BACKEND"):
        load_config({**base_env, "KB_BACKEND": "bm25"}).validate()

def test_embedding_backend_requires_openai_key(base_env):
    env = {**base_env, "KB_BACKEND": "embedding", "LLM_PROVIDER": "anthropic",
           "ANTHROPIC_API_KEY": "sk-ant-test", "STT_PROVIDER": "deepgram", "DEEPGRAM_API_KEY": "dg",
           "TTS_PROVIDER": "cartesia", "CARTESIA_API_KEY": "ck",
           "TTS_VOICE": "71a7ad14-091c-4e8e-a314-022ece01c121", "OPENAI_API_KEY": ""}
    with pytest.raises(ConfigError, match="OPENAI_API_KEY"):
        load_config(env).validate()
```

- [ ] **Step 2: Run** `pytest tests/test_embedding.py tests/test_config.py -q`. Expected: FAIL (`ModuleNotFoundError: voice_agent.embedding`).
- [ ] **Step 3: Implement** `embedding.py`, phần config, thay các chỗ dựng KB trong `cli.py`/`bot.py`, sửa `.env.example`, `.gitignore`, `test_cli_robustness.py`.
- [ ] **Step 4: Run** `ruff check . ; pytest -q`. Expected: PASS toàn bộ. Kiểm tra thêm `git status`: không có file `*.embeddings.json` nào bị track.
- [ ] **Step 5: Đo trước/sau trên cùng `eval/questions.json`** (🧑 cần key thật cho lần chạy embedding)

```powershell
voice-agent eval                                    # trước: keyword
$env:KB_BACKEND = "embedding"; $env:KB_MIN_SCORE = "0.4"
voice-agent eval                                    # sau: embedding
Remove-Item Env:KB_BACKEND, Env:KB_MIN_SCORE
```

Dò `KB_MIN_SCORE` trong khoảng 0.3–0.5 sao cho các câu ngoài phạm vi vẫn bị từ chối. Lưu lại dòng accuracy của cả hai lần và các câu đổi kết quả (đặc biệt câu đồng nghĩa) cho `EVALUATION.md` mục 5. Nếu embedding không tốt hơn thì vẫn ghi đúng số đo và giữ `keyword` trong cấu hình chốt.

- [ ] **Step 6: Commit**: `git commit -m "feat(kb): retrieval bằng embedding, chọn qua KB_BACKEND"`

---

### Task 8 (Bonus D, ~45 phút): Xử lý im lặng và kết thúc hội thoại

**Files:**
- Create: `src/voice_agent/idle.py`
- Modify: `src/voice_agent/config.py` (`idle_timeout_secs`), `src/voice_agent/prompts.py` (câu nói), `src/voice_agent/bot.py` (gắn sự kiện), `.env.example` (`IDLE_TIMEOUT_SECS=15`)
- Test: `tests/test_idle.py`, `tests/test_config.py`

**Interfaces:**
- Produces:
  - `class IdleAction(Enum)`: `PROMPT = "prompt"`, `GOODBYE = "goodbye"`
  - `class IdlePolicy`, `__init__(self, max_prompts: int = 1)`; `on_idle() -> IdleAction` trả `PROMPT` cho `max_prompts` lần đầu, sau đó luôn trả `GOODBYE`; `reset() -> None` đưa bộ đếm về 0.
  - Trong `prompts.py`: `IDLE_PROMPT = {"vi": "Bạn còn câu hỏi nào không?", "en": "Do you have any other questions?"}` và `IDLE_GOODBYE = {"vi": "Cảm ơn bạn đã trò chuyện. Hẹn gặp lại!", "en": "Thanks for chatting. Goodbye!"}`
  - Config: `IDLE_TIMEOUT_SECS` kiểu float, mặc định `0` (tắt); hợp lệ khi bằng `0` hoặc nằm trong `[5, 600]`, sai thì báo `ConfigError` có tên biến.

- [ ] **Step 1: Xác minh API Pipecat đã cài**

Run: `python -c "import pipecat, os; print(os.path.dirname(pipecat.__file__))"`, rồi tìm `user_turn_idle` và `idle_timeout` trong thư mục đó bằng `rg -n`.
Expected: thấy event `on_user_turn_idle` và tên tham số đặt thời gian chờ (ví dụ trong `LLMUserAggregatorParams`). Nếu không có, dùng `UserIdleProcessor` (`pipecat.processors.user_idle_processor`) đặt sau `transport.input()`, và ghi lựa chọn này vào `ARCHITECTURE.md`.

- [ ] **Step 2: Viết test fail**

```python
def test_prompt_then_goodbye():
    p = IdlePolicy()
    assert [p.on_idle(), p.on_idle(), p.on_idle()] == [IdleAction.PROMPT, IdleAction.GOODBYE, IdleAction.GOODBYE]

def test_reset_after_user_speaks():
    p = IdlePolicy(); p.on_idle(); p.reset()
    assert p.on_idle() is IdleAction.PROMPT

def test_idle_messages_cover_vietnamese():
    assert IDLE_PROMPT["vi"] and IDLE_GOODBYE["vi"]
```

Thêm vào `tests/test_config.py`:

```python
@pytest.mark.parametrize(("raw", "ok"), [("0", True), ("15", True), ("2", False), ("601", False)])
def test_idle_timeout_range(base_env, raw, ok):
    cfg = load_config({**base_env, "IDLE_TIMEOUT_SECS": raw})
    if ok:
        cfg.validate()
    else:
        with pytest.raises(ConfigError, match="IDLE_TIMEOUT_SECS"):
            cfg.validate()
```

- [ ] **Step 3: Run** `pytest tests/test_idle.py tests/test_config.py -q`. Expected: FAIL (ImportError).
- [ ] **Step 4: Implement** `idle.py`, config, chuỗi trong `prompts.py`. Trong `bot.py`, khi `cfg.idle_timeout_secs > 0`: đặt timeout cho user aggregator theo API tìm được ở Step 1; handler idle gọi `policy.on_idle()`. Nếu là `PROMPT`: thêm câu vào `context` với role `assistant`, `transcript.write("assistant", text, idle=True)`, rồi `queue_frames([TTSSpeakFrame(text)])`. Nếu là `GOODBYE`: ghi transcript như trên kèm `end=True`, rồi `queue_frames([TTSSpeakFrame(text), EndFrame()])` để bot nói xong mới đóng phiên. Trong `on_user_turn_stopped` có sẵn, gọi thêm `policy.reset()`.
- [ ] **Step 5: Run** `ruff check . ; pytest -q`. Expected: PASS.
- [ ] **Step 6: 🧑 Kiểm tra thật với `IDLE_TIMEOUT_SECS=10`**: (a) im lặng sau lời chào, bot hỏi lại khoảng 10 giây sau, im tiếp thì bot chào và phiên đóng; (b) trả lời sau câu hỏi lại, bot không chào kết thúc ngay. Lấy mốc `ts` trong transcript để tính thời gian thực tế từ lượt cuối đến câu hỏi lại và đến câu chào. **Trước:** chạy cùng kịch bản với `IDLE_TIMEOUT_SECS=0`, ghi nhận phiên treo đến khi tự ngắt kết nối.
- [ ] **Step 7: Commit**: `git commit -m "feat(idle): hỏi lại khi im lặng, lần hai chào và kết thúc"`

---

### Task 9 (CP4, 60 phút): Tuning có số liệu

**Files:** Modify: `ARCHITECTURE.md` mục 4; `.env` (cấu hình chốt).

- [ ] **Step 1: 🧑 Chọn 5 câu cố định** (3 trong phạm vi, 1 ngoài phạm vi, 1 câu dài có ngập ngừng), đọc giống nhau ở mọi cấu hình.
- [ ] **Step 2: 🧑 Chạy 4 cấu hình, mỗi lần đổi một tham số, mỗi cấu hình một phiên** (một file transcript):
  0. Baseline `.env.example`
  1. `VAD_STOP_SECS=0.6`
  2. `VAD_STOP_SECS=1.0`
  3. `LLM_MODEL=gpt-5.5` + `LLM_REASONING_EFFORT=none` (cấu hình đang dùng trong `.env`; baseline `.env.example` vẫn là `gpt-4.1-mini`)
  4. `KB_BACKEND=embedding` với `KB_MIN_SCORE` đã dò ở Task 7: đo thời gian embed câu hỏi làm chậm thêm bao nhiêu, đây là số liệu trước/sau về latency của bonus A
- [ ] **Step 3: Đo mỗi phiên**: `voice-agent latency logs/transcript-<session>.jsonl`. Đếm số lần bị cắt lời từ trường `interrupted` và từ trải nghiệm; đếm đúng/tổng.
- [ ] **Step 4: Điền bảng mục 4** (latency TB lấy từ lệnh `latency`, ghi thêm p90 ở cột Nhận xét) và viết "Kết luận cấu hình chốt và trade-off" có lý do dựa trên số. Đặt cấu hình chốt vào `.env`.
- [ ] **Step 5: Commit**: `git commit -am "docs(arch): kết quả tuning 5 cấu hình"`

---

### Task 10 (Bonus B, tuỳ chọn, làm nếu còn ≥ 40 phút): Tool `get_current_datetime`

**Files:**
- Modify: `src/voice_agent/tools.py`, `src/voice_agent/prompts.py`, `src/voice_agent/bot.py`
- Test: `tests/test_tools_datetime.py`

**Interfaces:**
- Produces: `GET_CURRENT_DATETIME = "get_current_datetime"`; `current_datetime(now: datetime) -> dict[str, str]` trả `{"date": "12/12/2026", "weekday": "Thứ bảy", "time": "15:04"}`; `datetime_tool_schema()` (không có tham số); `make_datetime_handler(clock: Callable[[], datetime])`. Giờ lấy theo `Asia/Ho_Chi_Minh` (`zoneinfo`; Windows cần `tzdata`, thêm vào `dependencies` nếu `ZoneInfo` báo lỗi).

- [ ] **Step 1: Viết test fail**

```python
def test_current_datetime_vietnamese_weekday():
    r = current_datetime(datetime(2026, 12, 12, 15, 4))
    assert r == {"date": "12/12/2026", "weekday": "Thứ bảy", "time": "15:04"}
    assert current_datetime(datetime(2026, 12, 13, 8, 0))["weekday"] == "Chủ nhật"

def test_prompt_mentions_datetime_tool(base_env):
    assert GET_CURRENT_DATETIME in build_system_prompt(load_config(base_env))
```

- [ ] **Step 2: Run**, Expected: FAIL (ImportError).
- [ ] **Step 3: Implement**; thêm quy tắc 7 vào prompt: "Câu hỏi về hôm nay, ngày, giờ, thứ thì gọi get_current_datetime; kết hợp với search_knowledge nếu cần lịch trong tài liệu." Đăng ký tool thứ hai trong `bot.py` (`register_function` + thêm vào `standard_tools`).
- [ ] **Step 4: Run** `pytest -q ; ruff check .`. Expected: PASS.
- [ ] **Step 5: 🧑 Chứng minh bằng transcript**: hỏi "Hôm nay thứ mấy?" và một câu kết hợp với domain; dòng log `tool=get_current_datetime` và trích đoạn transcript đưa vào `EVALUATION.md` mục 5.
- [ ] **Step 6: Commit**: `git commit -m "feat(tools): thêm tool get_current_datetime"`

---

### Task 11 (CP5, 50 phút): Đánh giá bằng giọng nói và hoàn thiện tài liệu

**Files:** Modify: `docs/EVALUATION.md`, `ARCHITECTURE.md` (mục 1, 2, 3, 5, 6), `README.md` (thêm 1 đoạn mô tả domain, tuỳ chọn)

- [ ] **Step 1: 🧑 Với cấu hình chốt, đọc to toàn bộ 20 câu eval** (một hoặc vài phiên). Lấy "STT nghe được" và "Bot trả lời" từ `logs/transcript-*.jsonl`, bỏ qua dòng `role == "latency"`.
- [ ] **Step 2: Điền `docs/EVALUATION.md`**: mục 1 dán dòng cuối `voice-agent eval`; mục 2 đủ 20 dòng; mục 3 tổng hợp (latency TB lấy từ `voice-agent latency`); mục 4 ba lỗi đáng chú ý, phân loại STT / retrieval / prompt / TTS.
- [ ] **Step 3: Thêm `## 5. Bài nâng cao`** vào `EVALUATION.md`, mỗi bài một tiểu mục có số **trước/sau**:
  - **C**: trước là latency ước lượng thủ công (TTFB/bấm giờ), sau là `mean`/`p90` tự động của cùng phiên, kèm chênh lệch.
  - **A**: accuracy của `voice-agent eval` với keyword so với embedding, bảng các câu đổi kết quả (nhất là câu đồng nghĩa), latency cấu hình 4 so với baseline (Task 9).
  - **D**: kịch bản im lặng với `IDLE_TIMEOUT_SECS=0` so với `10`: thời gian thực tế đến câu hỏi lại và đến lúc kết thúc (từ `ts`), trích đoạn transcript.
  - **B** (nếu làm): trích đoạn transcript có gọi tool.
- [ ] **Step 4: Hoàn thiện `ARCHITECTURE.md`**: mục 1 domain/người dùng/phạm vi, sơ đồ thêm observer latency, nhánh `KB_BACKEND` và luồng idle (và tool thứ hai nếu có); mục 2 bảng cấu hình chốt (ghi rõ `KB_BACKEND`, `KB_MIN_SCORE`, `IDLE_TIMEOUT_SECS`); mục 3 grounding (đối chiếu `prompts.py`, xử lý `found=false`, embedding lỗi thì quay về từ khoá, log không chứa audio/key); mục 5 failure policy với kết quả đã thử thật: thử 401 bằng key sai trong một shell riêng; dòng "Người dùng im lặng lâu" lấy theo kết quả Task 8; mục 6 reproducibility (`python --version`, `pip show pipecat-ai`, model, model embedding, mạng/phần cứng). Thêm mục 7 mô tả các bonus C, A, D (và B).
- [ ] **Step 5: Kiểm tra**

Run: `pytest -q ; voice-agent submission-check`
Expected: chỉ còn mục link video chưa đạt.

- [ ] **Step 6: Commit**: `git commit -am "docs: đánh giá end-to-end và hoàn thiện architecture"`

---

### Task 12: Video, báo cáo, nộp bài

**Files:** Modify: `report/README.md`

- [ ] **Step 1: 🧑 Quay video 1–2 phút** (màn hình + tiếng): một câu trả lời đúng, một câu ngoài phạm vi bị từ chối, một lần ngắt lời bot; nên cho thấy lệnh `voice-agent latency` ở cuối. Upload Google Drive, quyền "Bất kỳ ai có đường liên kết", mở thử bằng cửa sổ ẩn danh.
- [ ] **Step 2: Điền `report/README.md`**: họ tên + MSSV, lớp L3B, domain, link video, bảng khai báo AI (Claude Code: lập kế hoạch, code và test bonus C/A/D (B nếu có), soạn khung tài liệu; số liệu và transcript do người làm lab tự đo).
- [ ] **Step 3: Kiểm tra cuối**

Run: `ruff check . ; pytest -q ; voice-agent submission-check ; git ls-files .env logs`
Expected: `Sẵn sàng nộp bài.`; lệnh `git ls-files` chỉ in `logs/.gitkeep`.

- [ ] **Step 4: Commit, push, xem CI**: `git commit -am "docs(report): link video và khai báo AI"` rồi `git push`; tab Actions xanh.
- [ ] **Step 5: 🧑 Nộp link repo lên LMS trước 23h59 (GMT+7).**
