# Báo cáo nộp bài

## Người nộp

- Họ tên và MSSV (hoặc tên nhóm): Đoàn Sỹ Hưng - 2A202603990
- Lớp (L3A / L3B): L3B
- Domain đã chọn: Trợ lý Thủ tục Cư trú & VNeID (đăng ký tạm trú, thường trú, thẻ Căn cước,
  tài khoản VNeID, Cổng Dịch vụ công)

## Video demo

Dài 1–2 phút, có đủ: một câu trả lời đúng, một câu ngoài phạm vi bị từ chối, một lần ngắt lời bot.
Đặt quyền *Bất kỳ ai có đường liên kết đều xem được*.

Link video: https://drive.google.com/file/d/1dM9dPXPMze9dAUpQcLlLjs9picyaoI6V/view?usp=sharing

## Khai báo sử dụng AI

| Công cụ | Dùng cho phần nào |
| --- | --- |
| Claude Code (Anthropic) | Lập kế hoạch làm bài và bonus theo checkpoint |
| Claude Code (Anthropic) | Tra cứu nguồn (Luật Cư trú 2020, Luật Căn cước 2023, Cổng Dịch vụ công, bài hướng dẫn VNeID) và soạn `knowledge/faq.md`; tôi đối chiếu lại với văn bản gốc, tự dán nguyên văn Điều 21, 22 Luật Cư trú |
| Claude Code (Anthropic) | Soạn `eval/questions.json` và chỉnh heading KB để tăng retrieval accuracy |
| Claude Code (Anthropic) | Code và test: hỗ trợ model gpt-5.x (`max_completion_tokens`, `LLM_REASONING_EFFORT`), bonus C (đo latency), A (embedding), D (xử lý im lặng) |
| Claude Code (Anthropic) | Soạn khung và các phần mô tả của `ARCHITECTURE.md`, `docs/EVALUATION.md`, `README.md` |
| Claude Code (Anthropic) | Hướng dẫn quy trình tuning và đánh giá; đọc transcript trong `logs/` và log terminal của các phiên tôi tự nói để điền bảng, tính latency bằng `voice-agent latency`, viết kết luận và phân tích lỗi; thêm dòng cấu hình vào đầu transcript để kiểm chứng mỗi phiên chạy cấu hình nào |

Số liệu latency, kết quả hỏi bằng giọng nói, transcript và video do tôi tự đo và tự quay. Số đo
retrieval offline và so sánh keyword / embedding lấy từ output thật của `voice-agent eval`
(lưu tại `docs/measurements/`).
