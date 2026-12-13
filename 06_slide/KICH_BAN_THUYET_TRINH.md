# Kịch bản thuyết trình bảo vệ đồ án

Đi kèm `BaoVe_apiscan_NguyenDucTam.pptx` (28 slide). Lời nói của từng slide nằm trong khối trích dẫn (`>`). `tao_slide.js`
chép các khối này vào ghi chú người nói của PPTX: mở Presenter View là thấy lời nói của slide đang chiếu.

Số liệu khớp `05_bao-cao/Chuong3.md` và `KetLuan.md`. Câu hỏi dễ gặp trỏ tới số câu trong `HOI_DAP.md`.

## Thời lượng

| Phần | Slide | Thời gian |
|---|---|---|
| Mở đầu, đặt vấn đề, đóng góp | 1–5 | 3 phút |
| Chương 1 | 6–10 | 3 phút |
| Chương 2 | 11–13 | 2 phút |
| Chương 3: cài đặt, phương pháp | 14–18 | 4 phút |
| Chương 3: kết quả | 19–25 | 7 phút |
| Kết luận | 26–28 | 2 phút |
| **Tổng** | | **khoảng 21 phút** |
| Demo (nếu hội đồng cho) | sau slide 17 | 3 phút |

**Nếu chỉ được 15 phút:** nói lướt slide 7, 9, 13 (mỗi slide một câu), bỏ chi tiết bảy kỹ thuật ở slide 16 (chỉ đọc câu
ràng buộc và ablation), ở slide 24 chỉ nói câu cuối (hai lỗ hổng phân quyền ZAP không thấy), không demo. Không cắt slide 19–22: đó là phần hội đồng chấm.

**Nguyên tắc khi nói:**
- Mỗi slide một thông điệp, nói câu thông điệp trước rồi mới giải thích số.
- Chỉ tay vào con số khi đọc nó. Không đọc nguyên văn chữ trên slide.
- Số holdout (ứng dụng mới) luôn nói trước số tập phát triển.
- Nói "precision" là "tỉ lệ cảnh báo đúng" ở lần đầu, sau đó dùng "precision".

---

## Slide 1 — Bìa (20 giây)

> Em chào các thầy cô trong hội đồng. Em là Nguyễn Đức Tâm, lớp AT19A. Em xin trình bày đồ án tốt nghiệp với đề tài
> "Nghiên cứu công cụ tự động phát hiện lỗ hổng bảo mật API của ứng dụng Android", dưới sự hướng dẫn của thầy ThS. Trần
> Quang Kỳ.

## Slide 2 — Nội dung (15 giây)

> Bài trình bày gồm năm phần: đặt vấn đề, ba chương theo cấu trúc luận văn — tổng quan, phân tích thiết kế, cài đặt và
> đánh giá — và cuối cùng là kết luận.

## Slide 3 — Đặt vấn đề: bối cảnh (50 giây)

> Ứng dụng Android giao tiếp với máy chủ qua API, và phần lớn dấu vết của lỗ hổng ở lớp này nằm sẵn trong tệp APK: khoá
> viết cứng, URL http, cấu hình mạng, thành phần exported, cùng danh sách endpoint và tham số của từng yêu cầu.
>
> Người kiểm thử có sẵn công cụ, nhưng chúng đứng ở hai đầu. Một đầu là JADX, apktool: cho ra mã nguồn nhưng không chỉ ra
> lỗi nào. Đầu kia là ZAP, Burp: quét được máy chủ nhưng không biết ứng dụng gọi những API nào. Phần ở giữa — đọc mã để chỉ
> ra chỗ cần xem, biết cảnh báo nào đáng tin, và đưa danh sách API cho công cụ quét động — vẫn làm tay.
>
> Đồ án ban đầu định hướng so sánh bảy công cụ. Khi em chạy thử một bộ luật tĩnh đơn giản cho phần ở giữa, nó bắt đúng lỗi
> của ứng dụng cố ý có lỗi nhưng trên ứng dụng thật phần lớn cảnh báo là nhầm. Em đổi trọng tâm sang xây công cụ, thầy
> hướng dẫn đồng ý.

