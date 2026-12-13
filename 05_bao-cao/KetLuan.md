# KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN

## Kết quả đạt được

Đồ án bắt đầu từ việc khảo sát các công cụ tự động phát hiện lỗ hổng bảo mật API của ứng dụng Android, và kết thúc với
một công cụ phân tích tĩnh có đầu ra dùng được cùng một phương pháp đánh giá công cụ trung thực.

**Đóng góp chính.** Đồ án có ba đóng góp:
1. Công cụ `apiscan`: phân tích tĩnh tệp APK bằng một lệnh, giảm báo nhầm theo ngữ cảnh, chấm độ tin cậy cho từng cảnh
   báo, xuất bản đồ endpoint và dùng bản đồ này để dẫn đường cho quét động.
2. Một giao thức đánh giá và bộ dữ liệu để tái lập: mười một đợt holdout với luật đóng băng, các thực nghiệm có tiêu chí
   ghi trước (Phụ lục F), cùng 695 nhãn có lý do trên InsecureBankv2 và 28 ứng dụng thật.
3. Một kết quả âm được đo cẩn thận: ở cùng ngưỡng ≥ medium, precision đo trên ứng dụng đã dùng để chỉnh luật (39–63%)
   không phản ánh precision trên ứng dụng mới (gộp 15,5% ở các đợt 6–11; theo đợt, không thấy xu hướng tăng), và cải tiến luật theo các ca bỏ sót không
   đứng vững trên dữ liệu mới.

**Đối chiếu với mục tiêu.** So với năm kết quả cam kết trong đề cương:
1. *Tổng quan công cụ, môi trường thực nghiệm và bộ đáp án InsecureBankv2* — đạt một phần: Chương 1 và Phụ lục E khảo sát
   bảy công cụ, dựng môi trường lab và bộ đáp án (đã hiệu chỉnh bốn mục, Bảng 3.3); trong ma trận benchmark, JADX, apktool,
   MobSF và OWASP ZAP đã chạy thật, Burp Suite và Frida chưa chạy.
2. *Công cụ apiscan* — đạt: một lệnh từ tệp APK tới báo cáo HTML/JSON/SARIF có bằng chứng `tệp:dòng`, nhãn OWASP Mobile
   Top 10, độ tin cậy cho từng cảnh báo, bản đồ điểm cuối API và bề mặt tiếp nhận intent; nhãn OWASP API Security Top 10
   chỉ được gắn cho cảnh báo của lệnh quét động.
3. *Đánh giá định lượng* — đạt: recall trên bộ đáp án (6/6) và trên 111 lỗ hổng chưa dùng để chỉnh luật, precision qua
   mười một đợt holdout, đối chứng với MobSF và mobsfscan; kết quả cho thấy precision trên ứng dụng mới còn thấp.
4. *Bộ dữ liệu tái lập* — đạt: 695 nhãn có lý do trên InsecureBankv2 và 28 ứng dụng thật, kèm tiêu chí ghi trước.
5. *Quy trình sử dụng đề xuất* — đạt: sàng lọc tĩnh, rà soát theo tầng tin cậy, kiểm thử động khi có phép (mục 3.10).

Ba mục tiêu cụ thể nêu ở Lời nói đầu cũng đạt, với giới hạn đã nói: bản đồ điểm cuối giúp OWASP ZAP quét được 6/6 điểm
cuối của backend InsecureBankv2 thay vì 0/6; không kỹ thuật lọc nào làm mất lỗ hổng của bộ đáp án, nhưng ngoài bộ đáp án ba
trong bảy kỹ thuật là đánh đổi có đo; tính dùng được mới được suy ra từ số cảnh báo, chưa đo với người kiểm thử.

**Về tổng quan và đặc tả.** Chương 1 hệ thống hoá cơ chế giao tiếp API của ứng dụng Android, hai bộ tiêu chuẩn OWASP
Mobile Top 10 (2024) và API Security Top 10 (2023), ba phương pháp kiểm tra bảo mật và bảy công cụ tự động tiêu biểu.
Chương 2 đặc tả công cụ trước khi cài đặt: mười lăm yêu cầu chức năng, tám yêu cầu phi chức năng, sáu use case và đặc tả
hình thức phần lõi phân tích, cùng bốn tính chất được kiểm trên mã cài đặt bằng ca kiểm thử hồi quy. Khi đối chiếu bộ đáp
án InsecureBankv2 với mã nguồn thật, đồ án phát hiện bốn mục mô tả sai (trong đó V05 là AES/CBC với khoá cứng và IV tĩnh,
không phải DES) và hiệu chỉnh trước khi dùng để chấm công cụ.

