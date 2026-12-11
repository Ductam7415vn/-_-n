# Bộ luật v2 (bốn sửa từ phân tích bỏ sót) — tiêu chí ghi TRƯỚC khi cài đặt và đo (2026-12-11)

## Thay đổi của v2 (tuỳ chọn `--rules v2`; v1 giữ mặc định)
Rút ra từ chín ca bỏ sót ở `../KET_QUA.md` (AndroGoat, OVAA, Ghera):
1. **RES**: đọc `res/values/strings.xml` — chuỗi tài nguyên có tên/giá trị dạng bí mật (CRY-KEYLIT), URL chứa thông tin đăng
   nhập `user:pass@` (CRY-KEYLIT); khoá/IV lấy từ `getString(R.string.x)` đưa vào `SecretKeySpec`/`IvParameterSpec` coi là hằng
   (CRY-KEYHARD, CRY-IV0).
2. **ECB**: `Cipher.getInstance("AES")` / `("DES")` không ghi chế độ → ECB mặc định (CRY-WEAK).
3. **MULTI**: trong một hàm, biến được gán từ biểu thức chứa giá trị nhạy cảm rồi đưa vào lời gọi log (LOG-SENS).
4. **TMP**: `File.createTempFile(..., <thư mục bộ nhớ ngoài>)` (STO-EXT).

## Dữ liệu
- **Tập kiểm tra recall chưa thấy**: InsecureShop v1.0 (19 mục, README tag `v1.0`), Damn Vulnerable Bank v1.1.0 (5 mục
  là lỗ hổng trong danh sách `[x]` của README tag `v1.1.0`; bỏ các mục là cơ chế phòng thủ). Đáp án: `dap_an_tap_moi.json`.
  Trong lúc phát triển v2 **không mở mã** của hai app này.
- **Tập đo precision**: 28 ứng dụng thật đã gán nhãn (19 tập phát triển + 10 holdout 10–11, trừ MuPDF không có cảnh báo).
  Cảnh báo mới do v2 sinh ra (không có trong v1) được liệt kê để gán nhãn tay theo quy ước mục 3.3.3.
- **Tập đã dùng để rút ra thay đổi** (AndroGoat, OVAA, Ghera): chỉ báo cáo để tham khảo, không dùng để kết luận.

## Tiêu chí giữ từng thay đổi (ghi trước)
Một thay đổi được **giữ** nếu đồng thời:
(a) InsecureBankv2 vẫn 6/6 và bộ kiểm thử hồi quy qua;
(b) recall đúng cơ chế trên tập kiểm tra mới không giảm;
(c) các cảnh báo mới nó sinh ra trên 28 ứng dụng thật có precision ≥ 22,2% (precision ≥ medium của v1 trên holdout 10–11).
Nếu thay đổi sinh < 3 cảnh báo mới trên 28 ứng dụng thật thì (c) **chưa kết luận**; khi đó quyết định dựa trên (a), (b) và
được ghi là "chưa đủ dữ liệu". Thay đổi vi phạm (a) hoặc (c) bị **bỏ**.
