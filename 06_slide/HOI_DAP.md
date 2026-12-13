# Chuẩn bị hỏi–đáp bảo vệ đồ án

Mọi số liệu dưới đây lấy từ Chương 3 (`05_bao-cao/Chuong3.md`) và các tệp minh chứng ghi ở từng câu. Không thêm số nào
chưa có trong luận văn. Mỗi câu: **trả lời ngắn (≈ 30 giây)** trước, sau đó là ý bổ sung nếu hội đồng hỏi sâu.

---

## A. Về kết quả chính

### 1. Mục tiêu precision ≥ 50% không đạt — vậy công cụ có giá trị gì?

**Ngắn:** Đúng, trên ứng dụng mới precision chỉ 2,8–40% qua 11 đợt holdout, em ghi rõ là không đạt. Giá trị của công cụ
nằm ở ba điểm: (1) recall 6/6 trên bộ đáp án ở ngưỡng khuyến nghị; (2) tầng tin cậy low lọc được khoảng 58% cảnh báo mà
gần như không mất lỗ hổng thật — trên holdout đợt 7–9 tầng low không có TP nào (0/71), đợt 10 và 11 cũng vậy (0/4 và 0/34); (3) so với MobSF trên cùng nhãn,
precision 17,2% so với 5,0%, tức là người kiểm thử đọc ít hơn khoảng 3,6 lần số cảnh báo để có cùng số lỗ hổng thật.

**Bổ sung:** Lọc ≥ medium: 331 → 138 cảnh báo (−58,3%), chỉ mất 3/57 TP. Kết quả "không đạt" cũng là một phát hiện: nó
cho thấy precision báo trên tập phát triển (39–63% ở ≥ medium) là con số lạc quan giả.
*Minh chứng:* Bảng 3.12, Bảng 3.7; `03_benchmark/ket-qua-test/final/summary.txt`.

### 2. Tại sao precision trên tập phát triển cao mà holdout lại thấp?

**Ngắn:** Vì luật được chỉnh dựa trên chính các ứng dụng đó — giống overfitting trong học máy. Mỗi miền ứng dụng mới sinh
một lớp báo nhầm luật chưa gặp: đợt 2 lộ việc CRY-KEYLIT nhận nhầm tên cột cơ sở dữ liệu là bí mật, đợt 3 lộ namespace
XMPP, đợt 6 là ứng dụng quản lý mật khẩu có từ vựng trùng đúng từ khoá của luật (password, token, secret).

**Bổ sung:** Giao thức holdout: đóng băng luật (ghi mã commit) → chạy trên 2 app mới → gán nhãn → đo → chỉ sau đó mới sửa
luật. Đây là đóng góp về phương pháp mà em đề xuất cho việc đánh giá công cụ phân tích tĩnh. *Minh chứng:* mục 3.3.4,
Hình 3.3.

### 3. Precision tầng high 80,6% có phải là con số đẹp quá không?

**Ngắn:** Con số này phụ thuộc vào quy ước gán nhãn và em đã công bố cả hai cách tính. 22/25 TP tầng high là cấu hình mạng
hoặc sao lưu ở cấp toàn ứng dụng. Nếu coi nhóm này là hành vi có chủ đích (FP) thì tầng high chỉ còn 9,7%.

**Bổ sung:** Vì vậy mọi so sánh với MobSF đều tính lại theo cả quy ước nhạy: apiscan 9,7% so với MobSF 3,0% — vẫn cao hơn.
*Minh chứng:* Bảng 3.7, mục 3.11 "Ảnh hưởng của quy ước gán nhãn".

### 4. Công cụ bỏ sót bao nhiêu lỗ hổng trên app thật?

**Ngắn:** Em đo trên các lỗ hổng do GitHub Security Lab công bố trên app F-Droid, tiêu chí chấm ghi trước khi quét. Tập
ghi trước có 10 lỗ hổng, nhưng khi đối chiếu lại em phát hiện bản OsmAnd 5.3.10 đã chứa bản sửa của cả 3 lỗ hổng OsmAnd,
nên loại 3 mục đó. Trên 7 lỗ hổng còn lại (4 app): đúng cơ chế 3/7 (2/7 ở ≥ medium), chỉ đúng thành phần 4/7, bỏ sót 0/7.