Chuyển tiếp: chỉ vào ô cuối "Hướng đồ án".

## Slide 4 — Đặt vấn đề: hai đầu chưa nối với nhau (60 giây)

> Em đo khoảng trống này trên InsecureBankv2, ứng dụng ngân hàng cố ý có lỗi.
>
> Ở đầu dịch ngược: JADX làm lộ bằng chứng cho 6 trên 12 lỗ hổng — khoá AES cứng, IV tĩnh, cửa hậu devlogin, log lộ mật
> khẩu đều nằm trong mã. Nhưng JADX không chỉ ra lỗi nào; người kiểm thử phải tự đọc từng tệp mới thấy.
>
> Ở đầu quét động: chỉ đưa cho OWASP ZAP địa chỉ máy chủ thì ZAP không quét được endpoint API nào, 0 trên 6, vì backend không
> có trang liên kết để lần theo. Trên máy chủ thật Jellyfin, ZAP cũng chỉ chạm 4 endpoint công khai.
>
> Vậy dấu vết có sẵn trong APK nhưng không tự đến được tay người kiểm thử hay công cụ quét động. Mục tiêu của apiscan là lấp
> phần ở giữa: một lệnh từ APK ra cảnh báo gắn nhãn OWASP có độ tin cậy, và bản đồ API dẫn đường cho ZAP; không làm mất lỗ
> hổng của bộ đáp án; và đánh giá trung thực trên ứng dụng mới. So sánh với các công cụ quét tĩnh có sẵn như MobSF em trình
> bày ở slide 20.

Câu hỏi dễ gặp: vì sao không chỉ dùng MobSF — xem HOI_DAP 6 và 9.

## Slide 5 — Đóng góp chính (50 giây)

> Đồ án có ba đóng góp.
>
> Thứ nhất là công cụ apiscan: một lệnh từ tệp APK ra báo cáo gắn nhãn OWASP, bản đồ endpoint và độ tin cậy cho từng cảnh
> báo, với bảy kỹ thuật giảm báo nhầm.
>
> Thứ hai là giao thức đánh giá: mười một đợt holdout, luật được đóng băng và tiêu chí được ghi trước khi gặp ứng dụng mới,
> cùng 695 nhãn đúng sai có ghi lý do.
>
> Thứ ba là một kết quả âm được đo cẩn thận: precision đo trên ứng dụng đã dùng để chỉnh luật không phản ánh precision trên
> ứng dụng mới.
>
> Em cũng xin nói rõ ngay từ đầu: ở tầng API, công cụ đóng vai trò dẫn đường cho công cụ quét động, không tự phát hiện lỗi
> phía máy chủ.

Nhấn mạnh câu cuối: trả lời trước câu hỏi "chữ API trong tên đề tài" (HOI_DAP 13).

## Slide 6 — 1.1. Bề mặt tấn công ba tầng (40 giây)

> Chương 1 trình bày cơ sở lý thuyết. Bề mặt tấn công API của ứng dụng Android chia thành ba tầng.
>
> Tầng một là ứng dụng trên thiết bị: APK dịch ngược được, nên khoá và bí mật nhúng trong mã đều có thể bị lấy ra. Tầng hai
> là kênh truyền. Tầng ba là điểm cuối API trên máy chủ — nguy hiểm nhất, nhưng không để lại dấu vết trong APK.
>
> Hệ quả: tầng một và một phần tầng hai phát hiện được bằng phân tích tĩnh; tầng ba chỉ phát hiện được bằng kiểm thử động.

## Slide 7 — 1.2. Hai bộ chuẩn OWASP (30 giây)

> Hai bộ chuẩn OWASP nhìn cùng một hệ thống từ hai phía. Mobile Top 10 nhìn từ phía ứng dụng, API Security Top 10 nhìn từ
> phía máy chủ. Bộ luật tĩnh của apiscan nhắm sáu nhóm M1, M4, M5, M8, M9, M10; nhãn API Security chỉ gắn cho kết quả của
> lệnh quét động.

