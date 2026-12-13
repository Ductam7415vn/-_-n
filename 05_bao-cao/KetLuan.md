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

**Đối chiếu với mục tiêu.** So với năm kết quả cam kết trong đề cương, bốn kết quả đạt: công cụ `apiscan` (một lệnh từ
tệp APK tới báo cáo HTML/JSON/SARIF có bằng chứng `tệp:dòng`, nhãn OWASP Mobile Top 10, độ tin cậy, bản đồ điểm cuối;
nhãn OWASP API Security Top 10 chỉ gắn cho cảnh báo quét động), đánh giá định lượng (recall 6/6 và trên 111 lỗ hổng,
precision qua mười một đợt holdout, đối chứng với MobSF và mobsfscan), bộ dữ liệu tái lập (695 nhãn có lý do kèm tiêu chí
ghi trước) và quy trình sử dụng (mục 3.10). Kết quả về tổng quan công cụ, môi trường và bộ đáp án đạt một phần: Chương 1
khảo sát bảy công cụ, mục 3.3 mô tả môi trường và bộ đáp án đã hiệu chỉnh bốn mục (Bảng 3.3), nhưng trong ma trận
benchmark Burp Suite và Frida chưa chạy. Ba mục tiêu của Lời nói đầu cũng đạt, với giới hạn: tính dùng được mới suy ra từ
số cảnh báo, chưa đo với người kiểm thử, và ngoài bộ đáp án ba trong bảy kỹ thuật lọc là đánh đổi có đo.

**Về tổng quan, đặc tả và công cụ.** Chương 1 hệ thống hoá cơ chế giao tiếp API của ứng dụng Android, hai bộ tiêu chuẩn
OWASP, ba phương pháp kiểm tra và bảy công cụ tiêu biểu. Chương 2 đặc tả công cụ trước khi cài đặt: mười lăm yêu cầu chức
năng, tám yêu cầu phi chức năng, sáu ca sử dụng, đặc tả hình thức phần lõi và bốn tính chất được kiểm bằng ca kiểm thử hồi
quy. `apiscan` có 20 luật gắn nhãn OWASP và bảy kỹ thuật giảm báo nhầm; công cụ chỉ đọc tệp APK, và lệnh quét động có cổng
an toàn chỉ cho phép quét máy chủ cục bộ hoặc có văn bản cho phép.

**Về kết quả đánh giá.** Kết quả trả lời bốn câu hỏi nghiên cứu (chi tiết ở mục 3.4–3.9):

- *Đúng đắn (RQ1):* 6/6 lỗ hổng tĩnh của InsecureBankv2 ở mọi phiên bản luật; ngoài bộ đáp án, recall trong phạm vi luật
  62,1% nhưng chỉ 26% lỗ hổng có luật tương ứng.
- *So với công cụ sẵn có (RQ2):* trên tập đã dùng để chỉnh luật, precision cao hơn MobSF 12,2 điểm % và ít cảnh báo hơn
  khoảng 3,6 lần, chênh lệch nhỏ hơn khi chỉ tính nhóm luật chung; apiscan và mobsfscan bổ sung cho nhau.
- *Cơ chế (RQ3):* lọc ở ngưỡng ≥ medium bỏ 69,3% số báo nhầm, mất 3/57 lỗ hổng thật trên nhãn gán tay nhưng 5/21 phát
  hiện đúng trên ứng dụng có lỗ hổng cố ý.
- *Độ bền (RQ4):* ở cùng ngưỡng ≥ medium, precision từ 39–63% trên tập phát triển giảm còn 15,5% trên ứng dụng mới, không
  thấy xu hướng tăng.
- *Tầng API:* bản đồ endpoint giúp ZAP quét được API, nhưng lỗi phân quyền vẫn phải kiểm chứng thủ công.

**Về giá trị thực tế.** Khi rà soát cảnh báo trên ứng dụng thật, đồ án ghi nhận hai lỗ hổng mức cao ở thành phần
exported không được bảo vệ (ẩn danh, sẽ báo riêng cho nhà phát triển), activity cắt ảnh bị exported, công cụ debug lọt vào
bản phát hành và khoá API nhúng cứng; từ đó đề xuất quy trình ba bước ở mục 3.10.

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

- Thay so khớp tên biến bằng phân tích luồng dữ liệu xuyên lớp, cho bộ suy phạm vi nhận ra mã bị R8 dời ra ngoài package,
  và phân tích nội dung bước kiểm tra bên gọi của thành phần exported; mỗi thay đổi đo lại bằng holdout.
- Kết hợp `apiscan` với một công cụ có phạm vi bổ sung như mobsfscan, vì hai công cụ gần như không trùng lỗ hổng phát hiện.
- Cho lệnh `dynamic` lấy mã định danh thật từ phản hồi của các endpoint liệt kê và sinh ca kiểm thử phân quyền hai tài
  khoản từ bản đồ endpoint — hai bước mà thực nghiệm trên Jellyfin còn phải làm tay; thực hiện phần Burp Suite và Frida.
- Mời người gán nhãn độc lập để đo độ đồng thuận, và mở rộng tập đánh giá sang ngân hàng, thương mại điện tử với ứng dụng
  được phép phân tích.
