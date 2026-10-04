# LỜI MỞ ĐẦU

**Tính cấp thiết của đề tài.** Ứng dụng di động ngày nay giữ những dữ liệu nhạy cảm nhất của người dùng: thông tin đăng
nhập, dữ liệu tài chính, tin nhắn, dữ liệu sức khoẻ. Trên nền tảng Android, mỗi ứng dụng được phân phối dưới dạng một tệp
APK mà bất kỳ ai cũng có thể tải về và mở ra. Điều này có hai mặt. Kẻ tấn công có thể dịch ngược tệp APK để tìm khoá bí
mật, điểm cuối API ẩn hay thành phần bị mở cho ứng dụng khác gọi tới. Ngược lại, người kiểm thử bảo mật có thể dùng chính
kỹ thuật đó để phát hiện và khắc phục các điểm yếu trước khi ứng dụng đến tay người dùng. Kỹ thuật này gọi là phân tích
tĩnh: kiểm tra ứng dụng bằng cách đọc mã và cấu hình mà không cần chạy ứng dụng.

Danh sách OWASP Mobile Top 10 phiên bản 2024 [1] cho thấy phần lớn các nhóm rủi ro hàng đầu của ứng dụng di động có dấu
hiệu nằm ngay trong tệp APK: thông tin xác thực viết cứng trong mã, cấu hình cho phép giao tiếp không mã hoá, thành phần
exported không được bảo vệ, lưu trữ dữ liệu nhạy cảm không an toàn, hay sử dụng mật mã sai cách. Nắm vững kỹ thuật phân
tích tĩnh vì vậy là kiến thức cơ sở cần thiết cho sinh viên chuyên ngành An toàn thông tin muốn làm việc trong lĩnh vực
kiểm thử bảo mật ứng dụng di động.

**Mục tiêu của chuyên đề.** Chuyên đề hướng tới ba mục tiêu:

1. Hệ thống hoá kiến thức nền tảng về kiến trúc ứng dụng Android, cấu trúc tệp APK, các cơ chế bảo mật của nền tảng và
   các nhóm lỗ hổng theo OWASP Mobile Top 10 – 2024.
2. Tìm hiểu kỹ thuật phân tích tĩnh mà các công cụ tự động sử dụng để phát hiện lỗ hổng ứng dụng Android: dịch ngược, các
   kỹ thuật phát hiện lỗ hổng, các công cụ phổ biến và giới hạn của phương pháp.
3. Thực hành phân tích tĩnh một ứng dụng có lỗ hổng có chủ đích (InsecureBankv2), tập trung vào các điểm yếu liên quan
   tới giao tiếp API (thông tin xác thực, kênh truyền, điểm cuối ẩn, thành phần exported); ánh xạ các điểm yếu tìm được vào
   OWASP Mobile Top 10 – 2024, so sánh khả năng của ba công cụ và đề xuất biện pháp khắc phục.

**Đối tượng và phạm vi.** Đối tượng nghiên cứu là các kỹ thuật và công cụ phân tích tĩnh tệp APK. Phạm vi thực hành giới
hạn ở ứng dụng InsecureBankv2 [14], một ứng dụng ngân hàng được xây dựng có chủ đích để chứa lỗ hổng phục vụ học tập. Chuyên
đề chỉ phân tích tĩnh tệp APK, không chạy ứng dụng và không gửi yêu cầu tới bất kỳ máy chủ nào. Các lỗ hổng chỉ phát hiện
được khi ứng dụng chạy (phân tích động) hoặc nằm ở phía máy chủ không thuộc phạm vi chuyên đề.

**Phương pháp thực hiện.** Chuyên đề kết hợp nghiên cứu tài liệu (tài liệu chính thức của Android, các tiêu chuẩn OWASP,
tài liệu của công cụ, bài báo khoa học) với thực nghiệm trên máy tính cá nhân. Mọi con số trong chương thực nghiệm đều thu
từ lần chạy thật, kèm tập lệnh để tái lập.

**Bố cục.** Ngoài lời mở đầu và kết luận, báo cáo gồm ba chương:

- Chương 1 trình bày tổng quan về ứng dụng Android và bảo mật ứng dụng di động: kiến trúc nền tảng, cấu trúc tệp APK,
  các thành phần ứng dụng, các cơ chế bảo mật và danh sách OWASP Mobile Top 10 – 2024.
- Chương 2 trình bày kỹ thuật phân tích tĩnh ứng dụng Android: so sánh với phân tích động, quy trình dịch ngược, các kỹ
  thuật phát hiện lỗ hổng, các công cụ phổ biến và những thách thức của phương pháp.
- Chương 3 thực hành phân tích tĩnh InsecureBankv2: quy trình, các điểm yếu tìm được, so sánh ba công cụ, thử nghiệm về
  báo nhầm khi tìm kiếm theo mẫu và đề xuất khắc phục.

# CHƯƠNG 1. TỔNG QUAN VỀ ỨNG DỤNG ANDROID VÀ BẢO MẬT ỨNG DỤNG DI ĐỘNG

Chương này trình bày các kiến thức nền tảng cần có trước khi phân tích một ứng dụng Android: ứng dụng được đóng gói như
thế nào, gồm những thành phần nào, giao tiếp với ứng dụng khác ra sao, nền tảng cung cấp những cơ chế bảo vệ nào, và các
nhóm rủi ro phổ biến nhất theo OWASP.

## 1.1. Kiến trúc nền tảng Android

Android là hệ điều hành mã nguồn mở xây dựng trên nhân Linux. Kiến trúc của nền tảng gồm nhiều tầng: nhân Linux quản lý
tiến trình, bộ nhớ và trình điều khiển phần cứng; tầng trừu tượng phần cứng; môi trường thực thi Android Runtime (ART) cùng
các thư viện gốc; khung ứng dụng (Android Framework) cung cấp các dịch vụ hệ thống như quản lý Activity, quản lý gói,
quản lý thông báo; và trên cùng là các ứng dụng [4], [9].

Ứng dụng Android thường được viết bằng Java hoặc Kotlin. Mã nguồn được biên dịch thành bytecode Java, sau đó được chuyển
thành bytecode Dalvik và đóng gói trong các tệp `classes.dex` [16]. Từ Android 5.0, ART thay thế máy ảo Dalvik. ART biên dịch
bytecode Dalvik thành mã máy khi cài đặt hoặc khi chạy, nhưng định dạng DEX trong tệp APK vẫn giữ nguyên. Đặc điểm này
quan trọng với phân tích tĩnh: bytecode Dalvik giữ lại khá nhiều thông tin của mã nguồn gốc (tên lớp, tên phương thức,
hằng chuỗi, kiểu dữ liệu), nên có thể dịch ngược về mã Java gần đúng.

Nền tảng cô lập các ứng dụng với nhau bằng cơ chế hộp cát (sandbox). Mỗi ứng dụng khi cài đặt được cấp một mã định danh
người dùng Linux (UID) riêng và chạy trong tiến trình riêng. Dữ liệu trong thư mục riêng của ứng dụng
(`/data/data/<tên gói>`) chỉ tiến trình mang UID đó truy cập được [9]. Vì vậy, phần lớn lỗ hổng của ứng dụng Android không
đến từ việc phá vỡ sandbox, mà đến từ việc chính ứng dụng tự mở dữ liệu hoặc chức năng ra ngoài sandbox: lưu dữ liệu ở
bộ nhớ dùng chung, mở thành phần cho ứng dụng khác gọi tới, hay gửi dữ liệu qua kênh không mã hoá.

## 1.2. Cấu trúc tệp APK

Tệp APK (Android Package) thực chất là một tệp nén định dạng ZIP chứa toàn bộ những gì cần để cài đặt ứng dụng (Hình
1.1, Bảng 1.1).

![Hình 1.1. Cấu trúc của một tệp APK](hinh/hinh1_1_cau_truc_apk.png)

*Hình 1.1. Cấu trúc của một tệp APK*

*Bảng 1.1. Các thành phần chính của tệp APK và giá trị đối với phân tích tĩnh*

