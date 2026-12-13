# CHƯƠNG 3. CÀI ĐẶT VÀ ĐÁNH GIÁ CÔNG CỤ APISCAN

Chương 2 đã đặc tả yêu cầu, phần lõi phân tích và thiết kế của công cụ `apiscan`. Chương 3 trình bày cách cài đặt các
đặc tả đó và đánh giá công cụ trên ứng dụng có chủ đích InsecureBankv2 cùng các ứng dụng mã nguồn mở; môi trường thực
nghiệm được mô tả ở mục 3.3. `apiscan` là một công cụ phân tích tĩnh tệp
APK nhằm phát hiện dấu hiệu lỗ hổng, gắn nhãn OWASP Mobile Top 10 (2024) [1] cho cảnh báo tĩnh, giảm báo nhầm theo ngữ
cảnh và chấm điểm tin cậy cho từng cảnh báo; nhãn OWASP API Security Top 10 (2023) [2] chỉ được gắn cho cảnh báo của
lệnh quét động.
Chương gồm mười hai phần: bối cảnh, mục tiêu và câu hỏi nghiên cứu (3.1), cài đặt công cụ (3.2), phương pháp đánh giá
(3.3), kiểm chứng trên bộ đáp án InsecureBankv2 (3.4), đối chứng với công cụ sẵn có (3.5), điểm tin cậy và đóng góp của
từng kỹ thuật giảm báo nhầm (3.6), recall trên lỗ hổng đã biết ngoài bộ đáp án (3.7), độ bền trên ứng dụng mới qua mười
một đợt holdout (3.8), quét động có dẫn đường (3.9), các phát hiện trên ứng dụng thật (3.10), thảo luận và hạn chế (3.11),
kết luận chương (3.12).

## 3.1. Bối cảnh, mục tiêu và câu hỏi nghiên cứu

Dấu vết của lỗ hổng ở lớp giao tiếp API — khoá viết cứng, địa chỉ http, cấu hình mạng, thành phần exported, điểm cuối
API cùng tham số của từng yêu cầu — nằm trong tệp APK, nhưng các công cụ người kiểm thử thường dùng đứng ở hai đầu quy
trình. Ở một đầu, công cụ dịch ngược đưa ra mã mà không chỉ ra lỗ hổng: trên InsecureBankv2, JADX làm lộ bằng chứng cho
6/12 lỗ hổng của đáp án và apktool cho 2/12, nhưng người kiểm thử phải tự đọc mã để thấy (mục 3.4). Ở đầu kia, công cụ
kiểm thử động không biết ứng dụng gọi API nào: OWASP ZAP khi chỉ có địa chỉ máy chủ không quét được điểm cuối API nào của
backend InsecureBankv2 (0/6), vì backend không có trang liên kết để spider lần theo; trên máy chủ thật Jellyfin, spider
chỉ chạm tới 4 điểm cuối công khai (mục 3.9). Các khung quét tĩnh tự động như MobSF lấp một phần khoảng giữa nhưng báo
rộng để người kiểm thử tự lọc (mục 3.5.1). Một bộ luật tĩnh đơn giản cho phần ở giữa này gặp đúng khó khăn đó: bộ luật bắt đúng các lỗ hổng của InsecureBankv2 nhưng phần lớn cảnh báo trên ứng dụng mã nguồn mở thật
là báo nhầm.

Từ đó, đồ án đặt ra ba mục tiêu cho công cụ và cho cách đánh giá nó: (1) đầu ra dùng được — một lệnh từ tệp
APK tới báo cáo gắn nhãn OWASP, độ tin cậy cho từng cảnh báo và bản đồ endpoint dùng được để dẫn đường cho công cụ kiểm
thử động; (2) không làm mất lỗ hổng tĩnh nào của
bộ đáp án InsecureBankv2 khi thêm kỹ thuật giảm báo nhầm; (3) đánh giá trung thực trên ứng dụng thật — so với công cụ đang
được dùng trên cùng ứng dụng và cùng định nghĩa nhãn, và đo theo giao thức holdout với luật đóng băng trước khi gặp ứng
dụng mới. Mục tiêu (3) không đặt trước một ngưỡng precision: mục đích là biết công cụ thực sự đứng ở đâu, kể cả khi con số
thấp. Chương dùng ba thuật ngữ đánh giá theo nghĩa sau: độ chính xác (precision) là tỉ lệ cảnh báo
đúng trong các cảnh báo công cụ đưa ra; độ phủ (recall) là tỉ lệ lỗ hổng đã biết mà công cụ phát hiện được; kiểm tra độc lập
(holdout) là đo trên ứng dụng chưa từng dùng để chỉnh luật, với luật đã đóng băng trước khi gặp ứng dụng đó. Các tên tiếng
Anh được giữ trong phần còn lại của chương cho ngắn gọn. Bốn câu hỏi nghiên cứu tương ứng là:

- **RQ1 – Đúng đắn.** Công cụ phát hiện được bao nhiêu lỗ hổng đã biết, trên bộ đáp án dùng khi phát triển và trên ứng
  dụng chưa dùng để chỉnh luật, và các kỹ thuật giảm báo nhầm có làm mất lỗ hổng nào không?
- **RQ2 – So với công cụ sẵn có.** Trên cùng tập ứng dụng và cùng định nghĩa nhãn, `apiscan` khác MobSF và mobsfscan thế
  nào về precision, số cảnh báo người kiểm thử phải đọc và số lỗ hổng tìm được?
- **RQ3 – Cơ chế.** Điểm tin cậy theo từng cảnh báo và từng kỹ thuật giảm báo nhầm lọc được bao nhiêu báo nhầm, và đổi lại
  mất bao nhiêu lỗ hổng thật?
- **RQ4 – Độ bền.** Precision đo trên tập ứng dụng dùng để phát triển luật phản ánh precision trên ứng dụng mới đến mức nào?

Mục 3.4 và 3.7 trả lời RQ1 (trên bộ đáp án và ngoài bộ đáp án), mục 3.5 trả lời RQ2, mục 3.6 trả lời RQ3 và mục 3.8 trả
lời RQ4. Mục 3.9 kiểm tra bản đồ endpoint tĩnh giúp được gì cho quét động ở tầng API, và mục 3.10 tổng hợp các phát hiện
bảo mật trên ứng dụng thật cùng quy trình sử dụng đề xuất.

## 3.2. Cài đặt công cụ apiscan

Mục này trình bày cách cài đặt các đặc tả ở mục 2.3 và 2.4, cùng số liệu cho thấy tác dụng của từng kỹ thuật trên ứng
dụng thật: luồng xử lý (3.2.1), bộ luật (3.2.2), các kỹ thuật giảm báo nhầm (3.2.3), phạm vi mã (3.2.4), điểm tin cậy
(3.2.5) và đầu ra (3.2.6).

### 3.2.1. Luồng xử lý tổng thể

Các mô-đun và trách nhiệm của chúng đã được thiết kế ở mục 2.4.1 (Bảng 2.8); Hình 3.1 mô tả luồng xử lý của công cụ khi
chạy thật. Người dùng chỉ chạy một lệnh:

```
python3 apiscan.py scan app.apk --min-confidence medium
```

Công cụ tính SHA-256 của tệp APK, giải nén bằng apktool [16] (lấy AndroidManifest.xml và thư mục tài nguyên) và dịch ngược
bằng JADX [15] (lấy mã Java) vào một thư mục làm việc đặt theo SHA-256, để lần quét sau dùng lại. Sau đó công cụ suy ra phạm
vi mã của ứng dụng (mục 2.3.3, 3.2.4), chạy ba nhóm luật — Manifest, network security config và mã nguồn — đồng thời
trích bản đồ endpoint và bề mặt tiếp nhận intent, rồi chấm điểm tin cậy cho từng cảnh báo và xuất báo cáo HTML, JSON và
SARIF.

![Hình 3.1. Luồng xử lý của công cụ apiscan](hinh/hinh3_1_kien_truc.png)

*Hình 3.1. Luồng xử lý của công cụ apiscan*

Nguyên tắc thiết kế xuyên suốt là **chỉ đọc**: công cụ không cài đặt, không chạy ứng dụng và không gửi bất kỳ yêu cầu
nào tới máy chủ của ứng dụng. Điều này cho phép áp dụng hợp pháp lên ứng dụng của bên thứ ba ở dạng phân tích tĩnh,
phù hợp với ràng buộc NFR-01 (Bảng 2.3). Phần quét tĩnh nằm ở hai mô-đun `apiscan.py` (giao diện dòng lệnh) và
`static_scan.py` (bộ luật và phân tích); các mô-đun còn lại của Bảng 2.8 phục vụ cấu hình, quét động và giao diện. Mã
nguồn có bộ kiểm thử hồi quy 80 ca trong `04_code/tests/`.

### 3.2.2. Bộ luật và ánh xạ OWASP

Công cụ có 20 luật, mỗi luật gắn một mục OWASP Mobile Top 10 – 2024 (Bảng 3.1). Luật cấu hình đọc Manifest và tệp
network security config; luật mã nguồn quét từng dòng mã Java trong phạm vi ứng dụng.

*Bảng 3.1. Bộ luật của apiscan theo nhóm OWASP Mobile Top 10 – 2024*

| Nhóm OWASP | Luật | Phát hiện |
|---|---|---|
| M1 – Improper Credential Usage | CRY-KEYLIT, CRY-KEYHARD, KEY-SERVICE | Bí mật viết cứng; khoá mã hoá truy về hằng; chuỗi có dạng khoá API dịch vụ |
| M4 – Insufficient Input/Output Validation | WEB-JS, WEB-IFACE | WebView bật JavaScript; cầu nối JavaScript ↔ mã native |
| M5 – Insecure Communication | NET-CLEAR, NET-NSC, NET-TRUST, NET-SDK, NET-HTTP | Cho phép cleartext; tin CA do người dùng cài; targetSdk < 28; URL http khi kết nối |
| M8 – Security Misconfiguration | CFG-DEBUG, CFG-BACKUP, CFG-EXPORT, API-HIDDEN | debuggable; allowBackup; thành phần exported không bảo vệ; endpoint dev/test |
| M9 – Insecure Data Storage | STO-EXT, STO-PREF-WORLD, LOG-SENS | Tạo tệp ở bộ nhớ ngoài; SharedPreferences world-readable; ghi log giá trị nhạy cảm |
| M10 – Insufficient Cryptography | CRY-WEAK, CRY-IV0, CRY-HASH | ECB/DES/RC4; IV tĩnh; MD5/SHA-1 |

Ngoài danh sách cảnh báo, công cụ xuất hai thông tin hỗ trợ kiểm thử: **bản đồ endpoint** (các URL và đường dẫn API
xuất hiện trong mã có gọi mạng) và **bề mặt tiếp nhận intent** — các thành phần exported có lý do chính đáng (LAUNCHER,
intent hệ thống, giao thức với ứng dụng khác), được liệt kê để rà soát cách xử lý dữ liệu đầu vào nhưng không tính là
lỗ hổng.

### 3.2.3. Các kỹ thuật giảm báo nhầm theo ngữ cảnh

Các kỹ thuật dưới đây biến luật so khớp mẫu thô thành luật xét ngữ cảnh, tức cài đặt điều kiện `ctx_r` ở mục 2.3.4.
Mỗi kỹ thuật
xuất phát từ một lớp báo nhầm cụ thể quan sát được trên ứng dụng thật, và đều được kiểm tra lại với ràng buộc không làm
mất lỗ hổng nào của InsecureBankv2.

**(1) NET-HTTP theo ngữ cảnh của chuỗi.** Chuỗi `http://` chỉ là lỗ hổng khi được dùng làm địa chỉ kết nối. Công cụ phân
tích hàm bao quanh chuỗi và bỏ qua các trường hợp chuỗi là định danh: đối số của hàm XML/namespace, của phép so sánh, URI
có dạng đặc tả, liên kết mở bằng trình duyệt ngoài và mã chuẩn hoá scheme; phép hạ cấp `replace("https://", "http://")`
vẫn bị cảnh báo. Trên Conversations, kỹ thuật này loại 42/42 báo nhầm do namespace giao thức XMPP mà vẫn giữ các cảnh báo
`protocol = "http://"` của InsecureBankv2.

**(2) CFG-EXPORT tách cảnh báo và bề mặt tiếp nhận.** Manifest được đọc bằng bộ phân tích XML; thành phần exported ngầm
định (có intent-filter khi targetSdk < 31, provider khi targetSdk < 17) cũng được tính. Một thành phần exported không có
permission chỉ bị cảnh báo khi không có intent-filter, hoặc khi nhận một action tuỳ biến *do chính ứng dụng tự gửi*
(kênh nội bộ bị mở ra ngoài). Ví dụ, `MyBroadCastReceiver` của InsecureBankv2 vẫn bị cảnh báo vì ứng dụng tự gửi
action `theBroadcast` ở `ChangePassword.java:173`, trong khi các thành phần LAUNCHER hay nhận intent `VIEW`/`MEDIA_BUTTON`
của NewPipe được chuyển sang mục bề mặt tiếp nhận.

**(3) LOG-SENS chỉ khi ghi giá trị.** Một lời gọi log chỉ bị cảnh báo khi in ra biến hay biểu thức mang tên nhạy cảm,
hoặc khi chuỗi có từ khoá được nối với một giá trị (`"token=" + x`); thông điệp cố định như "Authentication exception
for new token" bị bỏ qua. Trên K-9 Mail, kỹ thuật này loại 9/9 báo nhầm.

**(4) STO-EXT chỉ khi tạo đường dẫn tệp.** Chỉ cảnh báo khi thư mục bộ nhớ ngoài được ghép với một tên tệp (ứng dụng tự
tạo tệp ở vùng dùng chung), bỏ qua việc chỉ lấy thư mục làm gốc cho bộ chọn tệp hay so sánh đường dẫn.

