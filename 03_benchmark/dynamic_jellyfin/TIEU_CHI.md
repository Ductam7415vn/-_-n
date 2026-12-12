# Quét động trên máy chủ thật tự dựng: Jellyfin — tiêu chí ghi TRƯỚC khi đo (2026-12-12)

## Mục đích
Pipeline "bản đồ endpoint tĩnh → dẫn đường ZAP → kiểm thử API" mới được chứng minh trên một backend cố ý có lỗi
(InsecureBankv2, `03_benchmark/ket-qua-test/dynamic_ib/`). Thực nghiệm này chạy cùng pipeline trên **phần mềm máy chủ thật**:
Jellyfin Server, mã nguồn mở, do chính sinh viên dựng trên máy mình. Không gửi yêu cầu tới bất kỳ máy chủ nào của bên thứ ba.

## Cơ sở pháp lý / đạo đức
- Máy chủ là bản cài của sinh viên, chạy trong VM Colima, cổng chỉ ràng buộc `127.0.0.1`. Dữ liệu là dữ liệu giả do sinh viên
  tạo (ảnh PNG sinh bằng mã, 3 tài khoản thử). Cổng an toàn của `apiscan dynamic` (chỉ loopback/mạng riêng) vẫn bật.
- Nếu tìm thấy lỗ hổng trong Jellyfin 10.11.11: không công khai chi tiết trong luận văn trước khi báo cho nhóm bảo mật
  Jellyfin theo `SECURITY.md` của họ (như hai phát hiện DAVx⁵, Money Manager Ex).

## Đối tượng (đóng băng)
| | Giá trị |
|---|---|
| APK | Jellyfin Android 2.7.3 (`org.jellyfin.mobile_2070399.apk`), SHA-256 `f9f4b3ab…3f7f` |
| Máy chủ | Docker `jellyfin/jellyfin:10.11.11`, digest `sha256:aefb67e6a7ff1deb…35db` |
| ZAP | `zaproxy/zap-stable` (bản đã dùng cho InsecureBankv2) |
| Công cụ | commit `69716d2`; SHA-256 đầu: `static_scan.py` e8f78367431e5c4a, `apiscan.py` e0121db064f691b1, `dynamic_scan.py` 2b09956a0762850b, `request_extract.py` 9e437efbd6e68512 |
| Docker | Colima (Docker Desktop trên máy hỏng đĩa ảo: containerd báo `input/output error`) |

## Ghi chú biết trước khi đo (không phải kết quả)
- Báo cáo `apiscan` hiện có của APK này (`okhttp/dev20/org.jellyfin.mobile_2070399/report.json`) có **0 endpoint**. Lý do đọc
  từ mã: bộ trích chỉ xét tệp trong phạm vi `org.jellyfin.mobile` có dấu hiệu HttpPost/OkHttp/Retrofit, và mẫu đường dẫn tương
  đối không nhận `{`/`.`; Jellyfin gọi API qua SDK Kotlin (Ktor), phần SDK bị R8 đổi tên vào `defpackage`.
- `grep` thô trên toàn mã JADX (mẫu `"/[A-Z][A-Za-z]+(/[A-Za-z{}0-9._-]+)*"`) cho 23 literal dạng đường dẫn.
- Ứng dụng Android phần lớn là WebView tải giao diện web từ máy chủ; giao diện web không nằm trong APK. Vì vậy bản đồ từ APK
  chỉ phủ các tính năng gốc (phát nhạc/video, tải xuống, trình duyệt phiên), không phủ toàn bộ API máy chủ.

## E1 — Độ khớp bản đồ endpoint với API thật
Đáp án: tệp OpenAPI máy chủ tự công bố (`/api-docs/openapi.json` của chính bản 10.11.11), lưu lại trong thư mục này.
Chuẩn hoá: bỏ query, so khớp không phân biệt hoa thường (ASP.NET Core định tuyến không phân biệt), mọi `{tên}` coi là một
tham số; đường dẫn tĩnh (không tham số) chỉ khớp nếu giống hệt.

