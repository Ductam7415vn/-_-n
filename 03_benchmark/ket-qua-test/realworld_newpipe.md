# Áp dụng static_scan.py lên ứng dụng mã nguồn mở thật: NewPipe

> Chạy ngày 2026-10-03. App: NewPipe 0.29.1 (`org.schabi.newpipe`), tải từ F-Droid.
> APK SHA-256 `1d66d19e…b7e8`, 11,5 MB. Mã nguồn công khai trên GitHub → đối chiếu được từng cảnh báo.
> Công cụ chỉ đọc tệp, không gửi yêu cầu mạng. Lý do chọn NewPipe: mã nguồn mở (hợp pháp để phân
> tích), có gọi nhiều API (YouTube/PeerTube/SoundCloud) nên kiểm tra được khả năng trích endpoint.

## 1. Số liệu thô

- **17 cảnh báo**: 6 cao, 10 trung bình, 1 thấp.
- **146 endpoint** trích được (ví dụ `/api/v1/videos/`, `/api/v1/search/videos`, `/channel/…`).
- So với InsecureBankv2 (app có lỗ hổng có chủ đích): 24 cảnh báo, precision ~100%.

## 2. Đối chiếu từng cảnh báo với mã nguồn gốc

| Cảnh báo | Số lượng | Thực chất sau khi xem mã | Phân loại |
|----------|---------|---------------------------|-----------|
| CFG-EXPORT | 6 | MainActivity (có intent-filter LAUNCHER), RouterActivity, MediaButtonReceiver, PanicResponderActivity… — **đều buộc phải exported** để app hoạt động | Cố ý, không phải lỗ hổng |
| STO-EXT | 5 | FilePickerActivityHelper, StoredFileHelper — truy cập bộ nhớ ngoài là **chức năng chính** (người dùng chọn thư mục tải video) | Cố ý |
| NET-HTTP | 3 | Cả 3 đều là mã **nâng cấp http→https**: `replaceHttpWithHttps(str)`, `"https://".concat(...)`, `replace("http://","https://")` → **mã bảo mật tốt bị báo nhầm** | ❌ Báo nhầm |
| LOG-SENS | 1 | `Log.i("NavigationHelper", "You unlocked a secret unicorn.")` — easter egg, khớp từ "secret" | ❌ Báo nhầm |
| WEB-JS | 1 | `ReCaptchaActivity` bật JavaScript — **cần thiết** để hiển thị trang reCaptcha | Cố ý |
| CFG-BACKUP | 1 | `allowBackup="true"` — điểm yếu cấu hình **có thật** (dù NewPipe không lưu dữ liệu nhạy cảm nên rủi ro thấp) | Điểm yếu thật (nhẹ) |

## 3. Kết quả: so sánh hai môi trường

| | InsecureBankv2 (có chủ đích) | NewPipe (app thật) |
|---|---|---|
| Tổng cảnh báo | 24 | 17 |
| Điểm yếu thật | ~24 (precision ≈ 100%) | **1** (allowBackup) |
| Cố ý / không phải lỗ hổng | 0 | 12 |
| Báo nhầm hẳn | 1 (đã sửa) | 4 |
| Precision như "lỗ hổng" | ~100% | **≈ 6%** |
| Endpoint trích được | 6 | 146 |

## 4. Đây chính là kết quả nghiên cứu có giá trị

Khoảng cách precision 100% → 6% khi chuyển từ app có chủ đích sang app thật **chính là phát hiện
đáng giá nhất** của đồ án, chứ không phải điểm trừ:

1. **Phân tích tĩnh theo dấu hiệu có recall cao nhưng precision thấp trên app thật.** Phần lớn cảnh
   báo trên app thật là hành vi cố ý (thành phần buộc phải exported, truy cập bộ nhớ là chức năng
   chính) chứ không phải lỗ hổng.
2. **Có trường hợp báo nhầm ngược đời: công cụ gắn cờ chính mã bảo mật tốt.** Ba cảnh báo NET-HTTP
   đều rơi vào đoạn mã *nâng cấp http lên https* — tức công cụ phạt code đang làm điều đúng. Đây là
   ví dụ kinh điển về hạn chế của kỹ thuật so khớp từ khoá.
3. **Vì vậy không thể bỏ bước con người rà soát.** Kết quả củng cố cho quy trình đề xuất: dùng công
   cụ để sàng lọc nhanh và lập bản đồ, rồi con người xác minh — không dùng công cụ để kết luận tự động.
4. **Giá trị ổn định nhất của công cụ trên app thật là bản đồ endpoint** (146 endpoint), phục vụ
   định hướng kiểm thử (có phép), chứ không phải danh sách lỗ hổng.

## 5. Hướng cải thiện precision (đưa vào "hướng phát triển")

- Bỏ qua thành phần exported có intent-filter chuẩn (LAUNCHER, media button…).
- Phân biệt *dùng* http với *kiểm tra/thay thế* http (bỏ qua các dòng `startsWith`, `replace`).
- Lọc log easter egg / chuỗi không phải dữ liệu nhạy cảm thật.
- Chấm điểm tin cậy cho mỗi cảnh báo thay vì nhị phân có/không.

## 6. Lưu ý đạo đức & pháp lý

- Chỉ phân tích **tĩnh** trên app **mã nguồn mở** (hợp pháp để đọc và dịch ngược).
- **Không** quét động, không gửi yêu cầu tới máy chủ của NewPipe hay bên thứ ba.
- allowBackup là cấu hình công khai trong APK; không có dữ liệu nhạy cảm nào bị trích xuất.
