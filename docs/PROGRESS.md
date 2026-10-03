# Sổ tiến độ (PROGRESS)

> Cập nhật file này ở CUỐI mỗi phiên: việc đã làm, số liệu mới, việc tiếp theo.
> Định dạng: ngày — việc — kết quả/đo được — file minh chứng.

## Trạng thái tổng (2026-10-03)

- Giai đoạn: **M0 xong → bắt đầu M1** (hợp nhất CLI + lọc FP).
- Công cụ: `static_scan.py` (tĩnh, chạy thật), `pipeline.py` (động, test mẫu).
- Số liệu thật: InsecureBankv2 (recall 100% tĩnh), NewPipe (precision ~6%).
- Chặn ngoài: cần máy Mac cho MobSF/ZAP/emulator; cần trao đổi GVHD về đổi hướng.

## Nhật ký

- **2026-10-03**
  - Viết `static_scan.py` (quét tĩnh, gắn nhãn OWASP, trích endpoint). → `04_code/scripts/`
  - Kiểm chứng InsecureBankv2: recall 6/6 nhóm tĩnh = 100%, precision ~100% (sửa 1 FP `PASSWORD_PATTERN`).
    → `03_benchmark/ket-qua-test/validation_insecurebankv2.md`
  - Chạy thật NewPipe 0.29.1: 17 cảnh báo, 146 endpoint, precision ~6%; FP gồm mã http→https, log
    easter egg, exported hợp lệ, bộ nhớ ngoài. → `.../realworld_newpipe.md`
  - Chốt đổi trọng tâm sang xây công cụ `apiscan`. Lập bộ handoff + harness.

## Việc tiếp theo (chi tiết ở ROADMAP_TOOL.md)

- [ ] Trao đổi GVHD (TRAO_DOI_GVHD.md).
- [ ] M1: CLI `apiscan` + lọc 4 loại FP, giữ recall 100% InsecureBankv2, đo lại precision NewPipe.

## Mẫu dòng cập nhật (copy khi ghi mới)

- **YYYY-MM-DD**
  - <việc đã làm> → <đo được gì> → <file minh chứng>
