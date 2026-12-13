# KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN

## Kết quả đạt được

Đồ án đã khảo sát các công cụ tự động phát hiện lỗ hổng bảo mật API của ứng dụng Android, xây dựng một công cụ phân
tích tĩnh có đầu ra dùng được và một phương pháp đánh giá công cụ trung thực.

**Đóng góp chính.** Đồ án có ba đóng góp:

1. Công cụ `apiscan`: phân tích tĩnh tệp APK bằng một lệnh, giảm báo nhầm theo ngữ cảnh, chấm độ tin cậy cho từng cảnh
   báo, xuất bản đồ endpoint và dùng bản đồ này để dẫn đường cho quét động.
2. Một giao thức đánh giá và bộ dữ liệu để tái lập: mười một đợt holdout với luật đóng băng, các thực nghiệm có tiêu chí
   ghi trước (Phụ lục), cùng 695 nhãn có lý do trên InsecureBankv2 và 28 ứng dụng thật.
3. Một kết quả âm được đo cẩn thận: ở cùng ngưỡng ≥ medium, precision đo trên ứng dụng đã dùng để chỉnh luật (39–63%)
   không phản ánh precision trên ứng dụng mới (gộp 15,5% ở các đợt 6–11; theo đợt, không thấy xu hướng tăng), và cải tiến luật theo các ca bỏ sót không
   đứng vững trên dữ liệu mới.

**Đối chiếu với mục tiêu.** So với năm kết quả cam kết trong đề cương:

1. *Tổng quan công cụ, môi trường thực nghiệm và bộ đáp án InsecureBankv2* — đạt một phần: Chương 1 khảo sát bảy công cụ, mục 3.3 mô tả môi trường lab và bộ đáp án (đã hiệu chỉnh bốn mục, Bảng 3.3); trong ma trận benchmark, JADX, apktool,
   MobSF và OWASP ZAP đã chạy thật, Burp Suite và Frida chưa chạy.
2. *Công cụ apiscan* — đạt: một lệnh từ tệp APK tới báo cáo HTML/JSON/SARIF có bằng chứng `tệp:dòng`, nhãn OWASP Mobile
   Top 10, độ tin cậy cho từng cảnh báo, bản đồ điểm cuối API và bề mặt tiếp nhận intent; nhãn OWASP API Security Top 10
   chỉ được gắn cho cảnh báo của lệnh quét động.
3. *Đánh giá định lượng* — đạt: recall trên bộ đáp án (6/6) và trên 111 lỗ hổng chưa dùng để chỉnh luật, precision qua
   mười một đợt holdout, đối chứng với MobSF và mobsfscan; kết quả cho thấy precision trên ứng dụng mới còn thấp.
4. *Bộ dữ liệu tái lập* — đạt: 695 nhãn có lý do trên InsecureBankv2 và 28 ứng dụng thật, kèm tiêu chí ghi trước.
5. *Quy trình sử dụng đề xuất* — đạt: sàng lọc tĩnh, rà soát theo tầng tin cậy, kiểm thử động khi có phép (mục 3.10).

Ba mục tiêu cụ thể nêu ở Lời nói đầu cũng đạt, với giới hạn đã nói: (1) công cụ đi từ tệp APK tới báo cáo bằng một
lệnh, và bản đồ điểm cuối giúp OWASP ZAP quét được 6/6 điểm cuối của máy chủ InsecureBankv2 thay vì 0/6, dù tính dùng được
mới được suy ra từ số cảnh báo, chưa đo với người kiểm thử; (2) không kỹ thuật lọc nào làm mất lỗ hổng của bộ đáp án,
nhưng ngoài bộ đáp án ba trong bảy kỹ thuật là đánh đổi có đo; (3) công cụ được so với MobSF trên cùng ứng dụng và cùng
định nghĩa nhãn, và được đo qua mười một đợt holdout với luật đóng băng.

**Về tổng quan, đặc tả và công cụ.** Chương 1 hệ thống hoá cơ chế giao tiếp API của ứng dụng Android, hai bộ tiêu chuẩn
OWASP, ba phương pháp kiểm tra và bảy công cụ tiêu biểu. Chương 2 đặc tả công cụ trước khi cài đặt: mười lăm yêu cầu chức
năng, tám yêu cầu phi chức năng, sáu ca sử dụng và đặc tả hình thức phần lõi, cùng bốn tính chất được kiểm bằng ca kiểm thử hồi quy. `apiscan` đi từ một tệp APK tới báo
cáo HTML, JSON và SARIF bằng một lệnh, với 20 luật gắn nhãn OWASP, bảy kỹ thuật giảm báo nhầm, độ tin cậy cho từng cảnh báo,
bản đồ endpoint và bề mặt tiếp nhận intent; công cụ chỉ đọc tệp APK, và lệnh quét động dẫn đường cho OWASP ZAP có cổng an
toàn chỉ cho phép quét máy chủ cục bộ hoặc có văn bản cho phép.

**Về kết quả đánh giá.** Kết quả trả lời bốn câu hỏi nghiên cứu (chi tiết ở mục 3.12):

- *Đúng đắn (RQ1):* 6/6 lỗ hổng tĩnh của InsecureBankv2 ở mọi phiên bản luật; ngoài bộ đáp án, recall trong phạm vi luật
  62,1% nhưng chỉ 26% lỗ hổng có luật tương ứng.
- *So với công cụ sẵn có (RQ2):* trên tập đã dùng để chỉnh luật, precision cao hơn MobSF 12,2 điểm % và ít cảnh báo hơn
  khoảng 3,6 lần, chênh lệch nhỏ hơn khi chỉ tính nhóm luật chung; apiscan và mobsfscan bổ sung cho nhau.