| Thành phần | Nội dung | Giá trị đối với phân tích tĩnh |
|---|---|---|
| `AndroidManifest.xml` | Tên gói, phiên bản SDK, quyền, khai báo các thành phần, cờ cấu hình (`allowBackup`, `debuggable`, `usesCleartextTraffic`…) | Nguồn chính để tìm lỗi cấu hình và bề mặt tấn công qua thành phần exported |
| `classes*.dex` | Bytecode Dalvik của toàn bộ mã ứng dụng và thư viện | Dịch ngược để tìm khoá viết cứng, URL, cách dùng mật mã, cách lưu dữ liệu |
| `resources.arsc`, `res/` | Chuỗi, bố cục giao diện, tệp XML cấu hình (gồm network security config) | Tìm khoá/URL trong tài nguyên, cấu hình mạng |
| `assets/` | Tệp thô ứng dụng tự đọc (cấu hình, cơ sở dữ liệu mẫu, mã JavaScript) | Có thể chứa bí mật hoặc mã web nhúng |
| `lib/<abi>/` | Thư viện native (`.so`) cho từng kiến trúc CPU | Cần công cụ phân tích mã máy; ngoài phạm vi dịch ngược Java |
| `META-INF/` và khối chữ ký | Chữ ký theo lược đồ v1 (JAR) và khối chữ ký v2/v3 | Kiểm tra lược đồ ký, chứng chỉ ký |

Tệp `AndroidManifest.xml` và các tệp XML trong `res/` được lưu ở dạng XML nhị phân, không đọc trực tiếp được bằng trình
soạn thảo văn bản; cần công cụ giải mã như apktool để chuyển về dạng văn bản (mục 2.2).

Về chữ ký, Android hỗ trợ nhiều lược đồ ký APK [7]. Lược đồ v1 dựa trên chữ ký JAR, chỉ bảo vệ từng tệp trong ZIP, và là
gốc của lỗ hổng Janus trên các phiên bản Android cũ. Lược đồ v2 (từ Android 7.0) và v3 (từ Android 9, hỗ trợ xoay vòng
khoá) ký toàn bộ tệp APK. Chữ ký bảo đảm bản cập nhật đến từ cùng một nhà phát triển, nhưng không ngăn được việc dịch
ngược: bất kỳ ai cũng đọc được nội dung tệp APK.

## 1.3. Các thành phần ứng dụng và giao tiếp liên tiến trình

Một ứng dụng Android được xây dựng từ bốn loại thành phần, mỗi loại là một điểm vào mà hệ thống hoặc ứng dụng khác có
thể kích hoạt [4] (Hình 1.2):

- **Activity:** một màn hình giao diện. Ứng dụng khác có thể mở Activity bằng `startActivity()` nếu Activity đó cho phép.
- **Service:** thành phần chạy tác vụ nền không có giao diện, ví dụ phát nhạc hay đồng bộ dữ liệu.
- **BroadcastReceiver:** thành phần nhận thông báo sự kiện (broadcast) từ hệ thống hoặc từ ứng dụng khác.
- **ContentProvider:** thành phần chia sẻ dữ liệu có cấu trúc, được truy cập qua URI dạng `content://` bằng các thao tác
  truy vấn, thêm, sửa, xoá.

![Hình 1.2. Các thành phần ứng dụng và giao tiếp giữa hai ứng dụng](hinh/hinh1_2_thanh_phan_ipc.png)

*Hình 1.2. Các thành phần ứng dụng và giao tiếp giữa hai ứng dụng*

Các thành phần giao tiếp với nhau qua đối tượng **Intent**, một thông điệp mô tả hành động cần thực hiện cùng dữ liệu
kèm theo (extra). Intent tường minh chỉ rõ thành phần đích; Intent ngầm định chỉ mô tả hành động và để hệ thống chọn thành
phần phù hợp dựa trên bộ lọc `<intent-filter>` khai báo trong Manifest.

Thuộc tính **`android:exported`** quyết định một thành phần có nhận lời gọi từ ứng dụng khác hay không. Trước Android 12,
thành phần có `<intent-filter>` mặc định là exported nếu không khai báo; từ Android 12, ứng dụng nhắm tới API 31 trở lên
bắt buộc phải khai báo rõ thuộc tính này [15]. Một thành phần exported mà không có thuộc tính `android:permission` có thể
bị bất kỳ ứng dụng nào trên thiết bị gọi tới. Nếu thành phần đó tin tưởng dữ liệu trong Intent, hoặc thực hiện thao tác
nhạy cảm mà không kiểm tra người gọi, kẻ tấn công có thể lợi dụng nó: mở màn hình đáng lẽ chỉ hiện sau khi đăng nhập,
đọc dữ liệu qua ContentProvider, hay kích hoạt chức năng qua BroadcastReceiver. Tuy nhiên, không phải thành phần exported
nào cũng là lỗ hổng: Activity khởi chạy (LAUNCHER), dịch vụ đồng bộ hay receiver của widget buộc phải exported theo thiết
kế của nền tảng. Phân biệt hai trường hợp này là một trong những khó khăn chính của phân tích tĩnh (mục 2.5).

## 1.4. Các cơ chế bảo mật của nền tảng liên quan tới phân tích tĩnh

Bên cạnh sandbox, nền tảng Android cung cấp nhiều cơ chế bảo mật mà nhà phát triển phải cấu hình đúng. Các cơ chế dưới
đây đều được khai báo trong tệp APK, nên phân tích tĩnh có thể kiểm tra trực tiếp.

**Mô hình quyền (permission).** Ứng dụng khai báo quyền cần dùng bằng `<uses-permission>`. Quyền được chia theo mức bảo
vệ (protection level): `normal` được cấp tự động, `dangerous` cần người dùng đồng ý, `signature` chỉ cấp cho ứng dụng ký
cùng chứng chỉ. Ứng dụng cũng có thể tự định nghĩa quyền để bảo vệ thành phần exported của mình; khi đó mức bảo vệ của
quyền quyết định ai được gọi thành phần.

**Cấu hình an toàn mạng (network security configuration).** Từ Android 7.0, ứng dụng có thể khai báo một tệp XML để cấu
hình chính sách mạng: có cho phép giao tiếp HTTP không mã hoá (cleartext) hay không, tin tưởng những chứng chỉ gốc nào,
có ghim chứng chỉ (certificate pinning) hay không, áp dụng cho toàn ứng dụng hay từng tên miền [5]. Với ứng dụng nhắm tới
Android 9 (API 28) trở lên, giao tiếp cleartext bị chặn theo mặc định; ứng dụng nhắm tới API thấp hơn thì vẫn được phép.
Cũng từ Android 7.0, ứng dụng nhắm tới API 24 trở lên mặc định không tin chứng chỉ gốc do người dùng tự cài, trừ khi cấu
hình cho phép.

**Sao lưu dữ liệu.** Thuộc tính `android:allowBackup` (mặc định `true`) cho phép sao lưu dữ liệu ứng dụng [6]. Trên các
phiên bản Android cũ, người có quyền truy cập vật lý và bật gỡ lỗi USB có thể dùng lệnh `adb backup` để trích toàn bộ dữ
liệu riêng của ứng dụng (cơ sở dữ liệu, SharedPreferences) mà không cần root. Từ Android 12, với ứng dụng nhắm tới API 31
trở lên, `adb backup` không còn lấy được dữ liệu ứng dụng, trừ ứng dụng đặt cờ `debuggable`.

**Cờ gỡ lỗi.** Thuộc tính `android:debuggable="true"` cho phép gắn trình gỡ lỗi vào tiến trình và chạy lệnh trong ngữ cảnh
của ứng dụng (`run-as`), tức là đọc được toàn bộ dữ liệu riêng. Cờ này không được phép xuất hiện trong bản phát hành.

**Lưu trữ dữ liệu.** Ứng dụng có thể lưu dữ liệu ở bộ nhớ riêng (thư mục riêng, SharedPreferences, SQLite) hoặc bộ nhớ
ngoài dùng chung. Trên các phiên bản Android trước khi có cơ chế lưu trữ theo phạm vi (scoped storage), tệp ở bộ nhớ ngoài
có thể bị bất kỳ ứng dụng nào có quyền đọc bộ nhớ truy cập. Các chế độ `MODE_WORLD_READABLE` và `MODE_WORLD_WRITEABLE` cho
phép mọi ứng dụng đọc/ghi tệp riêng; hai chế độ này đã bị loại bỏ từ API 17 và gây lỗi `SecurityException` với ứng dụng
nhắm tới API 24 trở lên. Dữ liệu bí mật nên được bảo vệ bằng khoá lưu trong Android Keystore, nơi khoá không thể trích
xuất ra khỏi thiết bị.

