# CHƯƠNG 3. THỰC NGHIỆM, KẾT QUẢ VÀ QUY TRÌNH ĐỀ XUẤT
*(Khung nội dung — phần đã có số liệu thật được đánh dấu ✅; phần chờ chạy trên Mac đánh dấu ⏳ [ĐIỀN SỐ LIỆU])*

Chương 2 đã cố định toàn bộ thiết kế thực nghiệm: ứng dụng đích, tập lỗ hổng đáp án V01–V12, môi
trường lab, ma trận kiểm thử và bảy tiêu chí đánh giá. Chương 3 tiến hành thực nghiệm theo đúng
thiết kế đó, trình bày số liệu thu được, phân tích theo từng công cụ và từng loại lỗ hổng, và cuối
cùng đề xuất một quy trình kiểm tra bảo mật API kết hợp nhiều công cụ.

---

## 3.1. Tổ chức thực nghiệm và quy ước trình bày số liệu

- Nhắc lại nguyên tắc: thiết kế cố định trước khi chạy công cụ đầu tiên (đã nêu ở 2.5).
- Mỗi công cụ chạy trên cùng một bản APK (nêu SHA-256 để bảo đảm tính đối chứng).
- Quy ước gán nhãn TP/FP/FN (nhắc lại từ 2.5.2).
- Mỗi ca kiểm thử chạy 3 lượt, lấy trung bình cho chỉ số thời gian.

> **SHA-256 của APK thực nghiệm:** `b18af2a0e44d7634bbcdf93664d9c78a2695e050393fcfbb5e8b91f902d194a4`
> (InsecureBankv2.apk, 3.462.429 byte).

---

## 3.2. Kết quả phân tích tĩnh ✅ (đã có số liệu thật)

### 3.2.1. JADX

Chạy thật ngày 2026-09-30, JADX 1.5.0, thời gian trung bình **22,9 giây/lượt** (3 lượt: 22,6 / 23,8 / 22,4 s).

JADX dịch ngược thành công 2.278 lớp. Trên gói ứng dụng `com.android.insecurebankv2` (14 lớp),
JADX làm lộ bằng chứng cho các lỗ hổng sau:

| Mã | Lỗ hổng | Nhãn | Minh chứng (tệp:dòng) |
|----|---------|------|------------------------|
| V01 | Thông tin xác thực nhúng trong mã | TP | `CryptoClass.java:22` – khoá cứng `"This is the super secret key 123"` |
| V05 | Mật mã yếu | TP | `CryptoClass.java:23,28` – AES/CBC với IV tĩnh toàn số 0 + khoá cứng |
| V06 | Thành phần exported | TP | Manifest dịch ngược – 5 thành phần `exported="true"` |
| V07 | Cửa hậu nhà phát triển | TP | `DoLogin.java:105-109` – nhánh `/devlogin` khi `username=="devadmin"` |
| V10 | Rò rỉ qua nhật ký | TP | `DoLogin.java:117` – `Log.d(... username + ":" + password)` |
| V11 | Cho phép sao lưu | TP | Manifest – `allowBackup="true"` |
| V02 | HTTP không mã hoá | Một phần | `DoLogin.java:100` – `HttpPost` từ biến `protocol`; xác nhận ở nhánh động |
| V04 | Lưu trữ không an toàn | Một phần | `DoLogin.java:142-150` – ghi creds vào SharedPreferences; xác nhận runtime |

→ JADX phát hiện chắc chắn **6/12** lỗ hổng, thêm 2 ở mức gợi ý; **0 false positive**.

### 3.2.2. apktool

Chạy thật ngày 2026-09-30, apktool 2.9.3, thời gian trung bình **7,8 giây/lượt** (7,4 / 7,7 / 8,6 s).

| Mã | Lỗ hổng | Nhãn | Minh chứng |
|----|---------|------|-----------|
| V06 | Thành phần exported | TP | `AndroidManifest.xml` – dòng 24,26,27,28,29,34 |
| V11 | Cho phép sao lưu | TP | `AndroidManifest.xml:15` – `allowBackup="true"` |

Ngoài đáp án, apktool còn cho thấy `debuggable="true"` (M8) và `targetSdk=22` (cleartext được phép
mặc định — liên quan V02). → apktool phát hiện **2/12**; **0 false positive**.

### 3.2.3. MobSF (tĩnh) ⏳ [ĐIỀN SỐ LIỆU sau khi chạy trên Mac]

- Chạy qua `pipeline.py --apk InsecureBankv2.apk --mobsf-url ... --mobsf-key ...`.
- Kỳ vọng (kiểm chứng lại): V01, V02(cấu hình), V04, V05, V06, V10, V11.
- [Bảng finding thật của MobSF + thời gian quét + số FP]

### 3.2.4. ⚠️ Đính chính đáp án V05 (phát hiện trong quá trình thực nghiệm)

Đáp án ở Chương 2 ghi V05 = "DES khoá 56 bit". Phân tích thực tế cho thấy ứng dụng **không dùng DES**
mà dùng **AES/CBC với khoá cứng và IV tĩnh toàn số 0**. Đề nghị sửa mô tả V05 cho khớp mã nguồn
thật (vẫn thuộc M10). *Đây là một kết quả có giá trị của thực nghiệm: cho thấy việc kiểm chứng bằng
công cụ giúp phát hiện cả sai sót trong tài liệu đáp án.*

