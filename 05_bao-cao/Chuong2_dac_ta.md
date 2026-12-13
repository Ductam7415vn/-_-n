# CHƯƠNG 2. PHÂN TÍCH VÀ THIẾT KẾ CÔNG CỤ APISCAN

Chương 1 đã trình bày các lỗ hổng API của ứng dụng Android theo OWASP Mobile Top 10 (2024) [1] và OWASP API Security
Top 10 (2023) [2], cùng ba phương pháp kiểm tra và các công cụ sẵn có. Chương 2 xác định chính xác công cụ `apiscan`
phải làm gì trước khi Chương 3 trình bày cách cài đặt và đánh giá nó. Chương gồm bốn phần: phân tích yêu cầu (2.1), mô
hình ca sử dụng (2.2), đặc tả hình thức phần lõi phân tích (2.3) và thiết kế hệ thống (2.4). Trong chương, tên công cụ
viết là `apiscan` (tên lệnh); `APIScan.app` chỉ riêng ứng dụng macOS bọc giao diện web của công cụ.

Phần lõi — cách sinh cảnh báo, lọc báo nhầm, chấm độ tin cậy và bỏ qua cảnh báo đã duyệt — được đặc tả bằng ký hiệu
tập hợp và logic vị từ, vì đây là nơi đóng góp chính của đồ án nằm và là nơi cần lập luận chặt về recall. Các phần
còn lại (giao diện dòng lệnh, giao diện web, quét động) được đặc tả bằng UML 2.5.1 [31].

## 2.1. Phân tích yêu cầu

Yêu cầu của `apiscan` được rút ra từ ba khoảng trống nghiên cứu nêu ở mục 1.5: độ chính xác của công cụ trên ứng dụng
thật (FR-02 đến FR-04, FR-06), liên kết giữa phân tích tĩnh và kiểm thử tầng API (FR-05, FR-09), và mức chắc chắn của
từng cảnh báo (FR-04). Mục này xác định ai dùng công cụ, công cụ
phải làm gì, phải đạt chất lượng nào và những gì nằm ngoài phạm vi.

### 2.1.1. Tác nhân

Bảng 2.1 liệt kê các tác nhân. Ba tác nhân chính dùng trực tiếp công cụ; ba tác nhân phụ là hệ thống ngoài mà công cụ
gọi tới hoặc lấy dữ liệu từ đó.

*Bảng 2.1. Các tác nhân của apiscan*

| Tác nhân | Loại | Vai trò |
|---|---|---|
| Người kiểm thử bảo mật | Chính | Quét APK, đọc báo cáo, phân loại cảnh báo, chạy quét động trên hệ thống được phép |
| Lập trình viên ứng dụng | Chính | Quét bản build của chính mình, ghi nhận các cảnh báo đã duyệt để chỉ thấy cảnh báo mới ở lần sau |
| Hệ thống tích hợp liên tục (CI) | Chính | Gọi `apiscan scan`/`batch` không tương tác, đọc kết quả JSON |
| apktool, JADX | Phụ (hệ thống ngoài) | Giải nén tài nguyên/Manifest và dịch ngược mã DEX sang Java |
| OWASP ZAP | Phụ (hệ thống ngoài) | Quét động máy chủ API theo bản đồ endpoint |
| MobSF | Phụ (hệ thống ngoài) | Cung cấp báo cáo đối chứng để gộp |

### 2.1.2. Yêu cầu chức năng

Bảng 2.2 trình bày mười lăm yêu cầu chức năng, mỗi yêu cầu gắn với lệnh hoặc tham số cài đặt nó. FR-01 đến FR-05 là
phần quét tĩnh, FR-06 và FR-07 là cơ chế bỏ qua cảnh báo, FR-08 và FR-09 mở rộng sang quét hàng loạt và quét động,
FR-10 đến FR-14 là giao diện web và ứng dụng macOS, FR-15 phục vụ tích hợp liên tục.

*Bảng 2.2. Yêu cầu chức năng của apiscan*

| Mã | Yêu cầu | Lệnh tương ứng |
|---|---|---|
| FR-01 | Nhận một tệp APK, tự giải nén và dịch ngược, xuất báo cáo HTML, JSON và SARIF 2.1.0 | `apiscan scan` |
| FR-02 | Tự suy phạm vi mã của ứng dụng, loại mã thư viện bên thứ ba | `scan` (mặc định), `--app-pkg` để ghi đè |
| FR-03 | Phát hiện dấu hiệu lỗ hổng trong Manifest, network security config và mã nguồn; gắn nhãn OWASP Mobile 2024 | `scan` |
| FR-04 | Gán mức nghiêm trọng và độ tin cậy cho từng cảnh báo; lọc theo ngưỡng tin cậy | `--min-confidence` |
| FR-05 | Trích bản đồ endpoint API và bề mặt tiếp nhận intent | `scan` |
| FR-06 | Tắt luật và bỏ qua cảnh báo đã duyệt qua tệp cấu hình YAML, kèm lý do | `--config` |
| FR-07 | Sinh tệp cấu hình bỏ qua mọi cảnh báo hiện có (baseline) | `apiscan baseline` |
| FR-08 | Quét nhiều APK, xuất báo cáo từng ứng dụng và bảng tổng hợp | `apiscan batch` |
| FR-09 | Quét động máy chủ API bằng ZAP, dẫn đường bằng bản đồ endpoint, gộp với kết quả tĩnh | `apiscan dynamic` |
| FR-10 | Giao diện web cục bộ chạy mọi lệnh trên, lưu lịch sử từng lần chạy (tham số, nhật ký, kết quả), cho dừng và xoá lần chạy | `apiscan ui` |
| FR-11 | Phân loại từng cảnh báo (đúng / báo nhầm / chưa chắc / đã sửa) kèm ghi chú, xem mã nguồn tại vị trí cảnh báo | `apiscan ui` |
| FR-12 | Từ kết quả phân loại, xuất tệp cấu hình bỏ qua các cảnh báo báo nhầm và tệp nhãn JSON; nhập tệp nhãn có sẵn | `apiscan ui` |
| FR-13 | Thư viện báo cáo: liệt kê mọi báo cáo đã quét hoặc nhập, so sánh với lần quét trước của cùng ứng dụng, in báo cáo | `apiscan ui` |
| FR-14 | Ứng dụng macOS mở giao diện web trong cửa sổ riêng, tự khởi động máy chủ cục bộ; mang theo bản script của công cụ nên không phụ thuộc vị trí repo | `APIScan.app` |
| FR-15 | Trả mã thoát riêng khi còn cảnh báo hiển thị có độ tin cậy từ một ngưỡng trở lên, để CI chặn bản build | `--fail-on` của `scan`, `batch` |