**Làm rối mã.** Công cụ R8 (trước đây là ProGuard) trong quá trình build có thể thu gọn mã, đổi tên lớp và phương thức
thành tên ngắn vô nghĩa [8]. Làm rối mã không phải biện pháp bảo vệ bí mật (hằng chuỗi vẫn còn nguyên), nhưng làm tăng
đáng kể công sức đọc hiểu mã dịch ngược.

## 1.5. OWASP Mobile Top 10 – 2024 và bộ tiêu chuẩn MASVS/MASTG

OWASP (Open Worldwide Application Security Project) là tổ chức phi lợi nhuận về an toàn ứng dụng. Danh sách OWASP Mobile
Top 10 phiên bản 2024 [1] là bản cập nhật lớn đầu tiên kể từ năm 2016, xếp hạng mười nhóm rủi ro phổ biến nhất của ứng
dụng di động (Bảng 1.2). Cột cuối của bảng là đánh giá của chuyên đề về khả năng phát hiện dấu hiệu của từng nhóm bằng
phân tích tĩnh, dựa trên nội dung của từng nhóm và các cơ chế đã trình bày ở mục 1.4.

*Bảng 1.2. OWASP Mobile Top 10 – 2024 và khả năng phát hiện bằng phân tích tĩnh*

| Mã | Tên rủi ro | Ví dụ dấu hiệu trong tệp APK | Phân tích tĩnh |
|---|---|---|---|
| M1 | Improper Credential Usage | Mật khẩu, khoá API viết cứng trong mã hoặc tài nguyên | Tốt |
| M2 | Inadequate Supply Chain Security | Thư viện bên thứ ba lỗi thời hoặc có lỗ hổng đã biết | Một phần (nhận diện thư viện) |
| M3 | Insecure Authentication/Authorization | Điểm cuối đăng nhập ẩn, kiểm tra quyền chỉ ở phía ứng dụng | Một phần |
| M4 | Insufficient Input/Output Validation | Truy vấn SQL ghép chuỗi, WebView nạp dữ liệu không kiểm tra | Một phần |
| M5 | Insecure Communication | URL `http://`, cấu hình cho phép cleartext, bỏ qua kiểm tra chứng chỉ | Tốt |
| M6 | Inadequate Privacy Controls | Thu thập dữ liệu cá nhân, ghi dữ liệu cá nhân vào log | Một phần |
| M7 | Insufficient Binary Protections | Không làm rối mã, không phát hiện root/giả mạo | Tốt |
| M8 | Security Misconfiguration | `debuggable`, `allowBackup`, thành phần exported không bảo vệ | Tốt |
| M9 | Insecure Data Storage | Dữ liệu nhạy cảm trong SharedPreferences, bộ nhớ ngoài, log | Tốt (dấu hiệu) |
| M10 | Insufficient Cryptography | Khoá viết cứng, IV cố định, thuật toán/chế độ yếu (DES, ECB, MD5) | Tốt |

Bên cạnh danh sách Top 10 mang tính nhận thức, OWASP còn duy trì hai tài liệu chi tiết hơn. MASVS (Mobile Application
Security Verification Standard) [2] là tiêu chuẩn yêu cầu bảo mật, chia theo các nhóm như lưu trữ (STORAGE), mật mã
(CRYPTO), xác thực (AUTH), mạng (NETWORK), nền tảng (PLATFORM), mã nguồn (CODE) và chống dịch ngược (RESILIENCE). MASTG
(Mobile Application Security Testing Guide) [3] là hướng dẫn kiểm thử, mô tả cách kiểm tra từng yêu cầu bằng phân tích
tĩnh và phân tích động. Trong chuyên đề này, OWASP Mobile Top 10 – 2024 được dùng để phân loại lỗ hổng, còn MASTG được dùng
làm tài liệu tham khảo cho quy trình kiểm thử.

## 1.6. Kết luận chương 1

Chương 1 đã trình bày kiến trúc nền tảng Android, cấu trúc tệp APK, bốn loại thành phần ứng dụng cùng cơ chế giao tiếp qua
Intent, các cơ chế bảo mật của nền tảng và danh sách OWASP Mobile Top 10 – 2024. Điểm then chốt rút ra là phần lớn dấu hiệu
lỗ hổng của ứng dụng Android nằm ngay trong tệp APK: trong Manifest (thành phần exported, cờ cấu hình), trong tài nguyên
(cấu hình mạng) và trong bytecode (khoá viết cứng, cách dùng mật mã, cách lưu dữ liệu). Đây là cơ sở để phân tích tĩnh trở
thành bước đầu tiên của quy trình kiểm thử bảo mật ứng dụng di động, được trình bày ở Chương 2.

# CHƯƠNG 2. KỸ THUẬT PHÂN TÍCH TĨNH ỨNG DỤNG ANDROID

Chương này trình bày khái niệm phân tích tĩnh, quy trình dịch ngược tệp APK, các kỹ thuật phát hiện lỗ hổng từ đơn giản
tới phức tạp, các công cụ phổ biến và những thách thức khiến phân tích tĩnh vừa bỏ sót vừa báo nhầm.

## 2.1. Phân tích tĩnh và phân tích động

Phân tích tĩnh (static analysis) là việc kiểm tra một chương trình mà không thực thi nó, bằng cách đọc mã nguồn, mã trung
gian hoặc tệp cấu hình. Phân tích động (dynamic analysis) ngược lại, quan sát hành vi của chương trình khi chạy: lưu lượng
mạng, tệp được ghi, lời gọi hàm. Với ứng dụng Android, phân tích động thường cần máy ảo hoặc thiết bị thật, máy chủ uỷ
nhiệm (proxy) như Burp Suite để chặn lưu lượng, và công cụ can thiệp thời gian chạy như Frida. Hai phương pháp bổ sung cho
nhau (Bảng 2.1).

*Bảng 2.1. So sánh phân tích tĩnh và phân tích động ứng dụng Android*

| Tiêu chí | Phân tích tĩnh | Phân tích động |
|---|---|---|
| Đầu vào | Tệp APK | Ứng dụng đang chạy trên thiết bị/máy ảo |
| Độ phủ mã | Toàn bộ mã, kể cả nhánh hiếm khi chạy | Chỉ những nhánh được kích hoạt khi thử |
| Hạ tầng cần có | Máy tính và công cụ dịch ngược | Thiết bị/máy ảo, proxy, công cụ can thiệp, máy chủ đích |
| Tốc độ, tự động hoá | Nhanh, dễ tự động hoá hàng loạt | Chậm hơn, cần kịch bản tương tác |
| Điểm mạnh | Khoá viết cứng, cấu hình sai, mật mã yếu, thành phần exported | Lỗi phía máy chủ, xác thực/phân quyền, dữ liệu thực sự được gửi/ghi |
| Điểm yếu | Báo nhầm cao; khó với mã làm rối, mã nạp động, mã native | Bỏ sót nhánh không được kích hoạt; bị cản bởi ghim chứng chỉ, phát hiện root |
| Yêu cầu pháp lý | Chỉ đọc tệp APK | Gửi yêu cầu tới máy chủ — cần sự cho phép của chủ ứng dụng |

Phân tích tĩnh vì vậy thường là bước đầu tiên: nó nhanh, không cần hạ tầng, không tác động tới hệ thống của người khác,
và chỉ ra những vị trí đáng nghi để phân tích động kiểm chứng sau.

## 2.2. Dịch ngược ứng dụng Android

Bước đầu tiên của phân tích tĩnh là đưa tệp APK về dạng con người đọc được. Có hai hướng dịch ngược bổ sung cho nhau
(Hình 2.1).

![Hình 2.1. Hai hướng dịch ngược tệp APK](hinh/hinh2_1_dich_nguoc.png)

*Hình 2.1. Hai hướng dịch ngược tệp APK*