## Slide 8 — 1.3. Ba phương pháp kiểm tra (40 giây)

> Bảng này so sánh ba phương pháp: phân tích tĩnh, kiểm thử động qua máy chủ uỷ nhiệm và can thiệp thời gian chạy. Cột phân
> tích tĩnh mạnh ở các lỗ hổng phía ứng dụng — khoá nhúng, cấu hình sai, mật mã yếu — nhưng không phát hiện được lỗi phân
> quyền phía máy chủ.
>
> Không phương pháp nào phủ hết. Hướng của đồ án là phân tích tĩnh trước, vừa để khoanh vùng lỗ hổng vừa để lập bản đồ
> endpoint, rồi dùng bản đồ đó dẫn đường cho kiểm thử động.

## Slide 9 — 1.4. Các công cụ (30 giây)

> Em khảo sát bảy công cụ tiêu biểu theo bốn nhóm. Khi đo thật trên InsecureBankv2: JADX làm lộ bằng chứng cho 6 trên 12
> lỗ hổng, apktool 2 trên 12, nhưng hai công cụ này chỉ dịch ngược, người kiểm thử phải tự đọc mã. MobSF ở cấu hình mặc
> định chỉ báo được 2 trên 6 lỗ hổng tĩnh. apiscan tự động hoá chính bước "tìm" trên đầu ra của JADX và apktool.

## Slide 10 — 1.5. Khoảng trống nghiên cứu (50 giây)

> Từ tổng quan, em xác định ba khoảng trống.
>
> Một: độ chính xác trên ứng dụng thật. Các nghiên cứu đo trên tập chuẩn có lỗ hổng biết trước; số cảnh báo sai trên ứng
> dụng chưa dùng để chỉnh luật ít được báo cáo. Ngay cả trên tập chuẩn Ghera, Ranganath và Mitra ghi nhận gộp 14 công cụ cũng
> chỉ phát hiện 30 trên 42 lỗ hổng.
>
> Hai: dùng phân tích tĩnh cho tầng API đã có tiền lệ — Extractocol dựng lại yêu cầu HTTP từ APK, WARDroid đối chiếu kiểm tra
> đầu vào của ứng dụng với máy chủ. Nhưng chưa có phép đo cho biết bản đồ endpoint trích từ mã giúp một công cụ quét động sẵn
> có như ZAP chạm tới được bao nhiêu API.
>
> Ba: các công cụ xếp cảnh báo theo mức nghiêm trọng; CodeQL có gắn precision nhưng cho cả luật, không cho từng cảnh báo.
>
> Ba khoảng trống này định hướng yêu cầu của công cụ ở Chương 2.

## Slide 11 — 2.1–2.2. Yêu cầu và ca sử dụng (40 giây)

> Chương 2 phân tích và thiết kế công cụ. Em xác định 15 yêu cầu chức năng, 8 yêu cầu phi chức năng và 6 ca sử dụng, với ba
> tác nhân: người kiểm thử, lập trình viên và hệ thống CI.
>
> Ràng buộc quan trọng nhất là NFR-01, chỉ đọc: công cụ không cài, không chạy ứng dụng và không gửi yêu cầu tới máy chủ của
> bên thứ ba. Nhờ vậy công cụ được dùng hợp pháp trên ứng dụng của người khác ở dạng phân tích tĩnh.

## Slide 12 — 2.3. Đặc tả hình thức (50 giây)

> Trước khi cài đặt, em đặc tả hình thức phần lõi phân tích. Cảnh báo là một bộ bảy có ràng buộc, luôn kèm bằng chứng tệp
> và dòng. Phạm vi mã là hàm của Manifest, để tách mã ứng dụng khỏi thư viện. Mỗi luật là mẫu cú pháp kết hợp điều kiện ngữ
> cảnh. Hàm độ tin cậy có hai tầng, cho ra high, medium hoặc low.
>
> Từ đặc tả, em rút ra bốn tính chất và kiểm từng tính chất bằng ca kiểm thử, chứ không chứng minh hình thức trên mã. Tính chất P3 có hệ quả thực tế: lọc ngữ cảnh
> luôn thu hẹp tập cảnh báo, nên mỗi lần sửa luật phải kiểm lại recall — tức tỉ lệ lỗ hổng bắt được.

