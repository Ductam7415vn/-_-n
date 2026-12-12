# E3 — chấm tay các ca máy đánh "cần xem tay" (2026-12-12)

Chạy: `e3_bola.py` trên container khôi phục từ `server/config_snapshot.tgz`, cổng 8098 → `e3/ket_qua.json`, `e3/log.txt`.
Thăm dò thêm (không thuộc ca ghi trước): `e3_thamdo.py` → `e3/tham_do.json` (chỉ lấy tên trường).

## Tổng hợp 17 ca (T1–T8, tách a/b)

| Kết luận | Số ca | Ca |
|---|---|---|
| An toàn | 13 | T1, T1b, T2, T3a, T3b, T4a, T4b, T5a, T5b, T6, T8a, T8c, T8e |
| Lỗ hổng (đã biết công khai) | 2 | T7a, T7b |
| Mơ hồ | 2 | T8b, T8d |

Ca ghi (T5a, T5b, T8e): userB nhận 403, trạng thái của userA sau đó không đổi (Played=false, IsFavorite=false,
IsAdministrator=false).

## Lý do từng ca xem tay

- **T7a** `GET /Users/{userA}` bằng token userB → 200, trả đối tượng người dùng của userA gồm `Configuration` và `Policy`
  (42 trường: `IsAdministrator`, `EnabledFolders`, `InvalidLoginAttemptCount`, `LoginAttemptsBeforeLockout`…). Theo quy tắc
  ghi trước: đọc được dữ liệu của userA → **lỗ hổng** (OWASP API3 — lộ thuộc tính đối tượng; API1 ở mức đối tượng người dùng).
- **T7b** `GET /Users` bằng token userB → 200, 3 người dùng (`labadmin`, `userA`, `userB`) đều kèm `Policy`. Trong khi đó
  `GET /Users/Public` không token trả 0 người dùng → máy chủ có ý ẩn danh sách. **Lỗ hổng** (API3), cùng nguyên nhân T7a.
- T7a/T7b **không phải phát hiện mới**: đã được ghi trong danh sách các vấn đề bảo mật tiềm ẩn của Jellyfin do cộng đồng tổng
  hợp (`GetUsers()` chỉ yêu cầu quyền người dùng; đọc được cấu hình người dùng khác dù từ 10.9 đã kiểm quyền khi ghi).
  Không cần công bố có trách nhiệm riêng; luận văn trích nguồn công khai đó.
- **T8a** `GET /Sessions` → 200 nhưng `[]`: không thấy phiên của người khác → an toàn.
- **T8b** `GET /System/Info` → 200 cho người dùng thường, lộ đường dẫn hệ thống (`ProgramDataPath`, `LogPath`, `CachePath`,
  `TranscodingTempPath`, `EncoderLocation`) và `LocalAddress`. Không phải dữ liệu của userA, không phải chức năng quản trị;
  là lộ thông tin cấu hình (API8). Không xác định được đây là thiết kế hay sai sót → **mơ hồ**.
- **T8c** `GET /System/Endpoint` → `{"IsLocal":false,"IsInNetwork":true}`: thông tin về chính kết nối của người gọi → an toàn.
- **T8d** `DELETE /Videos/ActiveEncodings?deviceId=x&playSessionId=x` → 204 cho cả quản trị lẫn userB. Không có phiên mã hoá
  nào đang chạy nên không quan sát được tác dụng (có dừng được phiên của người khác không) → **mơ hồ**; cần ca có phiên phát
  thật của userA mới kết luận được, chưa chạy vì ngoài giao thức ghi trước.
