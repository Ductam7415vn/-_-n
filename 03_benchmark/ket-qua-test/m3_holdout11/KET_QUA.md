# Holdout đợt 11 — kết quả (2026-11-11)

Tiêu chí ghi trước: `TIEU_CHI.md` (commit `150cf55`). Luật đóng băng ở `f660870`. Nhãn:
`03_benchmark/ground-truth/{binaryeye,kdeconnect,openkeychain,tasks,vlc}_labels.json` (87 dòng, gán hợp nhất cho v1, v2, v3;
MuPDF viewer không có cảnh báo nên không có tệp nhãn). Chấm lại: `python3 cham.py holdout` → `ket_qua_holdout.txt`,
`python3 cham.py gop` → `ket_qua_gop.txt`.

Sai lệch so với tiêu chí: Binary Eye chỉ có danh mục F-Droid "Multimedia", trùng với AntennaPod, Jellyfin, NewPipe; năm
ứng dụng còn lại có ít nhất một danh mục chưa xuất hiện. Danh sách ứng dụng giữ nguyên như đã commit.

## 1. Precision trên 6 ứng dụng holdout

| Bộ luật | Cảnh báo | TP | Precision | Chặt | ≥ medium | ≥ medium, chặt |
|---|---|---|---|---|---|---|
| v1 (Chương 3) | 84 | 12 | 14,3% | 7,1% | 24,0% (12/50) | 12,0% (6/50) |
| v2 | 87 | 12 | 13,8% | 6,9% | 21,4% (12/56) | 10,7% (6/56) |
| v3 | 87 | 12 | 13,8% | 6,9% | 21,4% (12/56) | 10,7% (6/56) |

Theo ứng dụng (v1): Binary Eye 2/8, KDE Connect 2/4, OpenKeychain 2/25, Tasks.org 2/24, VLC 4/23, MuPDF viewer 0/0.
Sáu trong 12 TP là borderline. Tầng low của v1: 0/34 TP.

## 2. Hai thay đổi của v2 và v3

| Thay đổi | Bị tác động ở đợt 11 | TP | Gộp đợt 10 + 11 | Kết luận theo tiêu chí ghi trước |
|---|---|---|---|---|
| (1) Không hạ CFG-EXPORT xuống low chỉ vì mã có gọi API kiểm tra bên gọi | 3 | 0 | 0/3 | **Bỏ** (0% < 22,2% là precision ≥ medium của v1 trên 10 ứng dụng) |
| (2) Service exported, không permission, nhận action tuỳ biến → cảnh báo | 3 | 0 | 0/5 | **Bỏ** |
| v3: bỏ action thuộc namespace thư viện khỏi (2) | bỏ 0 cảnh báo | — | (chỉ đợt 11) | Chưa kết luận được (< 3 cảnh báo bị bỏ) |

- (1): hai provider của Tasks.org (đọc cần `READ_TASKS`, hàm ghi rỗng) và `ArtworkProvider` của VLC
  (`AccessControl.isAuthorized(Binder.getCallingUid())`) — cả ba kiểm tra bên gọi đúng, hạ low như v1 là hợp lý.
- (2): ba service API của OpenKeychain (OpenPGP API ×2, SSH authentication API) — đều qua `ApiPermissionHelper` (danh sách
  ứng dụng được người dùng cấp phép). Action của chúng thuộc namespace `org.openintents.*`, không nằm trong danh sách thư
  viện của v3, nên v3 giữ nguyên cả ba.

## 3. Nhận xét

- Cả hai quy tắc rút ra từ phép đo recall bắt được CVE mà chúng được thiết kế theo, nhưng trên 10 ứng dụng mới không
  thêm được TP nào (0/8 cảnh báo bị tác động). Quyết định: **giữ v1 làm mặc định**; v2, v3 chỉ còn là tuỳ chọn thử nghiệm.
- Dấu hiệu "có gọi API kiểm tra bên gọi" và "service nhận action tuỳ biến" không đủ để phân biệt service API có xác thực
  đúng với service thiếu xác thực; muốn bắt lớp lỗi này cần phân tích nội dung kiểm tra, không phải sự có mặt của lời gọi.
- Precision holdout của v1 (14,3%, ≥ medium 24,0%) nằm trong dải 2,8–40% của mười đợt trước.

## 4. Số liệu tham khảo của v3 (không phải holdout)

Chạy sau khi chấm holdout, trên dữ liệu đã dùng để thiết kế v2/v3 (`python3 cham.py tham_khao dev|cve` →
`tham_khao/ket_qua_dev.txt`, `ket_qua_cve.txt`).

- 19 ứng dụng tập phát triển: v1 331 cảnh báo, v2 337, v3 332. v3 bỏ 5/6 cảnh báo service mới của v2 (UnifiedPush ×2,
  Media3 ×2, Health Connect — đều chưa gán nhãn); còn lại `Media3PlaybackService` của AntennaPod vì có thêm action riêng
  của ứng dụng. Precision trên cảnh báo có nhãn không đổi (17,2%; ≥ medium 39,3%).
- 5 bản lỗi của phép đo CVE: v2 112 cảnh báo, v3 111. v3 chỉ bỏ `NavigationCarAppService` của OsmAnd (Android Auto), vẫn
  giữ `OsmandAidlServiceV2` (CVE-2026-65995) → recall đúng cơ chế của v3 bằng v2 (4/10).
- Vậy danh sách namespace làm đúng việc được thiết kế trên dữ liệu cũ, nhưng không giải quyết được trường hợp của đợt 11
  (API công khai có xác thực dùng namespace riêng), và thay đổi (2) mà nó sửa đã bị bỏ theo tiêu chí.
