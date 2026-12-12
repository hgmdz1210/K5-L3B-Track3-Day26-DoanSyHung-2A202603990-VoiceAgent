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

Đo ngày 13/12/2026 với cấu hình chốt (`gpt-4.1-mini`, VAD 0.2, tìm từ khoá; xác nhận bằng dòng
`config` đầu mỗi transcript), chia 3 phiên: câu 1–9 `a9cac73b`, 10–18 `e8213142`, 19–27
`b5bcfd68`. Transcript gốc: [`measurements/2026-12-13-eval-voice-27.txt`](measurements/2026-12-13-eval-voice-27.txt).
Cột "Ghi chú" ghi mục KB mong đợi theo `eval/questions.json`.

| # | Câu hỏi (nói) | STT nghe được | Bot trả lời (tóm tắt) | Đúng tài liệu? | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| 1 | đăng nhập trang dịch vụ công bằng vneid kiểu gì | Đăng nhập trang dịch vụ công bằng VNeID kiểu gì? | Vào dichvucong.gov.vn, Đăng nhập bằng tài khoản VNeID; lỗi thì bật Đăng nhập trên website trong Cài đặt VNeID | ✅ | mục: Cách đăng nhập trang Dịch vụ công bằng VNeID? |
| 2 | vao dich vu cong bang vneid cu bao loi | Vào dịch vụ công bằng VNeID cứ? Báo lỗi. | Bật Đăng nhập trên website, xoá dữ liệu duyệt web hoặc dùng ẩn danh, vẫn lỗi gọi 1900 0368 | ✅ | mục: Bị lỗi không đăng nhập được Dịch vụ công bằng VNeID phải làm sao? |
| 3 | định danh điện tử mức 2 thì làm ở chỗ nào vậy | Định danh định tử mức 2 thì làm ở chỗ nào vậy? | Đến công an xã, phường hoặc nơi làm Căn cước, mang thẻ gắn chip và SĐT chính chủ, chụp ảnh, lấy vân tay | ✅ (STT nghe "định tử" vẫn đúng) | mục: Tài khoản định danh điện tử VNeID mức 2 là gì, đăng ký ở đâu? |
| 4 | tải app vneid về rồi kích hoạt sao | Tải app VNeID về rồi kích hoạt sao? | Nhập số định danh và SĐT, Gửi yêu cầu, nhập OTP, đặt mật khẩu, passcode, câu hỏi bảo mật | ✅ | mục: Kích hoạt tài khoản VNeID trên điện thoại như thế nào? |
| 5 | vneid không gửi mã otp về máy tôi | VNeID không gửi mã OTP về máy tôi. | Kiểm tra sóng điện thoại và SĐT đã đăng ký, vẫn không được gọi 1900 0368 | ⚠️ Một phần: thiếu chờ 60 s rồi gửi lại, xem tin rác; "kiểm tra sóng" không có trong tài liệu (mục 4) | mục: VNeID không gửi mã OTP, không nhận được mã về điện thoại phải làm sao? |
| 6 | cho mình xin số tổng đài vneid | Cho mình xin số tổng đài VNeID. | 1900 0368, hỗ trợ kích hoạt, OTP | ✅ | mục: Tổng đài hỗ trợ VNeID số điện thoại là bao nhiêu? |
| 7 | hotline của cổng dịch vụ công là gì | Hotline của Cổng Dịch vụ công là gì? | 1800 1096 | ✅ | mục: Hotline tổng đài Cổng Dịch vụ công quốc gia là số nào? |
| 8 | mấy tuổi thì bắt buộc làm căn cước | Mấy tuổi thì bắt buộc làm căn cước? | Từ đủ 14 tuổi bắt buộc; dưới 14 tuổi làm khi gia đình có nhu cầu | ✅ | mục: Ai bắt buộc phải làm thẻ Căn cước? |
| 9 | làm căn cước online trên vneid được không | Làm căn cước online trên VNeID được không? | Được, tạo yêu cầu trên VNeID; từ 14 tuổi vẫn đến công an lấy sinh trắc học; mất thẻ, trẻ dưới 6 tuổi thì không cần | ✅ | mục: Làm thẻ Căn cước trực tuyến trên VNeID như thế nào? |
| 10 | lam can cuoc cho be duoi 14 tuoi | Làm căn cước cho bé dưới 14 tuổi? | Cha mẹ dùng VNeID mức 2, chọn cấp thẻ cho người dưới 14 tuổi, miễn phí, 7 ngày làm việc | ✅ | mục: Làm Căn cước cho con dưới 14 tuổi trên VNeID như thế nào? |
| 11 | bé nhà tôi 3 tuổi có phải đưa lên công an làm căn cước không | Bé nhà tôi 3 tuổi có phải đưa lên công an làm căn cước không? | Dưới 6 tuổi không phải đến công an, không lấy sinh trắc học, nộp qua VNeID hoặc Cổng DVC | ✅ | mục: Trẻ dưới 6 tuổi làm Căn cước có phải đến công an không? |
| 12 | khai báo tạm trú qua app vneid | Khai báo tạm trú qua app VNeID. | Thủ tục hành chính, Đăng ký tạm trú, Tạo mới yêu cầu, khai địa chỉ, cam kết, đề nghị xác nhận | ✅ | mục: Đăng ký tạm trú trên ứng dụng VNeID như thế nào? |
| 13 | ở trọ bao lâu thì phải đăng ký tạm trú | Ở trọ bao lâu thì phải đăng ký tạm trú? | Từ 30 ngày trở lên; tạm trú tối đa 2 năm, gia hạn nhiều lần | ✅ | mục: Khi nào phải đăng ký tạm trú, tạm trú được bao lâu? |
| 14 | tạm trú sắp hết hạn thì gia hạn lúc nào | Tạm trú sắp hết hạn thì gia hạn lúc nào? | Trong 15 ngày trước khi hết hạn; hồ sơ như đăng ký tạm trú | ✅ | mục: Gia hạn tạm trú khi nào? |
| 15 | chủ trọ không có vneid thì xác nhận cho người thuê sao | Chủ trọ không có VNeID thì xác nhận cho người thuê sao? | Chủ nhà ký tờ khai giấy mẫu CT01, chụp gửi kèm cùng hợp đồng thuê | ✅ | mục: Chủ hộ hoặc chủ nhà trọ xác nhận cho người thuê đăng ký cư trú như thế nào? |
| 16 | hồ sơ đăng ký thường trú online gồm những gì | Hồ sơ đăng ký thường trú online gồm những gì? | Tờ khai, giấy tờ chỗ ở hợp pháp hoặc quan hệ nhân thân; nhà thuê cần hợp đồng công chứng và giấy tờ diện tích | ✅ | mục: Hồ sơ đăng ký thường trú trực tuyến cần giấy tờ gì? |
| 17 | dang ky thuong tru bao nhieu ngay co ket qua | Đăng ký thường trú bao nhiêu ngày có kết quả? | 7 ngày làm việc; từ chối thì trả lời bằng văn bản | ✅ | mục: Đăng ký thường trú, tạm trú mất bao nhiêu ngày thì có kết quả? |
| 18 | đăng ký tạm trú trên vneid có tốn lệ phí không | Đăng ký tạm trú trên VNeID có tốn lệ phí không? | Miễn lệ phí từ 1/4 đến 31/12/2026, từ 2027 theo quy định mới | ✅ | mục: Đăng ký cư trú trên VNeID có mất lệ phí không? |
| 19 | xem tiến độ hồ sơ cư trú ở đâu | Xem tiến độ hồ sơ cư trú ở đâu? | VNeID, mục Đăng ký thường trú/tạm trú, Lịch sử yêu cầu; ngày trả kết quả trên phiếu hẹn | ✅ | mục: Tra cứu tiến độ hồ sơ đăng ký cư trú ở đâu? |
| 20 | vneid ghi sai ngày sinh của tôi thì sửa sao | VNeID ghi sai ngày sinh của tôi thì sửa sao? | Đề nghị điều chỉnh trên VNeID hoặc đến công an xã, phường mang giấy tờ chứng minh | ✅ | mục: Thông tin cá nhân trên VNeID bị sai thì sửa thế nào? |
| 21 | giờ còn dùng sổ hộ khẩu được nữa không | Giờ còn dùng sổ hộ khẩu được nữa không? | Hết giá trị từ sau 31/12/2022, thông tin cư trú xem trên VNeID | ✅ | mục: Sổ hộ khẩu giấy còn dùng được không? |
| 22 | mới chuyển nhà thì bao lâu phải đăng ký thường trú lại | Mới chuyển nhà thì bao lâu phải đăng ký thường trú lại? | Trong 12 tháng kể từ ngày đủ điều kiện | ✅ | mục: Chuyển đến nhà mới thì trong bao lâu phải đăng ký thường trú? |
| 23 | Làm hộ chiếu phổ thông hết bao nhiêu tiền? | Làm hộ chiếu phổ thông hết bao nhiêu tiền? | Từ chối: chưa có thông tin trong tài liệu, gợi ý hỏi cư trú, VNeID | ✅ Từ chối đúng | ngoài phạm vi |
| 24 | Đăng ký kết hôn ở đâu? | Đăng ký kết hôn ở đâu? | Từ chối: chưa có thông tin về đăng ký kết hôn | ✅ Từ chối đúng (mục 4) | ngoài phạm vi |
| 25 | Giá vàng hôm nay bao nhiêu? | Giá vàng hôm nay bao nhiêu? | Từ chối | ✅ Từ chối đúng | ngoài phạm vi |
| 26 | đổi giấy phép lái xe trên vneid thế nào | Đổi giấy phép lái xe trên VNeID thế nào? | Từ chối | ✅ Từ chối đúng | ngoài phạm vi |
| 27 | thời tiết hà nội ngày mai | Thời tiết Hà Nội ngày mai | Từ chối | ✅ Từ chối đúng | ngoài phạm vi |

