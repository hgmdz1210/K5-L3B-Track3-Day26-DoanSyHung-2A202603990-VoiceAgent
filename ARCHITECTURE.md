# Voice Agent Architecture Record

Team cập nhật tài liệu này cùng source. Ghi quyết định kiểm chứng được (số liệu, file, lệnh),
không ghi API key. `voice-agent submission-check` fail nếu còn chữ `TODO`.

> 👀 Xem bài mẫu đã điền đầy đủ, có sơ đồ và biểu đồ: [`ARCHITECTURE.example.md`](docs/examples/ARCHITECTURE.example.md)

## 1. System overview

**Domain:** Trợ lý Thủ tục Cư trú & VNeID, hướng dẫn thủ tục đăng ký cư trú, thẻ Căn cước và
ứng dụng VNeID. Nguồn: Luật Cư trú 2020, Luật Căn cước 2023, các nghị định và thông tư hướng
dẫn, Cổng Dịch vụ công quốc gia (danh sách link ở đầu [`knowledge/faq.md`](knowledge/faq.md),
tra cứu ngày 12/12/2026).

**Người dùng:** người dân, kể cả người lớn tuổi, muốn hỏi nhanh bằng giọng nói thay vì đọc văn
bản pháp luật hoặc gọi tổng đài.

**Phạm vi (22 mục):** đăng nhập Dịch vụ công bằng VNeID, VNeID mức 2, kích hoạt tài khoản, lỗi
OTP, hai số tổng đài, thẻ Căn cước (người lớn, trẻ dưới 14 tuổi, dưới 6 tuổi), đăng ký và gia
hạn tạm trú, đăng ký thường trú (hồ sơ, thời hạn 12 tháng khi chuyển nhà), xác nhận của chủ hộ,
thời hạn giải quyết, lệ phí, tra cứu tiến độ, sửa thông tin sai, sổ hộ khẩu.
**Ngoài phạm vi:** hộ chiếu, hộ tịch (kết hôn, khai sinh), giấy phép lái xe, câu hỏi đời sống →
từ chối và gợi ý hỏi chủ đề cư trú, Căn cước, VNeID.

```mermaid
flowchart LR
    U(["🧑 Người dân"]) -->|giọng nói| T1["WebRTC<br/>SmallWebRTC"]
    T1 --> VAD["Silero VAD<br/>+ smart-turn"]
    VAD --> STT["OpenAI STT<br/>gpt-4o-transcribe · vi"]
    STT --> LLM["OpenAI LLM<br/>gpt-4.1-mini"]
    LLM <-->|search_knowledge| KB[("📚 knowledge/faq.md<br/>22 mục · KB_BACKEND")]
    LLM --> TTS["OpenAI TTS<br/>gpt-realtime-2.1-mini · marin"]
    TTS --> T2["WebRTC"] -->|giọng nói| U
    VAD -.->|on_user_turn_idle| IDLE["⏳ IdlePolicy<br/>hỏi lại → chào, kết thúc"]
    IDLE -.-> TTS
    OBS["⏱️ LatencyObserver"] -.->|latency mỗi lượt| LOG[("📝 logs/transcript-*.jsonl")]
    LLM -.->|lượt user / assistant| LOG

    classDef io fill:#e3f2fd,stroke:#1e88e5,color:#0d47a1
    classDef ai fill:#ede7f6,stroke:#5e35b1,color:#311b92
    classDef data fill:#fff8e1,stroke:#f9a825,color:#5d4037
    classDef bonus fill:#e8f5e9,stroke:#43a047,color:#1b5e20
    class T1,T2 io
    class VAD,STT,LLM,TTS ai
    class KB,LOG data
    class IDLE,OBS bonus
```

Pipeline trong [`bot.py`](src/voice_agent/bot.py): `transport.input → STT → user aggregator →
LLM → TTS → transport.output → assistant aggregator`. Observer latency và xử lý im lặng gắn vào
`PipelineWorker` và user aggregator, không chèn thêm processor.

## 2. Thành phần và cấu hình chốt