**Giải mã tài nguyên và hợp ngữ smali bằng apktool.** Apktool [11] giải mã `AndroidManifest.xml` và các tệp XML nhị phân
trong `res/` về dạng văn bản gần như nguyên bản, đồng thời chuyển bytecode DEX thành mã **smali**, một ngôn ngữ hợp ngữ cho
máy ảo Dalvik. Mã smali phản ánh chính xác từng lệnh bytecode, nên có thể sửa rồi đóng gói lại thành APK mới (dùng trong
kiểm thử chống giả mạo), nhưng khó đọc với khối lượng mã lớn. Ví dụ, một phép gán hằng chuỗi trong Java trở thành lệnh
`const-string` trong smali:

```
const-string v0, "This is the super secret key 123"
```

**Dịch ngược về mã Java bằng JADX.** JADX [12] dịch bytecode DEX trực tiếp về mã nguồn Java gần đúng, dễ đọc hơn smali nhiều
lần. Mã thu được không giống hệt mã gốc: tên biến cục bộ có thể bị mất, cấu trúc điều khiển có thể bị viết lại, và một số
phương thức phức tạp có thể không dịch ngược được. Tuy nhiên, với mục đích tìm lỗ hổng, mã Java gần đúng là đủ để đọc hiểu
logic, tìm hằng chuỗi và theo dõi luồng dữ liệu.

Trong thực hành, hai công cụ thường được dùng cùng nhau: apktool để đọc Manifest và tài nguyên, JADX để đọc mã. Kết quả
dịch ngược là đầu vào cho các kỹ thuật phát hiện lỗ hổng ở mục 2.3, dù người phân tích đọc thủ công hay công cụ quét tự
động.

## 2.3. Các kỹ thuật phát hiện lỗ hổng trong phân tích tĩnh

Các kỹ thuật phát hiện lỗ hổng có thể xếp theo độ phức tạp tăng dần như sau.

### 2.3.1. Phân tích cấu hình

Kỹ thuật đơn giản và đáng tin cậy nhất là đọc tệp cấu hình đã giải mã theo cấu trúc XML. Từ Manifest, có thể liệt kê các
cờ `debuggable`, `allowBackup`, `usesCleartextTraffic`, phiên bản SDK, và toàn bộ thành phần exported cùng permission bảo vệ
chúng. Từ tệp network security config, có thể biết ứng dụng có cho phép cleartext hay tin chứng chỉ do người dùng cài hay
không. Vì cấu hình có cấu trúc rõ ràng, kết quả ít bị nhầm. Khó khăn nằm ở việc diễn giải: cùng một cấu hình có thể là lỗ
hổng ở ứng dụng này nhưng là thiết kế bắt buộc ở ứng dụng khác (mục 1.3).

### 2.3.2. So khớp mẫu trên mã nguồn

Kỹ thuật phổ biến nhất trong các công cụ quét là so khớp mẫu: dùng biểu thức chính quy hoặc từ khoá để tìm các đoạn mã có
dấu hiệu nguy hiểm, ví dụ `Cipher.getInstance("AES/ECB…")`, chuỗi bắt đầu bằng `http://`, lời gọi `Log.d(` hay biến có tên
chứa `password`, `secret`, `key`. Ưu điểm là đơn giản, nhanh và dễ mở rộng: thêm một luật chỉ cần thêm một mẫu. Nhược
điểm là mẫu không hiểu ngữ cảnh. Chuỗi `"http://"` có thể là URL máy chủ thật, nhưng cũng có thể chỉ dùng để so sánh trong
hàm chuyển `http` thành `https`. Biến tên `PASSWORD_KEY` có thể chỉ là tên khoá trong SharedPreferences chứ không phải mật
khẩu. Do đó so khớp mẫu thường cho tỉ lệ báo nhầm cao; Chương 3 minh hoạ điều này bằng số liệu thật.

### 2.3.3. Phân tích cú pháp và luồng điều khiển

Thay vì xem mã như văn bản, công cụ có thể phân tích mã thành cây cú pháp trừu tượng (AST) hoặc đồ thị luồng điều khiển.
Khi đó luật có thể diễn đạt chính xác hơn: "lời gọi `Cipher.getInstance` với đối số là hằng chuỗi chứa `ECB`", thay vì
"dòng có chứa chữ ECB". Cách này loại được các trường hợp từ khoá nằm trong chú thích hay chuỗi không liên quan, nhưng chưa
biết được giá trị thực sự chảy vào lời gọi là gì.

### 2.3.4. Phân tích luồng dữ liệu và phân tích vết

Phân tích luồng dữ liệu theo dõi giá trị đi từ đâu tới đâu trong chương trình. Phân tích vết (taint analysis) là trường hợp
đặc biệt: đánh dấu dữ liệu từ một **nguồn** nhạy cảm (source), ví dụ mật khẩu người dùng nhập hay vị trí GPS, rồi kiểm tra
xem nó có chảy tới một **đích** nguy hiểm (sink) như lệnh ghi log, gửi SMS hay gửi qua mạng mà không qua bước làm sạch hay
không. FlowDroid [10] là công trình tiêu biểu cho Android: phân tích vết có xét tới vòng đời của các thành phần Android và
các lời gọi ngược (callback) do hệ thống kích hoạt. Phân tích luồng dữ liệu giảm báo nhầm đáng kể so với so khớp mẫu, nhưng
tốn nhiều tài nguyên tính toán, khó mở rộng cho ứng dụng lớn, và vẫn gặp khó với phản xạ (reflection) hay mã nạp động.

## 2.4. Các công cụ phân tích tĩnh phổ biến

Bảng 2.2 tóm tắt các công cụ được sử dụng trong chuyên đề.

*Bảng 2.2. Các công cụ phân tích tĩnh được sử dụng trong chuyên đề*

| Công cụ | Chức năng chính | Đầu ra | Mức tự động |
|---|---|---|---|
| apktool 2.9.3 [11] | Giải mã Manifest, tài nguyên; DEX ↔ smali; đóng gói lại | Thư mục Manifest, `res/`, `smali/` | Chỉ dịch ngược; người phân tích tự tìm lỗ hổng |
| JADX 1.5.0 [12] | Dịch ngược DEX về Java; giao diện có tìm kiếm, tham chiếu chéo | Thư mục mã Java hoặc giao diện duyệt mã | Chỉ dịch ngược; người phân tích tự tìm lỗ hổng |
| MobSF 4.5.4 [13] | Khung kiểm thử tự động: phân tích tĩnh (Manifest, mã, chứng chỉ, cấu hình mạng) và phân tích động | Báo cáo web/PDF/JSON có mức nghiêm trọng, ánh xạ OWASP/CWE | Tự động hoàn toàn với phần tĩnh |

MobSF (Mobile Security Framework) là công cụ mã nguồn mở phổ biến nhất cho kiểm thử ứng dụng di động. Với phân tích tĩnh,
MobSF tự giải nén và dịch ngược tệp APK, phân tích Manifest, chứng chỉ ký, cấu hình mạng, rồi chạy một bộ luật so khớp mẫu
trên mã Java để tìm khoá viết cứng, mật mã yếu, ghi log, truy vấn SQL thô và nhiều dấu hiệu khác. MobSF có một danh sách
đường dẫn lớp bị bỏ qua khi quét mã, mặc định gồm các tiền tố của thư viện phổ biến, nhằm giảm báo nhầm từ mã thư viện. Chương
3 cho thấy danh sách này có thể gây bỏ sót trong một trường hợp cụ thể.

Ngoài ba công cụ trên còn có nhiều công cụ khác như Androguard (thư viện Python phân tích APK), FlowDroid (phân tích vết),
hay các công cụ quét mã đa ngôn ngữ dùng luật dạng mẫu cú pháp. Nghiên cứu của Ranganath và Mitra [17] đánh giá 14 công cụ
phát hiện lỗ hổng Android miễn phí trên 42 lỗ hổng đã biết của bộ chuẩn Ghera: gộp tất cả công cụ lại cũng chỉ phát hiện
được 30/42 lỗ hổng. Kết quả này nhắc rằng không nên tin hoàn toàn vào một công cụ đơn lẻ.

## 2.5. Các thách thức của phân tích tĩnh