**(5) CRY-KEYLIT phân biệt tên khoá và bí mật.** Các hằng như `KEY_TITLE = "title"` (tên cột cơ sở dữ liệu) hay
`PREF_PROXY_PASSWORD = "prefProxyPassword"` (khoá SharedPreferences) chiếm 141 báo nhầm ở AntennaPod và Nextcloud.
Công cụ coi một hằng là tên khoá khi giá trị có dạng định danh và: là câu SQL, là tên đầy đủ theo package, tên biến
theo quy ước `KEY_*`/`PREF_*`/`EXTRA_*`, hoặc giá trị trùng từ với tên biến. Bí mật dạng câu như khoá
`"This is the super secret key 123"` của InsecureBankv2 vẫn bị bắt. Luật này cũng quét thêm `BuildConfig.java`, nhờ
đó phát hiện khoá API nhúng cứng của AntennaPod vốn bị bỏ sót trước đó.

**(6) CRY-KEYHARD bằng phân tích luồng dữ liệu trong tệp.** Thay vì cảnh báo mọi lời gọi `SecretKeySpec`, công cụ chỉ
cảnh báo khi byte khoá truy ngược được về một hằng (literal, mảng byte, `.getBytes()` hay Base64 của hằng), lan truyền qua
phép gán trong hàm và qua tham số của lời gọi trong cùng tệp — đúng đường đi field `key` → biến `keyBytes` → tham số của
`aes256decrypt()` trong InsecureBankv2. Kỹ thuật này loại 14/14 báo nhầm (khoá HMAC của SCRAM, khoá tin nhắn OMEMO, khoá
dẫn xuất PBKDF2).

**(7) NET-NSC/NET-TRUST theo phạm vi cấu hình.** Tệp network security config [6] được đọc theo cấu trúc: chỉ xét tệp được
Manifest tham chiếu; cleartext ở `base-config` là cảnh báo mức cao; ở `domain-config` chỉ cảnh báo khi có domain công
khai (bỏ qua `.onion`, `localhost`, IP nội bộ); tin CA người dùng trong `debug-overrides` bị bỏ qua vì chỉ có hiệu lực
ở bản debug.

### 3.2.4. Tự xác định phạm vi mã của ứng dụng

Một tệp APK chứa cả mã của ứng dụng lẫn hàng trăm thư viện. Quét toàn bộ sẽ sinh nhiễu từ thư viện, nhưng chỉ quét theo
package khai báo trong Manifest lại dễ bỏ sót: package đó là applicationId, có thể khác namespace mã (KeePassDX có
applicationId `com.kunzisoft.keepass.libre` nhưng mã ở `com.kunzisoft.keepass`) hoặc chỉ là một trong nhiều namespace
(K-9 Mail có mã ở `com.fsck.k9`, `app.k9mail` và `net.thunderbird`). Hàm `infer_app_packages` cài đặt định nghĩa
`Scope(a)` ở mục 2.3.3.

Tác động thực tế: với KeePassDX, cách quét theo package Manifest chỉ cho 1 cảnh báo (bỏ sót toàn bộ mã), còn phạm vi
tự suy cho 50 cảnh báo; với Nextcloud, phạm vi mở rộng thêm `com.owncloud` và số cảnh báo tăng từ 9 lên 46.

### 3.2.5. Điểm tin cậy theo từng cảnh báo

Công cụ tách hai khái niệm: **mức nghiêm trọng** (hậu quả nếu cảnh báo đúng) và **độ tin cậy** (khả năng cảnh báo đúng).
Hàm `conf` (mục 2.3.5) được cài đặt bằng `code_alert_confidence` và `refine_export_confidence` cho tầng tín hiệu riêng,
`RULE_CONFIDENCE` cho tầng mặc định (ý nghĩa ba tầng ở Bảng 2.6); các quy tắc được đặt ra trước khi đo (Bảng 3.2).

*Bảng 3.2. Một số quy tắc chấm độ tin cậy theo tín hiệu của cảnh báo*

| Luật | high | medium | low |
|---|---|---|---|
| LOG-SENS | In biến/field/getter có danh từ chính nhạy cảm (`this.password`, `distinctCredentials`) | Chuỗi kết thúc bằng từ khoá rồi nối giá trị | Từ khoá chỉ ở tên lớp/TAG hoặc giữa câu |
| CRY-KEYLIT | Giá trị dạng khoá ngẫu nhiên (≥ 16 ký tự, entropy ≥ 3,5 bit, có chữ và số) hoặc tiền tố khoá đã biết | Dạng passphrase | Nhãn chữ, tên định danh, đường dẫn/URL, bảng mã, chuỗi < 8 ký tự |
| CRY-IV0 | Mảng thực sự được truyền vào `IvParameterSpec`/`GCMParameterSpec` | — | Không dùng làm IV |
| CFG-EXPORT | — | Mặc định | Thành phần LAUNCHER hoặc mã có kiểm tra danh tính ứng dụng gọi |
| CFG-BACKUP | Không có quy tắc backup/backupAgent | Có quy tắc backup | — |
| Cấu hình mạng, CRY-KEYHARD | Mặc định | `domain-config` cho domain công khai | — |

Một quy tắc ban đầu — "thành phần không đọc dữ liệu từ intent thì xếp low" — đã bị loại bỏ vì sai về nguyên lý: activity
chuyển tiền `DoTransfer` của InsecureBankv2 không đọc intent, nhưng việc ứng dụng khác mở thẳng được màn hình này mà không
qua đăng nhập chính là lỗ hổng. Lỗi được phát hiện vì recall trên InsecureBankv2 ở ngưỡng ≥ medium giảm còn 5/6; đây là
ví dụ cho vai trò của bộ đáp án như một ràng buộc khi thiết kế quy tắc.

### 3.2.6. Đầu ra và tốc độ

Báo cáo HTML nhóm cảnh báo theo mục OWASP, mỗi dòng có mức nghiêm trọng, độ tin cậy, vị trí tệp:dòng, trích đoạn bằng
chứng và ghi chú, kèm bảng bề mặt tiếp nhận intent và bản đồ endpoint (Hình 3.2). Tệp JSON chứa cùng nội dung ở dạng máy
đọc được, kèm SHA-256 của APK và phạm vi mã đã quét. Tham số `--min-confidence` lọc báo cáo theo tầng tin cậy. Tệp SARIF 2.1.0 [32]
đưa cùng kết quả vào GitHub Code Scanning hay IDE, và tham số `--fail-on` trả mã thoát 3 khi còn cảnh báo vượt ngưỡng,
để dùng công cụ làm một bước kiểm tra trong CI (hàm `exit`, mục 2.3.7). Trên InsecureBankv2, 24 cảnh báo cho 24 kết quả
SARIF thuộc 13 luật, và `--fail-on high` chặn bản build vì còn 8 cảnh báo tin cậy high.

Ngoài lệnh `scan`, công cụ có các lệnh và tuỳ chọn phục vụ sử dụng thực tế:

- **`batch`** quét nhiều tệp APK (hoặc cả thư mục) và xuất báo cáo riêng cho từng ứng dụng, kèm trang tổng hợp
  `index.html` và tệp `summary.csv`/`summary.json`: số cảnh báo theo tầng tin cậy, số endpoint, thời gian, và tỉ lệ ứng
  dụng có cảnh báo theo từng luật. Một APK lỗi không làm dừng cả lượt quét mà được ghi vào bảng tổng hợp.
- **Tệp cấu hình YAML** (`--config`) cho phép tắt luật, đặt ngưỡng tin cậy và khai báo danh sách bỏ qua (suppression).
  Dấu vân tay và quy tắc khớp mục bỏ qua cài đặt đúng đặc tả ở mục 2.3.6: cảnh báo bị bỏ qua vẫn được đếm và liệt kê
  kèm lý do; mục bỏ qua không khớp cảnh báo nào được báo ra để phát hiện mục lỗi thời. Lệnh **`baseline`** sinh tệp cấu hình bỏ qua mọi cảnh báo hiện có, để các lần quét sau
  chỉ hiện cảnh báo mới.
- **`dynamic`** dùng bản đồ endpoint tĩnh làm điểm khởi đầu cho OWASP ZAP (spider rồi active scan), gắn nhãn OWASP API
  Security Top 10 – 2023 theo CWE và gộp với báo cáo tĩnh. Lệnh có cổng an toàn theo điều kiện `Allowed` (mục 2.3.8) và
  loại các điểm cuối thuộc host khác. Bước phân tích tĩnh còn trích phương thức và tên tham số của từng yêu cầu HTTP từ mã
  dịch ngược (Apache HttpClient, Retrofit, OkHttp) để tự sinh yêu cầu mẫu với giá trị giả; người dùng có thể thay bằng yêu
  cầu viết tay, và tuỳ chọn `--header` gắn token của tài khoản thử vào mọi yêu cầu. Tuỳ chọn thử nghiệm
  `--endpoint-rules v2` của lệnh `scan` thêm các literal dạng URI template cho ứng dụng gọi API qua SDK sinh từ OpenAPI
  (mục 3.9.2).

**Tốc độ.** Phân tích (không gồm giải nén) mất trung vị 0,82 giây mỗi ứng dụng, chậm nhất 6,92 giây với Gadgetbridge
(4.918 tệp Java trong phạm vi). Toàn bộ quy trình một lệnh trên InsecureBankv2, gồm cả giải nén bằng apktool và dịch ngược
bằng JADX, mất 14 giây; với ứng dụng lớn, phần lớn thời gian nằm ở bước dịch ngược JADX, và lần quét sau dùng lại thư mục
làm việc theo SHA-256.

Lệnh `batch` chạy lại trên toàn bộ 20 tệp APK (19 ứng dụng thật và InsecureBankv2) cho đúng số cảnh báo của từng ứng
dụng như phiên bản công cụ cuối (tổng 331 cảnh báo trên 19 ứng dụng thật), kể cả với bốn ứng dụng được giải nén và dịch
ngược lại từ đầu. Kết quả nằm ở `03_benchmark/ket-qua-test/batch_20apk/`.

![Hình 3.2. Một phần báo cáo HTML của apiscan trên InsecureBankv2](hinh/hinh3_2_bao_cao_ib.png){width=75%}

*Hình 3.2. Một phần báo cáo HTML của apiscan trên InsecureBankv2*

## 3.3. Phương pháp đánh giá

Công cụ được đánh giá trên hai loại dữ liệu bổ sung cho nhau: bộ đáp án InsecureBankv2 để đo recall (3.3.1) và tập ứng
dụng mã nguồn mở thật để đo precision (3.3.2). Precision dựa trên nhãn gán tay theo quy trình ở mục 3.3.3, đo theo giao
thức holdout ở mục 3.3.4 với các chỉ số ở mục 3.3.5. Thực nghiệm chạy trên một máy Apple Silicon (ARM64) chạy macOS với 16 GB bộ nhớ: máy ảo
Android tạo bằng Android Studio [22], MobSF và OWASP ZAP chạy trong Docker [23], và máy chủ của InsecureBankv2 viết bằng
Flask [24] chạy cục bộ ở cổng 8888. Giao thức ghi trước và nhật ký sai lệch của từng thực nghiệm được ghi ở Phụ lục.

### 3.3.1. Bộ đáp án InsecureBankv2 và hiệu chỉnh đáp án

Bộ đáp án của InsecureBankv2 gồm mười hai lỗ hổng V01–V12 (Bảng 3.3). Recall được đo trên sáu lỗ hổng thuộc phạm vi phân
tích tĩnh: V01 (khoá viết cứng), V02 (HTTP không mã hoá), V05 (mật mã yếu), V06 (thành phần exported), V07 (cửa hậu
`/devlogin`) và V11 (allowBackup). Điều kiện chấm được đặt chặt: V06 chỉ đạt khi phát hiện đủ cả sáu thành phần exported;
V02 đạt khi phát hiện cả cấu hình targetSdk lẫn chuỗi `http://` ở ba tệp gọi mạng. Tệp APK có SHA-256 `b18af2a0…94a4`.

Trước khi dùng đáp án để chấm công cụ, đáp án được đối chiếu lại với mã dịch ngược của ứng dụng và mã nguồn công khai của
máy chủ đi kèm (`AndroLabServer/app.py`). Mô tả của bốn mục không khớp với mã thật và đã được hiệu chỉnh (cột cuối của Bảng
3.3); danh sách điểm cuối trong tài liệu gốc cũng sai: máy chủ không có `/getusers`, và `/getaccounts` chỉ trả số tài
khoản. Nhóm OWASP của cả bốn mục giữ nguyên, và trong sáu mục tĩnh chỉ V05 đổi mô tả mà vẫn thuộc M10, nên kết quả recall
không bị ảnh hưởng. Sai sót trong chính tài liệu đáp án cho thấy đáp án cũng cần được kiểm chứng bằng mã nguồn trước khi dùng
để chấm công cụ.

*Bảng 3.3. Bộ đáp án InsecureBankv2 sau khi đối chiếu mã nguồn*

| Mục | Lỗ hổng | OWASP | Nhóm | Hiệu chỉnh so với mô tả gốc |
|---|---|---|---|---|
| V01 | Khoá bí mật dùng để mã hoá viết cố định trong mã nguồn | M1 | Tĩnh | — |
| V02 | Một số điểm cuối dùng HTTP thay vì HTTPS | M5 | Cả hai | — |
| V03 | Không có Certificate Pinning | M5 | Động | — |
| V04 | Tên đăng nhập (Base64) và mật khẩu (AES khoá cứng) lưu trong SharedPreferences, giải mã ngược được | M9 | Động | Gốc ghi "lưu dạng rõ" (`DoLogin.java:144-148`) |
| V05 | AES/CBC với khoá viết cứng và IV tĩnh toàn số 0 | M10 | Tĩnh | Gốc ghi "DES khoá 56 bit" (`CryptoClass.java:22-23`) |
| V06 | Nhiều Activity exported mà không yêu cầu quyền | M8 | Tĩnh | — |
| V07 | Điểm cuối `/devlogin` bỏ qua xác thực thông thường | API9 | Cả hai | — |
| V08 | `/dotransfer` nhận tài khoản nguồn tuỳ ý, chuyển được tiền từ tài khoản người khác | API1 | Động | Gốc ghi "đổi định danh để xem giao dịch" (`app.py`) |
| V09 | Không có cơ chế phiên; `/changepassword` không xác thực; `/login` cho phép dò tên người dùng | M3, API2 | Động | Gốc ghi "token không được kiểm tra, phiên không hết hạn" (`app.py`) |
| V10 | Thông tin nhạy cảm ghi vào nhật ký hệ thống | M9 | Động | — |
| V11 | allowBackup đặt bằng true trong tệp kê khai | M8 | Tĩnh | — |
| V12 | Độ phức tạp mật khẩu chỉ kiểm tra phía client, không giới hạn số lần đăng nhập | M3 | Động | — |

