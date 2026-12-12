# KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN

## Kết quả đạt được

Đồ án bắt đầu từ việc khảo sát các công cụ tự động phát hiện lỗ hổng bảo mật API của ứng dụng Android, và kết thúc với
một công cụ phân tích tĩnh có đầu ra dùng được cùng một phương pháp đánh giá công cụ trung thực.

**Đóng góp chính.** Đồ án có ba đóng góp:
1. Công cụ `apiscan`: phân tích tĩnh tệp APK bằng một lệnh, giảm báo nhầm theo ngữ cảnh, chấm độ tin cậy cho từng cảnh
   báo, xuất bản đồ endpoint và dùng bản đồ này để dẫn đường cho quét động.
2. Một giao thức đánh giá và bộ dữ liệu để tái lập: mười một đợt holdout với luật đóng băng, các thực nghiệm có tiêu chí
   ghi trước (Phụ lục F), cùng 695 nhãn có lý do trên InsecureBankv2 và 28 ứng dụng thật.
3. Một kết quả âm được đo cẩn thận: precision đo trên ứng dụng đã dùng để chỉnh luật (39–63% ở ngưỡng ≥ medium) không phản
   ánh precision trên ứng dụng mới (2,8–40% theo đợt, không có xu hướng tăng), và cải tiến luật theo các ca bỏ sót không
   đứng vững trên dữ liệu mới.

**Về tổng quan và đặc tả.** Chương 1 hệ thống hoá cơ chế giao tiếp API của ứng dụng Android, hai bộ tiêu chuẩn OWASP
Mobile Top 10 (2024) và API Security Top 10 (2023), ba phương pháp kiểm tra bảo mật và bảy công cụ tự động tiêu biểu.
Chương 2 đặc tả công cụ trước khi cài đặt: mười lăm yêu cầu chức năng, tám yêu cầu phi chức năng, sáu use case và đặc tả
hình thức phần lõi phân tích, cùng bốn tính chất được kiểm trên mã cài đặt bằng ca kiểm thử hồi quy. Khi đối chiếu bộ đáp
án InsecureBankv2 với mã nguồn thật, đồ án phát hiện bốn mục mô tả sai (trong đó V05 là AES/CBC với khoá cứng và IV tĩnh,
không phải DES) và hiệu chỉnh trước khi dùng để chấm công cụ.

**Về công cụ.** `apiscan` đi từ một tệp APK tới báo cáo HTML, JSON và SARIF bằng một lệnh: tự giải nén, tự suy phạm vi mã
của ứng dụng, áp dụng 20 luật gắn nhãn OWASP với bảy kỹ thuật giảm báo nhầm theo ngữ cảnh, kèm bằng chứng `tệp:dòng`, mức
nghiêm trọng, độ tin cậy, bản đồ endpoint và danh sách bề mặt tiếp nhận intent, trong khoảng một giây phân tích cho mỗi
ứng dụng. Công cụ chỉ đọc tệp APK. Các lệnh phụ trợ gồm quét hàng loạt, cấu hình YAML và danh sách bỏ qua, và quét động
dẫn đường cho OWASP ZAP bằng bản đồ endpoint cùng tham số tự trích từ mã, có cổng an toàn chỉ cho phép quét máy chủ cục bộ
hoặc có văn bản cho phép.

**Về kết quả đánh giá.** Kết quả gom thành ba thông điệp (mục 3.9):
- *Công cụ dùng được và các kỹ thuật lọc có tác dụng đo được.* Trên 111 lỗ hổng đã biết chưa dùng để chỉnh luật, recall
  trong phạm vi luật của `apiscan` (62,1%) tương đương mobsfscan (65,7%), nhưng trên bản đã sửa của Ghera, `apiscan` còn
  cảnh báo ở 1/7 benchmark so với 10/13 của mobsfscan. Bốn trong bảy kỹ thuật giảm báo nhầm chặn được báo nhầm mà không
  làm mất lỗ hổng đã biết nào. Trên 19 ứng dụng đã dùng để chỉnh luật, precision cao hơn MobSF 5,0–28,3 điểm % với số
  cảnh báo ít hơn khoảng 3,6 lần, và lọc ở ngưỡng ≥ medium bỏ 69,3% số báo nhầm mà chỉ mất 3/57 lỗ hổng thật.