---

## 3.3. Kết quả phân tích động ⏳ [ĐIỀN SỐ LIỆU trên Mac]

### 3.3.1. Burp Suite — [V07, V08, V09, V12 …]
- [Bảng kết quả từng ca TC; số lượt; nhãn TP/FP/FN; ảnh minh chứng đường dẫn `results/burp/…`]

### 3.3.2. OWASP ZAP — [V02, V08, API8, V12 …]
- [Kết quả active scan + alerts; đối chiếu với Burp]

### 3.3.3. Frida / objection — [V03 pinning, V04, V05, V10 kiểm chứng runtime]
- [Ghi nhận lệnh objection đã dùng; kết quả kiểm chứng]

> Lưu ý học thuật: phần động chỉ nhằm **xác nhận sự tồn tại** của lỗ hổng để chấm điểm năng lực công
> cụ, thực hiện trên ứng dụng có lỗ hổng có chủ đích trong lab nội bộ; không đưa mã khai thác vào báo cáo.

---

## 3.4. Tổng hợp benchmark 7 công cụ × 7 tiêu chí

⏳ [ĐIỀN khi đủ số liệu 7 công cụ]. Số liệu tĩnh đã có (điền sẵn vào `test_case_matrix.xlsx`, Phần 2):

| Công cụ | Detection Rate | FPR | Dễ dùng | Tốc độ | Coverage | Chất lượng output | Chi phí |
|---------|---------------|-----|---------|--------|----------|-------------------|---------|
| JADX | 100% (4/4 nhóm Tĩnh) | 0% | 5 | 0,4 phút | 6/12 | 2 | $0 |
| apktool | 50% (2/4 nhóm Tĩnh) | 0% | 4 | 0,1 phút | 2/12 | 1 | $0 |
| MobSF | ⏳ | ⏳ | ⏳ | ⏳ | ⏳ | ⏳ | $0 |
| Burp Suite | ⏳ | ⏳ | ⏳ | ⏳ | ⏳ | ⏳ | $449/năm (Pro) |
| OWASP ZAP | ⏳ | ⏳ | ⏳ | ⏳ | ⏳ | ⏳ | $0 |
| Frida/objection | ⏳ | ⏳ | ⏳ | ⏳ | ⏳ | ⏳ | $0 |

- Biểu đồ cột Detection Rate theo công cụ ⏳
- Biểu đồ Coverage theo nhóm phương pháp (tĩnh / động proxy / động runtime) ⏳
- Nhận xét: quy luật "mức tự động hoá cao ↔ chiều sâu phát hiện thấp" (đã nêu ở Chương 2, kiểm chứng bằng số).

---

## 3.5. pipeline.py — công cụ tích hợp và báo cáo hợp nhất ✅ (đã xây dựng)

- Kiến trúc: MobSFClient (REST) + ZAPClient (REST) → chuẩn hoá `Finding` → gắn nhãn OWASP → xuất HTML.
- Gắn nhãn theo bảng từ khoá OWASP Mobile 2024 / API 2023 (ưu tiên tiêu đề, rồi mô tả).
- Đã kiểm thử với dữ liệu mẫu: gộp 10 finding từ hai nguồn, phân đúng nhóm M1/M5/M8/M9/M10/API9
  (xem `pipeline_demo_report.html`).
- ⏳ [Chèn ảnh chụp báo cáo hợp nhất khi chạy thật trên lab; đo thời gian pipeline chạy đầu-cuối]
- Giá trị: một lệnh duy nhất thay cho việc chạy tay + đọc rời rạc hai công cụ; kết quả đã gắn nhãn
  OWASP sẵn sàng đưa vào báo cáo.

---

## 3.6. Quy trình kiểm tra bảo mật API tích hợp (đề xuất)

Từ kết quả benchmark, đề xuất quy trình bốn bước kết hợp điểm mạnh từng nhóm công cụ:

1. **Sàng lọc tĩnh nhanh** (JADX + apktool): lập bản đồ điểm cuối, tìm khoá cứng, cấu hình sai
   Manifest — rẻ, nhanh (< 30 giây), 0 FP trong thực nghiệm.
2. **Quét tĩnh sâu tự động** (MobSF qua pipeline.py): bao phủ rộng các lỗ hổng phía ứng dụng, có báo cáo.
3. **Kiểm thử động** (ZAP tự động trước để sàng, Burp thủ công để xác nhận các lỗ hổng phân quyền/logic;
   Frida/objection khi có certificate pinning).
4. **Hợp nhất & gắn nhãn OWASP** (pipeline.py): gộp kết quả tĩnh + động thành một báo cáo, phục vụ ra
   quyết định.

- Sơ đồ quy trình ⏳ [vẽ lưu đồ]
- Đối chiếu quy trình đề xuất với ba khoảng trống nghiên cứu nêu ở Chương 1.

---

## 3.7. Kết luận chương 3
- Tóm tắt số liệu chính.
- Khẳng định đóng góp: benchmark 7 công cụ trên cùng đáp án + pipeline tích hợp + quy trình đề xuất.
- Chuyển sang phần KẾT LUẬN chung.