### 3.3.2. Tập ứng dụng thật

Tập ứng dụng thật gồm 29 ứng dụng mã nguồn mở tải từ kho F-Droid [26], chọn trải rộng nhiều miền chức năng để tránh kết
luận chỉ đúng cho một loại ứng dụng (Bảng 3.4). Chúng được dùng theo hai nhóm:

- **19 ứng dụng** (NewPipe và holdout đợt 1–9) là tập đánh giá chính: mọi số liệu precision của phiên bản công cụ cuối
  (Bảng 3.7, 3.9) và đối chứng MobSF (mục 3.5.1) đều tính trên nhóm này. Mỗi ứng dụng holdout, sau khi được đo, trở
  thành một phần của tập phát triển, nên 19 ứng dụng này cũng là tập đã dùng để chỉnh luật.
- **10 ứng dụng** của holdout đợt 10 và 11 được thêm sau, chủ yếu để thử bộ luật CFG-EXPORT v2/v3 (mục 3.8.2). Một ứng
  dụng (MuPDF viewer) không sinh cảnh báo nào, nên tập nhãn có 28 ứng dụng. Mọi tệp APK đều được ghi SHA-256 trong `04_code/target-app/APK_SOURCES.md`
để tái lập. Việc chỉ dùng ứng dụng mã nguồn mở và chỉ phân tích tĩnh bảo đảm thực nghiệm hợp pháp và không tác động tới
máy chủ của bên thứ ba.

*Bảng 3.4. Tập ứng dụng thật và vai trò trong đánh giá*

| Vai trò | Ứng dụng (phiên bản) | Miền chức năng |
|---|---|---|
| Phát triển ban đầu | NewPipe 0.29.1 | Xem video |
| Holdout đợt 1 | Tusky 32.2; K-9 Mail 23.1 | Mạng xã hội; email |
| Holdout đợt 2 | AntennaPod 3.12.2; Nextcloud 35.0.0 | Podcast; đồng bộ tệp |
| Holdout đợt 3 | Conversations 2.20.4; Jellyfin 2.7.3 | Nhắn tin XMPP; máy chủ media |
| Holdout đợt 4 | DAVx⁵ 4.5.20; Feeder 2.23.2 | Đồng bộ lịch/danh bạ; RSS |
| Holdout đợt 5 | Aegis 3.4.3; RedReader 1.26 | Xác thực 2 lớp; Reddit |
| Holdout đợt 6 | KeePassDX 4.5.5; Breezy Weather 6.2.2 | Quản lý mật khẩu; thời tiết |
| Holdout đợt 7 | Gadgetbridge 0.94.0; Wikipedia | Thiết bị đeo; tri thức |
| Holdout đợt 8 | Briar 1.5.21; Money Manager Ex 5.5.13 | Nhắn tin qua Tor; tài chính cá nhân |
| Holdout đợt 9 | Termux 0.118.3; Catima 2.45.1 | Terminal; ví thẻ |
| Holdout đợt 10 | Organic Maps 2026.09.29; Etar 1.0.57; FlorisBoard 0.5.2; OpenTracks 4.29.0 | Bản đồ; lịch; bàn phím; theo dõi thể thao |
| Holdout đợt 11 | KDE Connect 1.37.2; OpenKeychain 6.0.4; VLC 3.7.2; Tasks.org 15.12; Binary Eye 1.75.7; MuPDF viewer 1.28.5a | Kết nối thiết bị; khoá OpenPGP; phát media; công việc; quét mã vạch; đọc tài liệu |

### 3.3.3. Quy trình gán nhãn

Mỗi cảnh báo được đối chiếu với mã dịch ngược, Manifest hoặc tệp cấu hình liên quan và gán một nhãn kèm lý do. **TP**
là cảnh báo chỉ đúng một điểm yếu bảo mật có thật. **FP** được chia hai loại: *pattern* (luật khớp mẫu sai, ví dụ URI
namespace bị coi là kết nối) và *intended* (hành vi cố ý hoặc bắt buộc của ứng dụng, ví dụ WebView đăng nhập OAuth cần
JavaScript). Nhãn *borderline* đánh dấu các nhận định có thể tranh luận; với các mục này, chương báo cáo thêm số liệu
"chặt" khi coi chúng là FP. Một số quy ước được giữ nhất quán xuyên ứng dụng: mật mã do giao thức quy định (CRAM-MD5,
APOP, giao thức thiết bị đeo) là FP *intended*; cho phép cleartext hoặc tin CA người dùng ở cấp toàn ứng dụng là TP
(điểm yếu có thật dù có chủ đích).

Tổng cộng có 695 dòng nhãn trên InsecureBankv2 và 28 ứng dụng thật, lưu ở `03_benchmark/ground-truth/`: 24 dòng của
InsecureBankv2, 565 dòng trên 19 ứng dụng của tập đánh giá chính, 19 dòng của holdout đợt 10 và 87 dòng của holdout đợt 11. Các lỗ hổng mà công cụ bỏ sót nhưng phát hiện được
khi rà soát được ghi riêng ở trường `known_false_negatives`.

### 3.3.4. Giao thức kiểm tra độc lập (holdout)

Khi một luật được chỉnh để loại các báo nhầm quan sát được trên một ứng dụng, precision trên chính ứng dụng đó tăng lên
— nhưng không cho biết công cụ hoạt động thế nào trên ứng dụng mới. Để đo trung thực, đồ án dùng giao thức **holdout
nhiều đợt**: trước mỗi đợt, toàn bộ luật được đóng băng tại một phiên bản mã (ghi lại mã commit); công cụ chạy trên hai
ứng dụng mới; các cảnh báo được gán nhãn và đo precision; chỉ sau đó mới được sửa luật dựa trên ứng dụng này, và ứng dụng
chuyển thành tập phát triển. Đợt kế tiếp lại dùng hai ứng dụng mới. Từ đợt 8, holdout được đo bằng chính lệnh
`apiscan scan` với phạm vi mã tự suy, tức là đúng hành vi mặc định mà người dùng nhận được. Đợt 10 dùng bốn ứng dụng
thay vì hai, vì mục đích chính của đợt này là đo hai thay đổi chỉ tác động tới luật CFG-EXPORT (mục 3.8.2), nên cần nhiều
thành phần exported hơn; tiêu chí chọn ứng dụng và tiêu chí kết luận được commit trước khi tải APK. Đợt 11 dùng sáu ứng
dụng với cùng mục đích, vì đợt 10 chưa đủ cảnh báo để kết luận. Bộ luật được đo ở đợt 10 và 11 là phiên bản cuối của
công cụ, gọi là **v1**; các biến thể thử nghiệm ở mục 3.8.2 và 3.8.3 đều được so với v1.

### 3.3.5. Chỉ số đánh giá

Gọi `λ : I → {TP, FP_pattern, FP_intended, borderline}` là hàm nhãn gán tay theo quy trình ở mục 3.3.3, với `I` là tập
cảnh báo định nghĩa ở mục 2.3.2. Với tập cảnh báo hiển thị `S`:

```
Precision(S)       = |{ i ∈ S : λ(i) = TP }| / |S|
Precision_chặt(S)  = Precision(S) với borderline tính là FP
Precision_≥θ(S)    = Precision({ i ∈ S : c(i) ≥ θ })
```

Với bộ đáp án `V` gồm các lỗ hổng tĩnh của InsecureBankv2 và quan hệ `detects(i, v)` (cảnh báo `i` chỉ đúng vị trí và
cơ chế của `v`):

```
Recall(S, V) = |{ v ∈ V : ∃ i ∈ S, detects(i, v) }| / |V|
```

Cụ thể, các chỉ số được báo cáo là:

- Recall tĩnh trên InsecureBankv2 = số mục tĩnh phát hiện được / 6.
- Precision = TP / (TP + FP) theo nhãn gán tay; báo cáo dạng gộp (micro, trên tổng số cảnh báo) và trung bình theo ứng
  dụng (macro).
- Precision theo tầng tin cậy: riêng từng tầng và cộng dồn (từ tầng đó trở lên).
- Tỉ lệ giảm số cảnh báo và số TP bị mất khi lọc theo ngưỡng tin cậy, so với một baseline lọc theo luật: tắt hẳn các
  luật có precision dưới 10% trên tập phát triển.
- Khoảng tin cậy 95% của precision tính bằng bootstrap theo ứng dụng [33]: mỗi mẫu rút có hoàn lại các ứng dụng và giữ
  nguyên mọi cảnh báo của ứng dụng (B = 10.000), vì cảnh báo của cùng một ứng dụng không độc lập với nhau.
- Xu hướng của precision holdout theo thời gian: hệ số tương quan hạng Spearman [34] giữa thứ tự đợt và precision của từng
  ứng dụng, với p-value tính bằng kiểm định hoán vị (đổi chỗ nhãn đợt giữa các ứng dụng, 10.000 lần).
- Thời gian phân tích trên máy MacBook Apple Silicon.

## 3.4. Kiểm chứng trên bộ đáp án InsecureBankv2 (RQ1)

Mục này trả lời phần đầu của RQ1 trên bộ đáp án đã hiệu chỉnh ở mục 3.3.1. Đây là phép kiểm chứng đúng đắn: luật được
thiết kế với InsecureBankv2 làm ràng buộc, nên kết quả ở đây là điều kiện cần, không phải số đo hiệu quả trên ứng dụng
thật. Phần đánh giá chính nằm ở các mục 3.5–3.8.

Công cụ phát hiện đủ **6/6 mục tĩnh** ở mọi phiên bản luật trong quá trình phát triển, với 24 cảnh báo đều là TP (precision
24/24) và bản đồ 6 endpoint (`/login`, `/devlogin`, `/getaccounts`, `/dotransfer`, `/changepassword`, `/Statements_`).
Công cụ còn phát hiện thêm V04 (SharedPreferences ở chế độ world-readable) và V10 (ghi log tên đăng nhập và mật khẩu) dù
đáp án xếp hai mục này vào nhánh động, vì bản thân mã nguồn đã để lộ dấu hiệu. Khi lọc ở ngưỡng tin cậy ≥ medium, recall
vẫn là 6/6; chỉ giữ tầng high thì còn 2/6, nên ngưỡng khuyến nghị cho báo cáo là ≥ medium. Lỗ hổng V03 (thiếu certificate
pinning) không phát hiện được vì là lỗi "vắng mặt một cơ chế", nằm ngoài khả năng của luật dựa trên dấu hiệu.

Mọi thay đổi luật đều được kiểm tra tự động bằng bộ kiểm thử hồi quy, gồm cả ca tích hợp kiểm tra recall và đối chiếu mọi
cảnh báo của InsecureBankv2 với nhãn TP. Vì InsecureBankv2 cũng là ràng buộc khi thiết kế luật, 6/6 là recall trên dữ liệu
phát triển; recall trên ứng dụng chưa dùng để chỉnh luật được đo ở mục 3.7.

Để so sánh, JADX 1.5.0 làm lộ bằng chứng cho 6/12 lỗ hổng (thêm 2 ở mức gợi ý) và apktool 2.9.3 cho 2/12, nhưng cả hai chỉ
dịch ngược, người kiểm thử phải tự đọc mã; `apiscan` tự động hoá chính bước "tìm" đó.

MobSF 4.5.4 ở cấu hình mặc định (thiết lập ở mục 3.5.1) chỉ báo được 2/6 mục tĩnh (V06, V11) và không báo được lỗ hổng
nào trong mã, vì danh sách bỏ qua `SKIP_CLASS_PATH` có tiền tố `com/android/`, trùng với package của ứng dụng; ngay cả khi
bỏ tiền tố này, MobSF vẫn không phát hiện V02 và V07, và với V05 chỉ báo nguy cơ padding oracle của chế độ CBC.

Như vậy, trên bộ đáp án, mục tiêu (2) đạt: 6/6 ở mọi phiên bản luật, kể cả ở ngưỡng khuyến nghị ≥ medium.

## 3.5. Đối chứng với công cụ sẵn có (RQ2)

Mục này đặt `apiscan` cạnh hai công cụ: MobSF trên 19 ứng dụng thật (3.5.1) và mobsfscan trên 111 lỗ hổng đã biết của các
ứng dụng chưa dùng để chỉnh luật (3.5.2).

### 3.5.1. MobSF trên 19 ứng dụng thật

Để so sánh với một công cụ phân tích tĩnh được dùng rộng rãi, có trong danh mục công cụ của OWASP MASTG [3], đồ án chạy
MobSF v4.5.4 [10] (Docker, cấu hình mặc định, chỉ
phân tích tĩnh) trên đúng 20 tệp APK đã dùng và chấm bằng cùng định nghĩa nhãn. Với MobSF, một cảnh báo là một cặp
(luật, tệp) ở phần mã, hoặc một mục manifest, network security config hay chứng chỉ ở mức high/warning. Mức info và danh
sách "secrets" không được tính. Vì MobSF đưa ra quá nhiều cảnh báo để gán nhãn hết, precision của MobSF được ước lượng
từ 100 cảnh báo lấy ngẫu nhiên (seed cố định), kèm khoảng tin cậy 95% theo phương pháp Wilson [27] và theo bootstrap
theo ứng dụng [33]. Khi một cảnh báo trùng
thành phần hoặc tệp đã gán nhãn cho `apiscan`, nhãn cũ được dùng lại để giữ nhất quán. Kết quả ở Bảng 3.5.

*Bảng 3.5. Đối chứng apiscan với MobSF trên cùng tập ứng dụng và cùng định nghĩa nhãn*