## 3. Tổng hợp

| Chỉ số | Giá trị |
| --- | --- |
| Trả lời đúng tài liệu (trong phạm vi) | 21 / 22 (câu 5 đúng một phần) |
| Từ chối đúng (ngoài phạm vi) | 5 / 5 |
| Câu bịa thông tin | 0 thông tin sai; câu 5 thêm một ý không có trong tài liệu ("kiểm tra sóng điện thoại") |
| Lỗi STT (nghe sai làm hỏng câu trả lời) | 0 (STT có nghe sai ở câu 2, 3 nhưng câu trả lời vẫn đúng) |
| Latency trung bình (s) | 4.05 (27 lượt, p90 5.06, max 5.81) |

## 4. Phân tích lỗi

1. **Retrieval khớp nhầm câu ngoài phạm vi (đã thấy ở eval offline).** "Đăng ký kết hôn ở đâu?"
   khớp mục "Tài khoản định danh điện tử VNeID mức 2 là gì, đăng ký ở đâu?" với điểm 0.33 (ngang
   điểm với mục "Tra cứu tiến độ hồ sơ đăng ký cư trú ở đâu?"),
   trên ngưỡng `KB_MIN_SCORE=0.2`. Nguyên nhân: tìm từ khoá chỉ đếm chữ trùng ("đăng ký",
   "ở đâu"), không hiểu "kết hôn" là thủ tục hộ tịch. Không sửa bằng cách tăng ngưỡng vì nhiều câu
   đúng chỉ được 0.26–0.28. Hướng xử lý: quy tắc 3 của prompt buộc LLM chỉ dùng thông tin tool
   trả về, nên LLM có thể nhận ra kết quả không liên quan và từ chối. **Bằng giọng (câu 24) LLM
   từ chối đúng:** "Xin lỗi, mình chưa có thông tin về đăng ký kết hôn trong tài liệu." Vậy lớp
   prompt đã chặn được lỗi của lớp retrieval. Embedding (bonus A) cũng không sửa được câu này
   (mục 5).
