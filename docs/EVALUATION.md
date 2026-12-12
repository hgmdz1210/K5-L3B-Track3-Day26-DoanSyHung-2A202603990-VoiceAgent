# Đánh giá end-to-end

Hỏi bằng **giọng nói** toàn bộ câu trong `eval/questions.json` (cấu hình chốt trong
`ARCHITECTURE.md`). Lấy câu STT nghe được và câu bot trả lời từ `logs/transcript-*.jsonl`.

> 👀 Xem bài mẫu đã điền đầy đủ, có sơ đồ và biểu đồ: [`EVALUATION.example.md`](examples/EVALUATION.example.md)

## 1. Retrieval offline

Dán kết quả dòng cuối của `voice-agent eval`:

```text
Retrieval accuracy: 96% (26/27)
```

Bộ eval có 27 câu: 22 câu trong phạm vi (văn nói, không dấu, từ đồng nghĩa với heading) và 5 câu
ngoài phạm vi, trong đó 2 câu "bẫy" cùng chủ đề hành chính ("Đăng ký kết hôn ở đâu?", "đổi
giấy phép lái xe trên vneid thế nào"). Câu sai duy nhất là "Đăng ký kết hôn ở đâu?" (mục 4).

## 2. Kết quả bằng giọng nói

Cột "Ghi chú" ghi mục KB mong đợi theo `eval/questions.json`.

| # | Câu hỏi (nói) | STT nghe được | Bot trả lời (tóm tắt) | Đúng tài liệu? | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| 1 | đăng nhập trang dịch vụ công bằng vneid kiểu gì | TODO | TODO | TODO | mục: Cách đăng nhập trang Dịch vụ công bằng VNeID? |
| 2 | vao dich vu cong bang vneid cu bao loi | TODO | TODO | TODO | mục: Bị lỗi không đăng nhập được Dịch vụ công bằng VNeID phải làm sao? |
| 3 | định danh điện tử mức 2 thì làm ở chỗ nào vậy | TODO | TODO | TODO | mục: Tài khoản định danh điện tử VNeID mức 2 là gì, đăng ký ở đâu? |
| 4 | tải app vneid về rồi kích hoạt sao | TODO | TODO | TODO | mục: Kích hoạt tài khoản VNeID trên điện thoại như thế nào? |
| 5 | vneid không gửi mã otp về máy tôi | TODO | TODO | TODO | mục: VNeID không gửi mã OTP, không nhận được mã về điện thoại phải làm sao? |
| 6 | cho mình xin số tổng đài vneid | TODO | TODO | TODO | mục: Tổng đài hỗ trợ VNeID số điện thoại là bao nhiêu? |
| 7 | hotline của cổng dịch vụ công là gì | TODO | TODO | TODO | mục: Hotline tổng đài Cổng Dịch vụ công quốc gia là số nào? |
| 8 | mấy tuổi thì bắt buộc làm căn cước | TODO | TODO | TODO | mục: Ai bắt buộc phải làm thẻ Căn cước? |
| 9 | làm căn cước online trên vneid được không | TODO | TODO | TODO | mục: Làm thẻ Căn cước trực tuyến trên VNeID như thế nào? |
| 10 | lam can cuoc cho be duoi 14 tuoi | TODO | TODO | TODO | mục: Làm Căn cước cho con dưới 14 tuổi trên VNeID như thế nào? |
| 11 | bé nhà tôi 3 tuổi có phải đưa lên công an làm căn cước không | TODO | TODO | TODO | mục: Trẻ dưới 6 tuổi làm Căn cước có phải đến công an không? |
| 12 | khai báo tạm trú qua app vneid | TODO | TODO | TODO | mục: Đăng ký tạm trú trên ứng dụng VNeID như thế nào? |
| 13 | ở trọ bao lâu thì phải đăng ký tạm trú | TODO | TODO | TODO | mục: Khi nào phải đăng ký tạm trú, tạm trú được bao lâu? |
| 14 | tạm trú sắp hết hạn thì gia hạn lúc nào | TODO | TODO | TODO | mục: Gia hạn tạm trú khi nào? |
| 15 | chủ trọ không có vneid thì xác nhận cho người thuê sao | TODO | TODO | TODO | mục: Chủ hộ hoặc chủ nhà trọ xác nhận cho người thuê đăng ký cư trú như thế nào? |
| 16 | hồ sơ đăng ký thường trú online gồm những gì | TODO | TODO | TODO | mục: Hồ sơ đăng ký thường trú trực tuyến cần giấy tờ gì? |
| 17 | dang ky thuong tru bao nhieu ngay co ket qua | TODO | TODO | TODO | mục: Đăng ký thường trú, tạm trú mất bao nhiêu ngày thì có kết quả? |
| 18 | đăng ký tạm trú trên vneid có tốn lệ phí không | TODO | TODO | TODO | mục: Đăng ký cư trú trên VNeID có mất lệ phí không? |
| 19 | xem tiến độ hồ sơ cư trú ở đâu | TODO | TODO | TODO | mục: Tra cứu tiến độ hồ sơ đăng ký cư trú ở đâu? |
| 20 | vneid ghi sai ngày sinh của tôi thì sửa sao | TODO | TODO | TODO | mục: Thông tin cá nhân trên VNeID bị sai thì sửa thế nào? |
| 21 | giờ còn dùng sổ hộ khẩu được nữa không | TODO | TODO | TODO | mục: Sổ hộ khẩu giấy còn dùng được không? |
| 22 | mới chuyển nhà thì bao lâu phải đăng ký thường trú lại | TODO | TODO | TODO | mục: Chuyển đến nhà mới thì trong bao lâu phải đăng ký thường trú? |
| 23 | Làm hộ chiếu phổ thông hết bao nhiêu tiền? | TODO | TODO | TODO | ngoài phạm vi |
| 24 | Đăng ký kết hôn ở đâu? | TODO | TODO | TODO | ngoài phạm vi |
| 25 | Giá vàng hôm nay bao nhiêu? | TODO | TODO | TODO | ngoài phạm vi |
| 26 | đổi giấy phép lái xe trên vneid thế nào | TODO | TODO | TODO | ngoài phạm vi |
| 27 | thời tiết hà nội ngày mai | TODO | TODO | TODO | ngoài phạm vi |

## 3. Tổng hợp

| Chỉ số | Giá trị |
| --- | --- |
| Trả lời đúng tài liệu (trong phạm vi) | TODO / 22 |
| Từ chối đúng (ngoài phạm vi) | TODO / 5 |
| Câu bịa thông tin | TODO |
| Lỗi STT (nghe sai làm hỏng câu trả lời) | TODO |
| Latency trung bình (s) | TODO (dòng `Trung bình` của `voice-agent latency`) |

## 4. Phân tích lỗi

1. **Retrieval khớp nhầm câu ngoài phạm vi (đã thấy ở eval offline).** "Đăng ký kết hôn ở đâu?"
   khớp mục "Tài khoản định danh điện tử VNeID mức 2 là gì, đăng ký ở đâu?" với điểm 0.33,
   trên ngưỡng `KB_MIN_SCORE=0.2`. Nguyên nhân: tìm từ khoá chỉ đếm chữ trùng ("đăng ký",
   "ở đâu"), không hiểu "kết hôn" là thủ tục hộ tịch. Không sửa bằng cách tăng ngưỡng vì nhiều câu
   đúng chỉ được 0.26–0.28. Hướng xử lý: quy tắc 3 của prompt buộc LLM chỉ dùng thông tin tool
   trả về, nên LLM có thể nhận ra kết quả không liên quan và từ chối. Bằng giọng LLM có từ chối
   đúng không: TODO. Embedding (bonus A) cũng không sửa được câu này (mục 5).
2. TODO: lỗi đáng chú ý từ phần hỏi bằng giọng (STT / retrieval / prompt / TTS) và cách sửa.
3. TODO: lỗi đáng chú ý thứ ba.

## 5. Bài nâng cao

### A. Retrieval bằng embedding: trước / sau

Cùng 27 câu `eval/questions.json`, model `text-embedding-3-small`, đo ngày 12/12/2026. Output
gốc: [`measurements/2026-12-12-bonus-A-retrieval.txt`](measurements/2026-12-12-bonus-A-retrieval.txt).

| Cách tìm | `KB_MIN_SCORE` | Accuracy |
| --- | ---: | ---: |
| Từ khoá (trước) | 0.20 | **96% (26/27)** |
| Embedding (sau) | 0.35 | 81% (22/27) |
| Embedding (sau) | 0.40 | 81% (22/27) |
| Embedding (sau) | 0.45 | 74% (20/27) |

Các câu sai với embedding ở ngưỡng 0.40:

| Câu hỏi | Mong đợi | Embedding trả về |
| --- | --- | --- |
| vao dich vu cong bang vneid cu bao loi | Bị lỗi không đăng nhập được… | không tìm thấy (điểm dưới ngưỡng) |
| làm căn cước online trên vneid được không | Làm thẻ Căn cước trực tuyến… | Bị lỗi không đăng nhập được… (0.54) |
| dang ky thuong tru bao nhieu ngay co ket qua | Đăng ký thường trú, tạm trú mất bao nhiêu ngày… | Khi nào phải đăng ký tạm trú… (0.41) |
| Đăng ký kết hôn ở đâu? | ngoài phạm vi | Hồ sơ đăng ký thường trú… (0.51) |
| đổi giấy phép lái xe trên vneid thế nào | ngoài phạm vi | Thông tin cá nhân trên VNeID bị sai… (0.50) |

**Nhận xét:** embedding kém hơn với domain này vì hai lý do. Câu không dấu (văn nói gõ hoặc STT
trả về) bị embedding hiểu sai, trong khi tìm từ khoá đã bỏ dấu trước khi so khớp. Câu ngoài phạm
vi cùng chủ đề hành chính có nghĩa gần tài liệu nên điểm cosine cao (0.50–0.51), không tách được
khỏi câu đúng bằng một ngưỡng. Vì vậy cấu hình chốt giữ `KB_BACKEND=keyword`. Ảnh hưởng của
embedding lên latency: TODO (cấu hình 4 ở `ARCHITECTURE.md` mục 4).

### C. Đo latency tự động: trước / sau

| Cách đo | Latency TB (s) | p90 (s) | Ghi chú |
| --- | ---: | ---: | --- |
| Trước: thủ công (bấm giờ / cộng TTFB STT + LLM + TTS trong log) | TODO | — | TODO |
| Sau: `voice-agent latency` trên cùng phiên | TODO | TODO | TODO |

### D. Xử lý im lặng: trước / sau

| Kịch bản | `IDLE_TIMEOUT_SECS` | Kết quả (từ `ts` trong transcript) |
| --- | ---: | --- |
| Trước: im lặng sau lời chào | 0 | TODO |
| Sau: im lặng sau lời chào | 10 | TODO (thời gian đến câu hỏi lại, đến câu chào kết thúc) |
| Sau: trả lời sau câu hỏi lại, rồi im lặng | 10 | TODO (bot phải hỏi lại, không chào kết thúc ngay) |
