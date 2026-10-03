# APK dùng để kiểm chứng (không commit file .apk — tải lại theo nguồn, đối chiếu SHA-256)

| File | App | Nguồn | SHA-256 |
|---|---|---|---|
| `InsecureBankv2.apk` | InsecureBankv2 (có chủ đích) | `raw.githubusercontent.com/dineshshetty/Android-InsecureBankv2/master/InsecureBankv2.apk` | `b18af2a0e44d7634bbcdf93664d9c78a2695e050393fcfbb5e8b91f902d194a4` |
| `org.schabi.newpipe_1015.apk` | NewPipe 0.29.1 | `f-droid.org/repo/org.schabi.newpipe_1015.apk` | `1d66d19eedbab969b1be2e44e0ea35f5f8921cbe83b5c5ac810767ca1a84b7e8` |

Giải nén lại (thư mục `OUT_*` không commit):

```bash
apktool d -f -o OUT_IB/apktool InsecureBankv2.apk && jadx -d OUT_IB/jadx InsecureBankv2.apk
apktool d -f -o OUT_NP/apktool org.schabi.newpipe_1015.apk && jadx -d OUT_NP/jadx org.schabi.newpipe_1015.apk
```