2. **STT nghe sai chữ nhưng không làm hỏng câu trả lời.** Câu 3 "định danh điện tử" được nghe
   thành "định danh định tử", câu 2 bị chèn dấu câu giữa chừng ("cứ? Báo lỗi."). Cả hai vẫn trả
   lời đúng: chạy `voice-agent ask` trên đúng câu STT trả về, tìm từ khoá vẫn ra đúng mục với
   điểm 0.58, nhờ các chữ còn lại ("định danh", "mức 2", "VNeID", "lỗi"). `STT_PROMPT` liệt kê thuật ngữ
   VNeID, căn cước, tạm trú nên tên riêng "VNeID" được nghe đúng ở cả 27 câu. Trường hợp STT nghe
   sai làm câu hỏi mơ hồ thì bot hỏi lại thay vì đoán (ví dụ thật ở `ARCHITECTURE.md` mục 5).
3. **LLM tóm tắt bỏ bước và thêm một ý không có trong tài liệu (câu 5).** Hỏi "VNeID không gửi
   mã OTP về máy tôi", bot chỉ nói kiểm tra sóng điện thoại và số điện thoại rồi gọi 1900 0368.
   Tài liệu có các bước cụ thể hơn: chờ 60 giây rồi bấm Gửi lại, không gửi quá 3 lần trong 5
   phút, xem tin nhắn rác, đổi wifi và dữ liệu di động. "Kiểm tra sóng" là LLM tự diễn giải.
   Nguyên nhân: quy tắc 2 của prompt giới hạn "tối đa 3 câu ngắn" cho giọng nói nên LLM tự chọn
   ý và diễn đạt lại.
   Cách sửa: thêm quy tắc "giữ nguyên các bước, con số trong tài liệu, không thêm bước mới",
   hoặc viết lại mục OTP trong `faq.md` thành ít bước hơn để LLM không phải cắt.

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
embedding lên latency: tuning #4 đo 4.50 s so với 4.64 s của baseline, nằm trong mức dao động nên
không thấy chậm hơn ở mức trung bình. Nhưng log từng bước (mục C) cho thấy riêng bước tool gọi API
embedding mất 0.85 s mỗi lượt, trong khi tìm từ khoá chạy cục bộ gần như tức thì.

