# LỜI MỞ ĐẦU

Điện thoại thông minh ngày nay lưu giữ những dữ liệu nhạy cảm nhất của người dùng, và phần lớn các ứng dụng Android không
tự xử lý nghiệp vụ mà đóng vai trò máy khách của các API trên máy chủ: đăng nhập, đồng bộ dữ liệu, thanh toán, tải quảng cáo.
Mỗi ứng dụng được phân phối dưới dạng một tệp APK mà bất kỳ ai cũng có thể tải về và dịch ngược. Vì vậy, khoá API viết cứng
trong mã, cấu hình cho phép giao tiếp không mã hoá hay một thành phần vô tình mở cho ứng dụng khác gọi tới đều có thể bị kẻ
tấn công phát hiện chỉ bằng cách đọc tệp APK. Danh sách OWASP Mobile Top 10 phiên bản 2024 và OWASP API Security Top 10 phiên
bản 2023 [1], [2] cho thấy đây là những nhóm rủi ro phổ biến nhất của ứng dụng di động hiện nay.

Với một doanh nghiệp phát hành nhiều ứng dụng Android như Công ty TNHH Công nghệ BetaSoft, việc kiểm tra bảo mật thủ công
từng tệp APK trước mỗi lần phát hành tốn nhiều công sức. Các công cụ quét tự động có sẵn như MobSF thì đưa ra rất nhiều
cảnh báo, phần lớn là báo nhầm, khiến người kiểm tra mất thời gian sàng lọc. Từ thực tế đó, trong kỳ thực tập em được giao
tìm hiểu kỹ thuật phân tích tĩnh ứng dụng Android và xây dựng một công cụ phân tích tĩnh có khả năng giảm báo nhầm, có thể
dùng làm bước sàng lọc bảo mật tự động trong quy trình phát triển ứng dụng.

Thực tập tốt nghiệp là một học phần quan trọng trong chương trình đào tạo đại học ngành An toàn thông tin. Thông qua quá
trình thực tập, sinh viên có cơ hội vận dụng kiến thức đã học vào môi trường làm việc thực tế. Chính vì những lý do trên, em
đã lựa chọn chủ đề thực tập **"Xây dựng công cụ phân tích tĩnh phát hiện lỗ hổng bảo mật API cho ứng dụng Android"**. Trong
quá trình thực tập em đã tìm hiểu và thực hiện những nội dung sau:

**Chương 1: Giới thiệu chung về cơ sở thực tập**

Chương này giới thiệu về Công ty BetaSoft: lĩnh vực hoạt động, cơ cấu tổ chức, mô hình kinh doanh, nhu cầu bảo mật đối với
các ứng dụng của công ty, cùng vị trí thực tập và nhiệm vụ được giao.

**Chương 2: Cơ sở lý thuyết về bảo mật API và phân tích tĩnh ứng dụng Android**

Chương này trình bày kiến thức nền tảng: cấu trúc tệp APK và các thành phần ứng dụng, các nhóm rủi ro theo OWASP Mobile Top
10 – 2024 và OWASP API Security Top 10 – 2023, kỹ thuật dịch ngược và các kỹ thuật phát hiện lỗ hổng bằng phân tích tĩnh,
cùng các công cụ sẵn có và hạn chế của chúng.

**Chương 3: Quá trình xây dựng và đánh giá công cụ phân tích tĩnh**

Chương này trình bày công việc thực tế trong kỳ thực tập: dựng môi trường làm việc, phân tích thủ công ứng dụng mẫu để xây
dựng bộ đáp án, thiết kế và cài đặt công cụ `apiscan`, các kỹ thuật giảm báo nhầm, đánh giá công cụ trên 19 ứng dụng mã
nguồn mở, đối chứng với MobSF và đề xuất quy trình áp dụng.

Em xin chân thành cảm ơn các thầy cô trong Khoa An toàn thông tin – Học viện Kỹ thuật mật mã đã dạy cho em các kiến thức đại
cương cũng như chuyên ngành, giúp em có cơ sở lý thuyết vững vàng để thực hiện báo cáo thực tập này. Em xin gửi lời cảm ơn
tới anh Nguyễn Văn Thịnh, người quản lý thực tập tại Công ty BetaSoft, đã giao nhiệm vụ, định hướng và góp ý cho em trong
suốt quá trình thực tập, cùng các anh chị trong công ty đã tạo điều kiện để em được làm việc trong môi trường thực tế.

Trong quá trình thực hiện và làm báo cáo, do thời gian có hạn nên khó tránh khỏi sai sót. Em mong nhận được góp ý, nhận xét
từ phía quý thầy cô để em có thể hoàn thiện kiến thức và rút ra được kinh nghiệm bổ ích để áp dụng vào thực tiễn trong tương
lai.

# CHƯƠNG 1. GIỚI THIỆU CHUNG VỀ CƠ SỞ THỰC TẬP

## 1.1. Giới thiệu về Công ty BetaSoft

Công ty TNHH Công nghệ BetaSoft là một doanh nghiệp hoạt động trong lĩnh vực phát triển và phát hành ứng dụng di động tại
Việt Nam. Sản phẩm chủ lực của công ty là các ứng dụng tiện ích và giải trí trên nền tảng Android, được phát hành miễn phí
trên kho ứng dụng Google Play và hướng tới người dùng ở nhiều quốc gia. Doanh thu của công ty đến chủ yếu từ quảng cáo trong
ứng dụng (In-App Advertising), bên cạnh một phần từ tính năng mua hàng để gỡ quảng cáo.

Để chuẩn hoá việc phát triển trên một danh mục nhiều ứng dụng, công ty xây dựng bộ công cụ phát triển dùng chung là BetaSoft
SDK, đóng gói các chức năng lặp lại như tích hợp quảng cáo và cấu hình từ xa thành một thư viện thống nhất. Nhờ đó, mỗi ứng
dụng mới có thể được phát triển nhanh và theo cùng một chuẩn chất lượng.

## 1.2. Quá trình hình thành và phát triển