| Chỉ số | apiscan | MobSF 4.5.4 |
|---|---|---|
| Recall tĩnh InsecureBankv2 (cấu hình mặc định) | 6/6 | 2/6 (V06, V11) |
| Recall tĩnh InsecureBankv2 (MobSF chỉnh `SKIP_CLASS_PATH`) | — | 3/6 + V05 một phần |
| Số cảnh báo trên 19 ứng dụng thật | 331 | 1.182 (+2.177 mức info) |
| Precision, mọi cảnh báo (KTC 95% Wilson) | 17,2% (13,5–21,7%) | 5,0% (2,2–11,2%), mẫu 100 |
| Precision, mọi cảnh báo (KTC 95% bootstrap theo ứng dụng) | 9,1–34,7% | 1,0–9,2% |
| Hiệu precision apiscan − MobSF (KTC 95% bootstrap ghép cặp theo ứng dụng) | +12,2 điểm % (+5,0 … +28,3) | — |
| Precision phần phân tích mã (KTC 95%) | 7,8% (20/258; 5,1–11,7%) | 1,3% (1/75; 0,2–7,2%) |
| Precision theo quy ước nhạy (cấu hình mạng, sao lưu → FP) | 9,7% | 3,0% |
| TP của apiscan mà MobSF cũng báo ở mức high/warning | — | 41/57 |
| Thời gian mỗi ứng dụng | 0,82 s trung vị phần phân tích, chưa gồm giải nén; 14 s cả quy trình trên InsecureBankv2 | 84 s trung vị, gồm giải nén |

Trên ứng dụng thật, MobSF báo được phần lớn các TP cấu hình mà `apiscan` tìm thấy (thành phần exported, sao lưu,
cleartext, tin CA người dùng). MobSF bỏ sót 16/57 TP:

- 9 URL `http://` ghép chuỗi trong mã, vì MobSF không có luật tương ứng.
- 5 cầu nối JavaScript, vì luật của MobSF đòi `setJavaScriptEnabled` và `addJavascriptInterface` nằm cùng một tệp.
- 2 lệnh log dữ liệu nhạy cảm, mà MobSF chỉ xếp chung vào mức info cùng mọi lệnh log.

Ngược lại, mẫu của MobSF chứa một lỗ hổng mà `apiscan` bỏ sót. Một ứng dụng trong tập tạo cơ sở dữ liệu người dùng mặc
định ở bộ nhớ ngoài, nhưng đoạn mã này bị R8 dời sang package `defpackage`, nằm ngoài phạm vi `apiscan` tự suy.

Ở quy ước chính, hai khoảng Wilson không chồng nhau, nhưng khoảng Wilson coi mỗi cảnh báo là độc lập trong khi cảnh báo
dồn theo ứng dụng (Gadgetbridge 100, KeePassDX 50, Nextcloud 46 cảnh báo). Tính bằng bootstrap theo ứng dụng, hai khoảng
chồng nhẹ ở biên (9,1–34,7% so với 1,0–9,2%), nên so sánh đúng là qua hiệu số ghép cặp: +12,2 điểm %, khoảng tin cậy 95%
từ +5,0 đến +28,3, dương ở cả 10.000 mẫu. Phần phân tích mã của MobSF gần như toàn báo nhầm: 35/36 cảnh báo
`android_hardcoded` là tên khoá preference, hằng số `*_KEY` hoặc chuỗi `toString()`, đúng lớp báo nhầm mà kỹ thuật nhận
diện tên khoá ở mục 3.2.3 loại bỏ.

**So trên cùng phạm vi luật.** Hai công cụ không có cùng tập luật, nên một phần chênh lệch đến từ việc chọn luật chứ không
từ cách phát hiện. Một phân tích làm sau khi đã có kết quả trên, không nằm trong tiêu chí ghi trước
(`04_code/scripts/mobsf_cung_pham_vi.py`), tách mẫu của MobSF theo việc `apiscan` có luật tương ứng hay không. 33 cảnh báo
thuộc các nhóm luật mà `apiscan` không có — Random không an toàn, lộ địa chỉ IP, truy vấn SQL thô, tệp tạm, CBC, task
affinity, thuật toán chứng chỉ — đều là báo nhầm (0/33). Trên 67 cảnh báo thuộc các nhóm luật cả hai cùng có, precision
của MobSF là 7,5% (5/67, KTC 95% Wilson 3,2–16,3%). Bỏ khỏi `apiscan` hai luật mà MobSF không báo ở mức high/warning
(NET-HTTP, LOG-SENS), precision của `apiscan` là 18,3% (46/252, KTC 14,0–23,5%). Chênh lệch vẫn cùng chiều nhưng nhỏ hơn,
hai khoảng tin cậy chạm nhau, và phía MobSF chỉ dựa trên 5 TP, nên trên phạm vi chung kết luận yếu hơn phép so trên toàn
bộ cảnh báo. Một phần lợi thế của `apiscan` vì vậy đến từ việc không đưa vào báo cáo các nhóm luật toàn báo nhầm; phần
còn lại có thể đến từ phạm vi mã (47/100 cảnh báo của mẫu MobSF nằm trong mã thư viện) và các điều kiện ngữ cảnh, nhưng
phép đo hiện có chưa tách riêng được hai yếu tố này. Ở luật khoá viết cứng, cả hai công cụ đều kém: MobSF 0/36, CRY-KEYLIT
của `apiscan` 2/36.

Về số lỗ hổng thật, ước lượng cho MobSF là khoảng 59 TP với khoảng tin cậy rất rộng (26–132), bao cả 57 TP của `apiscan`,
nên dữ liệu không phân biệt được hai công cụ về số lỗ hổng tìm được. Khác biệt đo được nằm ở chi phí kiểm tra: với 1.182
so với 331 cảnh báo, người kiểm thử dùng MobSF phải đọc nhiều gấp khoảng 3,6 lần. Phép đối chứng có ba hạn chế:

- Precision của MobSF là ước lượng từ mẫu.
- Người gán nhãn đã biết nhãn của `apiscan`.
- `apiscan` đã được chỉnh luật qua các đợt holdout trên chính các ứng dụng này; trên ứng dụng mới, precision của `apiscan`
  chỉ 2,8–40% (mục 3.8.1), nên lợi thế có thể nhỏ hơn.

Chi tiết số liệu và nhãn có lý do nằm ở `03_benchmark/ket-qua-test/doi_chung_mobsf.md` và
`03_benchmark/ground-truth/mobsf_sample_labels.json`.

### 3.5.2. Đối chứng với mobsfscan trên 111 lỗ hổng đã biết

Tập 111 lỗ hổng của AndroGoat, OVAA và Ghera, cùng cách xếp từng lỗ hổng vào luật của `apiscan` trước khi quét, được mô
tả ở mục 3.7.2.

Để có một mốc so sánh trên ứng dụng chưa dùng để chỉnh luật, đồ án chạy mobsfscan 1.2.0 — phần phân tích mã tĩnh tách riêng của MobSF —
trên cùng ba tập, cùng phạm vi mã. Trước khi chạy, mỗi lỗ hổng được ánh xạ sang các luật của mobsfscan chỉ dựa trên mã luật
và mô tả lỗ hổng, rồi khoá bằng mã băm. mobsfscan chỉ quét mã nguồn, không đọc Manifest hay network security config, nên các
lỗi cấu hình nằm ngoài phạm vi của nó. Kết quả ở Bảng 3.6.

*Bảng 3.6. Recall của apiscan v1 và mobsfscan trên cùng 111 lỗ hổng*

| Tập | mobsfscan: phát hiện / trong phạm vi | apiscan: phát hiện / trong phạm vi | Ít nhất một công cụ | Cả hai |
|---|---|---|---|---|
| AndroGoat 2.0.1 | 5 / 8 | 10 / 16 | 12 | 3 |
| OVAA 1.0.0 | 5 / 7 | 1 / 3 | 5 | 1 |
| Ghera (bản lỗi) | 13 / 20 | 7 / 10 | 19 | 1 |
| Gộp | 23 / 35 (65,7%) | 18 / 29 (62,1%) | 36 / 111 | 5 |

Tính trong phạm vi của từng công cụ, tỉ lệ phát hiện gần nhau (65,7% và 62,1%). Tính trên cùng 111 lỗ hổng, mobsfscan phát
hiện nhiều hơn (23 so với 18), và phạm vi hai công cụ gần như không giao nhau: chỉ 5 lỗ hổng được cả hai phát hiện. mobsfscan bắt được kiểm tra chứng chỉ TLS tự viết, cài đặt WebView, PendingIntent, chuyển hướng intent và SQL
injection; apiscan bắt được cấu hình Manifest và network security config, ghi ra bộ nhớ ngoài, URL http:// và cầu nối
JavaScript. Khác biệt rõ nhất nằm ở bản đã sửa của Ghera: trong các benchmark mỗi công cụ phát hiện, mobsfscan vẫn cảnh báo
cùng luật ở 10/13 bản đã sửa, apiscan chỉ 1/7 (tính trên 10 benchmark trong phạm vi luật là 1/10, mục 3.7.2). Nghĩa là các kỹ thuật lọc theo ngữ cảnh giúp apiscan phân biệt được mã đã sửa,
còn mobsfscan báo theo sự xuất hiện của API. Gộp cả hai công cụ cũng chỉ phát hiện 36/111 lỗ hổng (32%), nên phân tích tĩnh
dựa trên luật, dù của công cụ nào, vẫn bỏ sót phần lớn lỗ hổng mà các ứng dụng này minh hoạ. Số liệu ở
`03_benchmark/recall_vuln/mobsfscan/`.

Như vậy, với RQ2: so với MobSF trên 19 ứng dụng thật — cũng là tập đã dùng để chỉnh luật của `apiscan` — `apiscan` có precision cao hơn 12,2 điểm % (khoảng tin cậy 95% theo
ứng dụng +5,0 … +28,3) và số cảnh báo phải đọc ít hơn khoảng 3,6 lần, còn số lỗ hổng thật tìm được không phân biệt được.
Chỉ so trên các nhóm luật hai công cụ cùng có, chênh lệch nhỏ hơn: 18,3% so với 7,5%, hai khoảng tin cậy chạm nhau.
So với mobsfscan, `apiscan` tìm được ít lỗ hổng hơn nhưng bổ sung cho nhau, và gần như không còn cảnh báo trên mã đã sửa.

## 3.6. Điểm tin cậy và đóng góp của từng kỹ thuật giảm báo nhầm (RQ3)

Mục này đo cơ chế đứng sau kết quả ở mục 3.5: điểm tin cậy lọc được bao nhiêu (3.6.1), từng kỹ thuật ở mục 3.2.3 chặn được
bao nhiêu cảnh báo và phải trả bằng bao nhiêu lỗ hổng (3.6.2), và báo nhầm còn lại tập trung ở luật nào, miền ứng dụng nào
(3.6.3).

### 3.6.1. Hiệu quả của điểm tin cậy

Bảng 3.7 và Hình 3.3 trình bày precision theo tầng tin cậy của phiên bản công cụ cuối cùng trên 19 ứng dụng thật.

*Bảng 3.7. Precision theo tầng tin cậy, phiên bản công cụ cuối trên 19 ứng dụng thật (331 cảnh báo)*

| Tầng | Riêng tầng | Cộng dồn (≥ tầng) | Cộng dồn, chặt | Cộng dồn, nếu cấu hình mạng/backup là FP |
|---|---|---|---|---|
| high | 80,6% (25/31) | 80,6% | 80,6% | 9,7% |
| medium | 27,1% (29/107) | 39,1% (54/138) | 31,2% | 21,0% |
| low | 1,6% (3/193) | 17,2% (57/331) | 13,6% | 9,7% |

![Hình 3.3. TP và FP theo tầng tin cậy: (a) 19 ứng dụng thật; (b) gộp holdout đợt 7–9](hinh/hinh3_4_tang_tin_cay.png)

*Hình 3.3. TP và FP theo tầng tin cậy: (a) 19 ứng dụng thật; (b) gộp holdout đợt 7–9*

Bốn nhận xét rút ra:

- **Tầng low chứa phần lớn nhiễu.** Chỉ 3/193 cảnh báo tầng low là TP. Lọc ở ngưỡng ≥ medium giảm số cảnh báo
  từ 331 xuống 138 (−58,3%) và chỉ mất 3/57 TP. Trên holdout đợt 7–9 (đo khi điểm tin cậy đã đóng băng), tầng low không
  chứa TP nào (0/71); holdout đợt 10 và đợt 11 cho kết quả cùng chiều (0/4 và 0/34). Đây là đóng góp thực tế nhất của điểm tin cậy: người kiểm thử chỉ cần đọc khoảng 40% số cảnh báo. Con số
  3/57 chỉ tính trên cảnh báo mà công cụ đưa ra; trên lỗ hổng đã biết của ứng dụng có lỗ hổng cố ý, lọc ở ≥ medium mất
  5/21 phát hiện đúng (cuối mục này), nên cái giá của việc lọc không nhỏ như 3/57 gợi ý.
- **Tầng high có precision cao (80,6%) nhưng phụ thuộc mạnh vào quy ước gán nhãn.** 22/25 TP của tầng high là cấu hình
  mạng hoặc sao lưu ở cấp toàn ứng dụng; nếu coi nhóm này là hành vi có chủ đích, precision tầng high chỉ còn 9,7%.
- **Tầng medium không vượt được giới hạn của phân tích tĩnh.** Precision 27,1% trên 19 ứng dụng và 10% trên holdout đợt
  7–9: phần lớn cảnh báo medium là thành phần exported chỉ mở giao diện, cầu nối JavaScript tới trang tin cậy, hay chuỗi
  `http://` mà phân tích tĩnh không phân biệt được với kết nối thật.
- **Về precision, điểm tin cậy không hơn việc tắt các luật kém; ưu thế của nó là giữ lỗ hổng thật.** Baseline tắt hẳn 8
  luật có precision dưới 10% trên 19 ứng dụng cho precision 38,1% (51/134) và mất 6 TP, so với 39,1% và mất 3 TP của ngưỡng
  ≥ medium. Vì danh sách luật được chọn trên chính 19 ứng dụng này, phép so công bằng là trên holdout đợt 10–11: baseline
  đạt 23,2% (13/56) và mất 1 TP, ngưỡng ≥ medium đạt 22,2% (14/63) và không mất TP nào. Chênh lệch chỉ là 3 TP (19 ứng dụng) và 1 TP (holdout), nên đây
  là chỉ dấu, chưa phải kết luận chắc chắn. Số liệu ở `03_benchmark/phan_tich_bo_sung/`.