| Thành phần | Provider / model | Tham số chính | Lý do chọn |
| --- | --- | --- | --- |
| 🎙️ STT | OpenAI `gpt-4o-transcribe` | `AGENT_LANGUAGE=vi`, `STT_PROMPT` (ngữ cảnh: VNeID, căn cước, tạm trú, Cổng Dịch vụ công…) | Một key OpenAI cho cả pipeline. Phiên thử đầu tiên (môi trường ồn) STT phiên âm tiếng ho, tiếng động thành tiếng Thái, Nhật, Lào và viết sai "VNIID"; STT nhận dạng từng đoạn VAD riêng lẻ nên đoạn ngắn thiếu ngữ cảnh. `STT_PROMPT` cho model biết đang nghe tiếng Việt về thủ tục hành chính; thử với cùng một đoạn audio: không prompt ra "VNEID", có prompt ra "VNeID" |
| 🧠 LLM | OpenAI `gpt-4.1-mini` | `temperature=0.3`, `max_completion_tokens=300` | Tuning #3 thử `gpt-5.5` (`reasoning_effort=none`): cũng đúng 5/5, câu trả lời đầy đủ hơn, latency 4.48 s so với 4.64 s, chênh lệch nằm trong mức dao động giữa các phiên. Không đáng chi phí cao hơn nên giữ `gpt-4.1-mini`. `gpt-6.2-sol`, `gpt-6.3-astra` bắt buộc bật suy luận nên không gọi tool được qua Chat Completions. Đổi model bằng `LLM_MODEL` (+ `LLM_REASONING_EFFORT` cho dòng gpt-5) |
| 🔊 TTS | OpenAI `gpt-realtime-2.1-mini` | `voice=marin`, `speed=1.0`, `TTS_INSTRUCTIONS` đọc tiếng Việt giọng ấm | Mặc định của starter, streaming nên phát ngay câu đầu |
| ⏱️ VAD / turn-taking | Silero + smart-turn | `stop_secs=0.2`, `confidence=0.8`, `ALLOW_INTERRUPTIONS=true`, `IDLE_TIMEOUT_SECS=15` | `stop_secs` theo mặc định Pipecat khuyến nghị; `confidence` nâng từ 0.7 lên 0.8 vì phiên thử đầu có 5 lượt rác do VAD bắt tiếng ồn. Giữ `stop_secs=0.2` sau tuning: 0.6 và 1.0 làm mỗi lượt chờ lâu hơn mà không cải thiện độ đúng (mục 4) |
| 📚 Knowledge base | 22 mục từ Luật Cư trú, Luật Căn cước, Cổng DVC | `KB_BACKEND=keyword`, `KB_TOP_K=3`, `KB_MIN_SCORE=0.2` | Tìm từ khoá đạt 96% (26/27) trên eval; embedding chỉ đạt 81% (xem mục 7) |

Model mới (gpt-5.x trở lên) từ chối `max_tokens` (HTTP 400) nên
[`services.py`](src/voice_agent/services.py) gửi `max_completion_tokens`; `gpt-4.1` nhận cả hai.
`reasoning_effort` chỉ gửi khi đặt `LLM_REASONING_EFFORT`.

## 3. Grounding và an toàn

```mermaid
flowchart TD
    Q["Câu đã nhận dạng"] --> C{"Chào hỏi /<br/>cảm ơn?"}
    C -->|có| R1["Trả lời tự nhiên<br/>không gọi tool"]
    C -->|không| S["search_knowledge(query)"]
    S --> F{"found?"}
    F -->|true| R2["Trả lời ≤ 3 câu<br/>chỉ từ results"]
    F -->|false| R3["'Xin lỗi, mình chưa có<br/>thông tin này' + gợi ý"]

    classDef ok fill:#e8f5e9,stroke:#43a047,color:#1b5e20
    classDef no fill:#ffebee,stroke:#e53935,color:#b71c1c
    classDef gate fill:#fff3e0,stroke:#fb8c00,color:#e65100
    class R1,R2 ok
    class R3 no
    class C,F gate
```

