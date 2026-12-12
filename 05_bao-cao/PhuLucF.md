## Phụ lục F. Giao thức ghi trước và nhật ký sai lệch của các thực nghiệm

Phụ lục này ghi lại cách các thực nghiệm ở Chương 3 được ghi tiêu chí trước, và mọi sai lệch so với tiêu chí đã ghi. Mục
đích là để người đọc kiểm được rằng các con số trong Chương 3 không được điều chỉnh sau khi xem kết quả.

### F.1. Nguyên tắc

Với mỗi thực nghiệm có kết luận phụ thuộc vào dữ liệu mới, đồ án thực hiện bốn bước theo thứ tự:

1. Đóng băng mã của công cụ ở một phiên bản, ghi lại mã commit hoặc mã băm SHA-256 của tệp luật.
2. Viết tệp tiêu chí: dữ liệu dùng để đo, đáp án, cách chấm và tiêu chí kết luận.
3. Ghi mã băm SHA-256 của tệp tiêu chí và tệp đáp án, kèm thời điểm, vào tệp `KHOA_TRUOC_QUET.txt`, trước khi chạy công cụ trên
   dữ liệu đo.
4. Chạy, chấm theo đúng tiêu chí; mọi sai lệch được ghi riêng vào tệp kết quả, tệp tiêu chí không bị sửa sau khi quét.

Các thực nghiệm theo giao thức này: các đợt holdout 1–11 (mục 3.3.4), recall trên lỗ hổng đã công bố (mục 3.6.1–3.6.2,
`03_benchmark/recall_cve/`), CFG-EXPORT v2/v3 (mục 3.6.3, `m3_holdout10/`, `m3_holdout11/`), recall trên ứng dụng có lỗ hổng
cố ý và Ghera (mục 3.6.4, `03_benchmark/recall_vuln/`), đối chứng mobsfscan (mục 3.6.4, `recall_vuln/mobsfscan/`), bộ luật
v2 (mục 3.6.5, `recall_vuln/v2/`), ablation (mục 3.4.8, `03_benchmark/ablation/`) và quét động trên máy chủ Jellyfin
(mục 3.7.2, `03_benchmark/dynamic_jellyfin/`, tệp khoá `KHOA_TRUOC_DO.txt`).

### F.2. Nhật ký sai lệch

**Recall trên lỗ hổng đã công bố (mục 3.6.1).** (1) Manifest của Nextcloud 3.18.0 cho thấy CVE-2021-41166 đã được sửa ở bản
này, nên lỗ hổng được chấm trên bản 3.17.0 mà advisory nêu. (2) Khi đối chiếu lại sau đó, bản OsmAnd 5.3.10 dùng để đo hoá
ra đã chứa bản sửa của cả ba lỗ hổng OsmAnd. So với mã ở commit mà advisory kiểm (bản 5.3.3), mã dịch ngược của 5.3.10 cho
thấy: `isAppEnabled` đăng ký ứng dụng gọi lạ với `enabled = false` thay vì `true` (CVE-2026-65995); tham số `name` của deep
link `open-gpx` được lọc bằng `Algorithms.getFileWithoutDirs` (CVE-2026-65996); các extra nhập cấu hình chỉ được dùng khi có
mã xác thực `OsmandAidlApi.hasAuthToken` (CVE-2026-65997). Tiêu chí "chọn bản phát hành trước ngày bản sửa được xác nhận"
không bảo đảm bản được chọn còn lỗi, vì ngày nhà phát triển xác nhận (2026-06-28) không phải ngày phát hành bản sửa. Ba lỗ
hổng bị loại. Bảy lỗ hổng còn lại được kiểm theo cùng cách và đều còn trong bản được đo: provider của Nextcloud 3.18.0 và
ownCloud 2.21.1 exported không permission; provider ảnh của Nextcloud 3.17.0 chỉ có `readPermission`; ownCloud 2.21.1 ghép
tên tệp do người dùng nhập vào thư mục cache không lọc; `SettingsActivity` của Nextcloud News 0.9.9.62 trả nguyên intent nhận
được qua `setResult` (bản 0.9.9.63 đã sửa); Wikipedia r/50575 kiểm tra host bằng `endsWith("wikipedia.org")` không có dấu
chấm ranh giới và chuyển nguyên URI của trang cảm ơn quyên góp sang màn hình khác mà không kiểm domain.