Như vậy, về điểm tin cậy: lọc ở ngưỡng ≥ medium bỏ 58,3% số cảnh báo, tương ứng 69,3% số báo nhầm (190/274), và chỉ mất 3/57
lỗ hổng thật. Precision đạt được tương đương việc tắt hẳn các luật precision thấp, nhưng mất ít lỗ hổng thật hơn. Khoảng
tin cậy 95% theo ứng dụng của precision 39,1% ở ngưỡng ≥ medium là 23,0–61,3%; precision ở ngưỡng này trên ứng dụng mới
được đo ở mục 3.8.1.

Điểm tin cậy còn được kiểm trên lỗ hổng đã biết, nơi không cần gán nhãn: trong 21 phát hiện đúng cơ chế trên AndroGoat, OVAA,
InsecureShop [38], Damn Vulnerable Bank (DVBA) [39] và Ghera (mục 3.7.2, 3.8.3), 7 ở tầng high, 9 ở tầng medium và 5 ở tầng low, tức là 16/21 (76%) nằm ở
ngưỡng khuyến nghị. Trên 59 bản đã sửa của Ghera, luật cơ chế chỉ còn đúng một cảnh báo, và cảnh báo đó ở tầng low. Mẫu báo
nhầm này quá nhỏ để kết luận, nhưng cùng chiều với kết quả trên nhãn gán tay: tầng low chứa phần lớn báo nhầm, và lọc ở
≥ medium mất khoảng một phần tư số phát hiện đúng trên ứng dụng có lỗ hổng cố ý.

### 3.6.2. Đóng góp của từng kỹ thuật giảm báo nhầm (ablation)

Để biết kỹ thuật nào ở mục 3.2.3 thật sự có tác dụng, đồ án tắt lần lượt từng kỹ thuật (tuỳ chọn `--ablate`) và đo ba
đại lượng so với bộ luật đầy đủ: số lỗ hổng đã biết được phát hiện thêm (InsecureBankv2 và 25 mục trong phạm vi của AndroGoat,
OVAA, InsecureShop, DVBA, cùng 10 benchmark Ghera); số cảnh báo thêm trên 59 bản đã sửa của Ghera — mã an toàn nên mọi cảnh
báo thêm là báo nhầm, không cần gán nhãn; và số cảnh báo thêm trên 28 ứng dụng thật, đối chiếu với các nhãn đã có từ những
phiên bản luật trước. Cách đo được ghi trước khi chạy. Kết quả ở Bảng 3.8; Hình 3.4 biểu diễn cột cảnh báo thêm trên 28
ứng dụng thật.

*Bảng 3.8. Tác động khi tắt từng kỹ thuật giảm báo nhầm (so với bộ luật v1 đầy đủ)*

| Kỹ thuật bị tắt | Lỗ hổng đã biết bắt thêm | Cảnh báo thêm trên bản đã sửa (Ghera) | Cảnh báo thêm trên 28 ứng dụng thật | Trong đó đã có nhãn: TP / FP |
|---|---|---|---|---|
| NET-HTTP theo ngữ cảnh | 0 | 2 | 170 | 0 / 54 |
| Tách bề mặt tiếp nhận (CFG-EXPORT) | 1 | 69 | 216 | 0 / 12 |
| LOG-SENS chỉ khi ghi giá trị | 1 | 15 | 42 | 0 / 10 |
| STO-EXT chỉ khi tạo đường dẫn tệp | 1 | 1 | 218 | 0 / 6 |
| Phân biệt tên khoá và bí mật (CRY-KEYLIT) | 0 | 2 | 1.034 | 0 / 141 |
| Luồng dữ liệu của khoá (CRY-KEYHARD) | 0 | 6 | 64 | 0 / 14 |
| NSC theo phạm vi cấu hình | 0 | 0 | 3 | 0 / 3 |

![Hình 3.4. Số cảnh báo thêm trên 28 ứng dụng thật khi tắt từng kỹ thuật giảm báo nhầm](hinh/hinh3_5_ablation.png)

*Hình 3.4. Số cảnh báo thêm trên 28 ứng dụng thật khi tắt từng kỹ thuật giảm báo nhầm*

Không kỹ thuật nào làm mất mục nào của InsecureBankv2. Bốn kỹ thuật chặn được báo nhầm mà không kìm lỗ hổng nào: phân biệt
tên khoá và bí mật là kỹ thuật có tác dụng lớn nhất (1.034 cảnh báo trên 28 ứng dụng, trong đó 141 đã có nhãn đều là FP),
tiếp theo là NET-HTTP theo ngữ cảnh và luồng dữ liệu của khoá; NSC theo phạm vi tác động nhỏ. Ba kỹ thuật còn lại là đánh
đổi: mỗi kỹ thuật kìm đúng một lỗ hổng đã biết — bài Unprotected Activity của AndroGoat (activity nhận intent VIEW bị xếp vào
bề mặt tiếp nhận), log `accesstoken` của DVBA và tệp tạm ở bộ nhớ ngoài của AndroGoat — để đổi lấy 42–218 cảnh báo ít hơn trên
28 ứng dụng thật, trong đó mọi cảnh báo đã có nhãn đều là FP; riêng việc tách bề mặt tiếp nhận chặn 69 cảnh báo trên mã đã sửa của Ghera. Phần lớn cảnh báo thêm trên 28 ứng
dụng thật chưa có nhãn, nên số FP ở cột cuối là cận dưới. Cộng tác động đo riêng của bảy kỹ thuật, các kỹ thuật này chặn
khoảng 1.750 cảnh báo trên 28 ứng dụng thật, so với 331 cảnh báo còn lại. Dữ liệu ở `03_benchmark/ablation/`.

Với mục tiêu (2), ranh giới vì vậy rõ ràng: không kỹ thuật nào làm mất lỗ hổng của bộ đáp án InsecureBankv2, nhưng ngoài
bộ đáp án, ba kỹ thuật là đánh đổi có đo chứ không phải lọc không mất mát.

### 3.6.3. Báo nhầm theo luật và theo miền ứng dụng

Bảng 3.9 cho thấy precision rất khác nhau giữa các luật. Luật cấu hình mạng và sao lưu có precision cao; luật dựa trên từ
khoá trong mã (LOG-SENS, CRY-KEYLIT, STO-EXT) và luật mật mã có precision thấp.

*Bảng 3.9. Precision theo luật, phiên bản công cụ cuối trên 19 ứng dụng thật*

| Luật | TP / tổng | Precision | Lớp báo nhầm chính |
|---|---|---|---|
| NET-NSC | 7/7 | 100% | — |
| NET-TRUST | 7/7 | 100% | — |
| NET-CLEAR | 5/5 | 100% | — |
| CFG-BACKUP | 6/11 | 54,5% | Có backupAgent/quy tắc chỉ sao lưu dữ liệu không nhạy cảm |
| CFG-EXPORT | 12/43 | 27,9% | Activity chỉ mở giao diện; provider được bảo vệ bằng permission `dangerous`; kiểm tra quyền trong mã |
| NET-HTTP | 9/39 | 23,1% | Hằng `"http://"` dùng để so sánh; URL mẫu; link mở trình duyệt; namespace mới |
| WEB-IFACE | 5/22 | 22,7% | Cầu nối tới trang cục bộ hoặc trang tin cậy; hàm tự viết trùng tên |
| CRY-KEYLIT | 2/36 | 5,6% | Nhãn trường, tên tham số, đường dẫn API, khoá công khai |
| LOG-SENS | 2/40 | 5,0% | Tên lớp/TAG chứa từ khoá; thông điệp nối với giá trị không nhạy cảm |
| STO-EXT | 2/75 | 2,7% | Tệp xuất/cache do người dùng chủ động; đường dẫn chỉ để so sánh |
| WEB-JS, CRY-HASH, CRY-WEAK, CRY-IV0, CRY-KEYHARD | 0/46 | 0% | JS cần cho trang; hash không dùng cho bảo mật; mật mã do giao thức quy định |

Theo miền ứng dụng, báo nhầm tập trung theo kiểu: ứng dụng dùng giao thức dựa trên XML (podcast, XMPP, GPX) sinh báo nhầm
namespace; ứng dụng quản lý mật khẩu sinh báo nhầm từ khoá; ứng dụng thiết bị đeo sinh báo nhầm mật mã giao thức; ứng dụng
lớn có nhiều thành phần cấu hình exported. Precision theo ứng dụng vì vậy dao động từ 0% (Aegis, Wikipedia, Briar, Termux)
tới 70% (Jellyfin), với trung bình theo ứng dụng 26,4% và gộp 17,2%.

Như vậy, với RQ3: lọc ở ngưỡng ≥ medium bỏ 58,3% số cảnh báo, mất 3/57 lỗ hổng thật trên nhãn gán tay nhưng 5/21 phát hiện
đúng trên ứng dụng có lỗ hổng cố ý, và tầng low gần như không chứa lỗ hổng thật trong các cảnh báo được gán nhãn ở mọi đợt
holdout; về precision, điểm tin cậy chỉ ngang việc tắt hẳn các luật kém. Bốn trong bảy kỹ thuật giảm
báo nhầm không làm mất lỗ hổng đã biết nào; ba kỹ thuật còn lại mỗi kỹ thuật đổi một lỗ hổng lấy 42–218 cảnh báo ít hơn.

## 3.7. Độ phủ trên lỗ hổng đã biết ngoài bộ đáp án (RQ1)

Nhãn ở các mục 3.5–3.6 chỉ gán cho cảnh báo mà công cụ đưa ra, nên chưa cho biết công cụ bỏ sót bao nhiêu. Mục này đo phần
đó trên hai nguồn chưa dùng để chỉnh luật: lỗ hổng đã công bố trên ứng dụng thật (3.7.1), và ứng dụng có lỗ hổng cố ý
cùng bộ chuẩn Ghera (3.7.2).

### 3.7.1. Lỗ hổng đã công bố trên ứng dụng thật

Câu hỏi đầu tiên là: *trên ứng dụng thật,
`apiscan` bỏ sót bao nhiêu lỗ hổng?* Để có đáp án độc lập với quá trình chỉnh luật, đồ án lấy các lỗ hổng do GitHub
Security Lab công bố [29] trên ứng dụng Android mã nguồn mở có trên F-Droid. Hai phát hiện của chính `apiscan` không được
dùng, để tránh thiên lệch. Tập gồm 10 lỗ hổng trên 5 ứng dụng: Nextcloud (CVE-2021-43863, CVE-2021-41166), ownCloud
(GHSL-2022-059, GHSL-2022-060), Nextcloud News (CVE-2021-41256), Wikipedia (CVE-2026-65993 theo advisory GHSL-2026-101,
CVE-2026-65994 theo GHSL-2026-103) và OsmAnd (CVE-2026-65995 theo GHSL-2026-109, CVE-2026-65996 theo GHSL-2026-106,
CVE-2026-65997 theo GHSL-2026-108). Mỗi advisory có trang riêng trong danh mục [29].

Với mỗi lỗ hổng, đồ án tải bản APK bị ảnh hưởng từ kho lưu của F-Droid (đối chiếu SHA-256 với chỉ mục F-Droid; với năm lỗ hổng năm 2026, chọn bản phát hành trước ngày bản sửa được xác nhận). Luật được giữ nguyên như phiên bản cuối của mục 3.6,
và tiêu chí chấm được ghi lại trước khi quét. Mỗi lỗ hổng được xếp vào một trong ba mức:

- **phát hiện đúng cơ chế**: có cảnh báo gọi tên đúng thành phần, và luật của cảnh báo mô tả đúng nguyên nhân;
- **chỉ đúng thành phần**: thành phần xuất hiện trong cảnh báo hoặc trong mục bề mặt tiếp nhận intent, nhưng luật không
  mô tả nguyên nhân;
- **bỏ sót**.

Có hai sai lệch so với tiêu chí ghi trước (chi tiết và bằng chứng mã ở Phụ lục). CVE-2021-41166 được chấm trên bản
Nextcloud 3.17.0 mà advisory nêu, vì bản 3.18.0 đã sửa. Ba lỗ hổng của OsmAnd bị loại, vì đối chiếu mã dịch ngược với mã
trong advisory cho thấy bản 5.3.10 được đo đã chứa bản sửa của cả ba: ngày nhà phát triển xác nhận bản sửa không phải ngày
phát hành bản sửa. Tập hợp lệ còn 7 lỗ hổng trên 4 ứng dụng, và cả bảy được kiểm lại là còn tồn tại trong bản được đo.

Bảng 3.10 trình bày kết quả theo ba mức.

*Bảng 3.10. Recall của apiscan trên 7 lỗ hổng đã công bố còn tồn tại trong bản được đo*

| Mức | Số lỗ hổng | Lỗ hổng |
|---|---|---|
| Phát hiện đúng cơ chế | 3/7 (2/7 ở ngưỡng ≥ medium) | CVE-2021-43863 (low), CVE-2021-41166 (medium), GHSL-2022-059 (medium) |
| Chỉ đúng thành phần | 4/7 | GHSL-2022-060, CVE-2021-41256, CVE-2026-65993, CVE-2026-65994 |
| Bỏ sót | 0/7 | — |
| Loại khỏi phép đo (bản được đo đã sửa) | 3 | CVE-2026-65995, CVE-2026-65996, CVE-2026-65997 |

Ba lỗ hổng phát hiện đúng cơ chế đều là content provider exported thiếu permission (hoặc thiếu writePermission), đọc được trực tiếp từ Manifest; với hai
trong số đó (CVE-2021-43863, GHSL-2022-059), advisory mô tả lỗi là tiêm SQL qua provider, còn luật CFG-EXPORT chỉ nêu điều
kiện tiếp cận. Bốn lỗ hổng còn lại là lỗi logic ở thành phần có lý do chính đáng để exported: kiểm tra host của deep link
bằng `endsWith`, đưa URI từ ứng dụng khác vào WebView không kiểm tra domain, path traversal qua tên tệp chia sẻ, và trả
nguyên intent nhận được qua `setResult`.

