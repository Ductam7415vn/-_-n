# Kết quả recall trên ứng dụng có lỗ hổng cố ý và Ghera (2026-12-11)

Tiêu chí, đáp án: `TIEU_CHI.md`, `dap_an.json`, khoá lúc 2026-12-11 13:15 (`KHOA_TRUOC_QUET.txt`). Luật v1 đóng băng
(`static_scan.py` commit `6ab9c4b`). Báo cáo: `bao_cao/`, `ghera/`. Chấm: `python3 cham.py` → `ket_qua.txt`.

APK (SHA-256):
- AndroGoat 2.0.1 `3e6f6b538b82874d…` (GitHub Releases v2.0.1); OVAA 1.0.0 `app-release-unsigned.apk` `f43e2a8181d557117…`
  (GitHub Releases 1.0.0; không dùng bản debug vì bật `debuggable` giả tạo); InjuredAndroid 1.0.12 `b6b8d2dbd7a428b7…`
  (tải nhưng loại: không có danh sách lỗ hổng).
- Ghera: Bitbucket `secure-it-i/android-app-vulnerability-benchmarks` commit `ea1dbe2`; 119 APK (60 Benign + 59 Secure) tải
  qua LFS, SHA-256 mỗi tệp khớp con trỏ LFS.

## Kết quả

| Tập | Mục trong phạm vi / tổng | Đúng cơ chế | ≥ medium | Chỉ điều kiện/thành phần | Bỏ sót |
|---|---|---|---|---|---|
| AndroGoat 2.0.1 | 16 / 33 | 10/16 (62,5%) | 8/16 | 1/16 | 5/16 |
| OVAA 1.0.0 | 3 / 18 | 1/3 | 1/3 | 1/3 | 1/3 |
| Ghera (Benign) | 10 / 60 | 7/10 (70,0%) | 4/10 | — | 3/10 |
| **Gộp** | **29 / 111** | **18/29 (62,1%)** | **13/29 (44,8%)** | 2/29 | 9/29 |

- Theo tiêu chí ghi trước (50–80%): **khái quát một phần**. Kết quả 6/6 trên InsecureBankv2 không lặp lại trên ứng dụng
  chưa dùng để chỉnh luật.
- Phạm vi: chỉ 29/111 lỗ hổng được công bố (26%) có luật tương ứng trong apiscan. Toàn danh sách: AndroGoat 14/33 và OVAA
  8/18 được chỉ ra ở mức 1 hoặc 2; Ghera 7/60 benchmark phát hiện đúng cơ chế (để so: [19] ghi nhận 14 công cụ gộp lại
  phát hiện 30/42 benchmark của Ghera bản cũ).
- Bản Secure của Ghera: 1/10 benchmark trong phạm vi vẫn còn cảnh báo cùng luật (InternalToExternalStorage: bản an toàn vẫn
  ghi tệp vào `getExternalFilesDir`).

## Chấm tay (vị trí)
- AG14 Unprotected Activity = `AccessControl1ViewActivity` (exported, intent-filter VIEW `androgoat://vulnapp`): công cụ xếp
  vào bề mặt tiếp nhận, không cảnh báo → mức 2. AG29 Custom URL Scheme cùng thành phần → mức 2.
- AG17 `ContentProviderActivity` là `<provider>` exported (Manifest dòng 45 bản giải nén) → CFG-EXPORT mức 1.
- AG30 Broken Cryptography: lần dùng mật mã duy nhất trong app là `MessageDigest.getInstance("MD5")` băm PIN ở
  `AccessControlIssue1Activity.hashPIN` → CRY-HASH (low) mức 1.
- AG10/AG12: `setJavaScriptEnabled(true)` ở `XSSActivity`, `InputValidationsWebViewURLActivity` → WEB-JS là điều kiện.
- OV01–OV03: deeplink xử lý ở `DeeplinkActivity` (bề mặt tiếp nhận); OV05 `LoginActivity`, OV12 `TheftOverwriteProvider`
  có cảnh báo CFG-EXPORT; OV13 `InsecureLoggerService` trong bề mặt → mức 2. OV14 CRY-KEYHARD high ở `WeakCrypto.java:16`.

## Nguyên nhân bỏ sót (phân tích sau khi chấm, không sửa luật)
1. **Không đọc tài nguyên `res/values/strings.xml`**: OV17 (`test_url = https://adm1n:passw0rd@dev…`), Ghera ECB (khoá
   `R.string.secret_key`), Ghera NonRandomIV (IV lấy từ `R.string.IV`).
2. **ECB ngầm định**: Ghera ECB dùng `Cipher.getInstance("AES")` — Android mặc định ECB, nhưng CRY-WEAK chỉ bắt chuỗi
   ghi rõ ECB/DES/RC4.
3. **Phân tích theo dòng và theo tên biến**: AG09 ghép mật khẩu vào `logMessage` ở dòng trước rồi `Log.i("Info:", logMessage)`;
   OV13 `Log.d("ovaa", "Processing " + loginData)`; AG19 hằng `promoCode = "NEW2019"` không có từ khoá.
4. **Mẫu STO-EXT hẹp**: AG07 dùng `File.createTempFile("users", "_tmp", getExternalFilesDir(null))`.
5. **Đáp án ghi trước xếp sai luật** (giữ nguyên cách chấm, chỉ ghi nhận): AG03/AG04 dùng SharedPreferences chế độ private
   (0) — lỗi thật là lưu dạng rõ, không có luật; Ghera ExposedCredentials — STO-EXT đã chỉ đúng dòng ghi keystore ra bộ nhớ
   ngoài (`MainActivity.java:37`) nhưng đáp án xếp vào CRY-KEYLIT. Nếu chấm theo cơ chế thật, gộp thành 19/29.

## Ghi chú
- Mọi app Ghera đều có CFG-DEBUG và NET-SDK (bản dựng debug, targetSdk cũ) — đúng nhưng không thuộc lỗ hổng benchmark.
- Thời gian: AndroGoat 16 s, OVAA 14 s (gồm giải nén); 119 APK Ghera 347 s với 4 luồng.

Ghi chú: trong `bao_cao/AndroGoat_v2.0.1/`, giá trị hai khoá AWS giả mà AndroGoat cố tình viết cứng (`CloudServicesActivity.java:19–20`) được che trong phần bằng chứng để GitHub push protection không chặn; luật, vị trí và tầng tin cậy giữ nguyên. Báo cáo gốc tái lập được bằng `apiscan scan` trên APK có SHA-256 ở trên.