### 2.1.3. Yêu cầu phi chức năng

Bảng 2.3 trình bày tám yêu cầu phi chức năng. NFR-01 về an toàn và đạo đức được đặt đầu tiên vì nó giới hạn mọi chức
năng còn lại; NFR-02 và NFR-03 là điều kiện để các tính chất hình thức ở mục 2.3 có ý nghĩa.

*Bảng 2.3. Yêu cầu phi chức năng của apiscan*

| Mã | Nhóm | Yêu cầu |
|---|---|---|
| NFR-01 | An toàn, đạo đức | Công cụ chỉ đọc và phân tích APK, không sinh mã khai thác. Quét động chỉ chạy khi mục tiêu thuộc mạng riêng hoặc có tệp văn bản cho phép (đặc tả ở 2.3.9). Giao diện web chỉ lắng nghe trên 127.0.0.1 và từ chối yêu cầu có Host khác 127.0.0.1/localhost để chặn DNS rebinding |
| NFR-02 | Tái lập | Cùng APK, cùng phiên bản luật, cùng cấu hình cho cùng kết quả. Thư mục làm việc đặt theo SHA-256 của APK |
| NFR-03 | Ổn định định danh | Định danh cảnh báo không đổi khi mã xung quanh dịch dòng, để cấu hình bỏ qua vẫn khớp ở bản build sau (2.3.6) |
| NFR-04 | Truy vết | Mỗi cảnh báo có vị trí `tệp:dòng` hoặc thành phần Manifest, kèm trích đoạn bằng chứng |
| NFR-05 | Hiệu năng | Thời gian quét một APK phải đủ nhanh để chạy trong CI; số đo thực tế trình bày ở mục 3.2.6 |
| NFR-06 | Khả chuyển | Chạy trên macOS/Linux với Python 3 và JDK; cài đặt bằng `pip install`; báo cáo SARIF đọc được bởi GitHub Code Scanning và các IDE |
| NFR-07 | Khả dụng | Một lệnh duy nhất từ APK tới báo cáo; báo cáo HTML đọc được không cần công cụ khác |
| NFR-08 | Nhất quán | Giao diện web chạy đúng lệnh `apiscan.py` dưới dạng tiến trình con, nên kết quả giống hệt dòng lệnh; cổng an toàn của quét động vẫn do `apiscan.py` kiểm tra |

### 2.1.4. Ràng buộc và ngoài phạm vi

Bên cạnh các yêu cầu trên, công cụ chịu bốn ràng buộc sau; chúng cũng là giới hạn của các kết quả đánh giá ở Chương 3:

- Phân tích tĩnh làm việc trên mã Java do JADX dịch ngược; mã native (`.so`), mã nạp động và mã bị làm rối mạnh nằm ngoài phạm vi.
- Luật mã nguồn xét từng dòng và luồng dữ liệu trong phạm vi một tệp; luồng dữ liệu liên tệp không được phân tích.
- Với ứng dụng của bên thứ ba, chỉ phân tích tĩnh. Quét động chỉ thực hiện trên máy chủ dựng cục bộ trong lab (backend InsecureBankv2, máy chủ Jellyfin tự cài).
- Công cụ báo *dấu hiệu* lỗ hổng; kết luận lỗ hổng có thật cần người kiểm thử xác nhận.

## 2.2. Mô hình ca sử dụng

Mô hình ca sử dụng (*use case*, UML 2.5.1 [31]) mô tả chức năng của công cụ từ phía người dùng, làm cầu nối giữa các
yêu cầu ở mục 2.1 và đặc tả hình thức ở mục 2.3.

### 2.2.1. Sơ đồ ca sử dụng

Hình 2.1 cho thấy sáu ca sử dụng của `apiscan`. UC01 (quét một APK) là ca trung tâm: UC02 (quét hàng loạt) và UC05
(quét động) đều bao hàm (*include*) UC01, còn UC03 (cấu hình luật và bỏ qua cảnh báo) mở rộng (*extend*) UC01 khi người
dùng truyền tệp cấu hình. Hai ca nội bộ "Giải nén và dịch ngược" và "Kiểm tra quyền quét mục tiêu" là nơi công cụ giao
tiếp với apktool/JADX và với điều kiện an toàn của quét động.

![Hình 2.1. Sơ đồ use case của apiscan](hinh/hinh2_1_use_case.png)

*Hình 2.1. Sơ đồ use case của apiscan*

### 2.2.2. Đặc tả các ca sử dụng chính

Bốn ca sử dụng được đặc tả chi tiết ở Bảng 2.4 đến Bảng 2.7. Hai ca còn lại không cần bảng riêng: UC02 chỉ lặp UC01
trên từng tệp APK rồi ghép bảng tổng hợp, còn UC04 (sinh baseline) là trường hợp riêng của việc xuất cấu hình bỏ qua ở
UC06, được đặc tả hình thức ở mục 2.3.6.

*Bảng 2.4. Đặc tả use case UC01 — Quét một APK*