Các thành phần này đều có trong danh sách bề mặt tiếp nhận intent (6–10 mục mỗi ứng dụng), nên báo cáo dẫn người rà soát
tới đúng chỗ; "bỏ sót 0/7" chỉ có nghĩa là không thành phần bị ảnh hưởng nào nằm ngoài báo cáo, không có nghĩa là công cụ
phát hiện được lỗ hổng. Đây là cái giá của việc tách cảnh báo khỏi bề mặt tiếp nhận để giảm báo nhầm (mục 3.2.3).

Trên các bản đã sửa, công cụ phân biệt được bản sửa dạng cấu hình: khi Nextcloud thêm `android:permission`, cảnh báo biến
mất. Bản sửa logic của Nextcloud News thì công cụ không phân biệt được: báo cáo của bản lỗi và bản đã sửa như nhau. Tập lỗ hổng còn nhỏ và thiên
về nhóm thành phần exported, vì nguồn công bố chính tập trung vào nhóm này; recall của các luật mật mã, lưu trữ và ghi log
được đo ở mục 3.7.2. Dữ liệu và báo cáo nằm ở `03_benchmark/recall_cve/`.

### 3.7.2. Ứng dụng có lỗ hổng cố ý và bộ chuẩn Ghera

Kết quả 6/6 ở mục 3.4 đo trên InsecureBankv2, ứng dụng đã được dùng làm ràng buộc khi thiết kế luật. Để đo recall trên
ứng dụng chưa từng dùng để chỉnh luật, đồ án chạy bộ luật v1 đóng băng trên hai ứng dụng có lỗ hổng cố ý có danh sách lỗ
hổng do chính tác giả công bố — AndroGoat 2.0.1 [36] (33 mục) và OVAA 1.0.0 [37] (18 mục) — và trên bộ chuẩn Ghera [18]
mà Ranganath và Mitra đã dùng [19], bản ở kho chính thức gồm 60 benchmark có APK bản lỗi và 59 bản đã sửa. Lý do không
dùng InjuredAndroid và DIVA ghi ở Phụ lục.

Trước khi quét, mỗi lỗ hổng được xếp vào luật của apiscan chỉ dựa trên mô tả công khai và định nghĩa luật (Bảng 3.1): luật
mô tả đúng cơ chế, luật chỉ nêu điều kiện tiếp cận, hoặc ngoài phạm vi nếu không có luật nào. Tệp đáp án và tiêu chí được
khoá bằng mã băm trước khi quét. Cách chấm ba mức giống mục 3.7.1; ở Ghera, bản đã sửa còn cho biết công cụ có phân biệt được
bản an toàn hay không. Kết quả ở Bảng 3.11.

*Bảng 3.11. Recall trên ứng dụng có lỗ hổng cố ý và Ghera (bộ luật v1 đóng băng)*

| Tập | Mục trong phạm vi / tổng | Đúng cơ chế | Ở ngưỡng ≥ medium | Bỏ sót |
|---|---|---|---|---|
| AndroGoat 2.0.1 | 16 / 33 | 10/16 | 8/16 | 5/16 |
| OVAA 1.0.0 | 3 / 18 | 1/3 | 1/3 | 1/3 |
| Ghera (bản lỗi) | 10 / 60 | 7/10 | 4/10 | 3/10 |
| Gộp | 29 / 111 | 18/29 (62,1%) | 13/29 (44,8%) | 9/29 |

Theo tiêu chí ghi trước, recall 62,1% thuộc khoảng 50–80%, nghĩa là luật dựa trên dấu hiệu chỉ khái quát một phần sang ứng
dụng mới: kết quả 6/6 trên InsecureBankv2 không lặp lại. Ở ngưỡng khuyến nghị ≥ medium, recall còn 44,8%, vì nhiều phát
hiện đúng nằm ở tầng low (khoá API ở AndroGoat, MD5 băm mã PIN). Trên 10 benchmark Ghera trong phạm vi, bản đã sửa hết
cảnh báo ở 9 benchmark; benchmark còn lại vẫn ghi tệp ra bộ nhớ ngoài ở bản an toàn nên công cụ không phân biệt được.

Kết quả quan trọng hơn là phạm vi: chỉ 29/111 lỗ hổng được công bố (26%) có luật tương ứng trong apiscan. Các lỗ hổng còn
lại là SQL injection, TrustManager và kiểm tra hostname tự viết, cài đặt WebView ngoài JavaScript, lỗi logic giữa các thành
phần, giải tuần tự hoá và nạp mã động. Trên Ghera, apiscan phát hiện đúng cơ chế 7/60 benchmark, trong khi Ranganath và
Mitra ghi nhận 14 công cụ gộp lại phát hiện 30/42 benchmark của bản Ghera cũ hơn [19]. Hai con số không so trực tiếp được
(tập benchmark khác, một công cụ so với hợp của 14 công cụ), nhưng cho thấy apiscan là công cụ có phạm vi hẹp.

Phân tích chín ca bỏ sót (sau khi chấm, không dùng để sửa luật) cho thấy bốn nguyên nhân:

- Công cụ không đọc tài nguyên `strings.xml`: thông tin đăng nhập viết cứng trong URL của OVAA, khoá và IV của hai benchmark
  mật mã Ghera đều nằm ở đây.
- Chế độ ECB ngầm định: `Cipher.getInstance("AES")` dùng ECB theo mặc định của Android, nhưng CRY-WEAK chỉ bắt chuỗi ghi
  rõ ECB.
- Phân tích theo từng dòng và theo tên biến: mật khẩu được ghép vào biến `logMessage` ở dòng trước khi ghi log; hằng
  `promoCode` không chứa từ khoá; tệp tạm ở bộ nhớ ngoài tạo bằng `File.createTempFile`.
- Đáp án ghi trước xếp sai luật ở ba mục; cách chấm được giữ nguyên theo đáp án ghi trước, chi tiết ở Phụ lục.

So sánh với mobsfscan trên cùng 111 lỗ hổng đã trình bày ở mục 3.5.2.

Như vậy, với RQ1: công cụ giữ đủ 6/6 lỗ hổng tĩnh của bộ đáp án (mục 3.4), nhưng kết quả này không lặp lại trên ứng dụng
mới. Trong phạm vi luật, recall là 62,1% (44,8% ở ngưỡng ≥ medium), và chỉ 29/111 lỗ hổng (26%) có luật tương ứng. Trên 7
lỗ hổng đã công bố còn tồn tại trong bản được đo, công cụ đúng cơ chế 3/7 và chỉ trỏ tới thành phần cho 4/7. Phạm vi luật,
chứ không phải độ nhạy trong phạm vi, là giới hạn chính.

## 3.8. Độ bền trên ứng dụng mới (RQ4)

Các mục 3.5–3.6 đo precision trên 19 ứng dụng đã dùng để chỉnh luật. Mục này hỏi con số đó giữ được đến đâu trên ứng dụng
mới: so sánh tập phát triển với mười một đợt holdout (3.8.1), rồi thử hai lần cải tiến luật theo các ca bỏ sót hoặc chỉ đúng thành phần với tiêu chí
ghi trước (3.8.2, 3.8.3).

### 3.8.1. Tập phát triển và tập kiểm tra độc lập

Trên chính ứng dụng dùng để phát triển ban đầu, precision tăng rõ qua từng kỹ thuật: NewPipe đi từ 5,3% (1/19 cảnh báo)
lên 33,3% (1/3) sau bốn kỹ thuật NET-HTTP, CFG-EXPORT, LOG-SENS và STO-EXT ở mục 3.2.3. Trên toàn tập phát triển tại thời điểm đóng băng mỗi đợt, precision gộp dao động 14–42% với mọi cảnh báo và 39–63% ở
ngưỡng ≥ medium (đường màu xanh ở Hình 3.5). Đây là các con số một đánh giá thông thường sẽ báo cáo.

Bảng 3.12 trình bày precision của mười một đợt holdout, mỗi đợt đo trên các ứng dụng mới trước khi luật được sửa dựa trên chúng.
Đợt 10 và đợt 11 được đo bằng bộ luật của chương này (v1).

*Bảng 3.12. Precision trên holdout theo đợt*

| Đợt | Ứng dụng | Số cảnh báo | TP | Precision | Precision chặt |
|---|---|---|---|---|---|
| 1 | Tusky, K-9 Mail | 22 | 4 | 18,2% | 18,2% |
| 2 | AntennaPod, Nextcloud | 169 | 9 | 5,3% | 5,3% |
| 3 | Conversations, Jellyfin | 85 | 13 | 15,3% | 9,4% |
| 4 | DAVx⁵, Feeder | 25 | 10 | 40,0% | 32,0% |
| 5 | Aegis, RedReader | 22 | 7 | 31,8% | 27,3% |
| 6 | KeePassDX, Breezy Weather | 54 | 2 | 3,7% | 1,9% |
| 7 | Gadgetbridge, Wikipedia | 107 | 3 | 2,8% | 2,8% |
| 8 | Briar, Money Manager Ex | 16 | 4 | 25,0% | 18,8% |
| 9 | Termux, Catima | 7 | 1 | 14,3% | 14,3% |
| 10 | Organic Maps, Etar, FlorisBoard, OpenTracks | 17 | 2 | 11,8% | 5,9% |
| 11 | KDE Connect, OpenKeychain, VLC, Tasks.org, Binary Eye, MuPDF viewer | 84 | 12 | 14,3% | 7,1% |

Hình 3.5 đặt precision holdout (đường màu cam) cạnh precision của tập phát triển tại thời điểm đóng băng mỗi đợt (đường
màu xanh). Hình (a) tính trên mọi cảnh báo, cho cả mười một đợt; hình (b) chỉ tính cảnh báo có độ tin cậy ≥ medium, và chỉ có
số liệu cho các đợt 6–11.

![Hình 3.5. Precision trên tập phát triển (tại thời điểm đóng băng) và trên holdout qua các đợt: (a) mọi cảnh báo; (b) cảnh báo có độ tin cậy ≥ medium](hinh/hinh3_3_holdout.png)

*Hình 3.5. Precision trên tập phát triển (tại thời điểm đóng băng) và trên holdout qua các đợt: (a) mọi cảnh báo; (b) cảnh báo có độ tin cậy ≥ medium*

Kết quả trả lời RQ4 một cách rõ ràng: **precision trên tập phát triển không phản ánh precision trên ứng dụng mới.** Precision
holdout dao động từ 2,8% đến 40% và không thấy xu hướng tăng theo thời gian, dù luật được cải tiến sau mỗi đợt. Tương quan
Spearman giữa thứ tự đợt và precision của 27 ứng dụng holdout có cảnh báo là −0,14 (p = 0,48). Precision gộp của các đợt
6–11 là 8,4% (24/285), không cao hơn 13,3% (43/323) của các đợt 1–5: hiệu −4,9 điểm %, khoảng tin cậy 95% theo ứng dụng
từ −23,7 đến +5,5 điểm %. Như vậy dữ liệu loại trừ một mức cải thiện lớn hơn khoảng 5,5 điểm % giữa hai nửa, nhưng 27 ứng
dụng chưa đủ để phát hiện một xu hướng nhỏ hơn mức đó. Phần lớn dao động đến từ khác biệt giữa các ứng dụng: precision từng
ứng dụng từ 0% đến 70%, trung vị 10%. Ở ngưỡng ≥ medium,
khoảng cách giữa tập phát triển và holdout ở các đợt 6–11 là từ 9 đến 56 điểm phần trăm (Hình 3.5b); precision holdout
ở ngưỡng này là 3,8–30,8% theo đợt, gộp 15,5% (23/148), và 22,2% (14/63) ở đợt 10–11.

Nguyên nhân là mỗi miền ứng dụng sinh ra một lớp báo nhầm mới mà luật chưa gặp (mục 3.6.3). Ví dụ, đợt 2 làm lộ việc luật
CRY-KEYLIT nhận nhầm hàng trăm tên khoá cơ sở dữ liệu là bí mật; đợt 3 làm lộ namespace giao thức XMPP; đợt 6 cho thấy ứng
dụng quản lý mật khẩu có từ vựng trùng đúng các từ khoá mà luật dùng để tìm (password, token, secret).

### 3.8.2. Thử nghiệm bộ luật CFG-EXPORT v2 và v3

Phân tích sau khi xem kết quả ở mục 3.7.1 gợi ý hai thay đổi cho luật CFG-EXPORT: (1) không hạ provider xuống tầng low chỉ
vì mã có gọi API kiểm tra ứng dụng gọi (CVE-2021-43863 có lời gọi này nhưng kiểm tra sai); (2) coi dịch vụ exported không
permission nhận action tuỳ biến là cảnh báo (dạng của CVE-2026-65995). Hai thay đổi được cài thành biến thể CFG-EXPORT v2 và đo trên holdout đợt 10 và 11 (10 ứng dụng mới), với tiêu chí ghi trước: giữ một thay đổi nếu nhóm cảnh báo bị nó tác động có
precision không thấp hơn precision ≥ medium của v1 trên cùng các ứng dụng; đợt 11 đo thêm biến thể v3, bỏ qua action thuộc thư viện (`androidx.`, `org.unifiedpush.`, `com.google.`).

Theo tiêu chí ghi trước, **cả hai thay đổi bị bỏ**: trên 10 ứng dụng mới, thay đổi (1) tác động 3 cảnh báo và thay đổi (2)
tác động 5 cảnh báo, không cảnh báo nào là TP (0/8), trong khi precision ≥ medium của v1 trên cùng các ứng dụng là 22,2% (14/63); cả tám cảnh
báo bị tác động đều là provider hoặc dịch vụ có kiểm tra bên gọi đúng, và v3 không bỏ được ba cảnh báo mới của đợt 11 vì action của chúng thuộc namespace giao thức `org.openintents`. Muốn bắt
lớp lỗi này cần phân tích nội dung của bước kiểm tra, không chỉ sự có mặt của nó. Trên tập lỗ hổng đã công bố, hai thay đổi
trông như cải tiến (recall 3/10 → 4/10, tính trên 10 lỗ hổng trước khi loại ba lỗ hổng của OsmAnd), nhưng chính trường hợp tạo nên "cải tiến" đó hoá ra đã được sửa trong bản được đo.
Bộ luật mặc định vẫn là v1; chi tiết từng đợt ở Phụ lục.

### 3.8.3. Thử nghiệm bộ luật v2 rút ra từ các ca bỏ sót