**Bổ sung:** 3 lỗ hổng bắt đúng đều là content provider exported thiếu permission (lỗi cấu hình). 4 lỗ hổng còn lại là lỗi
logic (kiểm tra host deep link bằng `endsWith`, URI lạ vào WebView, path traversal, trả lại intent qua `setResult`) —
công cụ chỉ dẫn người rà soát tới đúng thành phần trong mục "bề mặt tiếp nhận intent". Em không dùng 2 phát hiện của chính
apiscan để tránh thiên lệch. Có một sai lệch so với tiêu chí ghi trước (CVE-2021-41166 chấm trên Nextcloud 3.17.0 vì bản
3.18.0 đã sửa), và việc loại 3 lỗ hổng OsmAnd (so mã dịch ngược 5.3.10 với mã lỗi trích trong advisory), đều đã ghi rõ.
*Minh chứng:* Bảng 3.10, `03_benchmark/recall_cve/TIEU_CHI.md`, `KET_QUA.md` (mục đính chính).

**Nếu hỏi "đã sửa luật để bắt 2 CVE bị lọt chưa?":** Em cài 2 quy tắc rút ra từ phép đo này thành bộ luật v2 (tuỳ chọn,
không đổi mặc định) và đo bằng holdout đợt 10 trên 4 app mới, tiêu chí kết luận ghi trước. Trên 4 app đó, quy tắc 1 không
chạm cảnh báo nào, quy tắc 2 thêm 2 cảnh báo đều là FP — dưới ngưỡng 3 cảnh báo nên chưa kết luận được. Em đo tiếp holdout
đợt 11 trên 6 app mới. Gộp hai đợt (10 app): quy tắc 1 tác động 3 cảnh báo, quy tắc 2 thêm 5 cảnh báo, **không cảnh báo nào
là TP (0/8)**, thấp hơn precision ≥ medium 22,2% của v1 nên theo tiêu chí ghi trước em **bỏ cả hai quy tắc**. Cả 8 đều là
provider/service có xác thực bên gọi đúng (Tasks.org, VLC, OpenKeychain, Android Auto, Health Connect). Bài học: dấu hiệu
"có gọi API kiểm tra" hay "service nhận action tuỳ biến" không phân biệt được API có xác thực đúng với API thiếu xác thực;
trên dữ liệu cũ hai quy tắc trông như cải tiến (recall 3/10 → 4/10), chỉ holdout mới cho thấy không phải — và CVE tạo nên
"cải tiến" đó (OsmAnd AIDL) hoá ra đã được sửa trong bản em đo. Em giữ v1 làm
mặc định. *Minh chứng:* mục 3.8.2, `03_benchmark/ket-qua-test/m3_holdout11/KET_QUA.md`.

---

## B. Về phương pháp đánh giá

### 5. Nhãn TP/FP do một mình em gán — có đáng tin không?

**Ngắn:** Đây là hạn chế em đã ghi trong luận văn. Để giảm chủ quan, mỗi nhãn đều kèm lý do (695 dòng nhãn), quy ước gán
được công bố rõ, các mục có thể tranh luận gắn nhãn *borderline* và báo thêm precision "chặt" khi coi chúng là FP.

**Bổ sung:** Em đã chuẩn bị bộ đo đồng thuận: phiếu 80 cảnh báo lấy mẫu phân tầng (30 TP + 50 FP, seed 42), ẩn nhãn gốc,
có hướng dẫn gán và script tính Cohen's kappa kèm bootstrap — chỉ còn thiếu người gán thứ hai.
*Minh chứng:* `03_benchmark/ground-truth/dong_thuan/`, `04_code/scripts/dong_thuan.py`.
*(Nếu đã có người gán 2 trước buổi bảo vệ: thay bằng số kappa thật.)*

### 6. So sánh với MobSF có công bằng không?