## Slide 13 — 2.4. Kiến trúc thành phần (30 giây)

> Kiến trúc gồm giao diện dòng lệnh apiscan.py với bốn lệnh scan, batch, baseline, dynamic; mô-đun static_scan chứa bộ luật
> và phân tích; mô-đun quét động dẫn đường cho OWASP ZAP; mô-đun cấu hình YAML; và giao diện web cục bộ cùng ứng dụng macOS.
> apktool và JADX là công cụ bên ngoài dùng để giải nén và dịch ngược.

## Slide 14 — 3.1. Bốn câu hỏi nghiên cứu (35 giây)

> Chương 3 cài đặt và đánh giá công cụ theo bốn câu hỏi nghiên cứu. Em không đặt trước một ngưỡng precision; mục đích là
> biết công cụ thực sự đứng ở đâu.
>
> RQ1, đúng đắn: công cụ phát hiện được bao nhiêu lỗ hổng đã biết. RQ2: so với công cụ đang được dùng thì khác thế nào. RQ3:
> điểm tin cậy và các kỹ thuật lọc bớt được bao nhiêu báo nhầm, và mất bao nhiêu lỗ hổng. RQ4: precision đo trên tập dùng để
> chỉnh luật có giữ được trên ứng dụng mới không.

## Slide 15 — 3.2. Luồng xử lý và bộ luật (45 giây)

> Người dùng chỉ chạy một lệnh. Công cụ tính SHA-256 của APK, giải nén bằng apktool, dịch ngược bằng JADX, tự suy ra phạm vi
> mã của ứng dụng, chạy ba nhóm luật, trích bản đồ endpoint, chấm độ tin cậy rồi xuất báo cáo. Thời gian phân tích trung vị
> là 0,82 giây mỗi ứng dụng.
>
> Bộ luật có 20 luật, mỗi luật gắn một nhóm OWASP Mobile Top 10 năm 2024, như hàng dưới cùng.

## Slide 16 — 3.2.3, 3.6.2. Bảy kỹ thuật giảm báo nhầm và ablation (70 giây)

> Đây là phần cốt lõi của công cụ. Bên trái là bảy kỹ thuật giảm báo nhầm; mỗi kỹ thuật xuất phát từ một lớp báo nhầm em
> quan sát được trên ứng dụng thật. Ví dụ kỹ thuật 1: chuỗi http chỉ là lỗ hổng khi được dùng làm địa chỉ kết nối, nên
> namespace và mã chuẩn hoá scheme bị bỏ qua — trên Conversations, kỹ thuật này loại 42 trên 42 báo nhầm. Kỹ thuật 5 phân
> biệt tên khoá như KEY_TITLE với bí mật thật.
>
> Ràng buộc chung: không kỹ thuật nào được làm mất lỗ hổng tĩnh nào của InsecureBankv2.
>
> Hình bên phải là phép đo ablation: tắt từng kỹ thuật và đếm số cảnh báo tăng thêm trên 28 ứng dụng thật. Bốn kỹ thuật màu
> xanh chặn báo nhầm mà không mất lỗ hổng đã biết nào; riêng phân biệt tên khoá và bí mật chặn 1.034 cảnh báo. Ba kỹ thuật màu
> cam là đánh đổi: mỗi kỹ thuật làm mất một lỗ hổng đã biết ngoài InsecureBankv2 để bớt từ 42 đến 218 cảnh báo, và mọi cảnh báo đã có
> nhãn trong số đó đều là báo nhầm. Em giữ cả ba vì báo cáo ít nhiễu
> hơn, và ghi rõ sự đánh đổi này trong luận văn.

