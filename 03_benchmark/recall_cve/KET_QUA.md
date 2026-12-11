# Kết quả recall trên 10 lỗ hổng đã công bố (2026-11-08)

Tiêu chí: `TIEU_CHI.md` (ghi trước khi quét). Báo cáo apiscan từng APK: `bao_cao/`. Dữ liệu chấm: `ket_qua.json`.
APK lấy từ F-Droid (repo/archive), SHA-256 khớp chỉ mục F-Droid.

| Mức | Số CVE | Tỉ lệ |
|---|---|---|
| Phát hiện đúng cơ chế (mọi tầng tin cậy) | 3 | 30% |
| — trong đó ở tầng ≥ medium | 2 | 20% |
| Chỉ trỏ đúng thành phần (cảnh báo lệch lý do hoặc mục bề mặt tiếp nhận) | 7 | 70% |
| Bỏ sót hoàn toàn | 0 | 0% |

Ba CVE phát hiện đúng đều là **provider exported thiếu permission** (lỗi cấu hình đọc được từ Manifest). Bảy CVE còn lại là
lỗi **logic xử lý dữ liệu đầu vào** của thành phần có lý do để exported (deep link, VIEW/SEND, AIDL của giao thức với
app khác): kiểm tra host bằng `endsWith`, path traversal theo tham số, trả intent nguyên trạng, không xác thực bên gọi
AIDL. Mọi thành phần này đều có mặt trong mục "bề mặt tiếp nhận intent" → báo cáo dẫn người rà soát tới đúng chỗ, nhưng
luật dựa trên dấu hiệu không tự kết luận được.

Hai quan sát dẫn tới hướng cải tiến (phân tích SAU khi xem kết quả — không dùng để sửa số recall ở trên):
1. CVE-2021-43863 bị xếp **low** vì mã provider có gọi API kiểm tra app gọi. Có API kiểm tra không có nghĩa là kiểm
   tra đúng — quy tắc hạ tin cậy này làm mất một CVE thật ở ngưỡng khuyến nghị ≥ medium.
2. CVE-2026-65995 là service exported không permission, nhưng vì nhận action tuỳ biến nên bị xếp là "giao thức với app
   bên thứ ba". Nâng riêng nhóm *service + action tuỳ biến + không permission* thành cảnh báo chỉ thêm 6 cảnh báo trên
   19 app thật (đếm từ `ket-qua-test/batch_20apk`). Cần một đợt holdout mới để đo tác động lên precision.

Bản đã sửa: công cụ phân biệt được 1/1 bản sửa dạng cấu hình (thêm `android:permission`), không phân biệt được các bản sửa
logic (News, OsmAnd, Wikipedia) — đúng với giới hạn của phân tích tĩnh dựa trên dấu hiệu.

Hạn chế: tập nhỏ (10 CVE, 5 app), thiên về lỗi thành phần exported vì nguồn chính (GitHub Security Lab) tập trung vào
nhóm này; không có CVE về mật mã, lưu trữ, log để đo recall các luật đó.

## Nguồn advisory của 5 lỗ hổng năm 2026 (kiểm lại 2026-12-10)

| CVE | Advisory | Trang |
|---|---|---|
| CVE-2026-65993 | GHSL-2026-101 (Wikipedia, deep link `endsWith`) | https://securitylab.github.com/advisories/GHSL-2026-101_apps-android-wikipedia/ |
| CVE-2026-65994 | GHSL-2026-103 (Wikipedia, PageActivity → WebView) | https://securitylab.github.com/advisories/GHSL-2026-103_apps-android-wikipedia/ |
| CVE-2026-65995 | GHSL-2026-109 (OsmAnd, AIDL không xác thực) | https://securitylab.github.com/advisories/GHSL-2026-109_osmand/ |
| CVE-2026-65996 | GHSL-2026-106 (OsmAnd, path traversal deep link open-gpx) | https://securitylab.github.com/advisories/GHSL-2026-106_OsmAnd/ |
| CVE-2026-65997 | GHSL-2026-108 (OsmAnd, extra đặc quyền gửi tới MapActivity) | danh mục https://securitylab.github.com/advisories/ |