**Ngắn:** Cùng 20 APK, cùng định nghĩa nhãn, MobSF cấu hình mặc định. Em tự nêu ba hạn chế: precision MobSF ước lượng từ
mẫu 100/1.182 cảnh báo; người gán đã biết nhãn của apiscan; apiscan đã được chỉnh luật trên chính các app này. Dù vậy,
tính bằng bootstrap theo ứng dụng (cảnh báo cùng app không độc lập), hiệu precision apiscan − MobSF là +12,2 điểm %, khoảng
tin cậy 95% từ +5,0 đến +28,3 điểm %, dương ở cả 10.000 mẫu. Không nói "hai khoảng không chồng nhau": theo ứng dụng, hai
khoảng chạm nhau ở biên (apiscan 9,1–34,7%, MobSF 1,0–9,2%).

**Nếu hỏi "hai công cụ có cùng tập luật không":** Không. 33/100 cảnh báo trong mẫu MobSF thuộc nhóm luật apiscan không có
(Random, lộ IP, SQL thô, tệp tạm…) và đều sai. Chỉ tính nhóm luật hai bên cùng có: MobSF 7,5% (5/67, KTC 3,2–16,3%), apiscan
18,3% (46/252, KTC 14,0–23,5%) — vẫn cùng chiều nhưng hai khoảng chạm nhau, nên em không nói quá. Đây là phân tích làm sau,
không ghi trước (`04_code/scripts/mobsf_cung_pham_vi.py`, mục 3.5.1). Ở luật khoá viết cứng cả hai đều kém (0/36 và 2/36).
apiscan không dùng MobSF bên trong; MobSF chỉ là công cụ đối chứng.

**Bổ sung:** Số TP không phân biệt được (MobSF ước lượng ~59, KTC 26–132; apiscan 57) — khác biệt đo được là chi phí kiểm tra. Trên
InsecureBankv2 MobSF mặc định chỉ 2/6 vì `SKIP_CLASS_PATH` chứa `com/android/` trùng package của app; chỉnh lại thì 3/6 +
1 một phần. MobSF cũng bắt được 1 TP mà apiscan bỏ sót (mã bị R8 dời sang `defpackage`). *Minh chứng:* Bảng 3.5,
`03_benchmark/ket-qua-test/doi_chung_mobsf.md` (mục 6 cho phép so cùng phạm vi luật).

### 7. InsecureBankv2 là app cố ý có lỗi — đo recall trên đó có ý nghĩa gì?

**Ngắn:** Nó đóng vai ràng buộc: mọi kỹ thuật giảm báo nhầm phải giữ được 6/6 mục tĩnh, được kiểm tra tự động bằng bộ test
hồi quy (37 ca). Ràng buộc này từng bắt được một quy tắc sai: "thành phần không đọc intent thì xếp low" làm recall ở
≥ medium tụt còn 5/6 (mất `DoTransfer`), nên quy tắc bị loại.

**Bổ sung:** Em còn phát hiện chính đáp án có sai: V05 mô tả là "DES 56 bit" nhưng mã thật là AES/CBC khoá cứng + IV toàn
số 0; V04, V08, V09 và danh sách điểm cuối cũng được hiệu chỉnh theo mã nguồn máy chủ. *Minh chứng:* Bảng 3.3.

### 8. Vì sao V03 (thiếu certificate pinning) không phát hiện được?

**Ngắn:** Đó là lỗi "vắng mặt một cơ chế": không có dòng mã nào để luật dựa trên dấu hiệu khớp vào. Em ghi rõ đây là giới
hạn của cách tiếp cận, không phải lỗi cài đặt.

---

## C. Về kỹ thuật

### 9. Công cụ khác gì so với grep từ khoá hay MobSF?

**Ngắn:** Bảy kỹ thuật xét ngữ cảnh, mỗi kỹ thuật sinh ra từ một lớp báo nhầm quan sát thật, cộng với tự suy phạm vi mã và
điểm tin cậy theo từng cảnh báo. Ví dụ: NET-HTTP chỉ cảnh báo khi chuỗi `http://` dùng làm địa chỉ kết nối (loại 42/42
báo nhầm namespace XMPP ở Conversations); CRY-KEYHARD lần ngược byte khoá về hằng (loại 14/14 báo nhầm); LOG-SENS chỉ
cảnh báo khi log in ra giá trị (loại 9/9 ở K-9 Mail).

