# Thực nghiệm 1–2: ablation 7 kỹ thuật và điểm tin cậy trên lỗ hổng đã biết (2026-12-12)

Tiêu chí khoá 15:19 (`KHOA_TRUOC_QUET.txt`). Script `ablation.py` → `ket_qua.txt`, `ket_qua.json` (4 phút, 8 cấu hình ×
IB + 4 app có lỗ hổng cố ý + 119 APK Ghera + 28 app thật, chạy trên bản giải nén đã có).

| Kỹ thuật tắt | IB | Lỗ hổng đã biết bắt thêm | +Ghera Secure | +28 app | TP | FP | chưa nhãn |
|---|---|---|---|---|---|---|---|
| net-http-ctx | 6/6 | 0 | 2 | 170 | 0 | 54 | 116 |
| export-surface | 6/6 | 1 (AG14) | 69 | 216 | 0 | 12 | 204 |
| log-value | 6/6 | 1 (DV02) | 15 | 42 | 0 | 10 | 32 |
| sto-path | 6/6 | 1 (AG07) | 1 | 218 | 0 | 6 | 212 |
| keylit-name | 6/6 | 0 | 2 | 1.034 | 0 | 141 | 893 |
| keyhard-flow | 6/6 | 0 | 6 | 64 | 0 | 14 | 50 |
| nsc-scope | 6/6 | 0 | 0 | **3** | 0 | 3 | 0 |

**Sửa cách đếm dòng nsc-scope:** output thô ghi "+20, 17 TP" vì cảnh báo base-config có sẵn xuất hiện lại với bằng chứng
thêm hậu tố "(base-config)" nên bị đếm là cảnh báo mới và khớp nhãn TP cũ. Đếm lại theo (luật, loại khối base/domain/debug):
chỉ 3 cảnh báo thật sự mới, đều là domain-config (Briar, Money Manager Ex, Tusky), 3 nhãn FP; Ghera Secure 0.

Kết luận theo tiêu chí: **có tác dụng** — net-http-ctx, keylit-name, keyhard-flow, nsc-scope (chặn báo nhầm, không kìm lỗ
hổng); **đánh đổi** — export-surface, log-value, sto-path (mỗi kỹ thuật kìm 1 lỗ hổng đã biết). Cột FP là cận dưới (nhiều
cảnh báo thêm chưa có nhãn); nhãn được ghép bằng `match_label` với nhãn có sẵn, không gán nhãn mới.

## Điểm tin cậy trên lỗ hổng đã biết (v1)
| Tầng | Phát hiện đúng cơ chế (21) | Cảnh báo luật cơ chế trên Ghera Secure (1) |
|---|---|---|
| high | 7 | 0 |
| medium | 9 | 0 |
| low | 5 | 1 |

≥ medium giữ 16/21 phát hiện đúng (76%); báo nhầm trên mã đã sửa chỉ có 1 mẫu (tầng low) — quá ít để kết luận về phân tách.