- *Precision trên ứng dụng mới thấp.* Trên holdout, precision là 2,8–40% theo đợt với mọi cảnh báo và 3,8–30,8% ở ngưỡng
  ≥ medium (đợt 6–11, gộp 15,5%). Mục tiêu ≥ 50% không đạt; hai lần cải tiến luật đều không thêm lỗ hổng nào trên dữ liệu
  mới.
- *Phạm vi phân tích tĩnh dựa trên luật là giới hạn chính.* Recall 6/6 trên InsecureBankv2 không lặp lại trên ứng dụng mới;
  chỉ 26% lỗ hổng được công bố có luật tương ứng, và hai công cụ gộp lại phát hiện 32%. Ở tầng API, bản đồ endpoint tĩnh là
  điều kiện để ZAP quét được API của InsecureBankv2, nhưng lỗi phân quyền và lỗi luồng xác thực vẫn phải kiểm chứng thủ công.
  Trên máy chủ thật Jellyfin, bản đồ tăng số đường dẫn API được quét từ 4 lên 17 nhưng gần như không tăng phản hồi hợp lệ
  vì thiếu mã định danh thật; hai lỗ hổng phân quyền (đã biết công khai) chỉ lộ ra khi kiểm thử thủ công bằng hai tài khoản.

**Về giá trị thực tế.** Khi rà soát cảnh báo trên ứng dụng thật, đồ án ghi nhận hai lỗ hổng mức nghiêm trọng cao ở thành
phần exported không được bảo vệ (đang được công bố có trách nhiệm cho nhà phát triển), activity của thư viện cắt ảnh bị
exported, công cụ debug lọt vào bản phát hành và khoá API nhúng cứng. Từ đó, đồ án đề xuất quy trình ba bước: sàng lọc tự
động bằng `apiscan` ở ngưỡng ≥ medium; chuyên gia rà soát theo thứ tự tầng tin cậy; kiểm thử động để xác nhận, chỉ khi có
văn bản cho phép của chủ ứng dụng.

## Hạn chế

Các hạn chế được phân tích kèm số liệu ở mục 3.8; phần này chỉ tóm tắt.

- **Một người gán nhãn**, chưa đo độ đồng thuận với người gán thứ hai (bộ phiếu và script tính kappa đã chuẩn bị sẵn; đồng
  thuận với một mô hình ngôn ngữ gán nhãn mù là kappa 0,608, chỉ dùng làm mốc tạm thời); kết quả
  precision còn phụ thuộc quy ước gán nhãn, ví dụ precision tầng high đổi từ 80,6% xuống 9,7% khi coi cấu hình cleartext
  ở cấp toàn ứng dụng là hành vi có chủ đích.
- **Chưa đo với người dùng**: precision được dùng thay cho tính dùng được; thời gian rà soát và lợi ích của việc đọc theo
  tầng tin cậy chưa được đo với người kiểm thử thật.
- **Phạm vi luật hẹp**: SQL injection, kiểm tra chứng chỉ tự viết, cài đặt WebView ngoài JavaScript, lỗi logic giữa các
  thành phần (4/7 lỗ hổng đã công bố thuộc nhóm này), lỗ hổng phía máy chủ và lỗi "vắng mặt cơ chế" như thiếu certificate
  pinning đều nằm ngoài khả năng của công cụ.
- **Phân tích theo mẫu**: luồng dữ liệu chỉ trong một tệp; luật dựa vào tên biến nên cải tiến theo mẫu không khái quát;
  phạm vi mã không nhận ra mã bị R8 dời ra ngoài package (2/32 ứng dụng đã đo, nhưng che đúng mã nhạy cảm).
- **Dữ liệu**: chỉ ứng dụng mã nguồn mở và ứng dụng có lỗ hổng cố ý, chưa có ứng dụng thương mại; phần quét động mới chạy
  trên hai máy chủ chạy cục bộ (backend có chủ đích InsecureBankv2 và Jellyfin tự dựng), bản đồ endpoint từ APK chỉ phủ
  một phần nhỏ API máy chủ khi ứng dụng là WebView; phần Burp Suite và Frida của ma trận ở Phụ lục E chưa được chạy.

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