BetaSoft khởi đầu là một nhóm nhỏ các kỹ sư phần mềm phát triển ứng dụng di động. Trong giai đoạn đầu, nhóm tập trung xây
dựng các ứng dụng tiện ích đơn giản và tìm hiểu cách vận hành mô hình doanh thu từ quảng cáo. Khi đã tích luỹ được kinh
nghiệm về thị trường ứng dụng quốc tế, nhóm chính thức thành lập công ty và mở rộng sang nhiều dòng sản phẩm.

Khi số lượng ứng dụng tăng lên, công ty chuyển từ cách mỗi ứng dụng tự xử lý các chức năng chung sang mô hình dùng chung bộ
công cụ BetaSoft SDK. Hướng phát triển hiện nay của công ty tập trung vào tăng số lượng và chất lượng ứng dụng phát hành,
cải tiến bộ công cụ dùng chung, và xây dựng năng lực phân tích dữ liệu người dùng để ra quyết định sản phẩm dựa trên số liệu.

## 1.3. Cơ cấu tổ chức và chức năng các bộ phận

Cơ cấu tổ chức của BetaSoft được thiết kế xoay quanh vòng đời của một ứng dụng: từ ý tưởng, phát triển, phát hành, vận hành
cho tới phân tích và tối ưu (Hình 1.1).

![Hình 1.1. Cơ cấu tổ chức của Công ty BetaSoft](hinh/hinh1_co_cau_to_chuc.png)

*Hình 1.1. Cơ cấu tổ chức của Công ty BetaSoft*

Chức năng chính của từng bộ phận như sau:

- **Ban Giám đốc:** điều hành chung, quyết định chiến lược sản phẩm và định hướng kinh doanh, phân bổ nguồn lực giữa các khối.
- **Khối Phát triển sản phẩm (Product):** nghiên cứu ý tưởng ứng dụng, khảo sát thị trường, thiết kế trải nghiệm và giao diện
  người dùng.
- **Khối Kỹ thuật:** lập trình ứng dụng trên Android và iOS, tích hợp các bộ công cụ dùng chung, xử lý các vấn đề kỹ thuật
  phát sinh. Đây là bộ phận em tham gia thực tập, cụ thể là nhóm phát triển ứng dụng Android.
- **Khối Vận hành quảng cáo (Ad Operations):** cấu hình đơn vị quảng cáo, thiết lập điều phối giữa nhiều mạng quảng cáo, theo
  dõi và tối ưu doanh thu.
- **Khối Phân tích dữ liệu (BI):** thu thập và phân tích các chỉ số về hành vi người dùng như tỉ lệ giữ chân, thời gian sử
  dụng và giá trị vòng đời người dùng.
- **Khối Hành chính – Nhân sự:** phụ trách tuyển dụng, hành chính, kế toán và các hoạt động hỗ trợ vận hành.

## 1.4. Lĩnh vực hoạt động và mô hình kinh doanh

Lĩnh vực hoạt động chính của BetaSoft là phát triển và phát hành ứng dụng di động miễn phí. Vòng tuần hoàn của mô hình kinh
doanh như sau: công ty phát hành ứng dụng miễn phí lên Google Play; người dùng tải về và sử dụng; trong quá trình sử dụng, ứng
dụng hiển thị quảng cáo do mạng quảng cáo cung cấp; nhà quảng cáo trả tiền theo lượt hiển thị hoặc lượt nhấp; phần doanh thu
được chia sẻ lại cho công ty để tái đầu tư phát triển ứng dụng mới.

Trong mô hình này, người dùng không trả tiền trực tiếp nhưng lại là tài sản quan trọng nhất của công ty, vì doanh thu tỉ lệ
thuận với số người dùng và thời gian họ ở lại trong ứng dụng. Niềm tin của người dùng vì vậy gắn trực tiếp với hoạt động kinh
doanh: một sự cố lộ dữ liệu hay một ứng dụng bị gỡ khỏi Google Play vì vi phạm chính sách bảo mật đều ảnh hưởng tới toàn bộ
danh mục sản phẩm.

## 1.5. Nhu cầu bảo mật đối với các ứng dụng của công ty

Một ứng dụng Android hiện đại của công ty phát hành ứng dụng thường tích hợp nhiều thành phần bên thứ ba: SDK quảng cáo, dịch
vụ cấu hình từ xa, công cụ phân tích hành vi, thư viện giao diện. Mỗi thành phần mang theo khoá, định danh và cấu hình riêng
được đóng gói trong tệp APK, đồng thời gọi tới các API trên máy chủ của bên thứ ba. Điều này đặt ra một số yêu cầu bảo mật cụ
thể trước mỗi lần phát hành:

- Không để lộ bí mật (khoá API, mật khẩu, token) trong mã nguồn hay tài nguyên của tệp APK.
- Giao tiếp với máy chủ qua kênh được mã hoá và cấu hình mạng đúng.
- Không vô tình mở thành phần của ứng dụng cho ứng dụng khác gọi tới.
- Không lưu dữ liệu nhạy cảm của người dùng ở nơi ứng dụng khác đọc được, và không ghi dữ liệu nhạy cảm vào nhật ký.
- Không để lại cờ gỡ lỗi và cấu hình phát triển trong bản phát hành.

Các yêu cầu này đều kiểm tra được bằng cách phân tích tệp APK mà không cần chạy ứng dụng. Tuy nhiên, kiểm tra thủ công từng
bản phát hành tốn nhiều thời gian, còn công cụ tự động phổ biến lại sinh nhiều báo nhầm. Đây là lý do nhiệm vụ thực tập của
em được đặt ra.

## 1.6. Vị trí thực tập và nhiệm vụ được giao

Trong kỳ thực tập, em được phân công vào nhóm phát triển ứng dụng Android thuộc Khối Kỹ thuật, dưới sự quản lý của anh Nguyễn
Văn Thịnh. Nhiệm vụ được giao là tìm hiểu kỹ thuật kiểm tra bảo mật ứng dụng Android và xây dựng một công cụ phân tích tĩnh
có thể dùng làm bước sàng lọc tự động. Các đầu việc cụ thể gồm:

- Tìm hiểu các nhóm lỗ hổng theo OWASP Mobile Top 10 – 2024 và OWASP API Security Top 10 – 2023.
- Dựng môi trường làm việc gồm các công cụ dịch ngược và công cụ quét có sẵn.
- Phân tích thủ công một ứng dụng có lỗ hổng có chủ đích để hiểu dấu hiệu của từng lỗ hổng và làm bộ đáp án kiểm tra.
- Thiết kế và cài đặt công cụ phân tích tĩnh, xuất báo cáo dễ đọc cho người kiểm tra.
- Đánh giá công cụ trên các ứng dụng mã nguồn mở thực tế và so sánh với công cụ có sẵn.

Một nguyên tắc được thống nhất từ đầu là công cụ chỉ đọc tệp APK, không chạy ứng dụng và không gửi yêu cầu tới máy chủ của
bên nào. Mọi thử nghiệm chỉ dùng ứng dụng có lỗ hổng có chủ đích và ứng dụng mã nguồn mở; việc áp dụng lên ứng dụng của công ty
chỉ thực hiện khi có sự đồng ý bằng văn bản.

# CHƯƠNG 2. CƠ SỞ LÝ THUYẾT VỀ BẢO MẬT API VÀ PHÂN TÍCH TĨNH ỨNG DỤNG ANDROID

## 2.1. Ứng dụng Android và tệp APK

Ứng dụng Android được viết bằng Java hoặc Kotlin, biên dịch thành bytecode Dalvik và đóng gói cùng tài nguyên vào một tệp APK
(Hình 2.1). Tệp APK thực chất là tệp nén ZIP gồm tệp khai báo `AndroidManifest.xml`, các tệp mã `classes.dex`, tài nguyên đã
biên dịch, thư viện native và chữ ký [3].

![Hình 2.1. Cấu trúc của một tệp APK](hinh/cau_truc_apk.png)

*Hình 2.1. Cấu trúc của một tệp APK*

Một ứng dụng được xây dựng từ bốn loại thành phần: Activity (màn hình), Service (tác vụ nền), BroadcastReceiver (nhận sự
kiện) và ContentProvider (chia sẻ dữ liệu). Các thành phần giao tiếp với nhau qua đối tượng Intent. Thuộc tính
`android:exported` trong Manifest quyết định thành phần có nhận lời gọi từ ứng dụng khác hay không; một thành phần exported mà
không có permission bảo vệ có thể bị bất kỳ ứng dụng nào trên thiết bị gọi tới.

Mỗi ứng dụng chạy trong hộp cát (sandbox) với mã định danh người dùng Linux riêng, nên dữ liệu riêng của ứng dụng được nền tảng
bảo vệ. Phần lớn lỗ hổng vì vậy không đến từ việc phá vỡ sandbox mà từ việc chính ứng dụng tự mở dữ liệu hoặc chức năng ra
ngoài: lưu dữ liệu ở bộ nhớ dùng chung, mở thành phần không bảo vệ, gửi dữ liệu qua kênh không mã hoá. Nhiều thay đổi an toàn
hơn của nền tảng, như chặn giao tiếp không mã hoá từ Android 9 hay không tin chứng chỉ do người dùng cài từ Android 7.0, chỉ
áp dụng khi ứng dụng khai báo `targetSdkVersion` đủ mới [4].

## 2.2. Các nhóm rủi ro theo OWASP

**OWASP Mobile Top 10 – 2024** [1] xếp hạng mười nhóm rủi ro phổ biến nhất của ứng dụng di động. Bảng 2.1 tóm tắt các nhóm
cùng dấu hiệu điển hình có thể tìm thấy trong tệp APK.

*Bảng 2.1. OWASP Mobile Top 10 – 2024 và dấu hiệu trong tệp APK*

| Mã | Tên rủi ro | Dấu hiệu điển hình trong tệp APK |
|---|---|---|
| M1 | Improper Credential Usage | Mật khẩu, khoá API viết cứng trong mã hoặc tài nguyên |
| M2 | Inadequate Supply Chain Security | Thư viện, SDK bên thứ ba lỗi thời hoặc thu thập dữ liệu ngoài ý muốn |
| M3 | Insecure Authentication/Authorization | Điểm cuối đăng nhập phụ, kiểm tra quyền chỉ ở phía ứng dụng |
| M4 | Insufficient Input/Output Validation | Truy vấn SQL ghép chuỗi, WebView nạp dữ liệu không kiểm tra |
| M5 | Insecure Communication | URL `http://`, cấu hình cho phép cleartext, bỏ kiểm tra chứng chỉ |
| M6 | Inadequate Privacy Controls | Xin quyền vượt nhu cầu, ghi dữ liệu cá nhân vào log |
| M7 | Insufficient Binary Protections | Không làm rối mã, không phát hiện root hay giả mạo |
| M8 | Security Misconfiguration | Cờ `debuggable`, `allowBackup`, thành phần exported không bảo vệ |
| M9 | Insecure Data Storage | Dữ liệu nhạy cảm trong SharedPreferences, bộ nhớ ngoài, log |
| M10 | Insufficient Cryptography | Khoá viết cứng, IV cố định, thuật toán hoặc chế độ yếu |

**OWASP API Security Top 10 – 2023** [2] tập trung vào rủi ro của API phía máy chủ, gồm: API1 Broken Object Level
Authorization (BOLA), API2 Broken Authentication, API3 Broken Object Property Level Authorization, API4 Unrestricted Resource
Consumption, API5 Broken Function Level Authorization, API6 Unrestricted Access to Sensitive Business Flows, API7 Server Side
Request Forgery, API8 Security Misconfiguration, API9 Improper Inventory Management và API10 Unsafe Consumption of APIs.

Phần lớn lỗ hổng API nằm ở logic phía máy chủ nên không khẳng định được chỉ bằng tệp APK. Tuy nhiên, phân tích tệp APK đóng góp
ba thông tin quan trọng cho kiểm thử API: danh sách điểm cuối mà ứng dụng gọi tới (kể cả điểm cuối không có trong tài liệu,
liên quan tới API5 và API9), cách ứng dụng xác thực với API (thông tin đăng nhập, khoá, token được gửi và lưu ra sao, liên
quan tới API2), và kênh truyền được sử dụng (liên quan tới API8). Đây là lý do công cụ được xây dựng trong kỳ thực tập vừa
tìm dấu hiệu lỗ hổng, vừa lập bản đồ điểm cuối API.