| Mục | Nội dung |
|---|---|
| Tác nhân | Người kiểm thử, lập trình viên, CI |
| Tiền điều kiện | Có tệp APK hợp lệ; apktool, JADX và Java đã cài |
| Hậu điều kiện | Thư mục báo cáo chứa `report.html`, `report.json` và `report.sarif`; mã thoát theo 2.3.7; mỗi cảnh báo trong báo cáo thoả các ràng buộc ở 2.3.2 |
| Luồng chính | 1. Người dùng chạy `apiscan scan app.apk`. 2. Hệ thống tính SHA-256 của APK. 3. Nếu chưa có thư mục làm việc tương ứng, gọi apktool và JADX. 4. Hệ thống suy phạm vi mã (2.3.3). 5. Chạy luật Manifest, NSC và mã nguồn (2.3.4). 6. Chấm độ tin cậy (2.3.5). 7. Áp cấu hình tắt luật và bỏ qua (2.3.6). 8. Lọc theo ngưỡng tin cậy. 9. Xuất báo cáo, in tóm tắt ra màn hình. 10. Nếu có `--fail-on φ`, trả mã thoát theo hàm `exit` ở 2.3.7 |
| Luồng rẽ nhánh | 3a. Đã có thư mục làm việc và không có `--force-decompile`: dùng lại. 4a. Người dùng truyền `--app-pkg`: dùng phạm vi đó, bỏ qua bước suy. 7a. Không có `--config`: không tắt luật, không bỏ qua |
| Ngoại lệ | E1. Thiếu apktool/JADX: báo lỗi và dừng. E2. Tệp cấu hình sai cú pháp: báo lỗi vị trí và dừng, không quét. E3. Dịch ngược lỗi một phần: quét trên phần dịch được |

*Bảng 2.5. Đặc tả use case UC03 — Cấu hình luật và bỏ qua cảnh báo*

| Mục | Nội dung |
|---|---|
| Tác nhân | Lập trình viên |
| Tiền điều kiện | Đã có ít nhất một báo cáo của UC01 |
| Hậu điều kiện | Ở lần quét sau, cảnh báo khớp một mục bỏ qua được chuyển sang danh sách "đã bỏ qua" kèm lý do, không bị xoá |
| Luồng chính | 1. Lập trình viên tạo `apiscan.yml` (hoặc sinh bằng UC04). 2. Khai báo `disable` (mã luật), `min_confidence`, và các mục `suppress` gồm một hoặc nhiều điều kiện `id`/`rule`/`location`/`evidence` cùng `reason`. 3. Chạy `apiscan scan --config apiscan.yml`. 4. Báo cáo liệt kê riêng cảnh báo bị bỏ qua và các mục bỏ qua không khớp cảnh báo nào |
| Ngoại lệ | E1. Mục bỏ qua thiếu `reason` hoặc không có điều kiện nào: từ chối cấu hình |

*Bảng 2.6. Đặc tả use case UC05 — Quét động có dẫn đường*

| Mục | Nội dung |
|---|---|
| Tác nhân | Người kiểm thử |
| Tiền điều kiện | Đã có `report.json` của UC01; ZAP đang chạy; có quyền kiểm thử máy chủ đích |
| Hậu điều kiện | Báo cáo động gộp cảnh báo ZAP với kết quả tĩnh; báo cáo ghi rõ căn cứ được phép quét |
| Luồng chính | 1. Chạy `apiscan dynamic report.json --target URL`. 2. Hệ thống kiểm tra điều kiện được phép (2.3.9). 3. Lấy bản đồ endpoint và yêu cầu mẫu trích từ mã làm điểm khởi đầu cho ZAP. 4. Chạy active scan trong giới hạn thời gian. 5. Gộp cảnh báo, xuất báo cáo |
| Ngoại lệ | E1. Mục tiêu không thuộc mạng riêng và không có `--authorization`: từ chối, không gửi yêu cầu nào. E2. Tệp uỷ quyền không tồn tại: từ chối |

*Bảng 2.7. Đặc tả use case UC06 — Xem và phân loại báo cáo*

| Mục | Nội dung |
|---|---|
| Tác nhân | Người kiểm thử |
| Tiền điều kiện | Giao diện web đang chạy (`apiscan ui` hoặc ứng dụng macOS); có ít nhất một lần quét đã xong hoặc một `report.json` được nhập vào thư viện |
| Hậu điều kiện | Mỗi cảnh báo đã duyệt có trạng thái phân loại và ghi chú; nếu xuất, có tệp `apiscan.yml` bỏ qua các cảnh báo báo nhầm và tệp nhãn JSON |
| Luồng chính | 1. Người kiểm thử mở báo cáo trong thư viện. 2. Hệ thống hiển thị kết luận tổng, danh sách cảnh báo theo OWASP và độ tin cậy, đánh dấu cảnh báo mới so với lần quét trước của cùng ứng dụng. 3. Người kiểm thử mở một cảnh báo, xem đoạn mã nguồn tại vị trí cảnh báo. 4. Chọn trạng thái (đúng / báo nhầm / chưa chắc / đã sửa) và ghi chú; hệ thống lưu ngay. 5. Xuất `apiscan.yml` và tệp nhãn |
| Luồng rẽ nhánh | 2a. Có tệp nhãn sẵn: nhập vào, hệ thống điền trạng thái cho các cảnh báo khớp. 5a. In báo cáo: trang in ẩn thanh điều hướng và các nút |
| Ngoại lệ | E1. Trạng thái không thuộc tập cho phép: từ chối. E2. Vị trí cảnh báo không trỏ tới tệp mã có trong thư mục làm việc: không hiển thị mã |

## 2.3. Đặc tả hình thức phần lõi phân tích

Mục này đặc tả phần lõi theo thứ tự xử lý của lệnh `scan`: định nghĩa cảnh báo (2.3.2), xác định phạm vi mã cần quét
(2.3.3), sinh cảnh báo bằng luật (2.3.4), chấm độ tin cậy (2.3.5), bỏ qua cảnh báo đã duyệt (2.3.6), rồi ghép thành hàm
phân tích tổng thể (2.3.7). Hai mục cuối đặc tả điểm an toàn hiển thị trên giao diện (2.3.8) và điều kiện an toàn của
quét động (2.3.9). Sau mỗi định nghĩa có một câu diễn giải bằng lời.

### 2.3.1. Ký hiệu và miền giá trị

Các ký hiệu dưới đây được dùng xuyên suốt mục 2.3.