**Làm rối mã.** Khi tên lớp và phương thức bị R8 đổi thành `a`, `b`, `c`, người phân tích mất các gợi ý ngữ nghĩa, còn công
cụ dựa vào tên (ví dụ tìm lớp tên `CryptoUtils`) không còn hiệu quả. R8 còn có thể gộp mã thư viện vào package của ứng dụng,
làm nhoè ranh giới giữa mã ứng dụng và mã bên thứ ba.

**Mã thư viện bên thứ ba.** Một ứng dụng thực tế thường chứa mã của hàng chục tới hàng trăm thư viện, chiếm phần lớn số tệp
sau dịch ngược. Quét toàn bộ mã sẽ sinh nhiều cảnh báo thuộc về thư viện mà nhà phát triển ứng dụng không trực tiếp sửa được.
Bỏ qua mã thư viện thì lại có nguy cơ bỏ sót, nếu danh sách bỏ qua không chính xác.

**Mã nạp động, phản xạ và mã native.** Mã được tải về khi chạy, lời gọi qua reflection với tên lớp ghép từ chuỗi, hay logic
viết bằng C/C++ trong thư viện `.so` đều nằm ngoài tầm với của dịch ngược DEX.

**Báo nhầm và bỏ sót.** Hai đại lượng thường dùng để đánh giá một công cụ là **precision** (tỉ lệ cảnh báo đúng trong tổng
số cảnh báo, TP/(TP + FP)) và **recall** (tỉ lệ lỗ hổng thật được phát hiện, TP/(TP + FN)), trong đó TP là cảnh báo đúng, FP
là báo nhầm, FN là lỗ hổng bị bỏ sót. Công cụ dựa trên mẫu thường có recall khá nhưng precision thấp. Một báo cáo có quá
nhiều báo nhầm khiến người kiểm thử mất thời gian rà soát và dễ bỏ qua cả cảnh báo đúng.

**Lỗ hổng không có dấu hiệu tĩnh.** Một số lỗ hổng là sự **vắng mặt** của cơ chế bảo vệ (không ghim chứng chỉ, không kiểm
tra phân quyền phía máy chủ), hoặc chỉ biểu hiện khi chạy. Phân tích tĩnh trên tệp APK không phát hiện được các lỗ hổng phía
máy chủ.

## 2.6. Kết luận chương 2

Chương 2 đã trình bày khái niệm phân tích tĩnh trong tương quan với phân tích động, hai hướng dịch ngược tệp APK bằng
apktool và JADX, bốn nhóm kỹ thuật phát hiện lỗ hổng từ phân tích cấu hình tới phân tích vết, ba công cụ được sử dụng và các
thách thức của phương pháp. Kết luận chính là phân tích tĩnh rất hiệu quả với lỗi cấu hình và các dấu hiệu có cấu trúc rõ,
nhưng các kỹ thuật dựa trên mẫu dễ báo nhầm vì không hiểu ngữ cảnh. Chương 3 kiểm chứng các nhận định này trên một ứng dụng
cụ thể.

# CHƯƠNG 3. THỰC NGHIỆM PHÂN TÍCH TĨNH ỨNG DỤNG INSECUREBANKV2

Chương này áp dụng các kỹ thuật đã trình bày để phân tích tĩnh ứng dụng InsecureBankv2: mô tả ứng dụng và môi trường,
quy trình thực hiện, các điểm yếu tìm được kèm bằng chứng mã nguồn, so sánh ba công cụ, một thử nghiệm về báo nhầm khi tìm
kiếm theo mẫu và đề xuất khắc phục.

## 3.1. Ứng dụng đích và môi trường thực nghiệm

InsecureBankv2 [14] là ứng dụng ngân hàng mô phỏng do Dinesh Shetty xây dựng, chứa có chủ đích nhiều lỗ hổng phổ biến để
phục vụ học tập và đánh giá công cụ. Ứng dụng có các chức năng đăng nhập, xem tài khoản, chuyển tiền, xem sao kê và đổi mật
khẩu, giao tiếp với một máy chủ Python đi kèm. Chuyên đề chỉ phân tích tệp APK, không chạy ứng dụng và máy chủ. Thông tin
tệp APK và môi trường được ghi ở Bảng 3.1.

*Bảng 3.1. Thông tin ứng dụng đích và môi trường thực nghiệm*

| Mục | Giá trị |
|---|---|
| Tệp APK | `InsecureBankv2.apk`, 3.462.429 byte, 555 mục trong tệp ZIP, một tệp `classes.dex` |
| SHA-256 | `b18af2a0e44d7634bbcdf93664d9c78a2695e050393fcfbb5e8b91f902d194a4` |
| Tên gói | `com.android.insecurebankv2` |
| minSdkVersion / targetSdkVersion | 15 / 22 |
| Kết quả dịch ngược | JADX: 2.992 tệp Java, trong đó 14 tệp thuộc package ứng dụng; apktool: 6.529 tệp smali |
| Máy tính | MacBook Apple Silicon, macOS |
| Công cụ | JADX 1.5.0, apktool 2.9.3, MobSF 4.5.4 (Docker, chạy cục bộ) |

Một con số đáng chú ý: chỉ 14 trên 2.992 tệp Java (dưới 0,5%) là mã của chính ứng dụng; phần còn lại là thư viện của
Android và Google (thư viện hỗ trợ, quảng cáo, thanh toán). Tỉ lệ này ảnh hưởng trực tiếp tới số báo nhầm khi quét toàn bộ
mã (mục 3.5).

## 3.2. Quy trình thực hiện

Quy trình phân tích gồm sáu bước (Hình 3.1), dựa trên hướng dẫn của MASTG [3]:

![Hình 3.1. Quy trình phân tích tĩnh được áp dụng](hinh/hinh3_1_quy_trinh.png)

*Hình 3.1. Quy trình phân tích tĩnh được áp dụng*

1. Thu thập tệp APK và tính SHA-256 để bảo đảm mọi bước phân tích làm trên cùng một tệp.
2. Dịch ngược bằng hai công cụ:

```
apktool d InsecureBankv2.apk -o OUT_IB/apktool
jadx -d OUT_IB/jadx InsecureBankv2.apk
```

3. Rà soát `AndroidManifest.xml` và tài nguyên: cờ cấu hình, phiên bản SDK, thành phần exported.
4. Tìm kiếm theo mẫu trong mã Java (URL, lời gọi mật mã, log, SharedPreferences, bộ nhớ ngoài), rồi đọc mã quanh từng kết
   quả để hiểu ngữ cảnh.
5. Xác nhận điểm yếu bằng bằng chứng mã nguồn (tệp:dòng) và ánh xạ vào OWASP Mobile Top 10 – 2024.
6. Đề xuất biện pháp khắc phục.

Song song, tệp APK được đưa vào MobSF ở cấu hình mặc định để so sánh kết quả của một công cụ tự động với kết quả phân tích
thủ công.

## 3.3. Kết quả phân tích

### 3.3.1. Cấu hình trong Manifest

Manifest sau khi giải mã bằng apktool cho thấy ngay nhiều lỗi cấu hình ở thẻ `<application>`:

```
<application android:allowBackup="true" android:debuggable="true" ...>
```

- `android:debuggable="true"` trong bản phân phối: kẻ có quyền truy cập thiết bị có thể gắn trình gỡ lỗi và đọc dữ liệu
  riêng của ứng dụng (M8).
- `android:allowBackup="true"`, không có quy tắc giới hạn sao lưu: dữ liệu riêng, gồm SharedPreferences chứa thông tin đăng
  nhập (mục 3.3.4), trích xuất được bằng `adb backup` trên các phiên bản Android hỗ trợ (M8).
- `targetSdkVersion` là 22: ứng dụng không được hưởng các mặc định an toàn hơn của nền tảng, như chặn cleartext (API 28) và
  không tin chứng chỉ do người dùng cài (API 24) (M5).

Manifest khai báo sáu thành phần với `android:exported="true"` mà không có permission bảo vệ:

