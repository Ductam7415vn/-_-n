# Kịch bản demo trước hội đồng (khoảng 3 phút)

Chạy thử ngày 2026-11-10 trên MacBook Apple Silicon. Thời gian lần đầu (chưa có cache, gồm cả apktool + JADX):
InsecureBankv2 13–19 s, NewPipe 25–45 s. Khi đã có cache: dưới 1 s.
Chạy lại ngày 2026-12-11 (cài sạch `pip install ".[config]"`, 76/76 ca kiểm thử qua): lần đầu InsecureBankv2 30 s,
NewPipe 80 s; có cache: 0 s. Kết quả giống hệt báo cáo chạy sẵn (22 cảnh báo ≥ medium + 6 endpoint; 1 cảnh báo + 145
endpoint). Vì thời gian lần đầu dao động mạnh, **luôn chạy `demo.sh` một lần trước giờ bảo vệ** để có cache.

## Chuẩn bị (trước giờ bảo vệ)

1. Cắm ổ SSD BetaSoft, mở Terminal ở thư mục đồ án: `cd "/Volumes/BetaSoft/Desktop/Đồ án"`.
2. Kiểm tra công cụ: `apktool --version && jadx --version && python3 04_code/scripts/apiscan.py --version`.
3. Chạy một lần để có cache: `bash 06_slide/demo/demo.sh --newpipe`. Lúc demo sẽ ra kết quả ngay.
4. Phóng to chữ Terminal (⌘ +) và thu nhỏ các cửa sổ khác.

## Trình tự demo

| Bước | Lệnh / thao tác | Nói gì |
|---|---|---|
| 1 | `bash 06_slide/demo/demo.sh` | "Một lệnh: từ tệp APK tới báo cáo. Công cụ giải nén, dịch ngược, tự xác định mã của ứng dụng rồi chạy 20 luật." |
| 2 | Terminal in tóm tắt: 22 cảnh báo ở ngưỡng ≥ medium | "Đây là ứng dụng ngân hàng cố ý có lỗi; ở ngưỡng khuyến nghị công cụ vẫn bắt đủ 6/6 lỗ hổng tĩnh của đáp án." |
| 3 | Báo cáo HTML tự mở — chỉ vào một cảnh báo high (khoá AES viết cứng, CRY-KEYHARD) | "Mỗi cảnh báo có OWASP, mức nghiêm trọng, độ tin cậy, tệp:dòng và đoạn mã bằng chứng." |
| 4 | Cuộn xuống bản đồ endpoint và bảng yêu cầu HTTP | "Công cụ trích được 6 endpoint và 5 yêu cầu POST kèm tên tham số — đây là đầu vào cho phần quét động bằng ZAP." |
| 5 | (Nếu còn thời gian) `bash 06_slide/demo/demo.sh --newpipe` | "Trên app thật NewPipe, ở ngưỡng ≥ medium chỉ còn 1 cảnh báo cần đọc, cùng 145 endpoint để kiểm thử tiếp." |

### Cách demo bằng giao diện web (thay cho Terminal, khoảng 5 phút)

Chuẩn bị: `python3 04_code/scripts/apiscan.py ui --port 8766` (cổng 8765 trùng trang BOARD), chạy thử cả 6 bước một lần
để có cache. Ở mọi ô chọn tệp, điền "Thư mục làm việc" = `/Volumes/BetaSoft/apiscan-work` để dùng lại cache giải nén.
Chạy thử 2026-11-11: mỗi bước xong trong 1–5 giây khi đã có cache.