- *Cơ chế (RQ3):* lọc ở ngưỡng ≥ medium bỏ 69,3% số báo nhầm, mất 3/57 lỗ hổng thật trên nhãn gán tay nhưng 5/21 phát
  hiện đúng trên ứng dụng có lỗ hổng cố ý.
- *Độ bền (RQ4):* ở cùng ngưỡng ≥ medium, precision từ 39–63% trên tập phát triển giảm còn 15,5% trên ứng dụng mới, không
  thấy xu hướng tăng.
- *Tầng API:* bản đồ endpoint giúp ZAP quét được API, nhưng lỗi phân quyền vẫn phải kiểm chứng thủ công.

**Về giá trị thực tế.** Khi rà soát cảnh báo trên ứng dụng thật, đồ án ghi nhận hai lỗ hổng mức nghiêm trọng cao ở thành
phần exported không được bảo vệ (được ẩn danh và sẽ báo riêng cho nhà phát triển trước khi công khai), activity của thư viện cắt ảnh bị
exported, công cụ debug lọt vào bản phát hành và khoá API nhúng cứng. Từ đó, đồ án đề xuất quy trình ba bước: sàng lọc tự
động bằng `apiscan` ở ngưỡng ≥ medium; chuyên gia rà soát theo thứ tự tầng tin cậy; kiểm thử động để xác nhận, chỉ khi có
văn bản cho phép của chủ ứng dụng.

## Hạn chế

Các hạn chế được phân tích kèm số liệu ở mục 3.11; phần này chỉ tóm tắt.

- **Precision trên ứng dụng mới thấp** (2,8–40% theo đợt holdout): luật dựa trên mẫu gặp từ vựng mới ở mỗi miền ứng
  dụng, và precision đo trên ứng dụng đã dùng để chỉnh luật là con số lạc quan.
- **Một người gán nhãn**, chưa đo độ đồng thuận với người gán thứ hai (bộ phiếu và script tính kappa đã chuẩn bị sẵn; phép
  kiểm tra nhất quán với một mô hình ngôn ngữ gán nhãn mù cho kappa 0,608, không thay được người gán thứ hai); kết quả
  precision còn phụ thuộc quy ước gán nhãn, ví dụ precision tầng high đổi từ 80,6% xuống 9,7% khi coi cấu hình cleartext và cho phép sao lưu ở cấp toàn ứng dụng là hành vi có chủ đích.
- **Chưa đo với người dùng**: precision được dùng thay cho tính dùng được; thời gian rà soát và lợi ích của việc đọc theo
  tầng tin cậy chưa được đo với người kiểm thử thật.
- **Phạm vi luật hẹp**: SQL injection, kiểm tra chứng chỉ tự viết, cài đặt WebView ngoài JavaScript, lỗi logic giữa các
  thành phần (4/7 lỗ hổng đã công bố thuộc nhóm này), lỗ hổng phía máy chủ và lỗi "vắng mặt cơ chế" như thiếu certificate
  pinning đều nằm ngoài khả năng của công cụ.
- **Phân tích theo mẫu**: luồng dữ liệu chỉ trong một tệp; luật dựa vào tên biến nên cải tiến theo mẫu không khái quát;
  phạm vi mã không nhận ra mã bị R8 dời ra ngoài package (2/32 ứng dụng đã đo, nhưng che đúng mã nhạy cảm).
- **Dữ liệu**: chỉ ứng dụng mã nguồn mở và ứng dụng có lỗ hổng cố ý, chưa có ứng dụng thương mại; phần quét động mới chạy
  trên hai máy chủ chạy cục bộ (backend có chủ đích InsecureBankv2 và Jellyfin tự dựng), bản đồ endpoint từ APK chỉ phủ
  một phần nhỏ API máy chủ khi ứng dụng là WebView; Burp Suite và Frida chưa được chạy.

## Hướng phát triển

- Thay so khớp tên biến bằng phân tích luồng dữ liệu thật, xuyên lớp (nguồn nhạy cảm → lời gọi log, khoá → `SecretKeySpec`),
  và cho bộ suy phạm vi mã nhận ra mã bị R8 dời ra ngoài package; mỗi thay đổi đo lại bằng holdout và tập ứng dụng mới.
- Phân tích nội dung bước kiểm tra bên gọi của thành phần exported, thay cho việc chỉ xét sự có mặt của lời gọi kiểm tra.
- Kết hợp `apiscan` với một công cụ có phạm vi bổ sung như mobsfscan, vì hai công cụ gần như không trùng lỗ hổng phát hiện.
- Cho lệnh `dynamic` lấy mã định danh thật từ phản hồi của các endpoint liệt kê (danh sách mục, danh sách thư viện) rồi mới
  điền vào đường dẫn có tham số, và sinh ca kiểm thử phân quyền hai tài khoản từ bản đồ endpoint, vì đây là hai bước mà quét
  động trên Jellyfin cho thấy còn phải làm tay.
- Mở rộng bộ trích yêu cầu HTTP sang mã bị làm rối và URL ghép từ nhiều đoạn, thực hiện phần Burp Suite và Frida, và đưa
  kiểm thử động vào quy trình với ứng dụng có sự cho phép của chủ sở hữu.
- Mời người gán nhãn độc lập để đo độ đồng thuận, và mở rộng tập đánh giá sang các miền ứng dụng chưa có (ngân hàng, thương
  mại điện tử) với ứng dụng được phép phân tích.