```
<activity android:exported="true" android:name="com.android.insecurebankv2.PostLogin"/>
<activity android:exported="true" android:name="com.android.insecurebankv2.DoTransfer"/>
<activity android:exported="true" android:name="com.android.insecurebankv2.ViewStatement"/>
<provider android:exported="true" android:name="com.android.insecurebankv2.TrackUserContentProvider" .../>
<receiver android:exported="true" android:name="com.android.insecurebankv2.MyBroadCastReceiver">
<activity android:exported="true" android:name="com.android.insecurebankv2.ChangePassword"/>
```

Bốn Activity `PostLogin`, `DoTransfer`, `ViewStatement` và `ChangePassword` là các màn hình chỉ được phép xuất hiện sau khi
đăng nhập, nhưng ứng dụng khác có thể mở thẳng chúng bằng Intent tường minh, bỏ qua màn hình đăng nhập (M8, M3).
`TrackUserContentProvider` không có permission; trong `DoLogin.java` (dòng 132–134), mỗi lần đăng nhập thành công ứng dụng
ghi tên người dùng vào provider này, nên ứng dụng khác có thể truy vấn danh sách tên người dùng qua URI
`content://com.android.insecurebankv2.TrackUserContentProvider/trackerusers`. Receiver `MyBroadCastReceiver` được phân tích
riêng ở mục 3.3.5. Ngược lại, `LoginActivity` có bộ lọc `MAIN/LAUNCHER` phải được mở từ trình khởi chạy, nên đó là thiết kế
bắt buộc chứ không phải lỗ hổng.

### 3.3.2. Khoá mã hoá viết cứng và IV cố định

Lớp `CryptoClass` chứa khoá AES và vector khởi tạo (IV) viết cứng (`CryptoClass.java`, dòng 22–23):

```
String key = "This is the super secret key 123";
byte[] ivBytes = {0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0};
```

Khoá dài 32 byte được dùng với `Cipher.getInstance("AES/CBC/PKCS5Padding")` để mã hoá mật khẩu người dùng. Thuật toán AES
không yếu, nhưng cách dùng thì sai ở hai điểm. Thứ nhất, khoá nằm trong mã nên bất kỳ ai dịch ngược APK đều có, tức là mọi
dữ liệu được "mã hoá" bằng khoá này đều giải mã được (M1, M10). Thứ hai, IV toàn số 0 cố định khiến cùng một bản rõ luôn cho
cùng một bản mã, làm lộ thông tin khi so sánh các bản mã (M10). Cùng hằng chuỗi này xuất hiện trong mã smali do apktool
sinh ra dưới dạng lệnh `const-string` (mục 2.2), cho thấy làm rối tên lớp không giúp che giấu bí mật dạng hằng chuỗi.

### 3.3.3. Giao tiếp không mã hoá và điểm cuối đăng nhập ẩn

Ba lớp gọi mạng đều dựng URL từ một trường giao thức là `"http://"`: `DoLogin.java` dòng 51, `DoTransfer.java` dòng 65,
`ChangePassword.java` dòng 57. Kết hợp với `targetSdkVersion` 22 và không có network security config, tên đăng nhập, mật khẩu
và lệnh chuyển tiền được gửi qua HTTP không mã hoá, có thể bị nghe lén hoặc sửa đổi trên đường truyền (M5).

Trong `DoLogin.java` (dòng 98–105), ứng dụng dựng hai yêu cầu tới `/login` và `/devlogin`, và chọn `/devlogin` khi tên đăng
nhập là `devadmin`:

```
HttpPost httppost2 = new HttpPost(... + "/devlogin");
if (DoLogin.this.username.equals("devadmin")) {
    httppost2.setEntity(new UrlEncodedFormEntity(nameValuePairs));
    responseBody = httpclient.execute(httppost2);
```

Đây là dấu hiệu của một điểm cuối dành cho nhà phát triển còn sót lại trong bản phân phối, một cửa hậu tiềm năng (M3).
Phân tích tĩnh chỉ cho thấy ứng dụng gọi tới điểm cuối này; muốn biết máy chủ xử lý nó ra sao cần kiểm thử động hoặc xem
mã máy chủ, nằm ngoài phạm vi chuyên đề.

### 3.3.4. Lưu trữ và ghi log dữ liệu nhạy cảm

Khi người dùng đăng nhập, hàm `saveCreds` trong `DoLogin.java` (dòng 140–149) lưu thông tin đăng nhập vào SharedPreferences:
tên đăng nhập chỉ được mã hoá Base64 (không phải mã hoá), còn mật khẩu được mã hoá AES bằng chính khoá viết cứng ở mục 3.3.2.
Ai lấy được tệp SharedPreferences, ví dụ qua `adb backup` nhờ `allowBackup="true"`, đều khôi phục được cả tên đăng nhập lẫn
mật khẩu (M9).

Dòng 115 của `DoLogin.java` ghi thẳng tên đăng nhập và mật khẩu vào nhật ký hệ thống:

```
Log.d("Successful Login:", ", account=" + DoLogin.this.username + ":" + DoLogin.this.password);
```

Trên các phiên bản Android cũ, ứng dụng có quyền `READ_LOGS` đọc được log của ứng dụng khác; người có quyền truy cập thiết bị
qua `adb logcat` cũng đọc được (M9).

Chức năng sao kê ghi tệp HTML ra bộ nhớ ngoài dùng chung (`DoTransfer.java` dòng 162 và 180, đường dẫn
`Environment.getExternalStorageDirectory() + "/Statements_" + …`). Màn hình `ViewStatement` (dòng 25–30) nạp lại chính tệp
này vào WebView qua URL `file://` và bật JavaScript. Ứng dụng khác có quyền ghi bộ nhớ ngoài có thể đọc sao kê, hoặc sửa tệp
để chèn mã JavaScript chạy trong WebView của ứng dụng (M9, M4).

### 3.3.5. BroadcastReceiver đổi mật khẩu

`MyBroadCastReceiver` là receiver exported, lắng nghe action `theBroadcast`. Khi nhận Intent có extra `phonenumber` và
`newpass`, receiver đọc SharedPreferences ở chế độ `1` (`MODE_WORLD_READABLE`, dòng 21), giải mã mật khẩu hiện tại bằng
khoá viết cứng, rồi gửi SMS chứa cả mật khẩu cũ và mới tới số điện thoại lấy từ Intent (dòng 32). Mật khẩu cũng được in ra
bằng `System.out.println` (dòng 31):

```
SharedPreferences settings = context.getSharedPreferences("mySharedPreferences", 1);
...
smsManager.sendTextMessage(textPhoneno, null, textMessage, null, null);
```

Vì receiver không có permission và không kiểm tra người gửi, bất kỳ ứng dụng nào cũng có thể gửi broadcast này để ứng dụng
gửi mật khẩu của người dùng tới một số điện thoại tuỳ ý. Đây là ví dụ điển hình cho việc nhiều điểm yếu nhỏ (thành phần
exported, khoá viết cứng, dữ liệu đọc chung) cộng lại thành một lỗ hổng nghiêm trọng (M8, M9, M1).

### 3.3.6. Tổng hợp

Ngoài các điểm trên, mã dịch ngược giữ nguyên tên lớp, tên phương thức có nghĩa (`CryptoClass`, `aesEncryptedString`,
`saveCreds`), cho thấy ứng dụng không được làm rối mã (M7). Ứng dụng có một hàm phát hiện root đơn giản trong `PostLogin`
(kiểm tra sự tồn tại của `Superuser.apk` và lệnh `su`), nhưng hàm này chỉ hiển thị thông báo chứ không ngăn ứng dụng chạy.
Bảng 3.2 tổng hợp các điểm yếu tìm được.

*Bảng 3.2. Tổng hợp các điểm yếu tìm được bằng phân tích tĩnh*