## 2.3. Phân tích tĩnh và dịch ngược ứng dụng Android

Phân tích tĩnh là việc kiểm tra chương trình mà không chạy nó, bằng cách đọc mã và cấu hình. Ngược lại, phân tích động quan
sát hành vi khi chạy, cần thiết bị hoặc máy ảo, máy chủ uỷ nhiệm như Burp Suite hay OWASP ZAP, và công cụ can thiệp như Frida.
Phân tích tĩnh nhanh, dễ tự động hoá, phủ toàn bộ mã và chỉ cần đọc tệp APK; đổi lại, nó dễ báo nhầm và không thấy được lỗi
phía máy chủ. Vì vậy phân tích tĩnh thường là bước sàng lọc đầu tiên, chỉ ra những vị trí cần kiểm thử động sau.

Bước đầu tiên của phân tích tĩnh là đưa tệp APK về dạng đọc được (Hình 2.2). apktool [5] giải mã Manifest và tài nguyên về
dạng văn bản, đồng thời chuyển bytecode thành mã hợp ngữ smali. JADX [6] dịch bytecode trực tiếp về mã Java gần đúng, dễ đọc
hơn nhiều. Trong thực tế, hai công cụ được dùng cùng nhau: apktool để đọc Manifest và tài nguyên, JADX để đọc mã.

![Hình 2.2. Hai hướng dịch ngược tệp APK](hinh/dich_nguoc.png)

*Hình 2.2. Hai hướng dịch ngược tệp APK*

## 2.4. Các kỹ thuật phát hiện lỗ hổng bằng phân tích tĩnh

Có thể xếp các kỹ thuật theo độ phức tạp tăng dần:

- **Phân tích cấu hình:** đọc Manifest và tệp network security config theo cấu trúc XML để tìm cờ gỡ lỗi, sao lưu, thành phần
  exported, cấu hình cleartext. Kết quả ít nhầm, nhưng cần diễn giải: Activity khởi chạy hay dịch vụ đồng bộ buộc phải
  exported theo thiết kế của nền tảng.
- **So khớp mẫu trên mã:** dùng biểu thức chính quy hoặc từ khoá để tìm `http://`, `Cipher.getInstance`, lời gọi log, biến tên
  `password`. Đơn giản và nhanh nhưng không hiểu ngữ cảnh, nên báo nhầm nhiều.
- **Phân tích cú pháp:** phân tích mã thành cây cú pháp để viết luật chính xác hơn, ví dụ chỉ xét đối số thật sự của một lời
  gọi hàm.
- **Phân tích luồng dữ liệu và phân tích vết:** theo dõi giá trị từ nguồn nhạy cảm tới đích nguy hiểm, như FlowDroid [7]. Chính
  xác hơn nhưng tốn tài nguyên và khó mở rộng.

Hai đại lượng dùng để đánh giá một công cụ là **precision**, tỉ lệ cảnh báo đúng trên tổng số cảnh báo, và **recall**, tỉ lệ
lỗ hổng thật được phát hiện. Công cụ dựa trên mẫu thường có recall khá nhưng precision thấp; một báo cáo có quá nhiều báo nhầm
khiến người kiểm tra mất thời gian và dễ bỏ qua cả cảnh báo đúng.

## 2.5. Các công cụ sẵn có và hạn chế

**MobSF** (Mobile Security Framework) [8] là khung kiểm thử mã nguồn mở phổ biến nhất cho ứng dụng di động. MobSF chạy dưới
dạng ứng dụng web trong Docker, nhận tệp APK qua giao diện web hoặc REST API, tự dịch ngược, phân tích Manifest, chứng chỉ, cấu
hình mạng và chạy bộ luật so khớp mẫu trên mã Java, rồi xuất báo cáo kèm điểm bảo mật. MobSF có một danh sách đường dẫn lớp
bị bỏ qua khi quét mã để giảm báo nhầm từ thư viện.

Hạn chế chung của các công cụ dựa trên mẫu là báo nhầm cao trên ứng dụng thực tế, vì chúng không phân biệt được mã của ứng
dụng với mã của hàng trăm thư viện đi kèm, cũng không phân biệt được một dấu hiệu nguy hiểm thật với một trường hợp vô hại có
cùng hình thức. Nghiên cứu của Ranganath và Mitra [9] đánh giá 14 công cụ phát hiện lỗ hổng Android miễn phí trên 42 lỗ hổng
đã biết và cho thấy gộp tất cả công cụ cũng chỉ phát hiện được 30/42 lỗ hổng. Hai nhận xét này là điểm xuất phát cho công việc
ở Chương 3: cần một công cụ vừa giữ được khả năng phát hiện, vừa giảm báo nhầm theo ngữ cảnh, và phải được đánh giá trung thực
trên ứng dụng thực tế chứ không chỉ trên ứng dụng mẫu.

# CHƯƠNG 3. QUÁ TRÌNH XÂY DỰNG VÀ ĐÁNH GIÁ CÔNG CỤ PHÂN TÍCH TĨNH

Chương này trình bày công việc thực tế trong kỳ thực tập theo trình tự thực hiện: dựng môi trường, phân tích thủ công ứng
dụng mẫu, thiết kế công cụ, các kỹ thuật giảm báo nhầm, đánh giá trên ứng dụng thực tế, đối chứng với MobSF và đề xuất quy
trình áp dụng.

## 3.1. Kế hoạch thực hiện

Công việc được chia thành bảy giai đoạn nối tiếp nhau (Bảng 3.1). Sau mỗi giai đoạn, kết quả được ghi vào sổ tiến độ và mã
nguồn được quản lý bằng Git, để mọi con số trong báo cáo đều có thể truy lại lần chạy tạo ra nó.

*Bảng 3.1. Các giai đoạn công việc trong kỳ thực tập*