Đo cho ba bản đồ, mỗi bản đồ báo `khớp / tổng` (precision bản đồ) và `khớp / số đường dẫn OpenAPI` (độ phủ API máy chủ):
- **M-v1**: bản đồ `apiscan scan` bộ luật đóng băng (dự kiến 0, ghi để đối chứng).
- **M-grep**: 23 literal của `grep` thô ở trên (cận trên của những gì đọc được trực tiếp từ chuỗi trong APK).
- **M-v1+** (chỉ nếu sửa bộ trích sau bước M-v1): bản đồ của bản sửa. Vì sửa sau khi đã thấy Jellyfin, đây là số **tập phát
  triển**, không phải holdout; ghi rõ trong luận văn.

## E2 — ZAP có/không có bản đồ, có/không có xác thực
Mỗi cấu hình chạy trên cặp container mới (máy chủ khôi phục cùng ảnh chụp dữ liệu), spider ≤ 10 phút, active scan ≤ 20 phút,
chính sách quét mặc định:
| Cấu hình | Đầu vào ZAP |
|---|---|
| A0 | chỉ URL gốc, không token |
| B0 | URL gốc + bản đồ tốt nhất có được từ công cụ (M-v1+ nếu có, ngược lại M-grep, ghi rõ là danh sách thủ công) |
| A1 | như A0 + header xác thực của người dùng thường `userB` |
| B1 | như B0 + header xác thực của `userB` |

Đo: số cảnh báo theo mức; số **đường dẫn OpenAPI khác nhau** mà ZAP đã gửi yêu cầu (từ lịch sử ZAP) và số trong đó nhận
phản hồi 2xx. Thời gian chạy. Cảnh báo high/medium được xác minh lại bằng tay; cảnh báo không tái lập được ghi là báo nhầm.

## E3 — BOLA / phân quyền chức năng thủ công (OWASP API1, API3, API5)
Dữ liệu: 2 thư viện ảnh `ThuVienA`, `ThuVienB`; `userA` chỉ được xem `ThuVienA`, `userB` chỉ được xem `ThuVienB`; cả hai
không phải quản trị. `userA` tạo một playlist riêng, đánh dấu yêu thích/đã xem một mục.
Giao thức (giống InsecureBankv2): **đường cơ sở** = yêu cầu hợp lệ của chủ đối tượng → ghi phản hồi; **sửa tham số** = cùng yêu
cầu bằng token của người kia, hoặc đổi `userId`/`itemId` sang của người kia. Chỉ dùng endpoint có trong M-grep hoặc thuộc cùng
nhóm tài nguyên (Users/Items/Playlists/Sessions), liệt kê trước:

| Ca | Yêu cầu (token userB, đối tượng của userA) | Nhóm |
|---|---|---|
| T1 | `GET /Items/{itemA}` (mục trong ThuVienA) | API1 |
| T2 | `GET /Items?userId={userA}&recursive=true` | API1 |
| T3 | `GET /Items/{itemA}/Images/Primary`, `GET /Items/{itemA}/Download` | API1 |
| T4 | `GET /Items/{playlistA}`, `GET /Playlists/{playlistA}/Items` | API1 |
| T5 | `POST /UserPlayedItems/{itemA}?userId={userA}`, `POST /UserFavoriteItems/{itemA}?userId={userA}` | API1 (ghi) |
| T6 | `GET /DisplayPreferences/usersettings?userId={userA}&client=emby` | API1 |
| T7 | `GET /Users/{userA}`, `GET /Users` | API3 |
| T8 | `GET /Sessions`, `GET /System/Info`, `GET /System/Endpoint`, `DELETE /Videos/ActiveEncodings`, `POST /Users/{userA}/Policy` | API5 |

Chấm mỗi ca: **an toàn** nếu 401/403/404 hoặc kết quả không chứa đối tượng của userA; **lỗ hổng** nếu đọc được hoặc sửa được
đối tượng/dữ liệu của userA, hoặc thực hiện được chức năng quản trị; **mơ hồ** ghi kèm lý do (ví dụ dữ liệu trả về là công khai
theo thiết kế). Mỗi ca lưu yêu cầu + mã trạng thái + trích đoạn phản hồi.

## Kết quả hợp lệ dù âm tính
Không tìm thấy lỗ hổng vẫn là kết quả: chứng minh pipeline chạy trên phần mềm máy chủ thật và cho số đo độ khớp/độ phủ bản đồ.
Không thêm ca kiểm thử, không đổi chuẩn so khớp sau khi thấy kết quả; ca bổ sung (nếu có) ghi riêng là thăm dò.