- `A` là tập các tệp APK. Với `a ∈ A`: `M(a)` là cây XML của AndroidManifest; `N(a)` là tệp network security config được
  Manifest tham chiếu (có thể rỗng); `J(a)` là tập tệp Java do JADX sinh ra.
- Mỗi tệp `f ∈ J(a)` có đường dẫn `path(f)` và là dãy dòng `f = ⟨l₁, l₂, …, lₙ⟩`.
- `R` là tập mã luật, chia thành `R_M` (Manifest: CFG-DEBUG, CFG-BACKUP, CFG-EXPORT, NET-CLEAR, NET-SDK),
  `R_N` (NSC: NET-NSC, NET-TRUST) và `R_J` (mã nguồn: CRY-WEAK, CRY-HASH, CRY-IV0, CRY-KEYLIT, CRY-KEYHARD, NET-HTTP,
  LOG-SENS, STO-EXT, STO-PREF-WORLD, WEB-JS, WEB-IFACE, API-HIDDEN, KEY-SERVICE).
- `O = {M1, …, M10}` là nhãn OWASP Mobile 2024; mỗi luật có đúng một nhãn `owasp : R → O`.
- Hai tập có thứ tự toàn phần: `Sev = {info < low < medium < high}` và `Conf = {low < medium < high}`.
- `pre(s, x)` đúng khi chuỗi `s` bắt đầu bằng tiền tố `x`; `Σ*` là tập chuỗi.

### 2.3.2. Cảnh báo

Một cảnh báo là bộ bảy

```
i = (r, o, s, ℓ, e, c, k)
```

với `r ∈ R` là luật sinh ra cảnh báo, `o = owasp(r)`, `s ∈ Sev`, `ℓ` là vị trí (`path:dòng` hoặc thành phần Manifest),
`e ∈ Σ*` là trích đoạn bằng chứng (cắt tối đa 160 ký tự), `c ∈ Conf` là độ tin cậy và `k` là định danh ổn định (2.3.6).
Ký hiệu `I` là tập mọi cảnh báo. Ràng buộc bất biến:

- **(C1)** `o = owasp(r)` — nhãn OWASP xác định duy nhất bởi luật.
- **(C2)** `ℓ` trỏ tới vị trí có thật trong `M(a)`, `N(a)` hoặc `J(a)`, và `e` là trích đoạn của chính vị trí đó.
- **(C3)** Mức nghiêm trọng `s` và độ tin cậy `c` độc lập: `s` nói hậu quả *nếu* điểm yếu có thật, `c` nói bằng chứng chắc đến đâu.

### 2.3.3. Phạm vi mã của ứng dụng

Gọi `pkg(a)` là thuộc tính `package` của Manifest, `Comp(a)` là tập thành phần (activity, activity-alias, service,
receiver, provider), `Lib` là tập tiền tố namespace thư viện đã biết. Hàm `ns(x)` lấy namespace của lớp `x`: phần tiền
tố chung với `pkg(a)` nếu dài từ hai đoạn trở lên, ngược lại hai đoạn đầu của tên gói; `ns(x) = ⊥` nếu `x` thuộc `Lib`.

```
cnt(n)    = |{ x ∈ Comp(a) : ns(x) = n }|
Launch(a) = { ns(x) : x ∈ Comp(a), x có intent-filter MAIN + LAUNCHER }
Cand(a)   = {pkg(a)} ∪ {ns(appClass(a))} ∪ { n : cnt(n) ≥ 2 ∨ n ∈ Launch(a) }
Code(a)   = { n ∈ Cand(a) : J(a) có ít nhất một tệp .java khác R.java nằm dưới n }
Scope(a)  = { n ∈ Code(a) : ¬∃ m ∈ Code(a), m ≠ n ∧ pre(n, m + ".") }
```

Tức là phạm vi là các namespace ứng viên có mã thật, sau khi bỏ namespace con của namespace đã có. Tập tệp được quét là

```
J_S(a) = { f ∈ J(a) : ∃ n ∈ Scope(a), path(f) nằm dưới n } \ { R.java, R$*.java }
```

Nếu người dùng truyền `--app-pkg P` thì `Scope(a) = P`. Nếu `Scope(a) = ∅` thì dùng `{pkg(a)}`.

### 2.3.4. Luật phát hiện

**Luật mã nguồn.** Mỗi luật `r ∈ R_J` gồm một mẫu cú pháp `match_r : Σ* → 𝔹` (biểu thức chính quy) và một điều kiện
ngữ cảnh `ctx_r : Σ* × J → 𝔹`. Luật không có điều kiện ngữ cảnh riêng có `ctx_r ≡ true`. Tập cảnh báo mã nguồn là

```
I_J(a) = { (r, owasp(r), sev(r), path(f):j, lⱼ, κ_r(lⱼ, f), ·) :
           f ∈ J_S(a), lⱼ ∈ f, r ∈ R_J, match_r(lⱼ) ∧ ctx_r(lⱼ, f) }
```

Riêng tệp `BuildConfig.java` chỉ áp luật CRY-KEYLIT. Điều kiện ngữ cảnh của các luật chính được liệt kê ở Bảng 2.8.

*Bảng 2.8. Điều kiện ngữ cảnh của các luật mã nguồn chính*

| Luật | `ctx_r(l, f)` đúng khi |
|---|---|
| NET-HTTP | `l` có literal `http://` dùng để kết nối: không phải đối số của hàm so sánh chuỗi hay hàm XML/namespace, không phải URI đặc tả (`#`, `/ns/`, `.dtd`…), không phải hằng namespace, không phải link mở bằng intent VIEW, không phải `"http://"` đi cùng `"https://"`. Hạ cấp `replace("https://", "http://")` luôn được giữ |
| LOG-SENS | Đối số của lời gọi `Log.*` có biểu thức (ngoài literal) mang tên nhạy cảm, hoặc literal chứa từ khoá được nối với một giá trị hay có placeholder định dạng |
| STO-EXT | `l` ghép thư mục bộ nhớ ngoài với một tên tệp (không tính tham chiếu thư mục trơn và tên quyền `*_EXTERNAL_STORAGE`) |
| CRY-KEYLIT | Literal được gán không phải là *tên* khoá (hằng `KEY_*`, `PREF_*`, tên định danh có dấu chấm…) |
| CRY-KEYHARD | Dòng `j` thuộc `H(f)` — tập dòng có `SecretKeySpec` mà đối số khoá truy ngược được, qua biến và tham số trong cùng tệp, về literal chuỗi hoặc mảng byte |