| Giai đoạn | Nội dung | Kết quả |
|---|---|---|
| 1. Tìm hiểu | OWASP Mobile/API Top 10, MASVS/MASTG, các công cụ hiện có | Danh sách nhóm lỗ hổng cần phát hiện |
| 2. Môi trường | Cài JADX, apktool, MobSF trong Docker trên máy Apple Silicon | Môi trường chạy được, có tài liệu cài đặt |
| 3. Bộ đáp án | Phân tích thủ công InsecureBankv2 | Danh sách lỗ hổng có bằng chứng mã nguồn |
| 4. Công cụ | Thiết kế, cài đặt `apiscan` và bộ luật | Một lệnh từ tệp APK tới báo cáo HTML/JSON |
| 5. Giảm báo nhầm | Chạy trên ứng dụng thật, gán nhãn, sửa luật theo đợt | Bảy kỹ thuật lọc theo ngữ cảnh, điểm tin cậy |
| 6. Đối chứng | Chạy MobSF trên cùng tập ứng dụng | So sánh trên cùng định nghĩa nhãn |
| 7. Tài liệu | Bộ kiểm thử hồi quy, hướng dẫn sử dụng, báo cáo | Công cụ có thể bàn giao |

## 3.2. Dựng môi trường làm việc

Môi trường làm việc gồm một máy MacBook dùng chip Apple Silicon. JADX và apktool được cài qua Homebrew và chạy trên OpenJDK.
MobSF chạy trong Docker, dùng ảnh hỗ trợ kiến trúc ARM64, và chỉ mở cổng trên địa chỉ 127.0.0.1 để không truy cập được từ mạng
ngoài:

```
brew install jadx apktool
docker run -d --name mobsf -p 127.0.0.1:8000:8000 opensecurity/mobile-security-framework-mobsf:latest
```

Trong quá trình dựng môi trường có hai vấn đề đáng ghi nhận. Thứ nhất, ảnh Docker của MobSF dung lượng khoảng 4,4 GB và khi
phân tích các ứng dụng lớn, Docker sử dụng gần hết bộ nhớ RAM 8 GB của máy, khiến bộ nhớ hoán đổi tăng lên 12–14 GB và ổ đĩa có
lúc chỉ còn khoảng 3 GB trống; cách xử lý là chạy MobSF theo lô và tắt container ngay khi không dùng. Thứ hai, khi gọi REST API
của MobSF cho một ứng dụng chưa từng quét với cờ quét lại (`re_scan=1`), MobSF chỉ cập nhật một bản ghi chưa tồn tại nên không
sinh báo cáo; tập lệnh chạy hàng loạt được sửa để chỉ bật cờ này khi thật sự cần quét lại.

## 3.3. Phân tích thủ công ứng dụng mẫu InsecureBankv2

Trước khi viết công cụ, em phân tích thủ công ứng dụng InsecureBankv2 [10], một ứng dụng ngân hàng mô phỏng được xây dựng có
chủ đích để chứa lỗ hổng, nhằm hiểu dấu hiệu của từng lỗ hổng trong mã và làm bộ đáp án để kiểm tra công cụ sau này. Ứng dụng
được dịch ngược bằng apktool và JADX rồi đọc theo các nhóm yêu cầu của MASVS. Hình 3.1 là lớp `CryptoClass` khi mở trong
JADX.

![Hình 3.1. Lớp CryptoClass của InsecureBankv2 trong giao diện JADX](hinh/jadx_cryptoclass.png)

*Hình 3.1. Lớp CryptoClass của InsecureBankv2 trong giao diện JADX*

Kết quả phân tích tìm được 11 nhóm điểm yếu thuộc 8 hạng mục OWASP Mobile Top 10 – 2024, tiêu biểu là:

- Khoá AES viết cứng `"This is the super secret key 123"` cùng vector khởi tạo toàn số 0 (M1, M10), như thấy trong Hình 3.1.
- Ba lớp gọi mạng dựng URL bằng `"http://"`, với `targetSdkVersion` 22 nên giao tiếp không mã hoá được phép (M5).
- Điểm cuối `/devlogin` chỉ được gọi khi tên đăng nhập là `devadmin`, dấu hiệu của điểm cuối dành cho nhà phát triển còn sót
  lại (M3, API5, API9).
- Tên đăng nhập và mật khẩu được lưu trong SharedPreferences, mật khẩu mã hoá bằng chính khoá viết cứng, và được ghi ra nhật ký
  hệ thống (M9).
- Sáu thành phần exported không có permission, trong đó một BroadcastReceiver có thể bị lợi dụng để gửi mật khẩu của người dùng
  qua SMS tới số điện thoại tuỳ ý (M8, M9).
- Cờ `debuggable="true"` và `allowBackup="true"` trong bản phân phối (M8).

Phân tích cũng lập được bản đồ năm điểm cuối API: `/login`, `/devlogin`, `/getaccounts`, `/dotransfer` và `/changepassword`.
Mọi yêu cầu đều gửi lại tên đăng nhập và mật khẩu thay vì token phiên; yêu cầu chuyển tiền gửi kèm tài khoản nguồn do ứng dụng
quyết định; yêu cầu đổi mật khẩu chỉ gồm tên người dùng và mật khẩu mới. Đây là các dấu hiệu cần kiểm thử động trên máy chủ để
khẳng định (API1, API2).

Một kết quả phụ của bước này là phát hiện **tài liệu đáp án đi kèm ứng dụng mẫu có bốn mục mô tả sai so với mã thật**, chẳng
hạn mục mật mã yếu được mô tả là thuật toán DES trong khi mã thật dùng AES chế độ CBC với khoá viết cứng và IV cố định. Bài học
rút ra là bộ đáp án cũng phải được kiểm chứng bằng mã nguồn trước khi dùng để chấm công cụ. Sáu lỗ hổng có dấu hiệu tĩnh rõ
ràng (khoá viết cứng, giao tiếp không mã hoá, mật mã yếu, thành phần exported, cửa hậu `/devlogin`, `allowBackup`) được chọn làm
bộ đáp án để đo recall của công cụ.

## 3.4. Thiết kế công cụ apiscan

### 3.4.1. Kiến trúc tổng thể

Công cụ được đặt tên `apiscan`, viết bằng Python, và được dùng bằng một lệnh duy nhất:

```
python3 apiscan.py scan app.apk --min-confidence medium
```