| STT | Điểm yếu | Bằng chứng | OWASP 2024 |
|---|---|---|---|
| 1 | Khoá AES viết cứng, IV toàn số 0 | `CryptoClass.java:22–23` | M1, M10 |
| 2 | Giao tiếp HTTP không mã hoá, targetSdk 22 | `DoLogin.java:51`, `DoTransfer.java:65`, `ChangePassword.java:57` | M5 |
| 3 | Điểm cuối `/devlogin` cho tài khoản `devadmin` | `DoLogin.java:98–105` | M3 |
| 4 | Thông tin đăng nhập trong SharedPreferences giải mã được | `DoLogin.java:140–149` | M9 |
| 5 | Ghi log tên đăng nhập và mật khẩu | `DoLogin.java:115`; `MyBroadCastReceiver.java:31` | M9 |
| 6 | Bốn Activity sau đăng nhập exported, không permission | `AndroidManifest.xml` | M8, M3 |
| 7 | ContentProvider exported lộ danh sách tên người dùng | `AndroidManifest.xml`; `DoLogin.java:132–134` | M8 |
| 8 | Receiver exported gửi mật khẩu qua SMS tới số tuỳ ý; đọc dữ liệu ở chế độ world-readable | `MyBroadCastReceiver.java:21–32` | M8, M9 |
| 9 | Sao kê ghi ra bộ nhớ ngoài, nạp lại vào WebView có JavaScript | `DoTransfer.java:162, 180`; `ViewStatement.java:25–30` | M9, M4 |
| 10 | `debuggable="true"`, `allowBackup="true"` | `AndroidManifest.xml` | M8 |
| 11 | Không làm rối mã | Tên lớp/hàm gốc trong mã dịch ngược | M7 |

## 3.4. So sánh khả năng của ba công cụ

Để so sánh, chuyên đề dùng sáu điểm yếu có dấu hiệu tĩnh rõ ràng làm thước đo chung: khoá viết cứng (1), giao tiếp không mã
hoá (2), điểm cuối `/devlogin` (3), thành phần exported (6–8), mật mã CBC với IV cố định (thuộc 1) và cờ `allowBackup` (10).
Kết quả ở Bảng 3.3. Thời gian của JADX và apktool là trung bình ba lần chạy; thời gian của MobSF tính từ lúc tải tệp lên tới
khi có báo cáo JSON.

*Bảng 3.3. Kết quả của ba công cụ trên sáu điểm yếu tĩnh của InsecureBankv2*

| Điểm yếu | JADX (đọc mã) | apktool (đọc Manifest/smali) | MobSF mặc định | MobSF sau khi chỉnh cấu hình |
|---|---|---|---|---|
| Khoá AES viết cứng | Có | Không (chỉ thấy hằng chuỗi, khó đọc) | Không | Có |
| Giao tiếp HTTP không mã hoá | Gợi ý (thấy `"http://"`, cần đọc thêm) | Không | Không | Không |
| CBC với IV cố định | Có | Không | Không | Một phần (chỉ cảnh báo CBC) |
| Thành phần exported | Có (qua Manifest JADX giải mã) | Có | Có | Có |
| Điểm cuối `/devlogin` | Có | Không | Không | Không |
| `allowBackup="true"` | Có | Có | Có | Có |
| **Tổng** | **5/6 + 1 gợi ý** | **2/6** | **2/6** | **3/6 + 1 một phần** |
| Thời gian | 22,9 giây | 7,8 giây | 24,4 giây | 16,9 giây (quét lại) |

Ba nhận xét rút ra từ bảng:

- **JADX và apktool chỉ làm lộ bằng chứng; người phân tích phải tự tìm lỗ hổng.** Con số 5/6 của JADX là kết quả của việc
  đọc mã thủ công theo quy trình ở mục 3.2, không phải kết quả tự động. apktool mạnh ở Manifest nhưng mã smali khó đọc.
- **MobSF ở cấu hình mặc định không báo được lỗ hổng nào trong mã của InsecureBankv2.** Nguyên nhân là danh sách đường dẫn
  bỏ qua khi quét mã của MobSF chứa tiền tố `com/android/` (vốn nhằm bỏ qua mã thư viện của Android), trùng với package
  `com.android.insecurebankv2` của ứng dụng. Khi bỏ tiền tố này khỏi cấu hình và quét lại, MobSF báo thêm khoá viết cứng,
  cảnh báo chế độ CBC, dữ liệu world-readable và việc ghi log. Đây là ví dụ cụ thể cho thách thức "bỏ qua mã thư viện" ở
  mục 2.5: một quy tắc hợp lý cho đa số ứng dụng lại gây bỏ sót toàn bộ ở một ứng dụng.
- **Không công cụ nào phát hiện được giao tiếp HTTP và điểm cuối `/devlogin` một cách tự động.** Cả hai đều cần hiểu ngữ cảnh
  của chuỗi trong mã: `"http://"` được nối với địa chỉ máy chủ ở đâu, và nhánh `devadmin` dẫn tới yêu cầu nào.

## 3.5. Thử nghiệm: tìm kiếm theo mẫu và vấn đề báo nhầm

Để định lượng nhận định "so khớp mẫu dễ báo nhầm" ở mục 2.3.2, chuyên đề đếm số dòng khớp sáu mẫu tìm kiếm điển hình trong
mã JADX, ở hai phạm vi: chỉ package của ứng dụng (14 tệp) và toàn bộ APK (2.992 tệp). Tập lệnh `thuc_nghiem_tim_mau.py` đi
kèm báo cáo tái lập được kết quả ở Bảng 3.4 và Hình 3.2.

*Bảng 3.4. Số dòng (số tệp) khớp mẫu trong mã dịch ngược của InsecureBankv2*

| Mẫu tìm kiếm | Package ứng dụng | Toàn APK | Điểm yếu thật liên quan |
|---|---|---|---|
| `http://` | 3 (3 tệp) | 38 (14 tệp) | 3 dòng, đều trong package ứng dụng |
| `Cipher.getInstance` | 2 (1 tệp) | 3 (2 tệp) | 2 dòng trong `CryptoClass` |
| `Log.[dievw](` | 1 (1 tệp) | 644 (146 tệp) | 1 dòng ghi mật khẩu trong `DoLogin` |
| `password` (không phân biệt hoa thường) | 70 (7 tệp) | 118 (17 tệp) | Vài dòng; phần lớn là tên biến, ID giao diện |
| `getExternalStorage` | 4 (2 tệp) | 12 (7 tệp) | 4 dòng của chức năng sao kê |
| `getSharedPreferences(…, 1)` | 1 (1 tệp) | 2 (2 tệp) | 1 dòng trong `MyBroadCastReceiver` |

![Hình 3.2. Số dòng khớp mẫu trong package ứng dụng và trên toàn APK](hinh/hinh3_2_tim_mau.png)

*Hình 3.2. Số dòng khớp mẫu trong package ứng dụng và trên toàn APK (thang logarit)*

Kết quả cho thấy hai nguồn báo nhầm khác nhau:

- **Mã thư viện.** Với mẫu `Log.*(`, cả APK có 644 dòng khớp trong 146 tệp, nhưng chỉ 1 dòng thuộc ứng dụng, và đó chính là
  dòng ghi mật khẩu. Nếu quét toàn bộ APK, người phân tích phải lọc 643 dòng không liên quan để tìm 1 dòng đáng chú ý. Mẫu
  `http://` cũng tương tự: 35 trong 38 dòng nằm ở thư viện.
- **Từ khoá không đủ ngữ cảnh.** Ngay trong 14 tệp của ứng dụng, mẫu `password` khớp 70 dòng, phần lớn là tên biến, nhãn giao
  diện và hằng ID trong `R.java`, chỉ vài dòng là nơi mật khẩu thực sự bị lưu hoặc ghi log.

Thử nghiệm này được thực hiện trên một ứng dụng nhỏ có lỗ hổng có chủ đích. Với ứng dụng thực tế có hàng nghìn tệp mã của
chính ứng dụng, số báo nhầm sẽ lớn hơn nhiều. Việc giới hạn phạm vi quét vào mã của ứng dụng và xét ngữ cảnh của từng kết
quả (giá trị được ghi log là gì, chuỗi `http://` được dùng để kết nối hay để so sánh) là hướng cải tiến tự nhiên cho các
công cụ quét tĩnh.

## 3.6. Đề xuất khắc phục

Bảng 3.5 đề xuất biện pháp khắc phục cho từng điểm yếu, theo khuyến nghị của MASVS [2] và tài liệu của Android [5], [6].

*Bảng 3.5. Đề xuất khắc phục các điểm yếu tìm được*

