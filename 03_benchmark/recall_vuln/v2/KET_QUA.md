# Kết quả bộ luật v2 (2026-12-11)

Tiêu chí: `TIEU_CHI.md`, đáp án tập mới `dap_an_tap_moi.json` (khoá 14:47). Mã v2 đóng băng 15:00 trước khi quét tập kiểm
tra (`KHOA_TRUOC_QUET.txt`: `static_scan.py` `0b33a0d5…`). Lệnh: `apiscan scan <apk> --rules v1|v2`.

## Trong lúc phát triển (trước khi đóng băng)
- 78/78 ca kiểm thử qua (thêm `04_code/tests/test_rules_v2.py`).
- InsecureBankv2 với v2: bản đầu sinh thêm 1 cảnh báo `loginscreen_password = "Password:"` (nhãn giao diện). Siết điều kiện
  RES: chuỗi tài nguyên chỉ coi là bí mật khi có chữ số hoặc tiền tố khoá đã biết. Sau khi siết: 24 cảnh báo như v1, 6/6.
- Điều kiện ngữ cảnh của khoá/IV lấy từ tài nguyên được cài là "dòng có SecretKeySpec, IvParameterSpec, Cipher, encrypt hoặc
  decrypt" (rộng hơn câu chữ "đưa vào SecretKeySpec/IvParameterSpec" ở tiêu chí) — chọn trước khi quét tập kiểm tra.

## (a) InsecureBankv2 và kiểm thử: đạt
6/6, 24 cảnh báo, không cảnh báo mới; 78/78 ca kiểm thử.

## (b) Recall trên tập kiểm tra chưa thấy: không giảm, không tăng
| App | Mục trong phạm vi | v1 | v2 |
|---|---|---|---|
| InsecureShop v1.0 (`a83298ae…`) | IS01 thông tin đăng nhập viết cứng, IS15 content provider, IS19 logging | 2/3 | 2/3 |
| DVBA v1.1.0 (`76c308fa…`) | DV01 thông tin nhạy cảm viết cứng, DV02 logcat, DV03 exported activity | 1/3 | 1/3 |
| Gộp | 6 | **3/6** | **3/6** |

Ba mục cả hai bỏ sót (chấm sau khi quét, đối chiếu mã):
- IS01: `map.put("shopuser", "!ns3csh0p")` trong `Util.getUserCreds` — không có tên biến/hằng chứa từ khoá.
- DV01: khoá XOR `"amazing"` ở lớp `c.b.a.e` — R8 dời ra ngoài package app nên nằm ngoài phạm vi mã tự suy.
- DV02: `Log.d("accesstoken", string)` — từ khoá ở tag, giá trị là biến tên chung.
v2 chỉ sinh thêm 2 cảnh báo trên tập này: `google_api_key`, `google_crash_reporting_api_key` (KEY-SERVICE, khoá Firebase
công khai), không ứng với mục nào của đáp án.

## (c) Cảnh báo mới trên 28 ứng dụng thật
9 cảnh báo mới (`canh_bao_moi_28app.json`, `PHIEU_GAN_NHAN.md`); nhãn đề xuất được người gán nhãn xác nhận cả 9 là FP.

| Thay đổi | Cảnh báo mới | TP | Quyết định theo tiêu chí ghi trước |
|---|---|---|---|
| RES (strings.xml, khoá/IV từ tài nguyên) | 4 | 0 | **Bỏ** (0% < 22,2%) |
| MULTI (log qua biến trung gian) | 4 | 0 | **Bỏ** |
| TMP (createTempFile ở bộ nhớ ngoài) | 1 | 0 | Chưa đủ dữ liệu |
| ECB (`Cipher.getInstance("AES")`) | 0 | 0 | Chưa đủ dữ liệu |

Nguyên nhân báo nhầm: MULTI coi biến là nhạy cảm khi tên hàm/lớp trong biểu thức chứa từ khoá (`nextToken()`,
`PublicKeyCredential…`); RES coi `getString(R.string.encryption_algorithm_key)` là khoá vì dòng có chữ "encryption", và
`backup_api_key` của Android Backup Service là khoá công khai theo thiết kế.

## Tham khảo: tập đã dùng để rút ra thay đổi (không dùng để kết luận)
- AndroGoat: v2 thêm AG07 (SD Card, TMP) và AG09 (Insecure Logging, MULTI); thêm 2 cảnh báo `Log.v("Query", qry)`.
- OVAA: thêm OV17 (`test_url` chứa mật khẩu, RES) và CRY-WEAK ECB ngầm định ở `WeakCrypto`.
- Ghera: benchmark trong phạm vi 7/10 → 9/10 (ECB, NonRandomIV), nhưng bản Secure còn cảnh báo cùng luật 1/10 → 3/10;
  12 cảnh báo v2 trên 119 APK.

## Kết luận
Bốn thay đổi sửa đúng các ca bỏ sót mà chúng được thiết kế theo, nhưng trên tập kiểm tra chưa thấy không thêm được lỗ hổng
nào (3/6 như v1), và trên 28 ứng dụng thật chỉ sinh báo nhầm (0/9). Bộ luật mặc định giữ v1; v2 giữ ở dạng tuỳ chọn để tái
lập. Đây là lần thứ hai (sau CFG-EXPORT v2/v3, mục 3.6.3) một cải tiến trông tốt trên dữ liệu dùng để thiết kế nó không
đứng vững trên dữ liệu mới.

Ghi chú: giá trị khoá giả (AWS, OpenAI của AndroGoat) và khoá Google API (DVBA) trong output được che để GitHub push protection không chặn; luật, vị trí, mức không đổi.