Nếu thiếu thời gian: chỉ nói câu ràng buộc và đoạn ablation.

## Slide 17 — 3.2.5–3.2.6. Điểm tin cậy và đầu ra (45 giây)

> Công cụ tách hai khái niệm. Mức nghiêm trọng là hậu quả nếu cảnh báo đúng. Độ tin cậy là khả năng cảnh báo đó đúng. Một
> cảnh báo có thể nghiêm trọng nhưng ít chắc chắn, và người kiểm thử cần biết điều đó để đọc cảnh báo nào trước.
>
> Đầu ra gồm HTML, JSON và SARIF để đưa vào GitHub Code Scanning. Tham số fail-on biến công cụ thành một bước kiểm tra trong
> CI: trên InsecureBankv2, fail-on high chặn bản build vì còn 8 cảnh báo tin cậy high.
>
> Khác với CodeQL hay Semgrep, vốn gắn độ chính xác hoặc độ tin cậy cho cả một luật, apiscan chấm độ tin cậy cho từng cảnh
> báo theo tín hiệu ngữ cảnh của chính cảnh báo đó, nên hai cảnh báo của cùng một luật có thể ở hai tầng khác nhau.

Demo (nếu được): chạy theo `06_slide/demo/DEMO.md`, bước 1–4, khoảng 3 phút. Chạy `demo.sh` một lần trước giờ bảo vệ để
có cache.

## Slide 18 — 3.3. Phương pháp đánh giá (50 giây)

> Để đánh giá trung thực, em dùng bốn nguồn dữ liệu: 695 nhãn đúng sai có ghi lý do, 19 ứng dụng thật trong tập phát triển,
> mười một đợt holdout trên 28 ứng dụng mới, và 111 lỗ hổng đã biết của AndroGoat, OVAA và Ghera để đo recall.
>
> Giao thức holdout như hàng giữa: đóng băng luật, quét ứng dụng mới, gán nhãn, tính precision, rồi mới được sửa luật cho
> đợt sau. Số liệu của mỗi đợt vì vậy là số đo trên ứng dụng công cụ chưa từng gặp.
>
> Bộ đáp án InsecureBankv2 cũng được hiệu chỉnh trước khi dùng: ví dụ V05 ghi là DES nhưng mã thật là AES/CBC với khoá cứng
> và IV tĩnh.
>
> Em xin nói trước một hạn chế: nhãn do chính em, tác giả công cụ, gán. Mỗi nhãn có ghi lý do, quy ước gán được công bố, và
> bộ phiếu 80 mục cùng script tính kappa đã sẵn sàng cho người gán thứ hai.

## Slide 19 — 3.4, 3.7. RQ1: Recall trên lỗ hổng đã biết (60 giây)

> Kết quả cho RQ1. Trên InsecureBankv2 — dữ liệu đã dùng khi phát triển luật, nên đây là phép kiểm chứng đúng đắn — công cụ
> giữ đủ 6 trên 6 lỗ hổng tĩnh ở mọi phiên bản luật, kể cả khi lọc ở ngưỡng medium; MobSF mặc định chỉ được 2 trên 6.
>
> Trên ứng dụng chưa dùng để chỉnh luật — AndroGoat, OVAA và bộ chuẩn Ghera — công cụ phát hiện 18 trên 29 lỗ hổng trong
> phạm vi luật, tức 62,1%. Trên 7 CVE còn tồn tại trong bản được đo, công cụ đúng cơ chế 3 trên 7, và trỏ đúng thành phần
> cho 4 trường hợp còn lại qua danh sách bề mặt tiếp nhận 6 đến 10 mục mỗi ứng dụng. Ba CVE của OsmAnd em loại vì bản được
> đo đã chứa bản sửa. Với hai CVE tiêm SQL, luật nêu điều kiện tiếp cận — provider exported không có permission — chứ không
> nêu chính lỗi tiêm SQL. Hai CVE năm 2026 còn tồn tại trong bản được đo có mã advisory GHSL-2026-101 và 103, ghi ở Phụ lục 6.
>
> Giới hạn chính em xin nói thẳng: chỉ 29 trên 111 lỗ hổng đã biết có luật tương ứng. Gộp cả mobsfscan cũng chỉ phát
> hiện được 36 trên 111. Đây là giới hạn của phân tích tĩnh dựa trên luật.