Mỗi advisory chỉ ghi một CVE.

## Đính chính 2026-12-11: bản OsmAnd 5.3.10 đã chứa bản sửa của cả ba CVE OsmAnd

Advisory kiểm OsmAnd ở commit 3043c92 (5.3.2/5.3.3); ngày 2026-06-28 là ngày nhà phát triển *xác nhận* đã sửa, không phải
ngày phát hành. Dịch ngược `net.osmand.plus_531003.apk` (jadx, từng lớp) cho thấy bản 5.3.10 đã sửa cả ba lỗi:

| CVE | Mã lỗi theo advisory (5.3.3) | Mã trong 5.3.10 |
|---|---|---|
| CVE-2026-65995 | `isAppEnabled`: `new ConnectedApp(app, pack, true)` | `new ConnectedApp(this.app, str, false)` |
| CVE-2026-65996 | `name` từ query ghép thẳng vào đường dẫn (chỉ lọc khi rỗng) | `Algorithms.getFileWithoutDirs(name)` trước khi ghép |
| CVE-2026-65997 | `handleOsmAndSettingsImport` đọc extra `replace`/`silent_import` không kiểm bên gọi | chỉ đọc khi `OsmandAidlApi.hasAuthToken(app, bundle)` |

→ Ba CVE này bị loại; tập hợp lệ còn 7 CVE trên 4 app: đúng cơ chế 3/7 (≥ medium 2/7), chỉ đúng thành phần 4/7, bỏ sót 0/7.
Câu "không phân biệt được các bản sửa logic (News, OsmAnd, Wikipedia)" ở trên chỉ còn đúng với News: cả hai bản OsmAnd đã
quét đều là bản đã sửa, và bản Wikipedia đã sửa không được quét.

Wikipedia r/50575 vẫn còn lỗi: `MainActivity` kiểm host bằng `endsWith(authority, "wikipedia.org")` không có dấu chấm ranh
giới (CVE-2026-65993); nhánh `thankyou` của trang quyên góp vẫn có trong `PageActivity` (CVE-2026-65994, chưa kiểm chi tiết).

Cỡ danh sách bề mặt tiếp nhận intent trên các bản bị ảnh hưởng: ownCloud 6, Nextcloud News 10, Wikipedia 6, OsmAnd 7.

## Kiểm 7 CVE còn lại có còn lỗi trong bản được đo (2026-12-11)

Đọc Manifest (androguard) và dịch ngược từng lớp (jadx) của đúng APK đã quét:

| CVE | Bản được đo | Bằng chứng còn lỗi |
|---|---|---|
| CVE-2021-43863 | Nextcloud 3.18.0 | `FileContentProvider` exported, không permission |
| CVE-2021-41166 | Nextcloud 3.17.0 | `DiskLruImageCacheFileProvider` chỉ có `readPermission` (3.18.0 đổi sang `permission`) |
| GHSL-2022-059 | ownCloud 2.21.1 | `FileContentProvider` exported, không permission |
| GHSL-2022-060 | ownCloud 2.21.1 | `ReceiveExternalFilesActivity`: kiểm `"/data"` + package bỏ qua được (dòng 439), `new File(getCacheDir(), tên)` không lọc (dòng 768) |
| CVE-2021-41256 | Nextcloud News 0.9.9.62 | `SettingsActivity.onStart`: `setResult(-1, getIntent())`; 0.9.9.63 dùng `resultIntent` mới |
| CVE-2026-65993 | Wikipedia r/50575 | `MainActivity`: `endsWith(authority, "wikipedia.org")` |
| CVE-2026-65994 | Wikipedia r/50575 | `PageActivity`: nhánh `thankyou` chuyển nguyên `data.toString()` sang màn hình khác, không kiểm domain |

GHSL-2022-059/060 được advisory gộp với CVE-2023-24804 và CVE-2023-23948 nhưng không ghi CVE nào ứng với mã nào, nên luận
văn giữ mã GHSL.