| Điểm yếu | Biện pháp khắc phục |
|---|---|
| Khoá viết cứng, IV cố định | Sinh khoá trong Android Keystore, không đưa khoá vào mã; dùng AES/GCM với IV ngẫu nhiên cho mỗi lần mã hoá |
| HTTP không mã hoá | Dùng HTTPS cho mọi điểm cuối; nâng `targetSdkVersion`; khai báo network security config với `cleartextTrafficPermitted="false"`; cân nhắc ghim chứng chỉ |
| Điểm cuối `/devlogin` | Gỡ mã và điểm cuối dành cho nhà phát triển khỏi bản phát hành; tách cấu hình theo biến thể build |
| Lưu thông tin đăng nhập | Không lưu mật khẩu; nếu cần duy trì phiên, lưu token có thời hạn bằng cơ chế mã hoá dựa trên Keystore |
| Ghi log dữ liệu nhạy cảm | Bỏ log chứa thông tin xác thực; loại bỏ lời gọi log ở bản phát hành bằng cấu hình R8 |
| Thành phần exported | Đặt `android:exported="false"` cho thành phần nội bộ; với thành phần cần chia sẻ, bảo vệ bằng permission mức `signature` và kiểm tra người gọi |
| Receiver gửi SMS | Không exported; không bao giờ gửi mật khẩu qua SMS; không dùng chế độ world-readable |
| Sao kê ở bộ nhớ ngoài | Lưu trong thư mục riêng của ứng dụng; tắt JavaScript và truy cập `file://` trong WebView khi không cần |
| `debuggable`, `allowBackup` | Tắt `debuggable` ở bản phát hành; đặt `allowBackup="false"` hoặc khai báo quy tắc loại trừ dữ liệu nhạy cảm |
| Không làm rối mã | Bật R8 cho bản phát hành (giảm thông tin cho người dịch ngược, nhưng không thay thế được việc không lưu bí mật trong mã) |

## 3.7. Kết luận chương 3

Chương 3 đã áp dụng quy trình phân tích tĩnh lên InsecureBankv2 và tìm được 11 nhóm điểm yếu thuộc 8 trong 10 hạng mục OWASP
Mobile Top 10 – 2024, mỗi điểm yếu đều có bằng chứng tệp:dòng. Kết quả so sánh cho thấy công cụ dịch ngược kết hợp với đọc
mã thủ công phát hiện được nhiều nhất (5/6 điểm yếu tĩnh và 1 gợi ý) nhưng tốn công. MobSF tự động hoàn toàn nhưng ở cấu
hình mặc định bỏ sót toàn bộ lỗ hổng trong mã vì một quy tắc bỏ qua thư viện. Thử nghiệm tìm kiếm theo mẫu cho thấy báo
nhầm đến từ hai nguồn: mã thư viện (643/644 dòng log nằm ngoài ứng dụng) và từ khoá thiếu ngữ cảnh.

# KẾT LUẬN

**Kết quả đạt được.** Chuyên đề đã hoàn thành ba mục tiêu đề ra:

1. Hệ thống hoá kiến thức nền tảng về kiến trúc Android, cấu trúc tệp APK, bốn loại thành phần ứng dụng và cơ chế giao tiếp
   qua Intent, các cơ chế bảo mật của nền tảng, cùng danh sách OWASP Mobile Top 10 – 2024 và mức độ phát hiện được của từng
   nhóm bằng phân tích tĩnh.
2. Trình bày kỹ thuật phân tích tĩnh ứng dụng Android: hai hướng dịch ngược bằng apktool và JADX, bốn nhóm kỹ thuật phát hiện
   lỗ hổng, các công cụ phổ biến và các thách thức của phương pháp.
3. Thực hành phân tích tĩnh InsecureBankv2: tìm được 11 nhóm điểm yếu thuộc 8 hạng mục OWASP, có bằng chứng mã nguồn và đề
   xuất khắc phục cụ thể; so sánh ba công cụ trên cùng thước đo; và định lượng vấn đề báo nhầm của tìm kiếm theo mẫu.

**Hạn chế.**
- Chuyên đề chỉ thực hành trên một ứng dụng có lỗ hổng có chủ đích. Ứng dụng này nhỏ, không làm rối mã, có lỗ hổng rõ ràng
  hơn nhiều so với ứng dụng thực tế.
- Chuyên đề chỉ dùng phân tích tĩnh, nên chưa kiểm chứng được các lỗ hổng phía máy chủ hay hành vi khi chạy, chẳng hạn máy
  chủ xử lý điểm cuối `/devlogin` thế nào.
- Việc tìm lỗ hổng bằng JADX phụ thuộc vào kỹ năng của người đọc mã, chưa phải quy trình tự động.

**Hướng phát triển.** Kết quả của chuyên đề là nền tảng để tiếp tục hướng nghiên cứu này ở đồ án tốt nghiệp, theo hai hướng:
- Tự động hoá quy trình phân tích tĩnh ở Chương 3 thành một công cụ.
- Giải quyết vấn đề báo nhầm đã định lượng ở mục 3.5 bằng cách giới hạn phạm vi mã và xét ngữ cảnh của từng cảnh báo, rồi
  đánh giá công cụ trên các ứng dụng mã nguồn mở thực tế thay vì chỉ trên ứng dụng có lỗ hổng có chủ đích.

# TÀI LIỆU THAM KHẢO

[1]. OWASP Foundation. OWASP Mobile Top 10 – 2024. Online: https://owasp.org/www-project-mobile-top-10/ [Truy cập: 4/10/2026].

[2]. OWASP Foundation. OWASP Mobile Application Security Verification Standard (MASVS). Online: https://mas.owasp.org/MASVS/ [Truy cập: 4/10/2026].

[3]. OWASP Foundation. OWASP Mobile Application Security Testing Guide (MASTG). Online: https://mas.owasp.org/MASTG/ [Truy cập: 4/10/2026].

[4]. Google. Application fundamentals — Android Developers. Online: https://developer.android.com/guide/components/fundamentals [Truy cập: 4/10/2026].

[5]. Google. Network security configuration — Android Developers. Online: https://developer.android.com/privacy-and-security/security-config [Truy cập: 4/10/2026].

[6]. Google. Back up user data with Auto Backup — Android Developers. Online: https://developer.android.com/identity/data/autobackup [Truy cập: 4/10/2026].

[7]. Android Open Source Project. Application signing. Online: https://source.android.com/docs/security/features/apksigning [Truy cập: 4/10/2026].

[8]. Google. Shrink, obfuscate, and optimize your app — Android Developers. Online: https://developer.android.com/build/shrink-code [Truy cập: 4/10/2026].

[9]. Elenkov, N. Android Security Internals: An In-Depth Guide to Android's Security Architecture. No Starch Press, 2014.

[10]. Arzt, S., Rasthofer, S., Fritz, C., Bodden, E., Bartel, A., Klein, J., Le Traon, Y., Octeau, D., McDaniel, P. FlowDroid: Precise Context, Flow, Field, Object-sensitive and Lifecycle-aware Taint Analysis for Android Apps. Proceedings of the 35th ACM SIGPLAN Conference on Programming Language Design and Implementation (PLDI), 2014, pp. 259–269.

[11]. iBotPeaches. Apktool — A Tool for Reverse Engineering Android APK Files. Online: https://apktool.org/ [Truy cập: 4/10/2026].

[12]. Skylot. JADX — Dex to Java Decompiler. GitHub. Online: https://github.com/skylot/jadx [Truy cập: 4/10/2026].

[13]. MobSF Development Team. Mobile Security Framework (MobSF). GitHub. Online: https://github.com/MobSF/Mobile-Security-Framework-MobSF [Truy cập: 4/10/2026].

[14]. Shetty, D. Android-InsecureBankv2. GitHub. Online: https://github.com/dineshshetty/Android-InsecureBankv2 [Truy cập: 4/10/2026].

[15]. Google. Behavior changes: Apps targeting Android 12 — Android Developers. Online: https://developer.android.com/about/versions/12/behavior-changes-12 [Truy cập: 4/10/2026].

[16]. Android Open Source Project. Dalvik executable format. Online: https://source.android.com/docs/core/runtime/dex-format [Truy cập: 4/10/2026].

[17]. Ranganath, V.-P., Mitra, J. Are Free Android App Security Analysis Tools Effective in Detecting Known Vulnerabilities?. Empirical Software Engineering, Vol. 25, 2020, pp. 178–219.