Nguồn advisory của năm lỗ hổng năm 2026 (danh mục [29]): CVE-2026-65993 — GHSL-2026-101,
https://securitylab.github.com/advisories/GHSL-2026-101_apps-android-wikipedia/; CVE-2026-65994 — GHSL-2026-103,
https://securitylab.github.com/advisories/GHSL-2026-103_apps-android-wikipedia/; CVE-2026-65995 — GHSL-2026-109,
https://securitylab.github.com/advisories/GHSL-2026-109_osmand/; CVE-2026-65996 — GHSL-2026-106,
https://securitylab.github.com/advisories/GHSL-2026-106_OsmAnd/; CVE-2026-65997 — GHSL-2026-108, tra theo mã trong
danh mục https://securitylab.github.com/advisories/.

**CFG-EXPORT v2/v3 (mục 3.6.3).** Holdout đợt 10 (Organic Maps, Etar, FlorisBoard, OpenTracks): precision của v1 là
11,8% (2/17), ở ngưỡng ≥ medium 15,4% (2/13); của v2 là 10,5% (2/19) và 13,3% (2/15). Thay đổi thứ nhất không tác động tới
cảnh báo nào; thay đổi thứ hai thêm 2 cảnh báo, đều là FP (dịch vụ thư viện Android Auto, Health Connect có xác thực bên
gọi). Vì mỗi nhóm có ít hơn 3 cảnh báo, đợt 10 chưa kết luận được, nên tiêu chí kết luận cho đợt 11 được ghi trước là gộp hai
đợt. Chạy lại trên dữ liệu cũ (chỉ tham khảo): thay đổi thứ nhất nâng 2 cảnh báo từ low lên medium trên 19 ứng dụng (1 TP,
1 FP) và đưa CVE-2021-43863 lên ngưỡng khuyến nghị; thay đổi thứ hai biến CVE-2026-65995 thành cảnh báo (recall 3/10 → 4/10
khi đó) nhưng cả 6 cảnh báo mới trên 19 ứng dụng là dịch vụ thư viện (Media3, UnifiedPush, Health Connect) nhận action của
thư viện. Holdout đợt 11 (KDE Connect, OpenKeychain, VLC, Tasks.org, Binary Eye, MuPDF viewer): ba cảnh báo của thay đổi thứ
nhất là hai provider của Tasks.org (đọc cần permission, hàm ghi rỗng) và provider ảnh bìa của VLC (kiểm tra UID bên gọi với
danh sách cho phép); ba cảnh báo mới của thay đổi thứ hai là dịch vụ OpenPGP API và SSH authentication API của OpenKeychain,
đi qua bước kiểm tra danh sách ứng dụng được người dùng cấp phép. v3 (bỏ action thuộc `androidx.`, `org.unifiedpush.`,
`com.google.android.gms.`, `com.google.firebase.`) không bỏ được ba cảnh báo này vì action thuộc namespace giao thức
`org.openintents.*`; trên dữ liệu cũ v3 bỏ 5/6 cảnh báo dịch vụ thư viện. Dữ liệu ở `03_benchmark/ket-qua-test/m3_holdout10/`
và `m3_holdout11/`.

**Recall trên ứng dụng có lỗ hổng cố ý và Ghera (mục 3.6.4).** (1) InjuredAndroid 1.0.12 được tải nhưng không dùng: README
là thử thách dạng CTF, không có danh sách lỗ hổng để làm đáp án. DIVA không dùng vì không có APK phát hành trên kho chính
thức. (2) Đáp án ghi trước xếp sai luật ở ba mục: hai bài SharedPreferences của AndroGoat dùng chế độ private (lỗi thật là
lưu dạng rõ, không có luật tương ứng chứ không phải chế độ world-readable), và ở benchmark ExposedCredentials của Ghera, luật
STO-EXT thực ra chỉ đúng dòng ghi kho khoá ra bộ nhớ ngoài trong khi đáp án xếp mục này vào CRY-KEYLIT. Cách chấm giữ nguyên
theo đáp án; nếu chấm theo cơ chế thật, kết quả gộp là 19/29 thay vì 18/29. (3) Giá trị các khoá giả mà AndroGoat cố tình
viết cứng, và khoá Google API của DVBA, được che trong báo cáo lưu ở kho mã để không bị cơ chế chặn bí mật của GitHub chặn;
luật, vị trí và tầng tin cậy không đổi.

**Đối chứng mobsfscan (mục 3.6.4).** Lượt chạy đầu gọi mobsfscan mà không có semgrep trong biến môi trường PATH, nên mọi
kết quả có lỗi "semgrep not found" và không có cảnh báo nào. Lượt này bị bỏ; lượt chạy lại với PATH đúng cho 121/121 kết quả
không lỗi. Bảng ánh xạ luật không đổi giữa hai lượt.