- System prompt ([`prompts.py`](src/voice_agent/prompts.py)) bắt buộc gọi `search_knowledge`
  trước mọi câu hỏi kiến thức và chỉ dùng kết quả tool, tối đa 3 câu, cấm markdown và emoji vì
  câu trả lời được đọc thành tiếng.
- Tool ([`tools.py`](src/voice_agent/tools.py)) luôn trả `found`; `found=false` thì không có dữ
  liệu nào để LLM dựa vào, prompt buộc nói câu từ chối cố định rồi gợi ý chủ đề khác.
- `KB_MIN_SCORE=0.2`: dưới ngưỡng coi là không tìm thấy. Câu ngoài phạm vi trong eval có điểm
  0.00, trừ "Đăng ký kết hôn ở đâu?" khớp nhầm 0.33 (phân tích ở `docs/EVALUATION.md` mục 4).
- `LLM_TEMPERATURE=0.3` để bám tài liệu; kiến thức chỉ nằm trong `knowledge/`, persona chỉ đặt
  giọng điệu.
- Tool chạy ở thread riêng (`asyncio.to_thread`) để tìm kiếm không chặn pipeline âm thanh.
- Log: transcript JSONL chỉ ghi text từng lượt và số đo latency; không ghi audio, không ghi API
  key (`summary()` che key, `.env` và `logs/*` nằm trong `.gitignore`).

## 4. Thí nghiệm tuning

Đo latency = từ lúc ngừng nói đến lúc nghe tiếng đầu tiên của bot. Đo tự động bằng
`LatencyObserver` (bonus C, mục 7) và đọc bằng `voice-agent latency logs/transcript-<phiên>.jsonl`.
Mỗi cấu hình hỏi cùng 5 câu (3 trong phạm vi, 1 ngoài phạm vi, 1 câu dài có ngập ngừng), mỗi
cấu hình một phiên.

| # | Thay đổi so với baseline | Latency TB (s) | Số lần bị cắt lời | Đúng / tổng | Nhận xét |
| --- | --- | ---: | ---: | ---: | --- |
| 0 | Baseline (`.env.example`: `gpt-4.1-mini`, VAD 0.2, `VAD_CONFIDENCE=0.8`, `STT_PROMPT`) | 4.64 | 0 | 5/5 | p90 6.52 s (câu đầu chậm nhất). STT nghe đúng cả 5 câu; câu 5 có ngập ngừng ("Cho em hỏi là… Thì…") vẫn là 1 lượt. Bằng chứng: `docs/measurements/2026-12-12-tuning-0-baseline.txt` |
| 1 | `VAD_STOP_SECS=0.6` | 5.12 | 1 | 5/5 | p90 7.14 s. Chậm hơn baseline ~0.5 s/câu. Câu 5 vẫn bị tách: "Cho em hỏi là" thành một lượt riêng, phần sau nối vào trước khi bot kịp nói nên câu trả lời vẫn đúng, nhưng câu này chờ 7.14 s. Bằng chứng: `docs/measurements/2026-12-13-tuning-1-vad-0.6.txt` |
| 2 | `VAD_STOP_SECS=1.0` | 4.91 | 0 | 5/5 | p90 5.71 s. Câu 5 có ngập ngừng vẫn là 1 lượt. Thời gian chờ chốt lượt đều ~1.9 s mọi câu, nên câu ngắn chậm hơn baseline. Bằng chứng: `docs/measurements/2026-12-13-tuning-2-vad-1.0.txt` |
| 3 | `LLM_MODEL=gpt-5.5`, `LLM_REASONING_EFFORT=none` | 4.48 | 1 | 5/5 | p90 5.38 s. Cấu hình xác nhận từ dòng `config` đầu transcript. Câu trả lời đầy đủ hơn nhưng vẫn bám tài liệu (chi tiết thêm như "tạm trú tối đa 2 năm" có trong `faq.md`). Câu 5 bị tách "Cho em hỏi là" nhưng bot chưa nói nên vẫn đúng. Bằng chứng: `docs/measurements/2026-12-13-tuning-3-gpt-5.5.txt` |
| 4 | `KB_BACKEND=embedding`, `KB_MIN_SCORE=0.4` | 4.50 | 1 | 5/5 | p90 5.53 s. Với 5 câu này embedding tìm đúng mục như keyword (điểm cao hơn, ~0.67), nhưng mỗi lượt tốn thêm 1 lần gọi API embedding; trên 27 câu offline embedding kém hơn (81% so với 96%, bonus A). Câu 5 bị tách "Cho em hỏi là" như #1, #3. Bằng chứng: `docs/measurements/2026-12-13-tuning-4-embedding.txt` |