**Bổ sung:** Tự suy phạm vi mã: KeePassDX quét theo package Manifest chỉ ra 1 cảnh báo, phạm vi tự suy ra 50; Nextcloud
9 → 46. *Minh chứng:* mục 3.2.3, 3.2.4.

### 10. Điểm tin cậy được tính thế nào? Có dùng học máy không?

**Ngắn:** Không dùng học máy. Điểm tin cậy là quy tắc theo tín hiệu của chính cảnh báo, đặt ra **trước khi đo** (Bảng 3.2):
high là bằng chứng trực tiếp, medium là dấu hiệu mạnh nhưng có thể có kiểm tra mà phân tích tĩnh không thấy, low là bề mặt
rủi ro chưa phải lỗ hổng. Tách riêng với mức nghiêm trọng (hậu quả nếu đúng).

**Bổ sung (nếu hỏi "sao không dùng ML"):** Tập nhãn chỉ 695 dòng trên 28 app, quá nhỏ để huấn luyện mà không overfit —
chính bài học của RQ2. Quy tắc giải thích được cho người kiểm thử vì sao cảnh báo bị hạ tầng.

### 11. Mã bị làm rối (R8/ProGuard) thì sao?

**Ngắn:** Ảnh hưởng thật và em đã ghi trong hạn chế: R8 đổi tên hàm (`replace` → `p.g0`) làm một số heuristic kết luận sai,
và dời mã vào package `defpackage` nằm ngoài phạm vi tự suy — chính là TP duy nhất MobSF tìm được mà apiscan bỏ sót.

### 12. Công cụ chạy nhanh cỡ nào, chạy nhiều app được không?

**Ngắn:** Phân tích trung vị 0,82 s/app (chậm nhất 6,92 s với Gadgetbridge, 4.918 tệp Java); cả quy trình một lệnh trên
InsecureBankv2 kể cả giải nén và JADX là 14 s. MobSF trung vị 84 s/app. Lệnh `batch` chạy 20 APK ra báo cáo từng app và
`index.html`/`summary.csv`; chạy lại cho đúng 331 cảnh báo như phiên bản cuối. *Minh chứng:* mục 3.2.6,
`03_benchmark/ket-qua-test/batch_20apk/`.

### 13. Phần quét động đóng góp gì, khi ZAP không tự tìm được lỗi nghiệp vụ?

**Ngắn:** Nó đo phân tích tĩnh giúp quét động được bao nhiêu. Không có bản đồ endpoint, ZAP quét được 0/6 endpoint API
(3 cảnh báo). Thêm bản đồ: 9 cảnh báo nhưng chỉ GET. Thêm POST có tham số lấy từ mã dịch ngược: 27 cảnh báo, 2 high là XSS
phản xạ ở `/login` và `/devlogin` — ngoài đáp án, đã xác minh tay. Khi công cụ tự trích phương thức và tên tham số từ mã
(thay cho yêu cầu viết tay), ZAP vẫn ra đúng 2 lỗi XSS này (26 cảnh báo, cả lệnh 123 giây).

**Bổ sung:** V07, V08 (BOLA), V09, V12 ZAP không tự phát hiện; em kiểm chứng thủ công bằng yêu cầu có chủ đích dựa trên bản
đồ endpoint, chỉ trên container cục bộ. Kết luận: lỗi phân quyền — trọng tâm của OWASP API Top 10 — cần yêu cầu có chủ
đích mà phân tích tĩnh giúp xác định. Hạn chế: một app, ZAP cấu hình mặc định; giá trị tham số (kể cả mật khẩu hợp lệ) không trích được
từ mã tĩnh; bộ trích hỗ trợ HttpClient, Retrofit, OkHttp nhưng chưa đọc được mã bị R8 làm rối (Tusky) và URL chỉ biết lúc chạy. *Minh chứng:* Bảng 3.13, `03_benchmark/ket-qua-test/dynamic_ib/KET_QUA.md`.