**Luật Manifest và NSC.** Các luật này là vị từ trên `M(a)` và `N(a)`, ví dụ:

```
CFG-DEBUG  ⇔ M(a) có android:debuggable = "true"
NET-CLEAR  ⇔ M(a) có android:usesCleartextTraffic = "true"
NET-SDK    ⇔ targetSdk(a) < 28
NET-NSC    ⇔ base-config có cleartextTrafficPermitted = "true"
             ∨ ∃ domain-config d có cleartext = "true" (kế thừa từ cha) và domain công khai
```

`domain công khai` là domain không thuộc mạng riêng hay tên không cần TLS (localhost, IP nội bộ, `.onion`, `.local`…).

**Thành phần exported.** Gọi `x ∈ Comp(a)` với `F(x)` là tập intent-filter, `Act(x)` là tập action, `t = targetSdk(a)`,
và `Sent(a)` là tập action mà chính mã ứng dụng tự gửi (qua `setAction`/`new Intent`). Thành phần được export khi

```
Exp(x) ⇔ enabled(x) ≠ false ∧ (
           exported(x) = "true"
         ∨ (exported(x) không khai báo ∧ x là provider ∧ t < 17)
         ∨ (exported(x) không khai báo ∧ x không là provider ∧ F(x) ≠ ∅ ∧ t < 31) )
Open(x) ⇔ Exp(x) ∧ không có permission (với provider: thiếu readPermission hoặc writePermission)
```

Tập thành phần mở được chia thành hai phần rời nhau:

```
Alert(a)   = { x : Open(x) ∧ ( Act(x) = ∅ ∨ ∃ α ∈ Act(x), α ∈ Sent(a) ∧ ¬pre(α, "android.") ) }
Surface(a) = { x : Open(x) } \ Alert(a)
```

Mỗi `x ∈ Alert(a)` sinh một cảnh báo CFG-EXPORT; mỗi `x ∈ Surface(a)` chỉ được liệt kê ở bề mặt tiếp nhận intent
(thành phần có lý do chính đáng để mở, cần rà soát xử lý đầu vào nhưng không tính là lỗ hổng).

### 2.3.5. Hàm độ tin cậy

Độ tin cậy gán theo hai tầng: tín hiệu riêng của từng cảnh báo (`κ_r`), nếu không có thì mặc định của luật (`ρ`).

```
conf(i) = κ_r(i)   nếu κ_r(i) ≠ ⊥
        = ρ(r)     nếu ngược lại
```

`ρ` gán theo *loại bằng chứng* của luật, đặt trước, không suy từ precision đo được:

*Bảng 2.9. Độ tin cậy mặc định ρ theo loại bằng chứng của luật*

| `ρ(r)` | Ý nghĩa | Luật |
|---|---|---|
| high | Bằng chứng trực tiếp: cờ cấu hình, giá trị literal, luồng từ hằng | CFG-DEBUG, NET-CLEAR, NET-NSC, NET-TRUST, NET-SDK, CRY-IV0, CRY-KEYHARD, STO-PREF-WORLD |
| medium | Dấu hiệu mạnh nhưng có thể có kiểm tra mà phân tích tĩnh không thấy | CFG-EXPORT, CRY-KEYLIT, CRY-WEAK, LOG-SENS, NET-HTTP, API-HIDDEN, WEB-IFACE, luật không có trong bảng |
| low | Bề mặt rủi ro, tự nó chưa phải lỗ hổng | STO-EXT, WEB-JS, CRY-HASH, KEY-SERVICE |

Ví dụ `κ_r` cho literal bí mật (CRY-KEYLIT) với giá trị `v`, dùng entropy Shannon

```
H(v) = − Σ_{ch ∈ v} p(ch) · log₂ p(ch),   p(ch) = (số lần ch xuất hiện trong v) / |v|

κ(v) = high   nếu v có tiền tố khoá đã biết (AIza, AKIA, ghp_, sk_live_, …)
     = low    nếu |v| < 8, hoặc v là tên bảng mã, đường dẫn, URL, nhãn chữ ≤ 3 từ, hoặc tên định danh
     = high   nếu |v| ≥ 16 ∧ v không có khoảng trắng ∧ H(v) ≥ 3,5 ∧ v có cả chữ và số
     = medium trong các trường hợp còn lại
```

Các `κ_r` khác: CRY-IV0 là high khi mảng byte thực sự được truyền vào `IvParameterSpec`/`GCMParameterSpec`, ngược lại low;
CFG-EXPORT là low khi thành phần là LAUNCHER hoặc mã lớp có gọi API kiểm tra danh tính bên gọi (`getCallingUid`,
`checkCallingPermission`…); CFG-BACKUP là medium khi có quy tắc sao lưu (`fullBackupContent`, `dataExtractionRules`,
`backupAgent`), ngược lại high; STO-EXT là medium khi dòng có tên tệp dữ liệu hoặc API ghi tệp, ngược lại low.

### 2.3.6. Định danh ổn định và cơ chế bỏ qua

**Định danh.** Gọi `strip(ℓ)` là vị trí sau khi bỏ hậu tố `:dòng`, `norm(e)` là bằng chứng sau khi gộp khoảng trắng,
`‖` là phép nối với ký tự phân cách `0x1F`:

```
k(i) = SHA-1( r ‖ strip(ℓ) ‖ norm(e) )[0..12)
```

Tính chất **(P-ID)**: nếu bản build sau chỉ dịch dòng của cảnh báo (cùng luật, cùng tệp, cùng bằng chứng) thì `k`
không đổi. Đây là cơ sở để cấu hình bỏ qua dùng được qua nhiều phiên bản (NFR-03).

