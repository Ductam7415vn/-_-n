# Đối soát số liệu Chương 3 với file minh chứng (2026-12-11)

Mỗi con số được lần về file kết quả gốc hoặc tính lại từ kết quả quét + nhãn. "✓" = khớp.

| Số liệu trong luận văn | Nguồn / cách kiểm | Kết quả |
|---|---|---|
| Bảng 3.5 NewPipe 19 → 13 → 7 → 6 → 3, TP 1 | `m0_baseline`, `m1_net-http`, `m1_cfg-export`, `m1_log-sens`, `m1_sto-ext` / `test_output*.txt` | ✓ |
| Bảng 3.6 holdout 11 đợt | `phan_tich_rq2.py` cộng từng app, assert khớp bảng | ✓ |
| Bảng 3.7, 3.8 (331 / 57, theo tầng, theo luật) | `final/summary.txt`; `phan_tich.py` tính lại | ✓ |
| Bảng 3.10 MobSF (1.182, 2.177 info, 5/100, 20/258, 1/75, 41/57, 59 TP 26–132, 84 s, KTC nhạy) | `doi_chung_mobsf.md`, `mobsf/summary.txt` | ✓ |
| 27 cảnh báo Random / IP / SQL thô đều sai | `mobsf_sample_labels.json`: 12 + 9 + 6 = 27 FP | ✓ |
| Bảng 3.11 (3/7, 4/7) | `recall_cve/KET_QUA.md` (đính chính + kiểm 7 CVE trong bản đo) | ✓ |
| Bảng 3.12 (3 và 5 cảnh báo, 0 TP, 22,2%) | `m3_holdout10/`, `m3_holdout11/KET_QUA.md`; `phan_tich.py` | ✓ |
| Bảng 3.13 ZAP (3/9/27/26 cảnh báo, 2 high, 123 s) | `dynamic_ib/KET_QUA.md` | ✓ |
| 42/42 báo nhầm XMPP Conversations | `m1_holdout3/cv.json` 75 (42 NET-HTTP) → `m1_net-http-ctx/cv.json` 33 (0 NET-HTTP), TP 6 giữ nguyên | ✓ |
| 141 báo nhầm CRY-KEYLIT (AntennaPod + Nextcloud) | `m1_holdout2/ap.json`, `nc.json` + nhãn: 141 FP | ✓ |
| 14/14 báo nhầm CRY-KEYHARD | `m1_holdout4` 14 cảnh báo → `m1_cry-keyhard` 0 | ✓ |
| KeePassDX 1 → 50; Nextcloud 9 → 46 (phạm vi mã) | `docs/PROGRESS.md` dòng 178, 227; `m1_net-http-ctx/nc.json` 9 → `m1_scope/nc.json` 46 | ✓ |
| Tầng low holdout 7–9: 0/71 | `m2_holdout7–9/test_output_holdout.txt`: 0/65 + 0/3 + 0/3 | ✓ |
| Tầng medium holdout 7–9: 10% | 1/37 + 4/10 + 0/3 = 5/50 | ✓ |
| JADX 6/12, 22,9 s; apktool 2/12, 7,8 s | `so-sanh-tool/test_case_matrix_da_dien.xlsx`, sheet "Tiêu chí đánh giá" (TB 3 lượt, 2026-09-30) | ✓ |
| Tập phát triển mọi cảnh báo 14–42% | `05_bao-cao/hinh/ve_hinh_chuong3.py` `dev_all` 14,3–41,8 | ✓ |
| Tập phát triển ≥ medium "40–63%" | `dev_med` = 53,1; 62,9; 39,5; 39,6; 39,1; 39,1 → **39–63%** | ✗ → đã sửa thành 39–63% (Chương 3 ×3, Kết luận, HOI_DAP) |
| Khoảng cách ≥ medium dev − holdout đợt 6–11: 9–56 điểm | `dev_med − hold_med` = 49,3; 55,8; 8,7; 14,6; 23,7; 15,1 | ✓ |
| Trung vị 0,82 s, chậm nhất 6,92 s (Gadgetbridge), macro 26,4% | `final/summary.txt` | ✓ |
| 76 ca kiểm thử | đếm `def test_` = 76; chạy trong venv sạch `pip install ".[config]"`: 76/76 OK | ✓ |

Ghi chú:
- `05_bao-cao/bao-cao-thuc-tap/BaoCaoThucTap.md` cũng ghi "40–63%" nhưng là báo cáo thực tập riêng, không sửa.
- Chạy `python3 -m unittest` bằng Python hệ thống không có PyYAML cho 5 lỗi (không phải lỗi mã): phải cài
  `pip install ".[config]"` như `04_code/README.md` hướng dẫn.
- Demo (2026-12-11, venv sạch): InsecureBankv2 lần đầu 30 s, NewPipe 80 s, có cache 0 s; kết quả giống hệt báo cáo chạy sẵn
  trong `06_slide/demo/`. Đã cập nhật thời gian trong `DEMO.md` và `demo.sh`.