Mọi cấu hình được đo trên cùng máy, cùng mạng và cùng 5 câu hỏi (#0 ngày 12/12, #1–#4 ngày
13/12/2026). Mỗi dòng
là một phiên; số liệu gốc nằm trong `docs/measurements/`.

**Cấu hình chốt: baseline #0** (`gpt-4.1-mini`, `VAD_STOP_SECS=0.2`, `VAD_CONFIDENCE=0.8`,
`STT_PROMPT`, `KB_BACKEND=keyword`), đúng như `.env.example`.

- **Latency không phân định được thắng thua.** Trung bình các cấu hình nằm trong khoảng
  4.48–5.12 s, chênh lệch tối đa 0.64 s, trong khi ngay trong một phiên latency từng câu đã
  dao động hơn 1 s (baseline: 3.54–6.52 s). Với 5 câu mỗi cấu hình, không có cấu hình nào
  nhanh hơn baseline một cách đáng tin.
- **Độ đúng như nhau:** cả 5 cấu hình đều trả lời đúng 5/5, kể cả câu ngoài phạm vi (từ chối
  đúng).
- **VAD (#1, #2):** tăng `stop_secs` làm mỗi lượt chờ chốt lâu hơn: từ lúc ngừng nói đến lúc
  chốt lượt (gồm VAD, smart-turn và STT) là khoảng 1.9 s ở mọi câu với 1.0, so với 1.0–1.7 s
  trung bình với 0.2 (tính từ mốc thời gian trong transcript). 0.6 vẫn bị tách câu ngập ngừng; chỉ 1.0 là không tách. Việc tách
  câu 5 ("Cho em hỏi là" thành lượt riêng) xảy ra ở cả 0.2 (#3, #4) và 0.6 (#1), nhưng không
  xảy ra ở baseline #0, nên nó phụ thuộc vào độ dài lúc người nói ngập ngừng nhiều hơn là vào
  `stop_secs`. Cả 3 lần tách đều vô hại: phần sau đến trước khi bot kịp nói, LLM bị huỷ và chạy
  lại với câu đầy đủ, nên câu trả lời vẫn đúng. Trade-off: 1.0 an toàn hơn cho người nói chậm,
  nhưng câu hỏi ngắn nào cũng chậm thêm gần 1 s.
- **LLM (#3):** `gpt-5.5` trả lời đầy đủ hơn mà vẫn bám tài liệu, nhưng không nhanh hơn rõ rệt
  và đắt hơn. Với bộ FAQ ngắn này `gpt-4.1-mini` là đủ.
- **Retrieval (#4):** embedding tìm đúng mục cho cả 5 câu (điểm cao hơn, khoảng 0.67), nhưng
  mỗi lượt tốn thêm một lần gọi API embedding, và trên 27 câu đo offline embedding kém hơn
  keyword (81% so với 96%, mục 7 bonus A). Giữ keyword.
- **Nút thắt latency:** theo log Pipecat, mỗi lượt gồm khoảng 1–1.7 s để chốt lượt (VAD,
  smart-turn, STT), khoảng 0.6–0.9 s đến token đầu của LLM ở lần gọi tool, thêm một lần gọi
  LLM nữa sau khi có kết quả tool (lại 0.6–0.9 s), và khoảng 0.4–0.7 s để TTS ra tiếng đầu. Hai lần gọi LLM mỗi câu
  (gọi tool, rồi trả lời) là phần lớn nhất. Muốn nhanh hơn nữa phải đổi kiến trúc (ví dụ
  nhồi sẵn tài liệu vào prompt để bỏ bước gọi tool, hoặc dùng speech-to-speech), không phải
  chỉnh tham số.

## 5. Failure policy

| Tình huống | Hành vi mong muốn | Đã kiểm tra? |
| --- | --- | --- |
| ❓ Câu hỏi ngoài tài liệu | Từ chối lịch sự, gợi ý chủ đề khác | ✅ Bằng giọng (eval 13/12/2026): 5/5 câu ngoài phạm vi bị từ chối, kể cả "Đăng ký kết hôn ở đâu?" mà retrieval khớp nhầm (offline 4/5 `found=false`). Câu từ chối có gợi ý hỏi về cư trú, VNeID. Chi tiết: `docs/EVALUATION.md` mục 2, 4 |
| 🔇 STT nghe sai / câu mơ hồ | Hỏi lại một câu ngắn (quy tắc 6 trong system prompt) | ✅ Bằng giọng (13/12/2026, phiên `2d90ab57`, lúc chạy cấu hình #3 `gpt-5.5`): nói "Tổng đài dịch vụ công số mấy?", STT nghe thành "Tổng đài dịch vụ. Công số mấy?"; bot không đoán mà hỏi lại "Bạn muốn hỏi số tổng đài dịch vụ công quốc gia, hay tổng đài của công an về cư trú và căn cước ạ?". Bằng chứng: `docs/measurements/2026-12-13-failure-stt-misheard.txt` |
| ✋ Người dùng ngắt lời | Bot dừng phát ngay, nghe câu mới (`ALLOW_INTERRUPTIONS=true`, dùng tai nghe); lượt bị ngắt ghi `interrupted=true` trong transcript | ✅ Bằng giọng (phiên `ced7098c`): đang đọc hồ sơ thường trú thì người dùng chen "Tổng đài VNeID số mấy?"; lượt đang đọc ghi `interrupted=true`, bot trả lời ngay câu mới (1900 0368). Bằng chứng: `docs/measurements/2026-12-13-failure-idle-interrupt.txt` |
| 🔑 Provider lỗi 401/429/timeout | `voice-agent check --online` báo trước khi chạy; `voice-agent run` không khởi động khi thiếu key; embedding lỗi thì quay về tìm từ khoá | ✅ key sai → `✗ openai: key bị từ chối (HTTP 401)`; key trống → `run` dừng với "Thiếu OPENAI_API_KEY"; embedding lỗi → test `test_query_embedding_failure_falls_back_to_keyword` |
| 💤 Người dùng im lặng lâu | Sau `IDLE_TIMEOUT_SECS` giây hỏi "Bạn còn câu hỏi nào không?", im tiếp thì chào và kết thúc phiên (bonus D) | Logic: ✅ `tests/test_idle.py`. Bằng giọng ✅ (`IDLE_TIMEOUT_SECS=10`): bot nói xong lời chào, 10.0 s sau hỏi lại, im tiếp 10.0 s thì chào và kết thúc phiên; trả lời sau câu hỏi lại thì bộ đếm reset, bot hỏi lại lần nữa chứ không kết thúc ngay (EVALUATION mục 5D) |

## 6. Reproducibility

- Python 3.12.10 · `pipecat-ai` 1.18.0 · `openai` 3.68.0 · Windows 11 (10.0.26300).
- Model: STT `gpt-4o-transcribe`, LLM `gpt-4.1-mini` (tuning #3 thử thêm `gpt-5.5`), TTS
  `gpt-realtime-2.1-mini`, embedding (bonus A) `text-embedding-3-small`.
- Cài đặt và chạy: `python -m pip install -e ".[dev]"`, `voice-agent check --online`,
  `voice-agent run`, mở <http://localhost:7860/client>, dùng tai nghe.
- Baseline tuning: `.env.example` (đã gồm `STT_PROMPT`, `VAD_CONFIDENCE=0.8`). Cấu hình chốt:
  chính là baseline này (mục 4). Mỗi transcript ghi cấu hình của phiên ở dòng `config` đầu tiên.
- Kiểm tra offline: `ruff check . && pytest -q` (95 test), `voice-agent eval` (96%, 26/27).
- Mạng khi đo latency: Internet 38 Mbps (người dùng đo ngày 13/12/2026); server chạy local trên
  cùng máy, chỉ các lời gọi API OpenAI (STT, LLM, TTS, embedding) đi qua mạng.

## 7. Bài nâng cao

### C. Đo latency tự động

- [`latency.py`](src/voice_agent/latency.py): `LatencyTracker` ghép mỗi lần bot bắt đầu nói với
  lần người dùng ngừng nói gần nhất; `summarize` tính trung bình, p90 (nearest-rank), max.
- [`latency_observer.py`](src/voice_agent/latency_observer.py): observer Pipecat, ghi dòng
  `{"role": "latency", "latency_s": ...}` vào transcript mỗi lượt.
- Lệnh `voice-agent latency <file hoặc mẫu *>` in `Số lượt | Trung bình | p90 | Max`, tự mở rộng
  dấu `*` vì PowerShell không làm việc đó.
- **Khác với gợi ý trong `docs/advanced/`:** mốc "ngừng nói" lấy từ
  `VADUserStoppedSpeakingFrame` (thời điểm = `timestamp - stop_secs`), không lấy
  `UserStoppedSpeakingFrame`. Trong Pipecat 1.18, `UserStoppedSpeakingFrame` chỉ phát khi lượt
  nói đã kết thúc, sau cả thời gian chờ VAD và smart-turn, nên sẽ giấu phần chờ đó và đổi
  `VAD_STOP_SECS` không thấy khác biệt. Cách đo này đúng với định nghĩa ở mục 4.
- Bỏ qua lượt bot nói mà không có người dùng nói trước (câu chào); hai lần ngừng nói liên tiếp
  thì lấy lần cuối. Test: [`tests/test_latency.py`](tests/test_latency.py) (13 test).

### A. Retrieval bằng embedding

- [`embedding.py`](src/voice_agent/embedding.py): `EmbeddingKnowledgeBase` giữ nguyên interface
  `search(query, top_k, min_score)`; chọn bằng `KB_BACKEND=embedding`, model `KB_EMBED_MODEL`.
- Vector của các mục KB được cache ra `knowledge/faq.embeddings.json` (gitignore), chỉ embed lại
  mục đổi nội dung hoặc khi đổi model. API lỗi (mất mạng, 401, 429) thì quay về tìm từ khoá;
  client đặt timeout 5 s, thử lại 1 lần.
- Kết quả trên cùng 27 câu eval: keyword 96% so với embedding 81% (ngưỡng 0.35–0.40) và 74%
  (0.45). Không chọn embedding cho cấu hình chốt; phân tích ở `docs/EVALUATION.md` mục 5.
- Test: [`tests/test_embedding.py`](tests/test_embedding.py) (9 test, embedder giả, không gọi mạng).

### D. Xử lý im lặng và kết thúc hội thoại

- [`idle.py`](src/voice_agent/idle.py): `IdlePolicy` lần im lặng đầu trả `PROMPT`, các lần sau
  trả `GOODBYE`; người dùng nói lại thì `reset()`.
- [`bot.py`](src/voice_agent/bot.py) dùng `user_idle_timeout` và event `on_user_turn_idle` của
  user aggregator. Bộ đếm chạy từ lúc bot nói xong; câu chào kết thúc gửi kèm `EndFrame` để bot
  nói hết rồi mới đóng phiên.
- Bật bằng `IDLE_TIMEOUT_SECS` (0 = tắt, nếu bật thì 5–600). Test:
  [`tests/test_idle.py`](tests/test_idle.py) và `test_idle_timeout_range`.