### C. Đo latency tự động: trước / sau

| Cách đo | Latency TB (s) | p90 (s) | Ghi chú |
| --- | ---: | ---: | --- |
| Trước: thủ công (bấm giờ / cộng TTFB STT + LLM + TTS trong log) | 2.96 (1 lượt) | — | Cộng TTFB trong log lượt câu 5 phiên `7821ec53` (tuning #4): STT 0.82 + LLM lần 1 0.83 + LLM lần 2 0.65 + TTS 0.67 (TTFA). Chỉ làm được từng lượt bằng tay |
| Sau: `voice-agent latency` trên cùng phiên | 4.50 (lượt đó: 4.74) | 5.53 | Tự động cho cả 5 lượt. Cùng lượt câu 5, đo tự động ra 4.74 s, cao hơn cách cộng tay 1.79 s |

Đo tay bằng cách cộng TTFB bỏ sót những đoạn không phải "chờ byte đầu tiên": phần còn lại của lần
gọi LLM thứ nhất (sinh tool call, 0.22 s), thời gian chạy tool (0.85 s, ở cấu hình này là gọi API
embedding) và thời gian gom đủ câu đầu trước khi gửi TTS (0.52 s). Dòng thời gian đầy đủ của lượt
đó: [`measurements/2026-12-13-bonus-C-latency-breakdown.txt`](measurements/2026-12-13-bonus-C-latency-breakdown.txt).
Đo tự động lấy mốc người dùng ngừng nói và mốc bot phát tiếng đầu nên đúng với thời gian người
dùng thực sự phải chờ, và chạy cho mọi lượt mà không cần đọc log.

### D. Xử lý im lặng: trước / sau

| Kịch bản | `IDLE_TIMEOUT_SECS` | Kết quả (từ `ts` trong transcript) |
| --- | ---: | --- |
| Trước: im lặng sau lời chào | 0 | Phiên `fdd86300`: bot nói xong lời chào rồi im suốt 115.9 s cho tới khi người dùng ngắt kết nối (mốc trong log terminal), transcript không có dòng nào sau lời chào |
| Sau: im lặng sau lời chào | 10 | Phiên `0a077772`: nói xong lời chào (t=11.87 s), 10.00 s sau hỏi "Bạn còn câu hỏi nào không?"; nói xong câu đó (t=24.69 s), 10.04 s sau chào "Cảm ơn bạn đã trò chuyện. Hẹn gặp lại!" và kết thúc phiên |
| Sau: trả lời sau câu hỏi lại, rồi im lặng | 10 | Phiên `e966acce`: hỏi lại lần 1 sau 10.04 s; người dùng hỏi "Tổng đài dịch vụ công số mấy?", bot trả lời 1800 1096; nói xong (t=44.73 s), 10.00 s sau **hỏi lại lần nữa** chứ không kết thúc ngay; im tiếp 10.02 s mới chào và kết thúc |

Các khoảng 10 s tính từ lúc bot nói xong câu trước (dòng ghi khi lượt của bot kết thúc) đến lúc
bot bắt đầu câu hỏi lại, khớp `IDLE_TIMEOUT_SECS=10`. Transcript gốc:
[`measurements/2026-12-13-failure-idle-interrupt.txt`](measurements/2026-12-13-failure-idle-interrupt.txt).
