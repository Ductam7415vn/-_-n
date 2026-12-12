# Kết quả: quét động trên máy chủ thật tự dựng — Jellyfin 10.11.11 (2026-12-12)

Tiêu chí ghi trước: `TIEU_CHI.md` (khoá 16:22:36, SHA-256 trong `KHOA_TRUOC_DO.txt`). Máy chủ là bản cài cục bộ của sinh viên
(Colima, cổng chỉ ràng buộc 127.0.0.1), dữ liệu giả; không gửi yêu cầu tới máy chủ bên thứ ba.

## E1 — độ khớp bản đồ endpoint với OpenAPI của máy chủ (314 đường dẫn sau chuẩn hoá)

| Bản đồ | Số đường dẫn | Khớp OpenAPI | Phủ API máy chủ |
|---|---|---|---|
| M-v1 (`apiscan scan`, luật đóng băng) | 0 | — | 0/314 |
| M-grep (grep thô 23 literal, thủ công) | 23 | 22 (95,7%) | 22/314 (7,0%) |
| M-v1+ (`--endpoint-rules v2`, **tập phát triển**) | 11 | 11 (100%) | 11/314 (3,5%) |

M-v1+ thêm đường dẫn URI template `"/x/{id}"` ở mọi tệp, kể cả SDK bị R8 đổi tên; viết sau khi đã thấy Jellyfin nên không phải
số holdout. Tệp: `e1/ket_qua_e1.json`.

## E2 — ZAP có/không bản đồ, có/không xác thực

Mỗi cấu hình chạy trên cặp container mới, `/config` khôi phục từ cùng ảnh chụp (`server/config_snapshot.tgz`, SHA-256
`20984f193146ba77c5e540e5a44e6f5eb4ff32639a17613a513c131f2b13e1a3`). Spider và active scan **đều xong trước giới hạn**
(10/20 phút).

| Cấu hình | Thời gian | Thông điệp | Yêu cầu mang token | Cảnh báo (M/L/I) | Đường dẫn OpenAPI đã gửi | … nhận 2xx |
|---|---|---|---|---|---|---|
| A0 gốc | 162 s | 7.748 | 0 | 45 (2/38/5) | 4 | 4 |
| B0 gốc + bản đồ | 168 s | 8.323 | 0 | 48 (2/38/8) | 17 | 4 |
| A1 gốc + token userB | 172 s | 7.760 | 100% | 45 (2/38/5) | 4 | 4 |
| B1 bản đồ + token userB | 170 s | 8.386 | 100% | 57 (2/39/16) | 17 | 5 |

Không có cảnh báo high. Hai cảnh báo medium giống nhau ở cả bốn cấu hình, **xác minh tay đúng** (`e2/xac_minh_web_headers.txt`):
`/web/` thiếu `X-Frame-Options` (ZAP-10020) và `Content-Security-Policy` (ZAP-10038) — cấu hình header, không phải lỗi API.
Cảnh báo low chủ yếu `X-Content-Type-Options` thiếu (36/38 ở A0). Cảnh báo thêm ở B0/B1 chỉ là "User Agent Fuzzer" (info) trên
URL lấy từ bản đồ và một `X-Content-Type-Options` ở `/Items` (B1).

Đọc kết quả:
- **Spider không tìm thấy API**: giao diện web là ứng dụng JavaScript một trang, nên A0/A1 chỉ chạm 4 endpoint công khai
  (`/System/Info/Public`, `/Users/Public`, `/Branding/Configuration`, `/QuickConnect/Enabled`). Thêm token mà không có bản đồ (A1)
  không thay đổi gì.
- **Bản đồ tĩnh tăng độ phủ yêu cầu 4 → 17 đường dẫn API**, nhưng gần như không tăng phản hồi 2xx (4 → 4, có token 4 → 5:
  thêm `/Items`). Lý do: tham số đường dẫn được điền giá trị giữ chỗ (`1`, `apiscan`), không phải id thật, nên máy chủ trả 4xx và
  active scan không vào được logic nghiệp vụ.
- Kết luận: trên phần mềm máy chủ thật, giới hạn của pipeline không còn nằm ở việc *biết endpoint* mà ở việc *có giá trị tham số
  hợp lệ*. Hướng sửa: lấy id thật từ phản hồi của các endpoint liệt kê (`/Items`, `/UserViews`) rồi mới dẫn ZAP — chưa làm.

## E3 — BOLA / phân quyền (17 ca ghi trước)

| Kết luận | Số ca |
|---|---|
| An toàn | 13 (gồm cả 3 ca ghi T5a, T5b, T8e: 403, trạng thái của userA không đổi) |
| Lỗ hổng — **đã biết công khai** | 2 (T7a, T7b) |
| Mơ hồ | 2 (T8b, T8d) |

T7a/T7b: người dùng thường đọc được hồ sơ và `Policy` (42 trường, gồm `IsAdministrator`, `EnabledFolders`, số lần đăng nhập sai)
của mọi người dùng, kể cả quản trị, dù `/Users/Public` không token trả 0 người dùng (OWASP API3). Vấn đề này đã được cộng đồng nêu
công khai (`GetUsers()` chỉ yêu cầu quyền người dùng), nên đây là **tái lập**, không phải phát hiện mới, không cần công bố có
trách nhiệm riêng. Chi tiết: `e3/cham_tay.md`, `e3/ket_qua.json`; thăm dò thêm (ngoài ca ghi trước): `e3/tham_do.json`.

**Đối chiếu E2–E3:** ZAP (cả B1 có token + bản đồ) không phát hiện T7a/T7b; hai lỗ hổng chỉ lộ ra khi kiểm thử phân quyền có
hai tài khoản. Khớp với nhận xét ở InsecureBankv2: lỗi logic phân quyền (API1/API3) nằm ngoài khả năng của quét động mặc định.

## Nhật ký sai lệch so với giao thức

1. Lượt E2 đầu (16:39–16:51) hỏng cả bốn cấu hình, không có số liệu (`e2_loi_1640/`): (a) `apiscan/jf-snapshot:1` tạo bằng
   `docker commit` không chứa volume `/config` → máy chủ trắng; (b) cổng 8090 trên máy bị một tiến trình không liên quan chiếm →
   mọi lệnh "ZAP" trả 404; (c) `run_e2.sh` lỗi mảng rỗng với `set -u`. Sửa: ảnh chụp `/config` dạng tar khôi phục vào volume mới mỗi
   cấu hình; cổng host 8097/8099; ZAP nghe 8099 cả trong container.
2. `apiscan dynamic` coi việc chạm giới hạn thời gian là lỗi và bỏ toàn bộ cảnh báo → sửa: dừng quét, giữ kết quả, ghi
   `spider_completed`/`ascan_completed` vào meta. Trong lượt đo thật không cấu hình nào chạm giới hạn.
3. `e2_dem.py` ban đầu đếm 315 đường dẫn (không chuẩn hoá hoa/thường như E1) → dùng chung `norm()` với E1: 314.
4. A1 chạy lần đầu 21:31: bước đếm độ phủ lỗi `RemoteDisconnected` từ ZAP, lịch sử ZAP mất khi cấu hình sau dọn container →
   chạy lại nguyên A1 trên cặp container mới lúc 21:40 (`e2_loi_A1_2131/` giữ lần lỗi; số cảnh báo hai lần giống nhau: 45).
5. `e3_bola.py` bị cắt dở trước khi chạy; phần chấm (trạng thái sau ca ghi, đề xuất kết luận) viết xong trước lần chạy duy nhất.