**Mục bỏ qua.** Một mục bỏ qua `σ` là bộ điều kiện tuỳ chọn `(id, rule, location, evidence)` có ít nhất một thành phần
khác rỗng, cùng lý do `reason(σ) ≠ ε`. Gọi `glob(p, s)` là khớp mẫu kiểu shell, phân biệt hoa thường:

```
match(σ, i) ⇔ (id(σ) = ⊥ ∨ id(σ) = k(i))
            ∧ (rule(σ) = ⊥ ∨ rule(σ) = r(i))
            ∧ (location(σ) = ⊥ ∨ glob(location(σ), ℓ(i)))
            ∧ (evidence(σ) = ⊥ ∨ glob(evidence(σ), e(i)))
```

Với danh sách mục `Σ = ⟨σ₁, …, σₘ⟩`, cảnh báo bị bỏ qua theo mục khớp *đầu tiên*:

```
first(i) = min { q : match(σ_q, i) }        (⊥ nếu không có)
Supp(I, Σ) = { (i, reason(σ_first(i))) : first(i) ≠ ⊥ }
Kept(I, Σ) = { i ∈ I : first(i) = ⊥ }
Unmatched(Σ) = { q : ∀ i ∈ I, ¬match(σ_q, i) }
```

`Unmatched` được báo lại cho người dùng để phát hiện mục bỏ qua đã lỗi thời.

**Phân loại và sinh danh sách bỏ qua.** Kết quả phân loại ở UC06 là hàm bộ phận
`τ : I ⇀ {tp, fp, unsure, fixed}`. Tệp cấu hình xuất ra từ giao diện là danh sách

```
Σ_τ = ⟨ (id = k, reason = ghi chú) : k ∈ { k(i) : τ(i) = fp } ⟩      (mỗi k một lần)
```

và lệnh `baseline` là trường hợp riêng với `τ(i) = fp` cho mọi cảnh báo của báo cáo. Theo (P-ID), áp `Σ_τ` lên bản
build sau sẽ ẩn đúng các cảnh báo đã xác nhận là báo nhầm, chỉ để lại cảnh báo mới hoặc cảnh báo đúng.

### 2.3.7. Hàm phân tích tổng thể

Với APK `a`, tập luật bị tắt `D ⊆ R`, danh sách bỏ qua `Σ` và ngưỡng `θ ∈ Conf`:

```
I₀      = I_M(a) ∪ I_N(a) ∪ I_J(a)                 (mỗi i nhận c = conf(i), k = k(i))
Dis     = { i ∈ I₀ : r(i) ∈ D }
I₁      = I₀ \ Dis
Kept    = Kept(I₁, Σ),     Supp = Supp(I₁, Σ)
Shown   = { i ∈ Kept : c(i) ≥ θ }
Hidden  = Kept \ Shown

analyze(a, D, Σ, θ) = (Shown, |Hidden|, Supp, |Dis|, Unmatched(Σ), Surface(a), Endpoints(a))
```

Tức là công cụ sinh mọi cảnh báo, bỏ những cảnh báo của luật bị tắt, tách các cảnh báo khớp mục bỏ qua, rồi chỉ hiển thị
những cảnh báo còn lại có độ tin cậy từ ngưỡng `θ` trở lên; số cảnh báo bị ẩn và bị tắt vẫn được ghi vào báo cáo.

Bốn tính chất dưới đây suy ra trực tiếp từ các định nghĩa trên. Việc mã cài đặt tuân theo chúng không được chứng minh hình
thức trên mã nguồn, mà được kiểm bằng ca kiểm thử hồi quy (Bảng 2.10):

- **(P1) Phân hoạch.** `I₀ = Shown ⊎ Hidden ⊎ π₁(Supp) ⊎ Dis`. Không cảnh báo nào biến mất mà không được đếm: báo cáo
  luôn cho biết bao nhiêu cảnh báo bị ẩn, bị bỏ qua, bị tắt.
- **(P2) Đơn điệu theo ngưỡng.** `θ ≤ θ' ⇒ Shown(θ') ⊆ Shown(θ)`. Nâng ngưỡng chỉ bớt cảnh báo, không thêm.
- **(P3) Lọc ngữ cảnh chỉ thu hẹp.** Gọi `I_J^raw(a)` là tập cảnh báo khi đặt `ctx_r ≡ true` với mọi `r`. Khi đó
  `I_J(a) ⊆ I_J^raw(a)`. Hệ quả: một lỗ hổng `v` mà bộ luật thô bắt được sẽ vẫn được bắt sau khi thêm lọc ngữ cảnh
  nếu và chỉ nếu `ctx_r` đúng tại dòng của `v`. Recall vì vậy được kiểm bằng cách chạy lại bộ đáp án sau *mỗi* thay
  đổi `ctx_r` (mục 3.4), không thể suy ra từ precision.
- **(P4) Tất định.** `analyze` là hàm của `(a, D, Σ, θ)` và phiên bản luật; không phụ thuộc thời điểm chạy hay mạng (NFR-02).

**Mã thoát cho CI.** Với ngưỡng chặn `φ ∈ Conf ∪ {⊥}` (tham số `--fail-on`), lệnh `scan` kết thúc bình thường với

```
exit(a, D, Σ, θ, φ) = 3   nếu φ ≠ ⊥ ∧ ∃ i ∈ Shown : c(i) ≥ φ
                    = 0   nếu ngược lại
```

Lệnh `batch` trên tập APK `B` trả 1 nếu có APK lỗi, ngược lại trả 3 nếu `∃ a ∈ B` có `exit(a, …) = 3`, còn lại trả 0;
lỗi đầu vào luôn trả 2. Vì `exit` xét trên `Shown`, theo (P1) một cảnh báo đã bị bỏ qua (`Supp`) hay bị tắt (`Dis`)
không bao giờ làm hỏng bản build, và theo (P2) nâng `φ` chỉ có thể làm `exit` từ 3 về 0. Báo cáo SARIF 2.1.0 [32] chứa mọi phần
tử của `Shown ∪ π₁(Supp)`; phần tử của `Supp` mang thêm `suppressions` ghi lý do, dấu vân tay `k(i)` nằm ở
`partialFingerprints`.

