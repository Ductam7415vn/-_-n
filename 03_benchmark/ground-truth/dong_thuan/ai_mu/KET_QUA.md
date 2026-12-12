# Đồng thuận giữa nhãn gốc và một mô hình ngôn ngữ gán nhãn mù (2026-12-12)

**Đây không phải người gán nhãn thứ hai.** Người gán là một tác tử mô hình ngôn ngữ (Claude) được khởi động mới, không có
ngữ cảnh của đồ án, chỉ nhận ba tệp chép vào một thư mục cách ly: `HUONG_DAN.md`, `phieu_gan_nhan.html`, `phieu_gan_nhan.csv`
(80 cảnh báo lấy mẫu phân tầng: 30 mục nhãn gốc TP, 50 mục FP). Tác tử được yêu cầu không mở tệp nào khác và xác nhận đã
tuân thủ; ràng buộc này là yêu cầu bằng lời, không được chặn về kỹ thuật. Kết quả chỉ dùng để bổ sung, phải ghi rõ là mô
hình ngôn ngữ nếu đưa vào luận văn.

Chấm: `python3 04_code/scripts/dong_thuan.py score --out .. --filled phieu_ai.csv` → `ket_qua.txt`.

| Chỉ số | Giá trị |
|---|---|
| Đồng ý | 65/80 = 81,2% |
| Cohen's kappa | 0,608 (bootstrap 95%: 0,424–0,772) |
| Kappa chặt (borderline → FP ở cả hai phía) | 0,752 |
| Nhãn gốc TP được đồng ý | 24/30 |
| Nhãn gốc FP được đồng ý | 41/50 |

## 15 mục bất đồng, theo nguyên nhân
1. **Quy ước chưa được viết vào hướng dẫn (8 mục, gốc FP → AI TP).** Gadgetbridge: 6 mục STO-EXT xuất/nhập SharedPreferences,
   cơ sở dữ liệu, dữ liệu sức khoẻ ra bộ nhớ ngoài; 2 mục WEB-IFACE của trang cấu hình Pebble. Người gán gốc theo quy ước "tệp
   xuất/nhập do người dùng chủ động là hành vi cố ý" (mục 3.4.5), nhưng quy ước này **không có trong `HUONG_DAN.md`**; AI coi
   việc dữ liệu chứa khoá xác thực thiết bị ra bộ nhớ ngoài là điểm yếu.
2. **Thông tin không có trong phiếu (4 mục, gốc TP → AI FP).** Jellyfin, RedReader CFG-BACKUP: người gán gốc đọc tệp quy tắc
   backup và thấy cookie/token OAuth được sao lưu; phiếu chỉ hiện dòng Manifest nên AI không thấy. Jellyfin WEB-IFACE ×2: người
   gán gốc dựa trên việc trang tải từ máy chủ qua HTTP được phép cleartext — ngữ cảnh nằm ngoài đoạn mã của phiếu.
3. **Khác đánh giá thật sự (3 mục).** M007 Nextcloud provider (gốc TP sau khi đọc hàm `isCallerNotAllowed`; AI tin ghi chú
   "có kiểm tra bên gọi"); M030 KeePassDX thêm `http://` mặc định cho URL mục mật khẩu (gốc TP theo quy ước nhất quán với
   Feeder, RedReader; AI FP).

## Đọc kết quả
- Kappa 0,61 nằm ở ranh giới "trung bình" – "khá" theo thang Landis–Koch; kappa chặt 0,75 là "khá".
- 12/15 bất đồng có nguyên nhân thủ tục (quy ước thiếu trong hướng dẫn, phiếu thiếu ngữ cảnh), không phải khác biệt nhận
  định. Trước khi đưa phiếu cho người gán thứ hai thật, nên bổ sung vào `HUONG_DAN.md` quy ước về tệp xuất/nhập do người
  dùng chủ động, và đưa tệp quy tắc backup vào phiếu cho các mục CFG-BACKUP.
- Chiều lệch: AI gán TP nhiều hơn ở nhóm bộ nhớ ngoài, ít hơn ở nhóm cần ngữ cảnh ngoài đoạn mã — không cho thấy nhãn gốc
  thiên về một phía có lợi cho công cụ.