**Trên máy chủ thật (Jellyfin 10.11.11, tự dựng):** bản đồ tăng đường dẫn API ZAP gửi từ 4 lên 17 nhưng phản hồi 2xx chỉ 4 lên
5, vì thiếu id thật; không có cảnh báo high. Hai lỗi phân quyền chỉ lộ ra khi kiểm thủ công bằng hai tài khoản (câu 30).
*Minh chứng:* Bảng 3.14, mục 3.9.2, `03_benchmark/dynamic_jellyfin/KET_QUA.md`.

### 14. Sao Burp Suite và Frida chưa được chạy?

**Ngắn:** Đồ án tập trung vào phân tích tĩnh và việc dẫn đường cho quét động. Trong bảy công cụ khảo sát, em đã chạy thật
JADX, apktool, MobSF và OWASP ZAP; Burp Suite và Frida cần máy ảo có quyền root và cài chứng chỉ, và không làm thay đổi kết
luận về phần phân tích tĩnh. Em ghi rõ việc này ở phần hạn chế và hướng phát triển.

---

## D. Đạo đức và pháp lý

### 15. Em có quyền quét các app này không?

**Ngắn:** Có. Em dùng hai nhóm: app có lỗ hổng có chủ đích (InsecureBankv2, AndroGoat, OVAA, Ghera) để đo recall, và 29
app mã nguồn mở đang phát hành thật trên F-Droid để đo precision. Với app thật của bên thứ ba, em chỉ phân tích tĩnh tệp APK,
không gửi yêu cầu nào tới máy chủ của nhà phát triển. Quét động chỉ chạy trên máy chủ em tự dựng trên máy mình (backend InsecureBankv2, Jellyfin
Server với dữ liệu giả), và
lệnh `dynamic` có cổng an toàn: chỉ cho phép loopback/mạng riêng, hoặc phải có tệp văn bản cho phép.

### 16. Hai lỗ hổng nghiêm trọng em tìm được đã xử lý thế nào?

**Ngắn:** Em ẩn danh trong luận văn và báo riêng cho nhà phát triển theo quy trình công bố có trách nhiệm.
**Bổ sung:** Kiểm tra lại ngày 10/11/2026 trên bản mới nhất ở F-Droid (phân tích tĩnh): cả hai vẫn chưa được sửa. Ở bản
4.5.21-ose của ứng dụng thứ nhất, activity xử lý chứng chỉ vẫn exported và vẫn ghi quyết định tin cậy theo extra của intent.
Ở bản 5.5.15 của ứng dụng thứ hai, content provider vẫn exported, không permission và không kiểm tra bên gọi. Vì vậy em
tiếp tục ẩn danh trong luận văn và slide.
*(Còn phải tự điền trước buổi bảo vệ: ngày gửi báo cáo và kênh gửi, nhà phát triển đã phản hồi chưa.)*

---

## E. Câu hỏi bổ sung

### 17. Số liệu có tái lập được không? Em chứng minh ngay được không?

**Ngắn:** Được. Ngày 28/11/2026 em quét lại 19 app thật từ đầu bằng bản công cụ hiện tại rồi chấm bằng tệp nhãn: ra đúng
331 cảnh báo, 57 TP, precision 17,2%; theo tầng high 80,6%, medium 27,1%, low 1,6%; InsecureBankv2 vẫn 6/6. Khớp từng số
với `final/summary.txt`.

**Bổ sung:** Nếu hội đồng muốn xem, em chạy `test_groundtruth.py` với báo cáo InsecureBankv2 và NewPipe, mất vài giây vì đã
có cache giải nén. Mỗi APK có SHA-256 ghi trong `04_code/target-app/APK_SOURCES.md`, nên ai cũng tải lại đúng bản em dùng.
*Minh chứng:* `03_benchmark/ket-qua-test/final/summary.txt`, `03_benchmark/ground-truth/*_labels.json`.

### 18. Làm sao em biết bộ lọc báo nhầm không xoá mất lỗ hổng thật?

**Ngắn:** Có hai lớp kiểm tra tự động. Một, recall 6/6 trên InsecureBankv2 là ràng buộc trong bộ test hồi quy, sửa luật làm
tụt recall thì test hỏng. Hai, `test_groundtruth.py` so với 695 nhãn và báo riêng nếu một TP đã gán nhãn biến mất.

