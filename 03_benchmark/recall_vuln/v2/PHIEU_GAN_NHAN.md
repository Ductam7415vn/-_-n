# Phiếu gán nhãn 9 cảnh báo mới của bộ luật v2 trên 28 ứng dụng thật

Nhãn **đề xuất** (chưa xác nhận). Người gán nhãn xác nhận hoặc sửa cột `nhan_xac_nhan` trong `canh_bao_moi_28app.json`.

| # | App | Thay đổi | Luật | Vị trí | Đề xuất | Lý do |
|---|---|---|---|---|---|---|
| 1 | k9mail | v2/MULTI | LOG-SENS | `com/fsck/k9/activity/MessageCompose.java:2541` | FP (pattern) | strDecode lấy từ stringTokenizer.nextToken(): luật coi tên hàm chứa 'token' là giá trị nhạy cảm; giá trị log là độ dài thân thư. |
| 2 | k9mail | v2/MULTI | LOG-SENS | `com/fsck/k9/mail/store/imap/RealImapConnection.java:187` | FP (intended) | Log lệnh IMAP gồm phản hồi xác thực ban đầu, nhưng chỉ khi người dùng bật chế độ debugSensitive — hành vi cố ý (có thể coi là borderline). |
| 3 | keepassdx | v2/RES | CRY-KEYHARD | `com/kunzisoft/keepass/settings/NestedDatabaseSettingsFragment.java:1079` | FP (pattern) | getString(R.string.encryption_algorithm_key) là TÊN khoá cài đặt, không phải khoá mã hoá; dòng có chữ 'encryption' nên lọt điều kiện ngữ cảnh mật mã. |
| 4 | keepassdx | v2/RES | CRY-KEYHARD | `com/kunzisoft/keepass/settings/NestedDatabaseSettingsFragment.java:1733` | FP (pattern) | Như trên: so sánh khoá cài đặt encryption_algorithm_key. |
| 5 | keepassdx | v2/MULTI | LOG-SENS | `com/kunzisoft/keepass/credentialprovider/passkey/PasskeyProviderService.java:913` | FP (pattern) | Log id của relying party (tên miền công khai); biến bị coi là nhạy cảm vì tên lớp chứa 'Credential'. |
| 6 | keepassdx | v2/MULTI | LOG-SENS | `com/kunzisoft/keepass/credentialprovider/passkey/util/PasskeyHelper.java:137` | FP (pattern) | Log thông báo lỗi kèm credential ID (định danh công khai của passkey, không phải bí mật). |
| 7 | openkeychain | v2/RES | CRY-KEYHARD | `org/sufficientlysecure/keychain/ui/DecryptListFragment.java:198` | FP (pattern) | R.string.filename_keys là tên tệp hiển thị cho dữ liệu khoá OpenPGP; dòng có 'Decrypt' trong tên lớp. |
| 8 | tasks | v2/RES | CRY-KEYLIT | `res/values/strings.xml:166` | FP (intended) | backup_api_key là khoá Android Backup Service, theo tài liệu Google được nhúng công khai trong app (giống khoá Firebase). |
| 9 | etar | v2/TMP | STO-EXT | `com/android/calendar/EventInfoFragment.java:1080` | FP (intended) | Tệp .vcs tạm ở getExternalCacheDir khi người dùng chủ động chia sẻ sự kiện — giống quy ước STO-EXT 'tệp xuất do người dùng chủ động'. |