Hình 3.2 mô tả luồng xử lý. Công cụ tính SHA-256 của tệp APK, gọi apktool và JADX để dịch ngược vào thư mục làm việc đặt theo
mã băm (lần quét sau dùng lại), tự suy ra phạm vi mã của ứng dụng, chạy bốn nhóm phân tích (Manifest, network security config,
bộ luật trên mã nguồn, bản đồ điểm cuối và bề mặt tiếp nhận Intent), chấm độ tin cậy cho từng cảnh báo rồi xuất báo cáo HTML
và JSON.

![Hình 3.2. Kiến trúc của công cụ apiscan](hinh/kien_truc_apiscan.png)

*Hình 3.2. Kiến trúc của công cụ apiscan*

Nguyên tắc thiết kế xuyên suốt là **chỉ đọc**: công cụ không cài đặt, không chạy ứng dụng và không gửi yêu cầu tới máy chủ
nào. Nhờ vậy, công cụ có thể chạy trên bất kỳ tệp APK nào mà không cần hạ tầng kiểm thử hay sự phối hợp của bên vận hành máy
chủ.

### 3.4.2. Bộ luật

Công cụ có 20 luật, mỗi luật gắn một hạng mục OWASP Mobile Top 10 – 2024: luật cấu hình đọc Manifest và network security
config (sao lưu, gỡ lỗi, thành phần exported, cleartext, tin chứng chỉ do người dùng cài); luật mã nguồn quét từng dòng mã Java
trong phạm vi ứng dụng (khoá viết cứng, URL `http://`, mật mã yếu, IV cố định, ghi log dữ liệu nhạy cảm, bộ nhớ ngoài, WebView
và cầu nối JavaScript). Ngoài danh sách cảnh báo, công cụ xuất bản đồ điểm cuối API và danh sách thành phần nhận Intent từ bên
ngoài, phục vụ trực tiếp cho bước kiểm thử API.

### 3.4.3. Tự xác định phạm vi mã của ứng dụng

Một tệp APK chứa cả mã của ứng dụng lẫn hàng trăm thư viện. Với InsecureBankv2, chỉ 14 trên 2.992 tệp Java sau dịch ngược là mã
của ứng dụng. Thử nghiệm cho thấy nếu tìm mẫu `Log.*(` trên toàn bộ tệp APK sẽ được 644 dòng trong 146 tệp, nhưng chỉ 1 dòng
thuộc ứng dụng, và đó chính là dòng ghi mật khẩu. Vì vậy công cụ tự suy phạm vi mã của ứng dụng từ Manifest: tên gói, lớp
Application, và các namespace chứa thành phần khai báo trong Manifest, loại trừ các tiền tố thư viện phổ biến. Với ứng dụng
KeePassDX, cách quét chỉ theo tên gói trong Manifest cho đúng 1 cảnh báo vì bỏ sót toàn bộ mã thật của ứng dụng, còn phạm vi
tự suy cho 50 cảnh báo; với Nextcloud, số cảnh báo tăng từ 9 lên 46 khi phạm vi được mở rộng đúng.

### 3.4.4. Các kỹ thuật giảm báo nhầm theo ngữ cảnh

Phần lớn thời gian thực tập dành cho việc biến các luật so khớp mẫu thô thành điều kiện mà một lỗ hổng thật phải thoả mãn. Mỗi
kỹ thuật dưới đây xuất phát từ một lớp báo nhầm cụ thể quan sát được trên ứng dụng thật:

1. **URL `http://` theo ngữ cảnh:** bỏ qua chuỗi chỉ dùng để so sánh hay chuyển `http` thành `https`, URL mẫu, namespace XML.
2. **Thành phần exported:** tách cảnh báo thật khỏi bề mặt tiếp nhận hợp lệ, như Activity khởi chạy hay receiver nhận nút media.
3. **Ghi log dữ liệu nhạy cảm:** chỉ cảnh báo khi giá trị nhạy cảm thật sự được ghi, không cảnh báo khi chỉ tên biến hay thông
   điệp chứa từ khoá.
4. **Bộ nhớ ngoài:** chỉ cảnh báo khi thư mục bộ nhớ ngoài được dùng để tạo đường dẫn tệp.
5. **Khoá viết cứng:** phân biệt tên khoá như `KEY_TITLE = "title"` với bí mật thật dựa trên độ dài và độ ngẫu nhiên của giá trị.
6. **Khoá mã hoá:** theo dõi luồng dữ liệu trong tệp để biết hằng nào thật sự chảy vào hàm tạo khoá.
7. **Cấu hình mạng theo phạm vi:** đọc network security config theo cấu trúc, chỉ xét cấu hình áp dụng cho toàn ứng dụng.

Trên ứng dụng NewPipe, bốn kỹ thuật đầu giảm số cảnh báo từ 19 xuống 3, nâng precision từ 5,3% lên 33,3% mà vẫn giữ lỗ hổng
thật duy nhất.

### 3.4.5. Điểm tin cậy và báo cáo đầu ra

Công cụ tách hai khái niệm: mức nghiêm trọng (hậu quả nếu cảnh báo đúng) và độ tin cậy (khả năng cảnh báo là đúng). Độ tin cậy
được chấm theo tín hiệu của chính cảnh báo đó, ở ba mức high, medium và low, và người dùng có thể lọc bằng tham số
`--min-confidence`. Báo cáo HTML nhóm cảnh báo theo hạng mục OWASP, mỗi dòng có mức nghiêm trọng, độ tin cậy, vị trí tệp:dòng,
trích đoạn bằng chứng và ghi chú (Hình 3.3); tệp JSON chứa cùng nội dung ở dạng máy đọc được để tích hợp vào quy trình khác.

![Hình 3.3. Báo cáo HTML của apiscan trên InsecureBankv2](hinh/bao_cao_html_apiscan.png)

*Hình 3.3. Một phần báo cáo HTML của apiscan trên InsecureBankv2*

Mọi thay đổi luật đều được kiểm tra bằng bộ kiểm thử hồi quy gồm 19 nhóm ca kiểm thử, trong đó có ca kiểm tra công cụ vẫn
phát hiện đủ lỗ hổng của InsecureBankv2. Thời gian phân tích (không tính bước dịch ngược) có trung vị 0,82 giây mỗi ứng dụng;
toàn bộ quy trình một lệnh trên InsecureBankv2, gồm cả dịch ngược, mất 14 giây.