**Bổ sung:** Ở ngưỡng khuyến nghị ≥ medium, công cụ mất 3/57 TP trên 19 app, và em công bố con số này chứ không giấu. Ràng
buộc này đã từng loại một quy tắc làm recall ở ≥ medium tụt còn 5/6 (câu 7). *Minh chứng:* `04_code/tests/`, Bảng 3.12.

### 19. 19 app đều là mã nguồn mở trên F-Droid, có đại diện cho app thương mại không?

**Ngắn:** Chưa đại diện đầy đủ, em ghi trong hạn chế. App F-Droid gần như không có SDK quảng cáo, trong khi app thương mại
có rất nhiều. Em chọn F-Droid vì có mã nguồn để kiểm chứng nhãn và được phép phân tích.

**Bổ sung:** Em có thử 2 app thương mại có SDK quảng cáo, kết quả không đưa vào luận văn vì chưa có văn bản cho phép. Lần
thử cho thấy bộ suy phạm vi coi mã SDK là mã app (khoảng 2/3 cảnh báo nằm trong mã SDK). Em đã thêm danh sách 30 SDK quảng
cáo, đo lường vào bộ loại trừ, hai app giảm từ 109 xuống 45 và từ 110 xuống 34 cảnh báo. Em chạy lại 35 APK cũ thì kết quả
giống hệt, nên số liệu Chương 3 không đổi. *Minh chứng:* `docs/PROGRESS.md` (2026-11-11).

### 20. Holdout dao động 2,8–40%, có phải do em chọn app tuỳ tiện không?

**Ngắn:** Không. Mỗi đợt có tệp tiêu chí commit **trước khi** tải APK: luật đóng băng theo mã commit, app chọn theo miền
chức năng F-Droid chưa có trong các đợt trước, chọn khi chưa mở APK hay Manifest. Sai lệch so với tiêu chí đều được ghi lại.

**Bổ sung:** Dao động lớn vì mỗi đợt chỉ 2–6 app và mỗi miền mang một lớp báo nhầm riêng (ví dụ app quản lý mật khẩu như
KeePassDX chỉ đúng 1/50). Chính vì dao động như vậy, em không báo một con số precision duy nhất cho "app thật" mà báo cả
khoảng. *Minh chứng:* `03_benchmark/ket-qua-test/m3_holdout11/TIEU_CHI.md` và các thư mục holdout khác.

### 21. Điểm an toàn 0–100 trong ứng dụng APIScan có cơ sở khoa học không?

**Ngắn:** Đó là chỉ số để ưu tiên công việc, không phải kết quả đánh giá và không xuất hiện trong số liệu luận văn. Công
thức công khai trong ứng dụng: bắt đầu 100, trừ theo mức nghiêm trọng × độ tin cậy (chỉ tính high và medium), mỗi nhóm luật
trừ tối đa gấp đôi mục nặng nhất. Mục người dùng đánh dấu Báo nhầm hoặc Đã sửa không bị trừ.

**Bổ sung:** Em chưa kiểm chứng điểm này với đánh giá của chuyên gia, nên chỉ dùng để sắp xếp. Ví dụ InsecureBankv2 được
8/100, NewPipe ở ngưỡng khuyến nghị chỉ trừ một mục allowBackup. Muốn nâng thành chỉ số có cơ sở thì phải đối chiếu với xếp
hạng rủi ro của người kiểm thử trên nhiều app, đó là hướng phát triển.

### 22. Ứng dụng giao diện có phải đóng góp của đồ án, hay chỉ là phần trình bày?

**Ngắn:** Đóng góp chính vẫn là công cụ, bộ luật, phương pháp holdout và bộ nhãn. Ứng dụng là lớp sử dụng: nó gọi đúng lệnh
`apiscan`, nên kết quả giống hệt dòng lệnh. Giá trị của nó là đưa đúng quy trình đề xuất trong luận văn (sàng lọc ≥ medium,
rà high trước, rồi mới kiểm thử động) tới người không chuyên.

**Bổ sung:** Ứng dụng có thêm ba việc dòng lệnh khó làm: rà soát và lưu kết luận từng cảnh báo (xuất được thành tệp nhãn đúng
định dạng ground-truth), so sánh hai phiên bản theo dấu vân tay cảnh báo, và xuất báo cáo PDF.