Ba nguyên nhân kỹ thuật ở mục 3.7.2 được cài thành bốn thay đổi của bộ luật thử nghiệm v2, mỗi thay đổi chỉ thêm cảnh báo: đọc khoá, IV từ
tài nguyên `strings.xml` (RES); coi `Cipher.getInstance("AES")` là ECB (ECB); theo dõi biến gán từ giá trị nhạy cảm rồi ghi
log trong cùng hàm (MULTI); nhận ra tệp tạm ở bộ nhớ ngoài (TMP). Tiêu chí ghi trước: giữ một thay đổi nếu InsecureBankv2
vẫn 6/6, recall trên một tập kiểm tra chưa từng thấy (InsecureShop, DVBA) không giảm, và cảnh báo
mới trên 28 ứng dụng thật có precision không thấp hơn 22,2%.

Kết quả: v2 vẫn giữ 6/6 trên InsecureBankv2 và đạt 3/6 trên tập kiểm tra chưa thấy, bằng v1; 9 cảnh báo mới trên 28 ứng dụng
thật đều sai (RES 0/4, MULTI 0/4, TMP 0/1, ECB 0/0); để tham khảo, trên Ghera v2 bắt 9/10 so với 7/10 của v1 nhưng bản đã
sửa còn cảnh báo 3/10 so với 1/10. Theo tiêu chí ghi trước, RES và MULTI bị bỏ, TMP và ECB chưa đủ dữ liệu để kết luận, và
bộ luật mặc định vẫn là v1. Trên dữ liệu dùng để rút ra các thay đổi, v2 trông như cải tiến rõ, nhưng trên tập kiểm tra chưa thấy nó
không thêm được lỗ hổng nào, và cả 9 cảnh báo mới trên 28 ứng dụng thật đều là báo nhầm (ví dụ RES coi tên khoá cài đặt
`encryption_algorithm_key` là khoá mã hoá). Đây là lần thứ hai một cải tiến trông tốt trên dữ liệu dùng để thiết kế nó không
đứng vững trên dữ liệu mới: một luật dựa trên dấu hiệu viết để bắt đúng một ca bỏ sót dễ khớp với mẫu vô hại ở ứng dụng
khác. Dữ liệu ở `03_benchmark/recall_vuln/v2/`.

Như vậy, với RQ4: precision đo trên tập dùng để chỉnh luật là một con số lạc quan. Trên ứng dụng mới, precision thấp hơn
nhiều, không thấy xu hướng tăng qua mười một đợt, và hai lần cải tiến theo ca bỏ sót không đứng vững trên dữ liệu mới. Đây
là một phát hiện về phương pháp đánh giá: công cụ dựa trên luật chỉ được đánh giá đúng khi precision được đo trên ứng dụng
chưa dùng để chỉnh luật.

## 3.9. Quét động có dẫn đường ở tầng API

Mục này kiểm tra lệnh `dynamic` (mục 3.2.6) trên hai máy chủ chạy cục bộ: backend có chủ đích của InsecureBankv2 (mục
3.9.1) và phần mềm máy chủ thật Jellyfin do sinh viên tự dựng (mục 3.9.2). Cả hai thực nghiệm chỉ gửi yêu cầu tới máy chủ
trên máy của sinh viên.

### 3.9.1. Backend có chủ đích InsecureBankv2

Phần này kiểm tra lệnh `dynamic` trên backend của InsecureBankv2. Backend chạy trong container chỉ lắng nghe ở
127.0.0.1, và OWASP ZAP 2.17.0 dùng chung network namespace với nó. Để đo phân tích tĩnh giúp quét động được bao nhiêu,
ZAP được chạy với bốn cấu hình. Mỗi cấu hình dùng một cặp container mới để cơ sở dữ liệu luôn ở trạng thái sạch. Kết quả ở
Bảng 3.13.

*Bảng 3.13. Kết quả ZAP trên backend InsecureBankv2 theo đầu vào dẫn đường*

| Cấu hình | Đầu vào cho ZAP | Cảnh báo | Mức high | Endpoint API được quét |
|---|---|---|---|---|
| A | Chỉ URL gốc | 3 | 0 | 0/6 |
| B | A + 6 đường dẫn từ bản đồ endpoint tĩnh | 9 | 0 | 6/6, chỉ bằng GET |
| C | B + 5 POST viết tay, tài khoản hợp lệ | 27 | 2 | 6/6, POST có tham số |
| D | B + 5 POST tự trích, giá trị giả | 26 | 2 | 6/6, POST có tham số |

Backend không có trang liên kết nào, nên spider của ZAP không tự tìm được endpoint; không có bản đồ thì ZAP không quét được
API. Riêng đường dẫn cũng chưa đủ: các endpoint chỉ nhận POST với tham số form, nên chỉ cấu hình C và D cho kết quả đáng
kể. Hai cảnh báo high của cấu hình C là **XSS phản xạ** ở `/login` và `/devlogin` (tham số `username`); kiểm tra lại bằng tay
cho thấy phản hồi `text/html` chứa nguyên đoạn mã chèn vào. Đây là lỗ hổng không có trong đáp án V01–V12. Các cảnh báo còn
lại là thiếu header bảo mật.

Cấu hình D kiểm tra việc tự động hoá bước dựng yêu cầu: công cụ tự trích đủ 5 yêu cầu POST, khớp từng tên tham số với tệp
viết tay của cấu hình C, và điền giá trị giả để ZAP thay bằng payload. Kết quả D có đúng hai cảnh báo XSS phản xạ như C
(toàn bộ lệnh chạy trong 123 giây); khác biệt chỉ ở mức low và medium. Trên 25 ứng dụng thật có sẵn thư mục dịch ngược tại thời điểm đo, việc trích yêu cầu không làm
đổi số cảnh báo tĩnh; công cụ trích được yêu cầu ở Wikipedia (33, Retrofit), Conversations (2), AntennaPod (3), Tasks.org
(3) và OpenKeychain (1), còn mã bị R8 đổi tên (Tusky) và URL chỉ biết lúc chạy thì không trích được.

ZAP không phát hiện được lỗ hổng nghiệp vụ nào của đáp án. Dựa trên bản đồ endpoint và tham số, đồ án kiểm chứng thủ công
từng mục bằng các yêu cầu có chủ đích, và xác nhận được cả bốn:

- **V07:** `/devlogin` chấp nhận `devadmin` với mật khẩu bất kỳ.
- **V08 (API1):** người dùng dinesh chuyển được tiền *từ* tài khoản của jack.
- **V09 (API2):** `/changepassword` đổi mật khẩu của người khác mà không cần xác thực; thông báo lỗi của `/login` cho phép dò
  tên người dùng.
- **V12:** mật khẩu dài một ký tự vẫn được chấp nhận.

Như vậy, quét tự động theo chữ ký chỉ phát hiện lỗi chèn mã và lỗi cấu hình. Lỗi phân quyền và lỗi luồng xác thực, vốn là
trọng tâm của OWASP API Top 10, cần yêu cầu có chủ đích mà phân tích tĩnh giúp xác định. Thực nghiệm này chỉ dùng một ứng
dụng có chủ đích với ZAP ở cấu hình mặc định; mục 3.9.2 lặp lại phép đo trên phần mềm máy chủ thật. Burp Suite và Frida
chưa được chạy. Dữ liệu nằm ở `03_benchmark/ket-qua-test/dynamic_ib/`.

### 3.9.2. Máy chủ thật tự dựng: Jellyfin

InsecureBankv2 là backend nhỏ viết ra để có lỗi. Để biết pipeline có dùng được trên phần mềm máy chủ thật hay không, đồ án
chạy cùng quy trình trên Jellyfin Server 10.11.11 [40], máy chủ media mã nguồn mở mà ứng dụng Jellyfin Android 2.7.3 (holdout
đợt 3, Bảng 3.4) kết nối tới. Máy chủ là bản cài của sinh viên, chạy trong container chỉ lắng nghe ở 127.0.0.1, với dữ liệu
giả: hai thư viện ảnh `ThuVienA`, `ThuVienB` và ba tài khoản thử (một quản trị; `userA` chỉ được xem `ThuVienA`, `userB` chỉ
được xem `ThuVienB`). Tiêu chí đo được ghi và khoá bằng mã băm trước khi khởi động máy chủ (Phụ lục). Đáp án cho bản đồ
endpoint là tệp OpenAPI do chính máy chủ công bố, gồm 314 đường dẫn sau khi chuẩn hoá. Thực nghiệm có ba phần.

**E1 — bản đồ endpoint.** Bản đồ của bộ luật đóng băng có 0 điểm cuối: ứng dụng gọi API qua SDK Kotlin sinh từ OpenAPI,
nằm ngoài phạm vi mã và bị R8 đổi tên. Tuỳ chọn mới `--endpoint-rules v2` lấy các literal dạng URI template
(`"/Items/{itemId}"`) ở mọi tệp, cho 11 đường dẫn và cả 11 khớp OpenAPI; vì tuỳ chọn này được viết sau khi đã thấy Jellyfin,
đây là số của tập phát triển. Dù khớp gần như tuyệt đối, bản đồ từ APK chỉ phủ 3,5–7,0% API máy chủ (11–22/314 đường dẫn; cận trên 22 là lần grep thủ công 23 literal của mã),
vì phần lớn ứng dụng là WebView tải giao diện web từ máy chủ.

**E2 — ZAP có và không có bản đồ, có và không có xác thực.** ZAP chạy bốn cấu hình, mỗi cấu hình trên cặp container mới với
dữ liệu khôi phục từ cùng một ảnh chụp. Cấu hình có xác thực gắn header chứa token của `userB` vào mọi yêu cầu (tuỳ chọn
`--header` của lệnh `dynamic`). Kết quả ở Bảng 3.14.

*Bảng 3.14. Kết quả ZAP trên máy chủ Jellyfin 10.11.11 theo đầu vào dẫn đường*

| Cấu hình | Đầu vào cho ZAP | Thời gian | Cảnh báo (medium/low/info) | Đường dẫn API đã gửi | Đường dẫn API nhận 2xx |
|---|---|---|---|---|---|
| A0 | Chỉ URL gốc | 162 s | 45 (2/38/5) | 4 | 4 |
| B0 | A0 + 11 đường dẫn từ bản đồ (`--endpoint-rules v2`) | 168 s | 48 (2/38/8) | 17 | 4 |
| A1 | A0 + token của `userB` | 172 s | 45 (2/38/5) | 4 | 4 |
| B1 | B0 + token của `userB` | 170 s | 57 (2/39/16) | 17 | 5 |

Không có cảnh báo mức high. Hai cảnh báo medium giống nhau ở cả bốn cấu hình và được kiểm tra lại bằng tay là đúng: trang
`/web/` không có header `X-Frame-Options` và `Content-Security-Policy`; đây là lỗi cấu hình header, không phải lỗi API. Giao
diện web là ứng dụng JavaScript một trang, nên spider chỉ chạm tới 4 endpoint công khai, và thêm token mà không có bản đồ
(A1) không thay đổi gì. Bản đồ tĩnh tăng số đường dẫn API được gửi từ 4 lên 17, nhưng số đường dẫn nhận phản hồi 2xx gần
như không đổi (4 lên 5, thêm `/Items` khi có token). Nguyên nhân là tham số đường dẫn được điền giá trị giữ chỗ chứ không
phải mã định danh thật, nên máy chủ trả 4xx và quét chủ động không đi được vào logic nghiệp vụ. Như vậy, trên phần mềm máy
chủ thật, giới hạn của pipeline chuyển từ việc biết endpoint sang việc có giá trị tham số hợp lệ.

**E3 — kiểm thử phân quyền thủ công.** Mười bảy yêu cầu thuộc OWASP API1, API3 và API5 được liệt kê trước. Mỗi ca gửi yêu
cầu bằng token của `userB` tới đối tượng của `userA` (mục, playlist, tuỳ chọn hiển thị, hồ sơ người dùng) hoặc tới chức năng
quản trị, và so với yêu cầu hợp lệ của chủ đối tượng. Kết quả: 13 ca an toàn, kể cả ba ca ghi (đánh dấu đã xem, đánh dấu yêu
thích, nâng quyền quản trị cho `userA`) đều bị từ chối 403; 2 ca là lỗ hổng đã biết công khai — `GET /Users/{userA}` và
`GET /Users` trả hồ sơ cùng toàn bộ chính sách quyền của mọi người dùng (API3); 2 ca mơ hồ (`/System/Info` lộ đường dẫn hệ
thống; `DELETE /Videos/ActiveEncodings` trả 204 nhưng không có phiên nào để quan sát tác dụng).

Ở hai ca lỗ hổng, người dùng thường đọc được 42 trường chính sách của mọi tài khoản (quyền quản trị, thư viện được phép,
số lần đăng nhập sai và ngưỡng khoá tài khoản), trong khi danh sách người dùng công khai không cần đăng nhập trả về rỗng,
tức máy chủ có ý ẩn danh sách này. Hành vi này đã được nêu công khai trong issue tổng hợp các vấn đề bảo mật tiềm ẩn của
Jellyfin [41], nên đây là kết quả tái lập trên bản 10.11.11, không phải phát hiện mới. Cả bốn cấu hình ZAP, kể cả B1 có
token và bản đồ, đều không phát hiện được hai lỗ hổng này. Kết quả giống với InsecureBankv2: quét động mặc định không thấy
lỗi phân quyền, còn bản đồ endpoint chỉ giúp xác định nơi cần kiểm thử thủ công. Dữ liệu và nhật ký sai lệch nằm ở
`03_benchmark/dynamic_jellyfin/`.

## 3.10. Các phát hiện trên ứng dụng thật và quy trình đề xuất

Ngoài các phép đo, công cụ đã dẫn tới một số phát hiện có giá trị khi người kiểm thử rà soát cảnh báo (Bảng
3.15). Mọi phát hiện đều từ phân tích tĩnh và cần kiểm chứng động — chỉ được thực hiện khi có sự cho phép của chủ ứng dụng.

*Bảng 3.15. Một số phát hiện bảo mật đáng chú ý*

