# apiscan

Công cụ phát hiện dấu hiệu lỗ hổng bảo mật trong tệp APK Android bằng phân tích tĩnh. Một lệnh nhận tệp APK và xuất báo
cáo HTML + JSON: cảnh báo gắn nhãn OWASP Mobile Top 10 – 2024, **độ tin cậy** của từng cảnh báo, **bản đồ endpoint**
API trích từ mã và **bề mặt tiếp nhận intent** (thành phần exported cần rà soát).

Công cụ chỉ đọc tệp: không cài, không chạy ứng dụng, không gửi yêu cầu tới máy chủ của ứng dụng. Riêng lệnh `dynamic`
gửi yêu cầu qua OWASP ZAP và chỉ chạy với máy chủ được phép (xem mục Quét động có dẫn đường).

## Cài đặt

Cần:
- Python ≥ 3.10
- [apktool](https://apktool.org) và [JADX](https://github.com/skylot/jadx) trong `PATH` (cả hai cần Java).
  Trên macOS: `brew install apktool jadx`.

```bash
cd 04_code
pip install .            # cài lệnh `apiscan`
pip install ".[config]"  # kèm PyYAML để đọc tệp cấu hình --config
apiscan --version
```

Không cài cũng chạy được: `python3 04_code/scripts/apiscan.py <lệnh> …` (các ví dụ dưới đây dùng được cả hai cách).

## Sử dụng

### Quét một APK

```bash
apiscan scan app.apk                              # báo cáo vào ./apiscan-report/<package>/
apiscan scan app.apk -o out/ --min-confidence medium
apiscan scan app.apk --app-pkg com.example.app --app-pkg com.example.core
```

Các bước: tính SHA-256 → giải nén bằng apktool và dịch ngược bằng JADX vào thư mục làm việc (mặc định
`~/.cache/apiscan/<sha256>`, đổi bằng `--work-dir`) → tự suy phạm vi mã của ứng dụng từ Manifest → chạy bộ luật → ghi
`report.html`, `report.json` và `report.sarif`. Lần quét sau của cùng một APK dùng lại kết quả giải nén (`--force-decompile` để làm lại).

Thời gian đo trên MacBook Apple Silicon (2026-11-10): InsecureBankv2 18,6 giây lần đầu, gần hết là thời gian của JADX;
0,2 giây khi đã có kết quả giải nén. NewPipe 0.29.1 khoảng 45 giây lần đầu.

**Phạm vi mã.** Công cụ chỉ quét mã của ứng dụng, không quét thư viện bên thứ ba. Phạm vi được tự suy từ package của
các thành phần khai báo trong Manifest. Nếu mã lõi nằm ở namespace không có thành phần nào trong Manifest, thêm bằng
`--app-pkg` (lặp lại được).

**Ngưỡng tin cậy khuyến nghị: `--min-confidence medium`.** Trên 19 ứng dụng thật của phần đánh giá, ngưỡng này bớt 58%
số cảnh báo và chỉ mất 3/57 cảnh báo đúng.

### Quét nhiều APK

```bash
apiscan batch apks/ -o out/            # thư mục hoặc danh sách tệp .apk
```

Xuất báo cáo riêng cho từng ứng dụng, cùng `out/index.html` và `out/summary.csv`/`summary.json`: số cảnh báo theo tầng
tin cậy, số endpoint, thời gian, tỉ lệ ứng dụng có cảnh báo theo từng luật. Một APK lỗi không làm dừng cả lượt.

### Tệp cấu hình và bỏ qua cảnh báo

```bash
apiscan scan app.apk --config apiscan.yml
apiscan baseline out/app/report.json -o apiscan.yml   # bỏ qua mọi cảnh báo hiện có
```

```yaml
min_confidence: medium
rules:
  disable: [CRY-HASH]
suppress:
  - rule: CFG-EXPORT
    evidence: "*.ShareActivity*"
    reason: "Nhận intent SEND là chức năng chính, đã rà cách xử lý dữ liệu đầu vào"
  - id: 0123456789ab              # dấu vân tay 12 ký tự in trong báo cáo
    reason: "Khoá công khai của Google Play, không phải bí mật"
```

Mỗi mục bỏ qua bắt buộc có `reason`. Cảnh báo bị bỏ qua vẫn được liệt kê kèm lý do trong báo cáo; mục không khớp cảnh
báo nào được báo ra để phát hiện mục lỗi thời. Mẫu đầy đủ: `scripts/apiscan.example.yml`.

### Quét động có dẫn đường

```bash
apiscan dynamic out/app/report.json --target http://127.0.0.1:8888 --zap-key <khoá API của ZAP>
```

Dùng bản đồ endpoint và các yêu cầu HTTP trích từ mã (phương thức và tên tham số của Apache HttpClient, Retrofit, OkHttp) làm
điểm khởi đầu cho OWASP ZAP, rồi gộp kết quả với báo cáo tĩnh thành `dynamic/merged.html`. **Cổng an toàn:** mục tiêu
phải là loopback hoặc mạng riêng; với địa chỉ khác phải truyền `--authorization <tệp văn bản cho phép>`, SHA-256 của tệp
được ghi vào báo cáo. Yêu cầu viết tay (ví dụ có tài khoản hợp lệ) truyền qua `--seed-requests`.

### Giao diện web cục bộ

```bash
apiscan ui                                # mở http://127.0.0.1:8765 trong trình duyệt
apiscan ui --port 9000 --data-dir ~/apiscan-ui --no-browser
```

Năm tab: **Quét 1 APK**, **Quét hàng loạt**, **Baseline**, **Quét động**, **Lịch sử**. Mỗi tab có đủ tuỳ chọn của
lệnh tương ứng; chọn tệp bằng đường dẫn, cây thư mục trên máy hoặc tải lên. Mỗi lần chạy gọi đúng lệnh CLI, hiện nhật
ký trực tiếp, rồi hiển thị kết quả ngay trên trang:
- quét 1 APK: thống kê theo độ tin cậy, mức, OWASP, luật; bảng cảnh báo lọc theo tầng, luật, từ khoá; endpoint; yêu cầu
  HTTP; bề mặt tiếp nhận intent; mục đã bỏ qua; liên kết báo cáo HTML đầy đủ;
- quét hàng loạt: bảng tổng hợp từng app, bấm "xem" để mở chi tiết từng app;
- **rà soát kết quả** (quét 1 APK và từng app của quét hàng loạt): nút "Xem mã" mở đoạn mã dịch ngược quanh dòng bị báo
  (dòng đó được tô sáng); mỗi cảnh báo đánh dấu được *Lỗ hổng thật / Báo nhầm / Chưa chắc* kèm ghi chú, lọc theo kết quả
  rà; thanh trên bảng đếm số đã rà và tính precision tạm tính; tải `apiscan.yml` bỏ qua các mục báo nhầm (dùng cho lần
  quét sau) hoặc tệp nhãn JSON cùng định dạng `03_benchmark/ground-truth/`. Ngược lại, nút "Nạp nhãn" ghép tệp nhãn
  có sẵn (hoặc cả thư mục `ground-truth`, chọn theo SHA-256 của APK) vào kết quả rà bằng đúng hàm `match_label` của
  `test_groundtruth.py`; bảng quét hàng loạt có cột precision, precision chặt từng app và dòng tổng. Kết quả rà lưu ở `<data-dir>/jobs/<id>/triage.json`;
- baseline: nội dung `apiscan.yml` và đường dẫn để dùng lại làm tệp cấu hình;
- quét động: bảng cảnh báo ZAP theo mức, OWASP API, đường dẫn, tham số; liên kết báo cáo hợp nhất.

Máy chủ chỉ lắng nghe ở 127.0.0.1 và từ chối Host khác (chặn DNS rebinding). Khoá ZAP truyền qua biến môi trường, không
ghi vào lịch sử. Cổng an toàn của quét động vẫn do `apiscan dynamic` kiểm tra như khi chạy dòng lệnh. Dữ liệu (lịch sử,
tệp tải lên, cache giải nén) nằm ở `~/apiscan-ui/`; chỉ dùng thư viện chuẩn của Python.

### Ứng dụng macOS

```bash
04_code/macos-app/build.sh                      # tạo ~/Applications/APIScan.app (cần Xcode Command Line Tools)
04_code/macos-app/build.sh /đường/dẫn/APIScan.app
```

`APIScan.app` mở giao diện web trong cửa sổ riêng và tự khởi động máy chủ cục bộ ở cổng 8766. Khi build, các script
trong `04_code/scripts/` được chép vào app, nên app chạy được trên máy khác chỉ với `python3`, apktool và JADX. Muốn app
dùng thẳng mã trong repo (có thêm thư mục nhãn và APK mẫu của đồ án) hoặc lưu lịch sử ở chỗ khác:

```bash
defaults write vn.datn.apiscan projectDir "/đường/dẫn/tới/repo"
defaults write vn.datn.apiscan dataDir "/đường/dẫn/lưu/lịch/sử"   # mặc định ~/apiscan-ui
```

Biến môi trường `APISCAN_HOME` và `APISCAN_DATA_DIR` có cùng tác dụng và được ưu tiên hơn.

### Dùng trong CI

```bash
apiscan scan app-release.apk -o out/ --config apiscan.yml --fail-on high
```

`--fail-on <mức>` (có ở `scan` và `batch`) trả mã thoát 3 khi còn cảnh báo hiển thị có độ tin cậy từ mức đó trở lên.
Phép kiểm tính sau khi tắt luật, bỏ qua theo cấu hình và lọc `--min-confidence`, nên cảnh báo đã xác nhận là báo nhầm
(ghi trong `apiscan.yml`, ví dụ sinh bằng `baseline`) không làm hỏng bản build.

`report.sarif` theo chuẩn SARIF 2.1.0, đọc được bởi GitHub Code Scanning và các IDE. Mỗi kết quả có mức `error` /
`warning` / `note` theo mức nghiêm trọng, độ tin cậy trong `properties.confidence`, dấu vân tay ổn định trong
`partialFingerprints`. Cảnh báo bị bỏ qua theo cấu hình vẫn có mặt, kèm `suppressions` ghi lý do. Đường dẫn tương đối với
mã dịch ngược của JADX hoặc thư mục apktool (`SRCROOT`), nên chỉ trùng với mã nguồn gốc khi cấu trúc package giống nhau.

Ví dụ GitHub Actions (đã cài apktool, JADX và apiscan trên runner):

```yaml
- run: apiscan scan app/build/outputs/apk/release/app-release.apk -o apiscan-out --config apiscan.yml --fail-on high
- uses: github/codeql-action/upload-sarif@v3
  if: always()
  with:
    sarif_file: apiscan-out/report.sarif
```

### Mã thoát

| Mã | Ý nghĩa |
|---|---|
| 0 | Chạy xong; không dùng `--fail-on`, hoặc không còn cảnh báo vượt ngưỡng |
| 1 | `batch`: có ít nhất một APK lỗi (ưu tiên hơn mã 3) |
| 2 | Lỗi đầu vào: không thấy tệp, thiếu apktool/JADX, tệp cấu hình sai |
| 3 | `--fail-on`: còn cảnh báo hiển thị có độ tin cậy từ ngưỡng trở lên |

## Đọc báo cáo

| Trường | Ý nghĩa |
|---|---|
| Mức nghiêm trọng | Hậu quả nếu cảnh báo đúng |
| Độ tin cậy | Khả năng cảnh báo đúng. **high**: bằng chứng trực tiếp. **medium**: dấu hiệu mạnh, nhưng mã có thể có kiểm tra mà phân tích tĩnh không thấy. **low**: bề mặt rủi ro, tự nó chưa phải lỗ hổng |
| Vị trí, bằng chứng | Tệp:dòng trong mã dịch ngược hoặc Manifest, và đoạn khớp luật |
| Bề mặt tiếp nhận intent | Thành phần exported có lý do chính đáng (LAUNCHER, intent hệ thống, giao thức với ứng dụng khác). Không tính là lỗ hổng, nhưng là nơi cần rà cách xử lý dữ liệu đầu vào |
| Endpoint, yêu cầu HTTP | URL và đường dẫn API trong mã có gọi mạng, kèm phương thức và tên tham số khi trích được |

Thứ tự rà soát đề xuất: high trước, medium sau; low chỉ xem khi cần độ phủ đầy đủ.

## Bộ luật

| Nhóm OWASP Mobile 2024 | Luật |
|---|---|
| M1 – Improper Credential Usage | CRY-KEYLIT, CRY-KEYHARD, KEY-SERVICE |
| M4 – Insufficient Input/Output Validation | WEB-JS, WEB-IFACE |
| M5 – Insecure Communication | NET-CLEAR, NET-NSC, NET-TRUST, NET-SDK, NET-HTTP |
| M8 – Security Misconfiguration | CFG-DEBUG, CFG-BACKUP, CFG-EXPORT, API-HIDDEN |
| M9 – Insecure Data Storage | STO-EXT, STO-PREF-WORLD, LOG-SENS |
| M10 – Insufficient Cryptography | CRY-WEAK, CRY-IV0, CRY-HASH |

Mô tả từng luật, các kỹ thuật giảm báo nhầm và quy tắc chấm độ tin cậy: luận văn, Chương 3, mục 3.2.
`--export-rules v2` bật hai thay đổi thử nghiệm cho CFG-EXPORT; `v3` như v2 nhưng không coi action thuộc namespace thư viện là tuỳ biến. Holdout đợt 10 + 11: hai thay đổi của v2 bị bỏ (0/8 cảnh báo bị tác động là TP), v3 chưa kết luận; mặc định là v1.

## Giới hạn

- Precision trên ứng dụng chưa dùng để chỉnh luật dao động 2,8–40% tuỳ ứng dụng: cảnh báo là gợi ý cho người rà soát,
  không phải kết luận.
- Luồng dữ liệu chỉ được theo dõi trong một tệp; mã bị R8 đổi tên hoặc dời vào package mặc định có thể bị bỏ sót.
- Phạm vi mã tự suy loại các thư viện đã biết (gồm SDK quảng cáo/đo lường phổ biến); thư viện lạ khai báo từ 2 thành phần
  trong Manifest vẫn có thể bị coi là mã app — khi đó chỉ định phạm vi bằng `--app-pkg`.
- Không thấy lỗi phía máy chủ và lỗi "vắng mặt cơ chế", ví dụ thiếu certificate pinning.

## Kiểm thử

```bash
python3 -m unittest discover -s 04_code/tests -v
```
