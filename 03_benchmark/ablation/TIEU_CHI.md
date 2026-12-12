# Ablation 7 kỹ thuật giảm báo nhầm, điểm tin cậy trên lỗ hổng đã biết, phạm vi mã R8 — ghi TRƯỚC khi chạy (2026-12-12)

Công cụ: bộ luật v1, `static_scan.analyze(..., ablate={kỹ thuật})` (tuỳ chọn `--ablate`), chạy trên đúng các bản giải nén đã
dùng ở mục 3.4 và 3.6. Mỗi lần tắt **một** kỹ thuật, so với v1 đầy đủ.

Bảy kỹ thuật (mục 3.2.3): `net-http-ctx` (NET-HTTP theo ngữ cảnh), `export-surface` (tách bề mặt tiếp nhận),
`log-value` (LOG-SENS chỉ khi ghi giá trị), `sto-path` (STO-EXT chỉ khi tạo đường dẫn tệp), `keylit-name` (phân biệt tên
khoá/bí mật), `keyhard-flow` (luồng dữ liệu của khoá), `nsc-scope` (NSC theo phạm vi cấu hình).

## Thực nghiệm 1 — ablation
Với mỗi kỹ thuật bị tắt, đo:
1. **Recall bị kìm** = số lỗ hổng đã biết (InsecureBankv2 6 mục, AndroGoat, OVAA, Ghera, InsecureShop, DVBA — các mục trong
   phạm vi) được phát hiện thêm khi tắt kỹ thuật (luật cơ chế, đúng lớp/thành phần như khi chấm ở `recall_vuln/`).
2. **Báo nhầm chặn được trên mã an toàn** = số cảnh báo thêm trên 59 bản Secure của Ghera (mã đã sửa → mọi cảnh báo thêm là
   báo nhầm) — đại lượng không cần gán nhãn.
3. **Trên 28 ứng dụng thật**: số cảnh báo thêm; số đã có nhãn (từ các phiên bản luật trước) chia TP/FP; số chưa có nhãn
   (không gán nhãn mới, báo cáo khoảng precision).
Kết luận cho mỗi kỹ thuật: "có tác dụng" nếu chặn được báo nhầm (2 hoặc 3) mà không kìm lỗ hổng nào (1 = 0); "đánh đổi" nếu
cả hai khác 0; "không tác dụng đo được" nếu không chặn gì trên các tập này.

## Thực nghiệm 2 — điểm tin cậy trên lỗ hổng đã biết
Phân bố tầng tin cậy của (a) cảnh báo đúng cơ chế trên các lỗ hổng đã biết và (b) cảnh báo của luật cơ chế trên bản Secure
của Ghera (báo nhầm chắc chắn). Điểm tin cậy được coi là tách được hai nhóm nếu tỉ lệ ≥ medium của (a) cao hơn (b).

## Thực nghiệm 3 — mã app bị R8 dời ra ngoài phạm vi
Trên 28 ứng dụng thật và 6 ứng dụng có lỗ hổng cố ý: đếm các tệp Java nằm **ngoài** phạm vi tự suy nhưng import hoặc tham
chiếu lớp `R` của package ứng dụng (dấu hiệu là mã của chính app), và số cảnh báo v1 mà các tệp đó sinh ra nếu được quét.
Không gán nhãn; báo cáo quy mô và ví dụ.
