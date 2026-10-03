# Sổ tiến độ (PROGRESS)

> Cập nhật file này ở CUỐI mỗi phiên: việc đã làm, số liệu mới, việc tiếp theo.
> Định dạng: ngày — việc — kết quả/đo được — file minh chứng.

## Trạng thái tổng (2026-10-03)

- Giai đoạn: **M0 xong → bắt đầu M1** (hợp nhất CLI + lọc FP).
- Công cụ: `static_scan.py` (tĩnh, chạy thật). `pipeline.py` (động) **không còn trên máy** — cần tìm lại.
- Số liệu thật: InsecureBankv2 (recall 100% tĩnh), NewPipe (precision 5,3% = 1/19, nhãn gán tay).
- Chặn ngoài: cần máy Mac cho MobSF/ZAP/emulator; cần trao đổi GVHD về đổi hướng.

## Nhật ký

- **2026-10-03**
  - Viết `static_scan.py` (quét tĩnh, gắn nhãn OWASP, trích endpoint). → `04_code/scripts/`
  - Kiểm chứng InsecureBankv2: recall 6/6 nhóm tĩnh = 100%, precision ~100% (sửa 1 FP `PASSWORD_PATTERN`).
    → `03_benchmark/ket-qua-test/validation_insecurebankv2.md`
  - Chạy thật NewPipe 0.29.1: 17 cảnh báo, 146 endpoint, precision ~6%; FP gồm mã http→https, log
    easter egg, exported hợp lệ, bộ nhớ ngoài. → `.../realworld_newpipe.md`
  - Chốt đổi trọng tâm sang xây công cụ `apiscan`. Lập bộ handoff + harness.

- **2026-10-03 (phiên 2)**
  - `git init` riêng cho `Đồ án/` + `.gitignore` (bỏ `OUT_*`, `*.apk`); SHA-256 APK ghi ở
    `04_code/target-app/APK_SOURCES.md`.
  - Chạy lại `static_scan.py` trên 2 app → trùng khớp 100% với `m0_baseline/` (24 & 19 cảnh báo).
  - Gán nhãn tay từng cảnh báo (đối chiếu mã/manifest) → `03_benchmark/ground-truth/*_labels.json`.
  - Viết lại `test_groundtruth.py`: precision từ nhãn, báo cảnh báo chưa nhãn, FAIL khi mất TP; V02/V06
    chấm chặt hơn (V06 đòi đủ 6 thành phần). Kết quả: recall IB 6/6, precision IB 100% (24/24),
    NewPipe **5,3% (1/19)** — thay cho 58% của công thức cũ. → `m0_baseline/test_output.txt`
  - Đính chính `realworld_newpipe.md` (17/146/≈6% cũ không tái lập được → 19/145/5,3%).

- **2026-10-03 (phiên 3) — M1: lọc FP `NET-HTTP`**
  - `static_scan.py`: `NET-HTTP` bỏ qua URI namespace/schema (dùng lại `URL_IGNORE`) và chuỗi `"http://"` trơn
    làm đối số hàm xử lý chuỗi (`startsWith`/`replace`/…, mẫu kiểm tra/nâng cấp http→https); vẫn giữ
    `replace("https://","http://")` (hạ cấp). Luật tổng quát, không dựa vào tên class của app.
  - Recall IB 6/6 giữ nguyên; precision IB 100% (24/24); NewPipe **5,3% (1/19) → 7,7% (1/13)**: hết 6/6 FP
    NET-HTTP, không mất TP, không phát sinh cảnh báo chưa nhãn; endpoint map không đổi (6 / 145).
    → `03_benchmark/ket-qua-test/m1_net-http/`

- **2026-10-03 (phiên 4) — M1: lọc FP `CFG-EXPORT`**
  - Đọc Manifest bằng XML parser; tính cả exported **ngầm định** (intent-filter + targetSdk<31, provider + targetSdk<17).
  - Vẫn là cảnh báo: exported không permission mà **không có intent-filter**, hoặc nhận **action tuỳ biến do
    chính app tự gửi** (`setAction`/`new Intent`) — kênh nội bộ bị mở. Còn lại (LAUNCHER, intent hệ thống/chuẩn,
    action của app bên thứ ba) chuyển sang mục **`attack_surface`** ("bề mặt tiếp nhận intent") trong JSON/HTML,
    không tính là lỗ hổng nhưng vẫn liệt kê để rà soát.
  - Recall IB 6/6 (V06 đủ 6 thành phần; `MyBroadCastReceiver` giữ nhờ app tự gửi `theBroadcast`); precision IB
    100% (24/24); NewPipe **7,7% (1/13) → 14,3% (1/7)**: hết 6/6 FP CFG-EXPORT, 6 thành phần sang bề mặt.
    IB phát hiện thêm `LoginActivity` exported ngầm định (LAUNCHER → bề mặt). → `ket-qua-test/m1_cfg-export/`

## Việc tiếp theo (chi tiết ở ROADMAP_TOOL.md)

- [ ] Trao đổi GVHD (TRAO_DOI_GVHD.md).
- [ ] M1: CLI `apiscan` + lọc 4 loại FP, giữ recall 100% InsecureBankv2, đo lại precision NewPipe.

## Mẫu dòng cập nhật (copy khi ghi mới)

- **YYYY-MM-DD**
  - <việc đã làm> → <đo được gì> → <file minh chứng>