| Bước | Tab · thao tác | Thấy gì | Nói gì |
|---|---|---|---|
| 1 | **Quét 1 APK** → `InsecureBankv2.apk`, ngưỡng medium → Chạy | 22 cảnh báo (high 8, medium 14), 6 endpoint, 5 yêu cầu POST | "Một thao tác từ APK tới báo cáo; đủ 6/6 lỗ hổng tĩnh của đáp án ở ngưỡng khuyến nghị." Lọc bảng theo high, chỉ CRY-KEYHARD. |
| 2 | **Quét 1 APK** → `org.schabi.newpipe_1015.apk`, medium | 1 cảnh báo, 145 endpoint | "App thật: ở ngưỡng khuyến nghị chỉ còn 1 cảnh báo phải đọc, nhưng có bản đồ 145 endpoint." |
| 3 | **Quét hàng loạt** → 5 APK (InsecureBankv2, NewPipe, Tusky, DAVx⁵, Wikipedia), medium | Bảng tổng hợp; bấm "xem" ở DAVx⁵ | "Quét nhiều app một lần, so nhanh app nào nhiều rủi ro." DAVx⁵: 6 cảnh báo, 13 thành phần bề mặt tiếp nhận. |
| 4 | **Baseline** → chọn báo cáo của bước 1 → Chạy | `apiscan.yml` 21 mục (2 cảnh báo cùng mã được gộp) | "Đánh dấu mọi cảnh báo đã rà để lần sau chỉ thấy cảnh báo mới." |
| 5 | **Quét 1 APK** → `InsecureBankv2.apk`, ngưỡng low, Tệp cấu hình = đường dẫn `apiscan.yml` của bước 4 | 2 cảnh báo mới (STO-EXT, WEB-JS tầng low), 22 đã bỏ qua kèm lý do | "Hạ ngưỡng xuống low thì chỉ hiện đúng 2 cảnh báo chưa rà — đây là cách dùng trong quy trình liên tục." |
| 6 | **Quét động** → báo cáo bước 1, đích `http://127.0.0.1:8888`, Cảnh báo ZAP đã xuất = `06_slide/demo/zap_alerts.json` | 27 cảnh báo ZAP, 2 XSS phản xạ `/login`, `/devlogin` | "Bản đồ endpoint dẫn đường cho ZAP. Ở đây phát lại kết quả ZAP thật đo ngày 08/11; đổi đích sang địa chỉ công cộng thì bị chặn nếu thiếu văn bản cho phép." |

Rà soát sau khi quét (bước 1 hoặc chi tiết một app ở bước 3): bấm **Xem mã** ở dòng CRY-KEYHARD → thấy
`new SecretKeySpec(keyBytes, "AES")` dòng 27 `CryptoClass.java` được tô sáng → chọn "Lỗ hổng thật", ghi lý do. Thanh rà
soát cập nhật precision tạm tính; "Tải tệp nhãn JSON" ra đúng định dạng nhãn dùng trong Chương 3. Nói: "Người kiểm thử
không phải mở JADX riêng; kết quả rà soát xuất thành cấu hình bỏ qua cho lần quét sau, hoặc thành nhãn để đo precision."

Ghi chú bước 6: tệp `zap_alerts.json` tạo từ `03_benchmark/ket-qua-test/dynamic_ib/merged.json` (trường `zap_raw`),
không gọi ZAP nên không cần Docker. Muốn chạy ZAP thật thì dựng `ib-backend` + `zap` theo
`03_benchmark/ket-qua-test/dynamic_ib/KET_QUA.md`, bỏ trống ô cảnh báo ZAP đã xuất và điền khoá API của ZAP.

## Khi có sự cố

| Sự cố | Cách xử lý |
|---|---|
| Thiếu apktool/JADX, hoặc quét lỗi | `bash 06_slide/demo/demo.sh --offline` mở báo cáo chạy sẵn trong `06_slide/demo/insecurebankv2/` và `newpipe/` (cùng tham số `--min-confidence medium`) |
| Không có ổ SSD | Mở `report.html` của bản sao repo hoặc bản đã chép sang máy khác; báo cáo là một tệp HTML độc lập |
| Hỏi "chạy lại từ đầu xem có thật không" | `bash 06_slide/demo/demo.sh --cold` xoá cache demo và chạy cả JADX (khoảng 15–20 s) |