Câu hỏi dễ gặp: HOI_DAP 4, 7, 8.

## Slide 20 — 3.5. RQ2: Đối chứng với công cụ sẵn có (60 giây)

> Với RQ2, em chạy MobSF trên cùng 19 ứng dụng thật — cũng là tập em đã dùng để chỉnh luật, nên điều kiện này có lợi cho
> apiscan — và chấm bằng cùng định nghĩa
> nhãn.
>
> Precision của MobSF là 5,0%, của apiscan là 17,2%. Hiệu số 12,2 điểm phần trăm, khoảng tin cậy 95% theo ứng dụng từ 5,0
> đến 28,3. apiscan đưa ra ít cảnh báo hơn khoảng 3,6 lần. Về số lỗ hổng thật tìm được, ước lượng cho MobSF có khoảng tin cậy
> quá rộng nên không phân biệt được hai công cụ; lợi thế đo được là người kiểm thử đọc ít hơn nhiều. MobSF còn bỏ sót 16
> trên 57 lỗ hổng thật mà apiscan tìm thấy.
>
> Hai công cụ không có cùng tập luật, nên em tách thêm: 33 trên 100 cảnh báo của MobSF thuộc các nhóm luật apiscan không có,
> như Random không an toàn hay lộ địa chỉ IP, và cả 33 đều sai. Chỉ tính các nhóm luật hai bên cùng có, apiscan đạt 18,3%,
> MobSF 7,5%: vẫn cùng chiều nhưng khoảng tin cậy chạm nhau, nên em không nói quá. Đây là phân tích em làm sau, không ghi
> trước.
>
> Với mobsfscan trên 111 lỗ hổng: mobsfscan tìm được nhiều hơn, 23 so với 18, nhưng hai công cụ chỉ trùng 5 lỗ hổng, nên
> chúng bổ sung cho nhau. Trên bản đã sửa của Ghera, mobsfscan vẫn cảnh báo ở 10 trên 13 benchmark, apiscan chỉ 1 trên 7.

Câu hỏi dễ gặp: HOI_DAP 6.

## Slide 21 — 3.6.1. RQ3: Điểm tin cậy (60 giây)

> RQ3 hỏi về cơ chế. Đóng góp thực tế nhất của điểm tin cậy là tầng low hoạt động như bộ lọc nhiễu: trên 19 ứng dụng, chỉ 3 trên 193
> cảnh báo tầng low là đúng; trên các đợt holdout, tầng low không chứa cảnh báo đúng nào.
>
> Lọc ở ngưỡng medium bỏ 58,3% số cảnh báo nhưng chỉ mất 3 trên 57 lỗ hổng thật — người kiểm thử chỉ phải đọc khoảng 40% số
> cảnh báo. Nhưng 3 trên 57 chỉ tính trên cảnh báo công cụ đã đưa ra; trên ứng dụng cố ý có lỗi, lọc ở medium
> mất 5 trên 21 phát hiện đúng.
>
> Em cũng so với cách đơn giản hơn là tắt hẳn 8 luật kém: precision tương đương, 22,2% so với 23,2% trên holdout đợt 10
> và 11, nhưng lọc theo độ tin cậy không mất lỗ hổng thật nào, còn tắt luật mất 1.
>
> Một lưu ý: tầng high đạt 80,6%, nhưng con số này phụ thuộc quy ước gán nhãn. Nếu coi cấu hình mạng và backup là hành vi có
> chủ đích, nó giảm còn 9,7%. Cả hai con số đều được báo cáo trong luận văn.

Câu hỏi dễ gặp: HOI_DAP 3, 10.

## Slide 22 — 3.8. RQ4: Độ bền trên ứng dụng mới (70 giây)