### 23. Phân tích tĩnh có lợi gì so với kiểm thử xâm nhập bằng tay hoặc chỉ quét động?

**Ngắn:** Ba lợi ích. Không cần phép của chủ máy chủ vì không gửi yêu cầu nào. Nhanh: trung vị 0,82 giây mỗi app, chạy được
trên hàng loạt APK. Thấy được lỗi trong mã mà quét động không chạm tới, như khoá viết cứng, IV tĩnh, log lộ mật khẩu.

**Bổ sung:** Hai cách bổ sung nhau chứ không thay nhau: không có bản đồ endpoint từ phân tích tĩnh, ZAP quét được 0/6 endpoint
API của InsecureBankv2 (câu 13). Ngược lại, lỗi phía máy chủ như BOLA thì phân tích tĩnh không thấy.

### 24. Đồ án mới ở đâu so với các công cụ đã có như MobSF hay FlowDroid?

**Ngắn:** Ba điểm. Độ tin cậy cho từng cảnh báo, đã đo được là tách nhiễu (tầng low 1,6%). Đánh giá bằng giao thức holdout
có tiêu chí ghi trước, thay vì báo precision trên chính tập dùng để chỉnh luật. Một bộ 695 nhãn có lý do, tái lập được để
đánh giá công cụ khác.

**Bổ sung:** MobSF em đã so trực tiếp bằng số (câu 6). FlowDroid theo dõi luồng dữ liệu giữa các hàm, là hướng em chưa làm:
apiscan chỉ theo dõi trong một tệp. Ở tầng API, Extractocol [43] và WARDroid [42] đã dùng phân tích tĩnh để dựng yêu
cầu và đối chiếu với máy chủ; phần mới của em hẹp hơn: đưa bản đồ endpoint vào ZAP sẵn có và đo nó chạm tới bao nhiêu API
(InsecureBankv2 0/6 → 6/6; Jellyfin chỉ 11–22/314 đường dẫn, phản hồi hợp lệ 4 → 5). Em không tự nhận là tốt hơn mọi công cụ, mà nói rõ phạm vi đã đo.

### 25. Trong thực tế, một nhóm phát triển dùng apiscan thế nào?

**Ngắn:** Ba bước như đề xuất trong luận văn: quét tự động ở ngưỡng ≥ medium, người kiểm thử rà high trước rồi medium, chỉ
quét động khi có văn bản cho phép của chủ app.

**Bổ sung:** Sau lần rà đầu, lệnh `baseline` ghi mọi cảnh báo đã xem vào `apiscan.yml`. Từ lần quét sau chỉ hiện cảnh báo
mới: trên InsecureBankv2, quét lại với tệp này chỉ còn 2 cảnh báo mới, 22 mục được bỏ qua kèm lý do. Công cụ chạy được
trong CI trước mỗi bản phát hành: `apiscan scan app.apk --config apiscan.yml --fail-on high` trả mã thoát 3 khi còn cảnh
báo tin cậy high chưa được bỏ qua, nên CI chặn được bản build mà không phải đọc `report.json`. Tệp `report.sarif` (chuẩn
SARIF 2.1.0) đưa cảnh báo lên GitHub Code Scanning, hiện thẳng trên pull request. Trên InsecureBankv2, `--fail-on high`
chặn vì còn 8 cảnh báo tin cậy high; 24 cảnh báo cho 24 kết quả SARIF.

*Minh chứng:* `04_code/tests/test_ci_sarif.py`, mục 2.3.7 (hàm `exit`), `04_code/README.md` mục "Dùng trong CI".

### 26. Nếu có thêm ba tháng, em làm gì trước?

**Ngắn:** Theo thứ tự tác động lên điểm yếu lớn nhất: (1) phân tích luồng dữ liệu liên tệp để thay luật so khớp từ khoá, vì
đó là nguồn báo nhầm chính trên app mới; (2) có người gán nhãn thứ hai và đo kappa; (3) thêm các đợt holdout, gồm app thương
mại khi có văn bản cho phép.