## 3.5. Đánh giá công cụ trên ứng dụng thực tế

### 3.5.1. Phương pháp

Recall được đo trên sáu lỗ hổng tĩnh của InsecureBankv2. Precision được đo trên 19 ứng dụng mã nguồn mở tải từ kho F-Droid [11],
thuộc nhiều lĩnh vực: xem video, mạng xã hội, email, podcast, đồng bộ tệp, nhắn tin, máy chủ media, quản lý mật khẩu, thời tiết,
thiết bị đeo, tài chính cá nhân. Mỗi cảnh báo được em đối chiếu với mã dịch ngược và gán nhãn đúng hoặc nhầm kèm lý do; tổng
cộng 589 nhãn.

Để tránh tự đánh giá quá cao, việc đánh giá theo **giao thức holdout nhiều đợt**: luật được đóng băng trước, rồi chạy trên hai
ứng dụng mới chưa từng dùng để chỉnh luật, gán nhãn và đo precision, sau đó mới được sửa luật dựa trên các ứng dụng đó. Quy
trình này được lặp lại chín đợt.

### 3.5.2. Kết quả

- **Recall:** công cụ phát hiện đủ 6/6 lỗ hổng tĩnh của InsecureBankv2 ở mọi phiên bản luật, kể cả khi lọc ở ngưỡng tin cậy ≥
  medium.
- **Precision trên ứng dụng mới:** qua chín đợt holdout, precision dao động từ 2,8% đến 40%, trong khi precision đo trên chính
  các ứng dụng đã dùng để chỉnh luật là 40–63% ở ngưỡng ≥ medium (Hình 3.4). Mục tiêu precision ≥ 50% trên ứng dụng mới chưa đạt.

![Hình 3.4. Precision trên tập phát triển và trên holdout qua các đợt](hinh/precision_holdout.png)

*Hình 3.4. Precision trên tập phát triển (tại thời điểm đóng băng) và trên holdout qua các đợt*

- **Điểm tin cậy:** trên 19 ứng dụng, phiên bản cuối có 331 cảnh báo, 57 lỗ hổng thật. Precision là 80,6% ở tầng high, 39,1% ở
  ngưỡng ≥ medium và 17,2% với mọi cảnh báo. Tầng low chỉ chứa 3/193 lỗ hổng thật, nên lọc ở ngưỡng ≥ medium giảm 58,3% số cảnh
  báo mà chỉ mất 3/57 lỗ hổng thật (Hình 3.5).

![Hình 3.5. TP và FP theo tầng tin cậy](hinh/tang_tin_cay.png)

*Hình 3.5. Số cảnh báo đúng (TP) và nhầm (FP) theo tầng tin cậy*

Kết quả quan trọng nhất về phương pháp là **precision đo trên tập ứng dụng dùng để chỉnh luật không phản ánh precision trên ứng
dụng mới**. Mỗi lĩnh vực ứng dụng sinh ra một lớp báo nhầm mới mà luật chưa gặp: ứng dụng dùng giao thức XML sinh báo nhầm
namespace, ứng dụng quản lý mật khẩu có từ vựng trùng đúng từ khoá mà luật dùng để tìm, ứng dụng thiết bị đeo dùng mật mã do
giao thức của thiết bị quy định. Nếu chỉ đo trên ứng dụng quen thuộc, kết quả sẽ đẹp hơn nhiều so với thực tế.

Khi rà soát cảnh báo trên ứng dụng thật, em ghi nhận một số phát hiện bảo mật, trong đó có hai lỗ hổng mức nghiêm trọng cao
ở thành phần exported không được bảo vệ của hai ứng dụng mã nguồn mở. Hai phát hiện này được ẩn danh trong báo cáo cho tới khi
nhà phát triển được thông báo theo quy trình công bố có trách nhiệm.

## 3.6. Đối chứng với MobSF

Để biết công cụ tốt hơn hay kém hơn giải pháp có sẵn, MobSF được chạy trên đúng 20 tệp APK và chấm bằng cùng định nghĩa nhãn.
Hình 3.6 là trang tổng quan báo cáo của MobSF cho InsecureBankv2.

![Hình 3.6. Trang tổng quan báo cáo MobSF cho InsecureBankv2](hinh/mobsf_tong_quan.png)

*Hình 3.6. Trang tổng quan báo cáo MobSF cho InsecureBankv2*

*Bảng 3.2. Đối chứng apiscan với MobSF trên cùng tập ứng dụng và cùng định nghĩa nhãn*

| Chỉ số | apiscan | MobSF 4.5.4 |
|---|---|---|
| Lỗ hổng tĩnh của InsecureBankv2 phát hiện được (cấu hình mặc định) | 6/6 | 2/6 |
| Số cảnh báo trên 19 ứng dụng thật | 331 | 1.182 |
| Precision với mọi cảnh báo (khoảng tin cậy 95%) | 17,2% (13,5–21,7%) | 5,0% (2,2–11,2%), ước lượng từ mẫu 100 |
| Lỗ hổng thật của apiscan mà MobSF cũng báo | — | 41/57 |

Ở cấu hình mặc định, MobSF không báo được lỗ hổng nào trong mã của InsecureBankv2. Nguyên nhân là danh sách đường dẫn bỏ qua
của MobSF chứa tiền tố `com/android/`, trùng với tên gói `com.android.insecurebankv2` của ứng dụng: một quy tắc hợp lý cho
đa số ứng dụng lại gây bỏ sót toàn bộ ở một ứng dụng. Trên ứng dụng thật, số lỗ hổng thật hai công cụ tìm được là tương đương,
nhưng người kiểm tra phải đọc số cảnh báo nhiều gấp khoảng 3,6 lần nếu dùng MobSF. Ngược lại, MobSF cũng tìm được một lỗ hổng
mà `apiscan` bỏ sót, do mã của ứng dụng đó bị công cụ tối ưu R8 dời sang package mặc định, nằm ngoài phạm vi `apiscan` tự suy.
Hai công cụ vì vậy bổ sung cho nhau hơn là thay thế nhau.

## 3.7. Đề xuất quy trình áp dụng

Dựa trên kết quả đánh giá, em đề xuất quy trình kiểm tra bảo mật gồm ba bước có thể áp dụng cho các ứng dụng Android trước khi
phát hành, khi được công ty đồng ý:

1. **Sàng lọc tự động:** chạy `apiscan` trên tệp APK bản phát hành ở ngưỡng tin cậy ≥ medium; có thể chạy song song MobSF để bổ
   sung các kiểm tra mà `apiscan` chưa có (chữ ký APK, thư viện theo dõi).
2. **Rà soát theo tầng tin cậy:** người kiểm tra xem các cảnh báo high trước, medium sau; dùng bản đồ điểm cuối để đối chiếu với
   danh sách API chính thức của ứng dụng, phát hiện điểm cuối thừa hoặc điểm cuối gỡ lỗi.
3. **Kiểm thử động có kiểm soát:** chỉ với những dấu hiệu cần xác nhận (xác thực, phân quyền API), và chỉ trên hệ thống được phép.

Công cụ được bàn giao kèm bộ kiểm thử hồi quy, hướng dẫn chạy và tài liệu mô tả từng luật, để có thể bổ sung luật mới khi gặp
lớp báo nhầm mới.

## 3.8. Kết quả và kinh nghiệm thu được

Qua kỳ thực tập, em rút ra một số kinh nghiệm:

- **Về kỹ thuật:** nắm được quy trình dịch ngược và phân tích bảo mật ứng dụng Android, cách đọc Manifest, cách nhận diện các
  nhóm lỗ hổng phổ biến trong mã thật, và cách dùng các công cụ apktool, JADX, MobSF.
- **Về đánh giá:** một con số đẹp trên dữ liệu quen thuộc không có nhiều ý nghĩa; cần đánh giá trên dữ liệu mới, gán nhãn có lý
  do và công bố rõ quy ước gán nhãn. Ngay cả tài liệu đáp án cũng cần được kiểm chứng.
- **Về quy trình làm việc:** quản lý mã nguồn bằng Git, lưu lại mọi lần chạy kèm minh chứng, và viết bộ kiểm thử hồi quy giúp
  sửa luật mà không vô tình làm hỏng khả năng phát hiện đã có.
- **Về đạo đức nghề nghiệp:** chỉ phân tích ứng dụng được phép, không gửi yêu cầu tới máy chủ của bên thứ ba, và thông báo có
  trách nhiệm cho nhà phát triển khi tìm thấy lỗ hổng.

# KẾT LUẬN

**1. Kết quả đạt được**

Trong thời gian thực tập tại Công ty BetaSoft, em đã hoàn thành các nhiệm vụ được giao:

- Tìm hiểu các nhóm lỗ hổng theo OWASP Mobile Top 10 – 2024 và OWASP API Security Top 10 – 2023, kỹ thuật dịch ngược và phân
  tích tĩnh ứng dụng Android.
- Dựng môi trường làm việc với JADX, apktool và MobSF; phân tích thủ công InsecureBankv2, tìm được 11 nhóm điểm yếu thuộc 8 hạng
  mục OWASP và lập được bản đồ điểm cuối API.
- Xây dựng công cụ `apiscan` chạy bằng một lệnh, có 20 luật, bảy kỹ thuật giảm báo nhầm theo ngữ cảnh, tự suy phạm vi mã, điểm
  tin cậy cho từng cảnh báo, báo cáo HTML/JSON và bản đồ điểm cuối API.
- Đánh giá công cụ trung thực trên 19 ứng dụng mã nguồn mở với 589 nhãn có lý do và chín đợt holdout; đối chứng với MobSF trên
  cùng định nghĩa nhãn.

**2. Hạn chế của bài báo cáo**

- Precision trên ứng dụng mới (2,8–40% qua các đợt) chưa đạt mục tiêu 50%; luật dựa trên mẫu vẫn gặp lớp báo nhầm mới ở mỗi
  lĩnh vực ứng dụng.
- Việc gán nhãn do một người thực hiện; recall trên ứng dụng thực tế chưa đo được.
- Công cụ chưa được áp dụng trên ứng dụng của công ty vì cần sự đồng ý bằng văn bản; phần kiểm thử động chưa được thực hiện.

**3. Hướng phát triển**

- Mở rộng phân tích luồng dữ liệu ra ngoài phạm vi một tệp, và cải tiến bộ suy phạm vi cho mã bị R8 dời vào package mặc định.
- Bổ sung chế độ quét hàng loạt nhiều tệp APK kèm bảng tổng hợp, cơ chế bỏ qua cảnh báo đã xác nhận và cấu hình luật bằng tệp.
- Khi được phép, áp dụng công cụ vào quy trình phát hành ứng dụng của công ty và kết hợp kiểm thử động trên hệ thống được phép.

# TÀI LIỆU THAM KHẢO

[1] OWASP Foundation, "OWASP Mobile Top 10 – 2024", https://owasp.org/www-project-mobile-top-10/.

[2] OWASP Foundation, "OWASP API Security Top 10 – 2023", https://owasp.org/API-Security/editions/2023/en/0x11-t10/.

[3] Google, "Application fundamentals — Android Developers", https://developer.android.com/guide/components/fundamentals.

[4] Google, "Network security configuration — Android Developers", https://developer.android.com/privacy-and-security/security-config.

[5] iBotPeaches, "Apktool — A Tool for Reverse Engineering Android APK Files", https://apktool.org/.

[6] Skylot, "JADX — Dex to Java Decompiler", https://github.com/skylot/jadx.

[7] S. Arzt và cộng sự, "FlowDroid: Precise Context, Flow, Field, Object-sensitive and Lifecycle-aware Taint Analysis for Android Apps", PLDI 2014, pp. 259–269.

[8] MobSF Development Team, "Mobile Security Framework (MobSF)", https://github.com/MobSF/Mobile-Security-Framework-MobSF.

[9] V.-P. Ranganath, J. Mitra, "Are Free Android App Security Analysis Tools Effective in Detecting Known Vulnerabilities?", Empirical Software Engineering, Vol. 25, 2020, pp. 178–219.

[10] D. Shetty, "Android-InsecureBankv2", https://github.com/dineshshetty/Android-InsecureBankv2.

[11] F-Droid, "F-Droid — Free and Open Source Android App Repository", https://f-droid.org/.