> RQ4 là câu hỏi em muốn nói kỹ nhất. Đường xanh là precision trên tập phát triển tại thời điểm đóng băng, đường cam là
> precision trên ứng dụng mới của từng đợt.
>
> Trên ứng dụng mới, precision dao động từ 2,8% đến 40% theo đợt; ở ngưỡng medium, gộp các đợt 6 đến 11 chỉ đạt 15,5%. Trong khi đó,
> ở cùng ngưỡng medium, tập phát triển đạt 39 đến 63% tại thời điểm đóng băng; bản cuối trên 19 ứng dụng là 39,1%, khoảng tin cậy 95% theo ứng dụng từ 23,0 đến 61,3%.
>
> Đường cam không thấy xu hướng tăng qua mười một đợt, dù luật được cải tiến sau mỗi đợt: tương quan Spearman âm 0,14, p bằng
> 0,48; nửa sau không cao hơn nửa đầu. Em còn thử hai lần cải tiến luật theo các ca bỏ sót với tiêu chí ghi trước; cả hai
> trông tốt trên dữ liệu dùng để thiết kế nhưng không thêm lỗ hổng nào trên dữ liệu mới.
>
> Em coi đây là một phát hiện về phương pháp: precision đo trên tập dùng để chỉnh luật là con số lạc quan, và một công cụ
> dựa trên luật chỉ được đánh giá đúng khi đo trên ứng dụng chưa dùng để chỉnh luật.

Câu hỏi dễ gặp: HOI_DAP 1, 2, 20. Nói chậm, chỉ vào khoảng cách hai đường.

## Slide 23 — 3.9.1. Quét động có dẫn đường trên InsecureBankv2 (40 giây)

> Ở tầng API, em đo vai trò dẫn đường của bản đồ endpoint với OWASP ZAP trên backend InsecureBankv2, chạy cục bộ.
>
> Chỉ có URL gốc, ZAP không tìm được endpoint API nào. Thêm bản đồ endpoint, ZAP quét được cả 6. Thêm các yêu cầu POST do công
> cụ tự trích từ mã, ZAP tìm ra hai lỗi XSS phản xạ ở login và devlogin — hai lỗi không có trong đáp án.
>
> Lỗi phân quyền và lỗi nghiệp vụ, như V08, V09, em kiểm chứng thủ công dựa trên bản đồ này. Công cụ có cổng an toàn: chỉ
> quét máy chủ cục bộ, mạng riêng hoặc có văn bản cho phép.

## Slide 24 — 3.9.2. Quét động trên máy chủ thật Jellyfin (50 giây)

> InsecureBankv2 là backend nhỏ viết ra để có lỗi, nên em chạy lại cùng quy trình trên phần mềm máy chủ thật: Jellyfin
> 10.11.11, máy chủ media mã nguồn mở, do em tự dựng trên máy mình với dữ liệu giả và hai tài khoản thử. Tiêu chí đo được
> khoá trước khi khởi động máy chủ.
>
> Bản đồ endpoint từ APK khớp 11 trên 11 đường dẫn của OpenAPI, nhưng chỉ phủ 11 đến 22 trên 314 API của máy chủ, tức 3,5 đến 7%, vì ứng dụng chủ
> yếu là WebView. Với ZAP, bản đồ tăng số đường dẫn API được gửi từ 4 lên 17, nhưng số phản hồi hợp lệ chỉ từ 4 lên 5: tham
> số được điền giá trị giả, không phải id thật. Trên máy chủ thật, nút thắt chuyển từ biết endpoint sang có giá trị tham số
> hợp lệ.
>
> Kiểm thử phân quyền thủ công 17 ca: 13 an toàn, kể cả ba ca ghi bị chặn; hai ca cho phép người dùng thường đọc chính sách
> quyền của mọi tài khoản. Lỗi này đã được nêu công khai trong issue 5415 của Jellyfin, nên em ghi là tái lập, không phải
> phát hiện mới. ZAP ở cả bốn cấu hình đều không thấy hai lỗi này.