**Bổ sung:** Sau đó mới đến Burp và Frida cho quét động, vì phần này phụ thuộc vào việc có phép quét máy chủ. Mọi thay đổi
luật vẫn đi qua giao thức holdout như các đợt trước.

---

## E. Đặc tả và thiết kế (Chương 2)

### 27. Đặc tả hình thức trong Chương 2 để làm gì, khi công cụ đã chạy được?

**Ngắn:** Để nói chính xác công cụ đảm bảo điều gì, và kiểm được điều đó. Phần lõi (cảnh báo, phạm vi mã, luật, độ tin
cậy, bỏ qua cảnh báo, mã thoát) được viết bằng tập hợp và vị từ; từ đó rút ra bốn tính chất P1–P4, và mỗi tính chất có ca
kiểm thử hồi quy tương ứng (Bảng 2.7).

**Bổ sung:** Phần giao diện và quét động chỉ đặc tả bằng UML, vì ở đó không có tính chất nào cần lập luận chặt. Em chọn
đặc tả hình thức đúng chỗ đóng góp chính của đồ án là giảm báo nhầm mà không mất lỗ hổng.

### 28. P3 nói lọc ngữ cảnh "chỉ thu hẹp" — vậy lấy gì bảo đảm không mất lỗ hổng thật?

**Ngắn:** P3 không bảo đảm điều đó, và chính vì vậy em nêu nó ra. Mỗi luật là mẫu cú pháp ∧ điều kiện ngữ cảnh, nên thêm
điều kiện chỉ có thể bớt cảnh báo; một lỗ hổng còn được bắt khi và chỉ khi điều kiện ngữ cảnh đúng tại dòng của nó. Hệ
quả là recall phải đo lại sau mỗi lần sửa luật, không suy ra được từ precision.

**Bổ sung:** Ca `TestInsecureBankv2` chạy lại bộ đáp án sau mọi thay đổi, ở cả ngưỡng low và ≥ medium. Một quy tắc tin cậy
ban đầu đã bị loại đúng nhờ phép kiểm này: recall ở ngưỡng ≥ medium tụt còn 5/6 (mục 3.2.5).

### 29. Cảnh báo em đã đánh dấu báo nhầm có làm hỏng bản build trong CI không?

**Ngắn:** Không. Hàm `exit` chỉ xét tập `Shown`; theo P1, cảnh báo đã bỏ qua hay luật đã tắt nằm ở tập khác, nên không thể
làm lệnh trả mã 3. Dấu vân tay không chứa số dòng (tính chất P-ID), nên mục bỏ qua vẫn khớp khi mã xung quanh dịch dòng.

*Minh chứng:* `test_scan_passes_once_high_alerts_are_suppressed`, `test_stable_across_line_shift`.

---

### 30. Hai lỗ hổng phân quyền trên Jellyfin có phải phát hiện của em không?

**Ngắn:** Không. Người dùng thường đọc được hồ sơ và 42 trường chính sách quyền của mọi tài khoản, kể cả quản trị, qua
`GET /Users` và `GET /Users/{id}`. Lỗi này đã được nêu công khai trong issue jellyfin/jellyfin#5415 từ năm 2021 (đóng năm
2025 với lý do trùng lặp); em tái lập được trên bản 10.11.11. Vì đã công khai nên không cần công bố có trách nhiệm riêng.

**Bổ sung:** Ý nghĩa của kết quả này nằm ở phép so sánh: ZAP ở cả bốn cấu hình, kể cả khi có token và bản đồ endpoint, không
phát hiện được nó. Ba ca ghi (đánh dấu đã xem, yêu thích, nâng quyền quản trị) đều bị chặn 403. *Minh chứng:* mục 3.9.2,
`03_benchmark/dynamic_jellyfin/e3/cham_tay.md`.

## Câu chốt khi bị dồn về hạn chế

"Em không đạt mục tiêu precision 50% trên ứng dụng mới, và em báo cáo đúng như vậy. Đóng góp của đồ án là một công cụ chạy
được một lệnh, giữ recall trên bộ đáp án, đọc ít cảnh báo hơn MobSF khoảng 3,6 lần, cùng với một giao thức đánh giá
holdout cho thấy vì sao các con số precision báo trên tập phát triển không đáng tin."