Mỗi tính chất, cùng tính chất (P-ID) ở mục 2.3.6, điều kiện `Allowed` ở mục 2.3.9 và hàm `exit`, được kiểm bằng ca kiểm thử hồi
quy trong `04_code/tests/` (Bảng 2.10). Ứng dụng mẫu của các ca P1, P2, P4 được dựng sao cho có đủ ba mức tin cậy, và
một ca riêng khẳng định điều đó để phép kiểm không đúng một cách tầm thường.

*Bảng 2.10. Ca kiểm thử hồi quy cho các tính chất của đặc tả*

| Tính chất | Ca kiểm thử |
|---|---|
| (P1) Phân hoạch | `test_spec_properties.py::test_p1_partition` |
| (P2) Đơn điệu theo ngưỡng | `test_spec_properties.py::test_p2_monotonic_in_threshold` |
| (P3) Lọc ngữ cảnh giữ recall | `test_static_scan.py::TestInsecureBankv2` (`test_recall_static_answer_key`, `test_recall_kept_at_medium_confidence`) |
| (P4) Tất định | `test_spec_properties.py::test_p4_deterministic` |
| (P-ID) Định danh ổn định | `test_config_batch.py::test_stable_across_line_shift` |
| `Allowed` của quét động | `test_dynamic.py` (`test_private_targets_allowed`, `test_public_target_needs_authorization`) |
| Hàm `exit` | `test_ci_sarif.py::TestFailOn` (5 ca, gồm bỏ qua cảnh báo thì không chặn và mã 1 ưu tiên hơn mã 3) |
| Báo cáo SARIF | `test_ci_sarif.py::TestSarif` (một kết quả cho mỗi phần tử của `Shown ∪ π₁(Supp)`, luật, mức, vị trí) |

### 2.3.8. Điểm an toàn của báo cáo

Màn hình kết quả của giao diện (UC06) hiển thị một điểm từ 0 đến 100 để sắp xếp ưu tiên. Điểm tính trên các cảnh báo
hiển thị (`Shown`, mục 2.3.7) chưa bị đánh dấu báo nhầm hay đã sửa theo hàm phân loại `τ` (mục 2.3.6):

```
w_s(high) = 10, w_s(medium) = 4, w_s(low) = 1, w_s(info) = 0
w_c(high) = 1,  w_c(medium) = 0,6, w_c(low) = 0
p(i)   = w_s(s(i)) · w_c(c(i))
A      = { i ∈ Shown : τ(i) ∉ {fp, fixed} ∧ p(i) > 0 },   A_r = { i ∈ A : r(i) = r }
pen(r) = min( Σ_{i ∈ A_r} p(i),  2 · max_{i ∈ A_r} p(i) )
score  = max( 0, round(100 − Σ_r pen(r)) )
```

Tức là mỗi cảnh báo trừ một số điểm bằng tích trọng số mức nghiêm trọng và trọng số độ tin cậy, và mỗi luật trừ không
quá hai lần cảnh báo nặng nhất của nó. Mức hiển thị: `score ≥ 80` là "Khá an toàn", `50 ≤ score < 80` là "Cần chú ý",
còn lại là "Rủi ro cao". Trần `2 · max` ngăn một luật lặp lại nhiều lần (ví dụ hàng chục chuỗi `http://`) kéo điểm về 0,
và `w_c(low) = 0` giữ điểm nhất quán với ngưỡng tin cậy khuyến nghị `medium`. Đây là chỉ số sắp xếp do đồ án đặt ra, chưa
được đối chiếu với xếp hạng rủi ro của chuyên gia, nên không được dùng trong phần đánh giá ở Chương 3.

### 2.3.9. Điều kiện được phép quét động

Gọi `t` là URL mục tiêu, `addr(t)` là tập địa chỉ IP mà tên máy của `t` phân giải ra, `auth` là đường dẫn tệp uỷ quyền:

```
Private(t) ⇔ addr(t) ≠ ∅ ∧ ∀ ip ∈ addr(t), ip là loopback ∨ ip thuộc dải riêng
Allowed(t, auth) ⇔ (auth ≠ ⊥ ∧ tệp auth tồn tại) ∨ Private(t)
```

Quét động chỉ được gửi yêu cầu khi `Allowed(t, auth)`. Báo cáo ghi lại căn cứ: chế độ `authorization` kèm SHA-256 của
tệp uỷ quyền, hoặc chế độ `private-network` (NFR-01).

Tức là công cụ chỉ gửi yêu cầu khi người dùng đưa ra tệp uỷ quyền, hoặc khi mọi địa chỉ của mục tiêu đều nằm trong mạng
riêng (máy cục bộ, lab); một tên máy phân giải ra cả địa chỉ công khai sẽ bị từ chối.

## 2.4. Thiết kế hệ thống

Mục này chuyển đặc tả ở mục 2.3 thành thiết kế: các mô-đun và quan hệ giữa chúng, luồng xử lý của hai lệnh chính và cấu
trúc dữ liệu của báo cáo. Các sơ đồ dùng ký pháp UML 2.5.1 [31].

### 2.4.1. Kiến trúc thành phần

Bảng 2.11 gán mỗi mô-đun với phần đặc tả mà nó cài đặt, để mỗi yêu cầu ở mục 2.1 và mỗi định nghĩa ở mục 2.3 đều có nơi
chịu trách nhiệm.

*Bảng 2.11. Các mô-đun của apiscan và phần đặc tả tương ứng*