Câu hỏi dễ gặp: HOI_DAP 13, 30.

## Slide 25 — 3.10. Phát hiện trên ứng dụng thật (45 giây)

> Khi rà soát cảnh báo trên ứng dụng thật, em ghi nhận một số phát hiện bảo mật, trong đó có hai lỗ hổng mức cao ở thành phần
> exported không được bảo vệ. Em sẽ báo cho nhà phát triển trước khi công khai chi tiết, nên trên slide không nêu tên.
>
> Từ kết quả, em đề xuất quy trình ba bước: sàng lọc tĩnh bằng apiscan ở ngưỡng medium, chuyên gia rà soát tầng high trước,
> và kiểm thử động chỉ khi có văn bản cho phép của chủ ứng dụng.

Trước buổi bảo vệ: kiểm lại đã gửi báo cáo cho nhà phát triển chưa, ngày gửi, để trả lời HOI_DAP 16.

## Slide 26 — Kết luận: bốn câu trả lời (60 giây)

> Em xin tóm tắt bằng câu trả lời cho bốn câu hỏi.
>
> RQ1: công cụ giữ đủ 6 trên 6 lỗ hổng của bộ đáp án, nhưng trên ứng dụng mới chỉ 26% lỗ hổng có luật tương ứng — phạm vi
> luật là giới hạn chính.
>
> RQ2: trên tập em đã dùng để chỉnh luật, so với MobSF precision cao hơn 12,2 điểm phần trăm và ít cảnh báo hơn 3,6 lần; với mobsfscan, hai công cụ bổ sung
> cho nhau.
>
> RQ3: lọc ở ngưỡng medium bỏ 58% cảnh báo, mất 3 trên 57 lỗ hổng thật đã gán nhãn nhưng 5 trên 21 phát hiện đúng trên
> ứng dụng cố ý có lỗi; bốn trong bảy kỹ thuật lọc không mất lỗ hổng
> đã biết nào.
>
> RQ4: precision trên tập phát triển không giữ được trên ứng dụng mới, và thêm mẫu theo ca bỏ sót không cải thiện được.
>
> Ở tầng API, bản đồ endpoint dẫn đường cho ZAP, nhưng lỗi phân quyền ở cả InsecureBankv2 lẫn Jellyfin vẫn phải kiểm thủ
> công.

## Slide 27 — Hạn chế và hướng phát triển (45 giây)

> Về hạn chế: precision trên ứng dụng mới còn thấp, từ 2,8 đến 40% theo đợt; nhãn do một người gán — em mới có một phép kiểm tra nhất quán với mô hình ngôn ngữ gán mù,
> kappa 0,608, chưa thay được người gán thứ hai; phạm vi luật hẹp; quét động mới chạy trên hai máy chủ cục bộ và chưa
> chạy Burp Suite, Frida.
>
> Hướng phát triển ưu tiên là phân tích luồng dữ liệu xuyên lớp thay cho so khớp mẫu, mời người gán nhãn độc lập và mở rộng
> holdout sang các miền như ngân hàng, thương mại điện tử khi được phép.

Câu hỏi dễ gặp: HOI_DAP 5, 26.

## Slide 28 — Cảm ơn (15 giây)

> Em xin chân thành cảm ơn các thầy cô đã lắng nghe. Em rất mong nhận được câu hỏi và góp ý của hội đồng.

---

## Khi trả lời câu hỏi

- Nghe hết câu hỏi, nhắc lại ý chính bằng một câu, rồi trả lời con số trước, giải thích sau.
- Câu hỏi về hạn chế: thừa nhận ngay, nêu con số, rồi nói đã đo hoặc đã ghi nhận ở mục nào. Không phòng thủ.
- Không biết thì nói "em chưa đo điều này", không ước lượng.
- Ba câu trả lời cho ba điểm yếu chính (phạm vi luật, một người gán nhãn, chữ "API") xem `HOI_DAP.md`; câu chốt ở cuối tệp
  đó.