**Bộ luật v2 (mục 3.6.5).** (1) Trong lúc phát triển, bản đầu của thay đổi RES sinh một báo nhầm trên InsecureBankv2 (nhãn
giao diện `loginscreen_password = "Password:"`); điều kiện được siết lại (chuỗi tài nguyên chỉ coi là bí mật khi có chữ số
hoặc tiền tố khoá đã biết) trước khi đóng băng v2 và trước khi quét tập kiểm tra. (2) Điều kiện ngữ cảnh của khoá và IV lấy
từ tài nguyên được cài là "dòng có SecretKeySpec, IvParameterSpec, Cipher, encrypt hoặc decrypt", rộng hơn câu chữ "đưa vào
SecretKeySpec/IvParameterSpec" ở tệp tiêu chí; lựa chọn này được đưa ra trước khi quét tập kiểm tra. (3) Nhãn của 9 cảnh báo
mới trên 28 ứng dụng thật được đề xuất kèm lý do rồi người gán nhãn xác nhận.

**Ablation (mục 3.4.8).** Output thô của kỹ thuật "NSC theo phạm vi" ghi 20 cảnh báo thêm, 17 TP, vì cảnh báo base-config
đã có xuất hiện lại với chuỗi bằng chứng khác nên bị đếm là cảnh báo mới và khớp nhãn TP cũ. Đếm lại theo luật và loại khối
cấu hình (base, domain, debug) chỉ còn 3 cảnh báo thật sự mới, đều là FP. Dấu hiệu "tệp ngoài phạm vi tham chiếu lớp R của
ứng dụng", ghi trước để đo mã bị R8 dời ra ngoài phạm vi, không dùng được vì mã thư viện cũng tham chiếu lớp R của ứng dụng
sau khi dựng; kết quả ở mục 3.8 dùng dấu hiệu thăm dò (package làm rối được mã của ứng dụng import trực tiếp), được thêm sau
khi ghi tiêu chí.

**Đồng thuận gán nhãn với mô hình ngôn ngữ (mục 3.8).** Phiếu 80 cảnh báo (`03_benchmark/ground-truth/dong_thuan/`) được chép
cùng hướng dẫn gán nhãn vào một thư mục riêng; một tác tử mô hình ngôn ngữ được khởi động mới, không có ngữ cảnh của đồ án,
được yêu cầu chỉ đọc ba tệp đó và xác nhận đã tuân thủ. Ràng buộc này là chỉ dẫn, không được chặn về kỹ thuật. Kết quả và
phân tích từng bất đồng ở `dong_thuan/ai_mu/KET_QUA.md`. Một phiếu xáo thứ tự để người gán gốc tự gán lại (đo độ nhất quán
intra-rater) được chuẩn bị ở `dong_thuan/tu_gan_lai/`.

**Quét động trên máy chủ Jellyfin (mục 3.7.2).** (1) Lượt chạy E2 đầu tiên hỏng ở cả bốn cấu hình và không cho số liệu:
ảnh chụp máy chủ tạo bằng `docker commit` không chứa volume `/config` nên máy chủ khởi động không có dữ liệu; cổng 8090 trên
máy bị một tiến trình không liên quan chiếm nên mọi lệnh gửi "ZAP" nhận 404; script chạy lỗi khi danh sách header rỗng. Sau
khi sửa (ảnh chụp `/config` dạng tệp nén khôi phục vào volume mới cho mỗi cấu hình, đổi cổng), cả bốn cấu hình được chạy lại
từ đầu. (2) Lệnh `dynamic` lúc đó coi việc chạm giới hạn thời gian là lỗi và bỏ toàn bộ cảnh báo; công cụ được sửa để dừng
quét và giữ kết quả. Trong lượt đo, không cấu hình nào chạm giới hạn. (3) Script đếm độ phủ ban đầu đếm 315 đường dẫn
OpenAPI vì không chuẩn hoá hoa/thường như phép đo E1; script được sửa để dùng cùng cách chuẩn hoá (314). (4) Ở lần chạy đầu
của cấu hình A1, bước đếm độ phủ lỗi do ZAP ngắt kết nối, và lịch sử của ZAP mất khi cấu hình sau dọn container; A1 được
chạy lại toàn bộ trên cặp container mới (số cảnh báo hai lần bằng nhau, 45). (5) Script kiểm thử phân quyền E3 chưa viết
xong phần chấm khi tiêu chí được khoá; phần này được viết theo quy tắc chấm trong tệp tiêu chí trước lần chạy duy nhất. Sau
E3, một lượt thăm dò chỉ đọc (không thuộc ca ghi trước) lấy tên các trường trong phản hồi của hai ca lỗ hổng. (6) Tuỳ chọn
`--endpoint-rules v2` được viết sau khi đã thấy Jellyfin nên số đo của nó thuộc tập phát triển, đúng như tệp tiêu chí đã
ghi trước.