| Mô-đun | Trách nhiệm | Phần đặc tả |
|---|---|---|
| `apiscan.py` | Điểm vào dòng lệnh (`scan`, `batch`, `baseline`, `dynamic`, `ui`); giải nén, cache theo SHA-256; mã thoát `--fail-on` | FR-01, FR-07, FR-08, FR-15 |
| `static_scan.py` | Suy phạm vi, luật Manifest/NSC/mã nguồn, độ tin cậy, xuất HTML/JSON/SARIF | 2.3.2–2.3.5, 2.3.7 |
| `apiscan_config.py` | Đọc và kiểm tra YAML, định danh ổn định, bỏ qua cảnh báo, sinh baseline | 2.3.6 |
| `request_extract.py` | Trích yêu cầu HTTP mẫu từ mã (HttpClient, Retrofit, OkHttp) | FR-05, FR-09 |
| `dynamic_scan.py` | Kiểm tra điều kiện được phép, điều khiển ZAP, gộp kết quả | 2.3.9 |
| `apiscan_ui.py`, `apiscan_app.html` | Máy chủ và giao diện web cục bộ (127.0.0.1): lần chạy, thư viện, phân loại, xem mã nguồn, xuất cấu hình/nhãn, điểm an toàn | FR-10 – FR-13, 2.3.6, 2.3.8 |
| `APIScan.app` (Swift, WebKit) | Ứng dụng macOS: khởi động `apiscan ui` và hiển thị trong cửa sổ riêng; tìm script theo thứ tự biến môi trường, cấu hình `defaults`, bản đóng gói trong app | FR-14 |

![Hình 2.2. Sơ đồ thành phần của apiscan](hinh/hinh2_2_thanh_phan.png)

*Hình 2.2. Sơ đồ thành phần của apiscan*

Hình 2.2 cho thấy `apiscan.py` là điểm vào duy nhất: giao diện web và ứng dụng macOS không tự phân tích mà gọi lại dòng
lệnh (NFR-08). Chỉ `apiscan.py` gọi apktool và JADX, và chỉ `dynamic_scan.py` giao tiếp với ZAP, nên mọi yêu cầu gửi ra
mạng đều đi qua cổng kiểm tra `Allowed` ở mục 2.3.9.

### 2.4.2. Mô hình hoạt động và tuần tự

Hình 2.3 mô tả luồng hoạt động của lệnh `scan`, bám theo hàm `analyze` ở mục 2.3.7: tính SHA-256 để dùng lại thư mục làm
việc, đọc cấu hình, xác định phạm vi mã, chạy ba nhánh luật, rồi chấm độ tin cậy, tính định danh, áp bỏ qua và lọc theo
ngưỡng. Ba nhánh luật (Manifest, NSC, mã nguồn) độc lập về dữ liệu nên được vẽ song song; bản cài đặt hiện tại chạy tuần
tự.

![Hình 2.3. Sơ đồ hoạt động của lệnh apiscan scan](hinh/hinh2_3_hoat_dong_scan.png)

*Hình 2.3. Sơ đồ hoạt động của lệnh apiscan scan*

Hình 2.4 trình bày cùng luồng đó dưới dạng trao đổi thông điệp giữa các mô-đun. Mô-đun cấu hình được gọi hai lần: lần đầu
để đọc tập luật tắt `D`, danh sách bỏ qua `Σ` và ngưỡng `θ`, lần sau để tính định danh `k(i)` và tách `Kept`, `Supp`,
`Unmatched` theo mục 2.3.6.

![Hình 2.4. Sơ đồ tuần tự của lệnh apiscan scan](hinh/hinh2_4_tuan_tu_scan.png)

*Hình 2.4. Sơ đồ tuần tự của lệnh apiscan scan*

Hình 2.5 là sơ đồ tuần tự của lệnh `dynamic`. Điểm thiết kế chính là nhánh từ chối nằm trước mọi tương tác với ZAP: khi
`Allowed(t, auth)` sai, công cụ dừng và không gửi yêu cầu nào tới máy chủ API. Khi được phép, bản đồ endpoint và yêu cầu
mẫu trích từ `report.json` được nạp làm điểm khởi đầu cho ZAP, và cảnh báo động được gộp với kết quả tĩnh.

![Hình 2.5. Sơ đồ tuần tự của lệnh apiscan dynamic](hinh/hinh2_6_tuan_tu_dynamic.png)

*Hình 2.5. Sơ đồ tuần tự của lệnh apiscan dynamic*

### 2.4.3. Mô hình dữ liệu báo cáo

Hình 2.6 là sơ đồ lớp của tệp `report.json`, đầu ra mà lệnh `dynamic` và thư viện báo cáo của giao diện web đọc lại. Lớp `Issue` là cài đặt trực tiếp của bộ bảy cảnh báo ở mục 2.3.2 (thêm `title` và `note` cho người
đọc); `Suppressed` là phần tử của `Supp(I, Σ)` ở mục 2.3.6; `SurfaceEntry` là phần tử của `Surface(a)` ở mục 2.3.4;
`Request` là yêu cầu mẫu trích từ mã, dùng cho quét động.

![Hình 2.6. Sơ đồ lớp của báo cáo report.json](hinh/hinh2_5_lop_bao_cao.png)

*Hình 2.6. Sơ đồ lớp của báo cáo report.json*

Các trường `hidden` và `disabled` của `Report` ghi số cảnh báo bị ẩn và bị tắt, nên báo cáo luôn thoả tính chất phân
hoạch (P1) ở mục 2.3.7.

## 2.5. Kết luận chương 2

Chương 2 đã xác định mười lăm yêu cầu chức năng và tám yêu cầu phi chức năng của `apiscan`, mô hình hoá sáu ca sử dụng
và đặc tả chi tiết bốn ca sử dụng chính. Phần lõi phân tích được đặc tả hình thức: cảnh báo là bộ bảy có ràng buộc, phạm vi
mã là hàm của Manifest, mỗi luật mã nguồn là tích của mẫu cú pháp và điều kiện ngữ cảnh, độ tin cậy là hàm hai tầng,
và cơ chế bỏ qua là phép phân hoạch theo mục khớp đầu tiên. Từ đặc tả rút ra bốn tính chất, được kiểm trên mã cài đặt bằng ca kiểm thử hồi quy, trong đó
(P3) chỉ ra rằng lọc ngữ cảnh luôn thu hẹp tập cảnh báo nên recall phải được kiểm lại sau mỗi thay đổi luật. Chương 3
trình bày cài đặt các đặc tả này và đánh giá công cụ trên InsecureBankv2 cùng 29 ứng dụng mã nguồn mở.
