# Holdout đợt 11 — tiêu chí ghi trước khi quét (2026-11-11)

Mục đích: đo trên ứng dụng mới hướng sửa thay đổi (2) của v2 rút ra từ holdout đợt 10
(`../m3_holdout10/KET_QUA.md`, mục 4): không coi action thuộc namespace của thư viện là action tuỳ biến. Đồng thời
thu thêm dữ liệu cho thay đổi (1) và (2) của v2, vì đợt 10 chưa đủ 3 cảnh báo bị tác động. Tệp này được commit
**trước khi** tải APK.

## Luật đóng băng

Commit `f660870`. Ba bộ luật chạy trên cùng APK, cùng phạm vi tự suy:

- **v1** (mặc định, bộ luật của Chương 3): `apiscan.py scan <apk>`
- **v2** (holdout 10, không đổi): `--export-rules v2`
- **v3**: `--export-rules v3` = v2, trừ một điểm: ở thay đổi (2), service chỉ thành cảnh báo khi có ít nhất một action
  tuỳ biến **không** bắt đầu bằng `androidx.`, `org.unifiedpush.`, `com.google.android.gms.`, `com.google.firebase.`.
  Thay đổi (1) giữ nguyên như v2.

Danh sách namespace chốt trước: hai namespace đầu xuất hiện trong 10 cảnh báo thư viện của đợt 10; hai namespace Google
thêm vì là SDK phổ biến nhất có giao thức intent cho service, **chưa có cảnh báo nào trên dữ liệu cũ dùng hai namespace
này**. Không sửa luật, điểm tin cậy hay phạm vi trong đợt này cho tới khi gán nhãn xong.

## Ứng dụng

Sáu ứng dụng (đợt 10 có bốn ứng dụng nhưng chỉ ra 2 cảnh báo bị tác động). Tiêu chí chọn, chưa mở APK hay Manifest:
- miền chức năng (theo danh mục F-Droid) chưa có trong 23 ứng dụng của tập phát triển + holdout 1–10 và 5 ứng dụng
  của phép đo recall;
- ưu tiên ứng dụng mà **mô tả công khai** nói có tích hợp với ứng dụng hoặc thiết bị khác (API cho ứng dụng khác, điều
  khiển từ xa, phát media, plugin), vì thay đổi chỉ tác động tới service exported;
- ứng dụng phổ biến trên F-Droid, bản mới nhất trong chỉ mục `index-v2.json` (tải 2026-11-11, last-modified
  2026-11-09); ứng dụng nhiều bản theo ABI lấy bản có `arm64-v8a`.

| Ứng dụng | Miền (danh mục F-Droid) | Phiên bản | Tệp | SHA-256 theo chỉ mục F-Droid |
|---|---|---|---|---|
| KDE Connect | File Transfer, Remote Controller | 1.37.2 | `org.kde.kdeconnect_tp_13702.apk` | `277b31e8e4ffa50e1f7d157bcefe5f41d7050675a2d554b81a6a47e97d2d3aab` |
| OpenKeychain | Security, Text Encryption | 6.0.4 | `org.sufficientlysecure.keychain_60400.apk` | `f88374b9113aa9ddba865258bd989eb3ac2ca1577d92e59d6e84228e080674ce` |
| VLC | Cast, Local Media Player | 3.7.2 (arm64) | `org.videolan.vlc_13070206.apk` | `e748c3e0bb9ec447f3e49f71d5c73e0b48c2c0309faa7fb79806d3afb5601b66` |
| Tasks.org | Task | 15.12 | `org.tasks_151202.apk` | `ed972cc1cec3456a11992435a3fcf132d1311f1e8dfd27758265122fbc206ce0` |
| Binary Eye | Multimedia (quét mã vạch) | 1.75.7 | `de.markusfisch.android.binaryeye_182.apk` | `6dd3737392fe2df47caa70a4df735fc7ea37c00e4fc328b7980aea428268cd3f` |
| MuPDF viewer | đọc tài liệu | 1.28.5a | `com.artifex.mupdf.viewer.app_270.apk` | `18c1f0b47d89870ddbf3b93d4f4d444e479c686377c696ef54dbe0e73a7b0a0e` |

## Đo gì

- Gán nhãn **hợp nhất** mọi cảnh báo của v1, v2 và v3 (cùng định nghĩa TP/FP/borderline, cùng quy ước với các đợt trước).
- Chỉ số chính: precision của v1, v2, v3 trên 6 ứng dụng — mọi cảnh báo, ≥ medium, và chặt (borderline → FP).
- Chỉ số riêng:
  - (1) số cảnh báo đổi tầng low → medium, bao nhiêu TP;
  - (2) số cảnh báo service mới của v2, bao nhiêu TP;
  - (3) trong số cảnh báo của (2): bao nhiêu bị v3 bỏ, bao nhiêu TP bị v3 bỏ.
- Kết luận cho mỗi thay đổi (1), (2) của v2 — gộp đợt 10 và đợt 11 (cùng luật đóng băng cho hai thay đổi này):
  - **Giữ** nếu nhóm cảnh báo bị tác động có precision không thấp hơn precision ≥ medium của v1 trên cùng các đợt.
  - **Bỏ** nếu thấp hơn.
  - **Chưa kết luận được** nếu nhóm bị tác động có ít hơn 3 cảnh báo.
- Kết luận cho v3 (chỉ dùng đợt 11, vì namespace được chọn sau khi xem đợt 10):
  - **v3 tốt hơn v2** nếu v3 bỏ ≥ 3 cảnh báo của (2) và không bỏ TP nào;
  - **v3 không tốt hơn** nếu v3 bỏ ít nhất một TP;
  - **Chưa kết luận được** nếu v3 bỏ ít hơn 3 cảnh báo.
- Số liệu tham khảo (không phải holdout): v3 trên 19 ứng dụng cũ và 10 lỗ hổng đã công bố — chạy sau khi chấm holdout.