**Về công cụ.** `apiscan` đi từ một tệp APK tới báo cáo HTML, JSON và SARIF bằng một lệnh: tự giải nén, tự suy phạm vi mã
của ứng dụng, áp dụng 20 luật gắn nhãn OWASP với bảy kỹ thuật giảm báo nhầm theo ngữ cảnh, kèm bằng chứng `tệp:dòng`, mức
nghiêm trọng, độ tin cậy, bản đồ endpoint và danh sách bề mặt tiếp nhận intent, với phần phân tích mất khoảng một giây
mỗi ứng dụng (cả quy trình kể cả giải nén mất 14 giây trên InsecureBankv2). Công cụ chỉ đọc tệp APK. Các lệnh phụ trợ gồm quét hàng loạt, cấu hình YAML và danh sách bỏ qua, và quét động
dẫn đường cho OWASP ZAP bằng bản đồ endpoint cùng tham số tự trích từ mã, có cổng an toàn chỉ cho phép quét máy chủ cục bộ
hoặc có văn bản cho phép.

**Về kết quả đánh giá.** Kết quả trả lời bốn câu hỏi nghiên cứu (mục 3.12):
- *Đúng đắn (RQ1).* Công cụ giữ đủ 6/6 lỗ hổng tĩnh của InsecureBankv2 ở mọi phiên bản luật, trong khi MobSF mặc định chỉ
  báo 2/6. Ngoài bộ đáp án, recall trong phạm vi luật là 62,1% (18/29), nhưng chỉ 26% lỗ hổng được công bố có luật tương
  ứng; trên 7 lỗ hổng đã công bố còn tồn tại trong bản được đo, công cụ đúng cơ chế 3/7 và chỉ trỏ tới thành phần cho 4/7.
- *So với công cụ sẵn có (RQ2).* Trên 19 ứng dụng thật, cũng là tập đã dùng để chỉnh luật của `apiscan`, precision cao hơn MobSF 12,2 điểm % (khoảng tin cậy 95% +5,0 …
  +28,3) với số cảnh báo phải đọc ít hơn khoảng 3,6 lần; chỉ tính các nhóm luật hai công cụ cùng có, chênh lệch nhỏ hơn
  (18,3% so với 7,5%, hai khoảng tin cậy chạm nhau). So với mobsfscan, `apiscan` phát hiện ít hơn (18 so với 23 trên
  111 lỗ hổng) nhưng hai công cụ chỉ trùng 5 lỗ hổng, và trên bản đã sửa của Ghera, `apiscan` còn cảnh báo ở 1/7
  benchmark so với 10/13 của mobsfscan.
- *Cơ chế (RQ3).* Lọc ở ngưỡng ≥ medium bỏ 69,3% số báo nhầm, mất 3/57 lỗ hổng thật trên nhãn gán tay nhưng 5/21 phát
  hiện đúng trên ứng dụng có lỗ hổng cố ý; trong các cảnh báo được gán nhãn, tầng low gần như không chứa lỗ hổng thật. Bốn trong bảy kỹ thuật giảm báo nhầm không làm mất lỗ hổng đã biết nào.
- *Độ bền (RQ4).* Precision đo trên tập phát triển (39–63% ở ngưỡng ≥ medium) không giữ được trên ứng dụng mới: trên
  holdout, precision là 2,8–40% theo đợt với mọi cảnh báo và gộp 15,5% ở ngưỡng ≥ medium (đợt 6–11), không thấy xu hướng
  tăng; hai lần cải tiến luật theo ca bỏ sót không thêm lỗ hổng nào trên dữ liệu mới.
- *Tầng API.* Bản đồ endpoint tĩnh là điều kiện để ZAP quét được API của InsecureBankv2, nhưng lỗi phân quyền và lỗi luồng
  xác thực vẫn phải kiểm chứng thủ công. Trên máy chủ thật Jellyfin, bản đồ tăng số đường dẫn API được quét từ 4 lên 17
  nhưng gần như không tăng phản hồi hợp lệ vì thiếu mã định danh thật; hai lỗ hổng phân quyền (đã biết công khai) chỉ lộ ra
  khi kiểm thử thủ công bằng hai tài khoản.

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