| Lớp phát hiện | Ứng dụng | Ghi chú |
|---|---|---|
| Hai lỗ hổng mức nghiêm trọng cao ở thành phần exported không được bảo vệ | Hai ứng dụng trong tập đánh giá | Ẩn danh; sẽ báo riêng cho nhà phát triển trước khi công khai chi tiết |
| Activity cắt/sửa ảnh exported trả dữ liệu ảnh đã giải mã cho ứng dụng gọi | Tusky, Conversations (thư viện CanHub cropper), Gadgetbridge | Rủi ro chuỗi cung ứng (M2) |
| `PreviewActivity` của công cụ debug Compose lọt vào bản phát hành | Feeder, RedReader, Breezy Weather | Cấu hình build sai |
| Provider exported bỏ kiểm tra người gọi cho bảng metadata tệp | Nextcloud | Độ tin cậy trung bình |
| Sao lưu token/cookie/cơ sở dữ liệu không yêu cầu mã hoá | Jellyfin, RedReader | Trích xuất được qua adb backup trên Android ≤ 11 |
| Thông tin xác thực/khoá API nhúng cứng | Feeder (Basic Auth đồng bộ), AntennaPod (PodcastIndex) | |
| Ghi log mật khẩu ICE | Conversations | Mức nhẹ |

Từ các kết quả của chương, đồ án đề xuất quy trình ba bước khi kiểm thử bảo mật API của một ứng dụng Android: (1) sàng lọc
tự động bằng `apiscan` ở ngưỡng ≥ medium, bỏ khoảng 58% số cảnh báo, chấp nhận mất một phần phát hiện đúng ở tầng low (3/57 trên nhãn gán tay, 5/21 trên
ứng dụng có lỗ hổng cố ý, mục 3.6.1); (2)
chuyên gia rà soát theo thứ tự tầng tin cậy, high trước medium, và đọc danh sách bề mặt tiếp nhận intent để tìm lỗi logic
mà luật không bắt được (mục 3.7.1); (3) kiểm thử động dẫn đường bằng bản đồ endpoint, kèm kiểm thử phân quyền thủ công,
chỉ khi có văn bản cho phép của chủ ứng dụng (mục 3.9).

## 3.11. Thảo luận và hạn chế

**Bài học về phương pháp đánh giá.** Kết quả quan trọng nhất của chương không phải một con số precision cụ thể, mà là
khoảng cách giữa tập phát triển và holdout. Nếu chỉ đo trên các ứng dụng đã dùng để chỉnh luật, đồ án có thể báo cáo
precision 39–63% ở ngưỡng ≥ medium. Giao thức holdout nhiều đợt cho thấy con số thật trên ứng dụng mới, ở cùng ngưỡng,
chỉ là 15,5% gộp (đợt 6–11), thấp hơn nhiều và phụ thuộc mạnh vào miền ứng dụng. Đồ án đề xuất rằng việc đánh giá công cụ phân tích tĩnh nên kết hợp một bộ đáp
án có chủ đích (để đo recall) với nhiều đợt holdout trên ứng dụng thật (để đo precision).

**Giới hạn của luật dựa trên mẫu.** Các kỹ thuật ngữ cảnh giảm mạnh từng lớp báo nhầm đã biết, nhưng mỗi miền ứng dụng mới
lại sinh lớp báo nhầm mới. Nhiều báo nhầm còn lại là hành vi có chủ đích (WebView cần JavaScript, người dùng chủ động xuất
tệp) mà phân tích tĩnh không phân biệt được với lỗ hổng nếu không hiểu ngữ nghĩa ứng dụng.

**Ảnh hưởng của quy ước gán nhãn.** Precision tầng high thay đổi từ 80,6% xuống 9,7% chỉ vì một quy ước: coi cấu hình cleartext, tin CA người dùng và cho phép sao lưu ở cấp toàn ứng dụng là lỗ hổng hay hành vi có chủ đích. Mọi so sánh precision giữa các công
cụ chỉ có ý nghĩa khi dùng cùng một quy ước gán nhãn được công bố rõ.

**Phạm vi đóng góp ở tầng API.** Đóng góp của đồ án ở tầng API là dẫn đường, không phải phát hiện: thiếu bản đồ endpoint
thì ZAP không quét được điểm cuối API nào của InsecureBankv2, nhưng có bản đồ thì ZAP cũng chỉ tự phát hiện lỗi chèn mã và
lỗi cấu hình, còn lỗi phân quyền và lỗi luồng xác thực phải kiểm chứng bằng yêu cầu viết tay (mục 3.9). Trên Jellyfin, bản
đồ chỉ phủ 3,5–7,0% API máy chủ và cần mã định danh thật mới đi được vào logic nghiệp vụ.

**Giới hạn kỹ thuật của công cụ.**

- *Mã bị R8 dời ra ngoài phạm vi*: trên 28 ứng dụng thật và 4 ứng dụng có lỗ hổng cố ý, chỉ 2 ứng dụng (Tusky, DVBA) có
  package bị làm rối mà mã của ứng dụng import trực tiếp, và các tệp đó chỉ sinh 1 cảnh báo; khi xảy ra, nó che đúng mã
  nhạy cảm (khoá XOR viết cứng của DVBA). Dấu hiệu "tham chiếu lớp R của ứng dụng" được ghi trước để đo việc này không dùng
  được, vì sau khi dựng, mã thư viện cũng tham chiếu lớp R của ứng dụng.
- *Phạm vi mã*: namespace không có thành phần nào khai báo trong Manifest (mã lõi của Briar và Conversations) không được
  tự suy và cần chỉ định bằng `--app-pkg`. Trước khi có bộ suy phạm vi, precision của Nextcloud bị thổi phồng (44,4% với
  một phần ba mã so với 13,0% khi quét đủ phạm vi).
- *Mã đã tối ưu*: R8 [28] đổi tên hàm (hàm `replace` thành `p.g0`) và gộp mã thư viện vào package ứng dụng làm một số heuristic
  kết luận sai.
- *Phân tích luồng dữ liệu* chỉ trong một tệp; khoá khai báo ở lớp này và dùng ở lớp khác không được theo dõi.
- *Phân tích tĩnh không thấy lỗi phía máy chủ* (V08, V09, V12) và lỗi "vắng mặt cơ chế" (V03).

**Các mối đe doạ tới tính hợp lệ của kết quả.** Theo cách phân loại của Wohlin và cộng sự [25]:

- *Hiệu lực cấu trúc* (phép đo có đo đúng khái niệm không). Precision được đo bằng nhãn của một người gán, chưa có độ đồng
  thuận giữa người gán. Nhãn TP nghĩa là "điểm yếu có thật", chưa được xác nhận là khai thác được trên ứng dụng thật. Kết quả
  phụ thuộc quy ước gán nhãn: precision tầng high đổi từ 80,6% xuống 9,7% khi đổi quy ước về cấu hình mạng. Với MobSF, đơn vị
  "một cảnh báo" (cặp luật–tệp) do đồ án chọn, nên tỉ lệ "ít cảnh báo hơn khoảng 3,6 lần" phụ thuộc cách đếm này. Hai
  công cụ có tập luật khác nhau; phép so trên nhóm luật chung ở mục 3.5.1 là phân tích làm sau, không ghi trước. Precision
  được dùng làm thước đo thay cho tính dùng được, nhưng chưa có thực nghiệm với người kiểm thử (thời gian rà soát, số phát
  hiện được xử lý), nên lợi ích của việc đọc theo thứ tự tầng tin cậy mới là suy luận từ số cảnh báo. Bộ phiếu
  80 cảnh báo ẩn nhãn gốc (30 TP, 50 FP) và script tính Cohen's kappa [30] đã sẵn sàng ở
  `03_benchmark/ground-truth/dong_thuan/` nhưng chưa có người gán thứ hai. Một phép kiểm tra nhất quán tạm thời với một mô
  hình ngôn ngữ (Claude) gán nhãn mù cho mức đồng ý 65/80 (81,2%), Cohen's kappa 0,608 (khoảng tin cậy 95% bootstrap
  0,424–0,772); 12/15 mục bất đồng do một quy ước chưa viết vào hướng dẫn hoặc do phiếu thiếu ngữ cảnh, và mô hình gán TP
  nhiều hơn người gán gốc ở nhóm bộ nhớ ngoài. Kết quả này không thay được người gán thứ hai.
- *Hiệu lực nội tại* (kết quả có do yếu tố khác gây ra không). Cùng một người viết luật, chọn ứng dụng holdout và gán nhãn,
  nên việc chọn ứng dụng có thể vô tình thiên lệch; các đợt 10–11 còn được chọn có chủ đích để có nhiều thành phần exported.
  Giao thức holdout giảm rủi ro này bằng cách đóng băng luật và ghi tiêu chí trước, nhưng không loại bỏ được. Khi gán nhãn
  mẫu của MobSF, người gán đã biết nhãn của `apiscan`.
- *Hiệu lực ngoại tại* (kết quả có khái quát được không). Mọi ứng dụng thật đều là ứng dụng mã nguồn mở trên F-Droid, ít bị
  làm rối mã và gần như không có SDK quảng cáo; chưa có ứng dụng thương mại, ngân hàng hay thương mại điện tử. Tập lỗ hổng
  đã công bố trên ứng dụng thật chỉ có 7 mục và thiên về thành phần exported; recall của các luật mật mã, lưu trữ, ghi log
  mới đo trên ứng dụng có lỗ hổng cố ý và Ghera (mục 3.7.2), là các ứng dụng nhỏ viết để minh hoạ.
  Phần động mới chạy trên hai máy chủ (InsecureBankv2 và Jellyfin) với ZAP ở cấu hình mặc định.
- *Hiệu lực kết luận* (kết luận thống kê có vững không). Mỗi đợt holdout chỉ có 2–6 ứng dụng và 7–169 cảnh báo, nên
  precision từng đợt dao động mạnh. Vì cảnh báo của cùng một ứng dụng không độc lập, khoảng tin cậy được tính bằng
  bootstrap theo ứng dụng và rộng hơn đáng kể so với khoảng Wilson. Precision của MobSF ước lượng từ mẫu 100/1.182 cảnh báo.
  Recall trên 19 ứng dụng của tập đánh giá vẫn chưa biết, vì nhãn chỉ gán cho cảnh báo công cụ đưa ra.

**Đạo đức.** Thực nghiệm chỉ dùng ứng dụng có lỗ hổng có chủ đích và ứng dụng mã nguồn mở, chỉ phân tích tĩnh, không gửi
yêu cầu tới máy chủ của bên thứ ba. Hai phát hiện mức nghiêm trọng cao được ẩn danh trong báo cáo, kể cả lĩnh vực của ứng
dụng, và sẽ được báo riêng cho nhà phát triển trước khi công khai chi tiết.

## 3.12. Kết luận chương 3

Chương 3 đã cài đặt `apiscan` và đánh giá công cụ theo bốn câu hỏi nghiên cứu, với các phép đo ghi tiêu chí trước.

**RQ1 – Đúng đắn.** Công cụ phát hiện đủ 6/6 lỗ hổng tĩnh của InsecureBankv2 ở mọi phiên bản luật, kể cả ở ngưỡng ≥ medium,
trong khi MobSF mặc định chỉ báo 2/6 (3/6 khi chỉnh cấu hình). Ngoài bộ đáp án, recall trong phạm vi luật là 62,1% (18/29) trên AndroGoat, OVAA và
Ghera, nhưng chỉ 29/111 lỗ hổng (26%) có luật tương ứng; trên 7 lỗ hổng đã công bố còn tồn tại trong bản được đo, công cụ
đúng cơ chế 3/7 và chỉ trỏ tới thành phần cho 4/7.

**RQ2 – So với công cụ sẵn có.** Trên 19 ứng dụng thật — tập đã dùng để chỉnh luật của `apiscan` — cùng định nghĩa nhãn, precision của `apiscan` cao hơn MobSF 12,2
điểm % (khoảng tin cậy 95% theo ứng dụng +5,0 … +28,3) với số cảnh báo ít hơn khoảng 3,6 lần (331 so với 1.182); chỉ tính các nhóm luật hai công cụ cùng
có, chênh lệch còn 18,3% so với 7,5% với hai khoảng tin cậy chạm nhau. So với mobsfscan trên 111 lỗ hổng, `apiscan` phát hiện ít hơn (18 so với 23) nhưng hai công cụ chỉ trùng 5 lỗ hổng, và trên bản đã
sửa của Ghera, `apiscan` chỉ còn cảnh báo ở 1/7 benchmark so với 10/13 của mobsfscan.

**RQ3 – Cơ chế.** Lọc ở ngưỡng tin cậy ≥ medium bỏ 58,3% số cảnh báo, 69,3% số báo nhầm, mất 3/57 lỗ hổng thật trên nhãn
gán tay nhưng 5/21 phát hiện đúng trên ứng dụng có lỗ hổng cố ý; trong các cảnh báo được gán nhãn, tầng low gần như không
chứa lỗ hổng thật ở mọi đợt holdout. Về precision, điểm tin cậy chỉ ngang việc tắt hẳn các luật kém,
nhưng giữ được lỗ hổng của các luật đó. Bốn trong bảy kỹ thuật giảm báo nhầm không làm mất lỗ hổng đã biết nào; ba kỹ thuật còn lại là đánh đổi có đo.

**RQ4 – Độ bền.** Precision đo trên tập phát triển (39–63% ở ngưỡng ≥ medium) không giữ được trên ứng dụng mới: qua mười một
đợt holdout, precision là 2,8–40% với mọi cảnh báo và gộp 15,5% ở ngưỡng ≥ medium (đợt 6–11), không thấy xu hướng tăng. Hai
lần cải tiến luật theo các ca bỏ sót trông tốt trên dữ liệu dùng để thiết kế nhưng không thêm lỗ hổng nào trên dữ liệu mới.

Ở tầng API, bản đồ endpoint tĩnh là điều kiện để ZAP quét được API của InsecureBankv2 và giúp tìm ra hai lỗi XSS phản xạ
ngoài đáp án, nhưng lỗi phân quyền và lỗi luồng xác thực, trên cả InsecureBankv2 lẫn máy chủ thật Jellyfin, vẫn phải kiểm
chứng thủ công. Các hạn chế ở mục 3.11 và hướng phát triển được tổng kết trong phần Kết luận.
