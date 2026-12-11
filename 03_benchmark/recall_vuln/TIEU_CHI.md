# Recall trên ứng dụng có lỗ hổng cố ý và bộ chuẩn Ghera — tiêu chí ghi TRƯỚC khi quét (2026-12-11)

## Mục đích
Recall ở Chương 3 (RQ1) chỉ đo trên 6 lỗ hổng tĩnh của InsecureBankv2, mà app này đã được dùng làm ràng buộc khi thiết kế
luật. Thực nghiệm này đo recall trên các ứng dụng **chưa từng dùng để chỉnh luật**, với đáp án do tác giả của chính các ứng
dụng công bố:
- **A.** AndroGoat 2.0.1 (33 mục, README ở tag `v2.0.1`) và OVAA 1.0.0 (18 mục, README ở tag `1.0.0`).
- **B.** Ghera (Mitra & Ranganath [18]), snapshot `ea1dbe2` (2019-11-19): 60 benchmark có APK bản lỗi (Benign), 59 có bản
  đã sửa (Secure). Bộ chuẩn mà Ranganath & Mitra [19] dùng (khi đó 42 benchmark).

InjuredAndroid 1.0.12 đã tải nhưng **loại**: README là thử thách CTF, không có danh sách lỗ hổng để làm đáp án.
DIVA **không dùng**: không có APK phát hành trên GitHub chính thức.

## Phiên bản công cụ (đóng băng)
`04_code/scripts/static_scan.py` commit cuối `6ab9c4b` (2026-12-05), SHA-256 bắt đầu `09886a15dbd012d2`; `apiscan.py`
`faf2ab2ca9d3c181`. Lệnh: `apiscan scan <apk>` cấu hình mặc định, bộ luật v1, mọi tầng tin cậy, phạm vi mã tự suy.
Không sửa luật trong suốt thực nghiệm.

## Đáp án
`dap_an.json`. Mỗi mục được xếp **chỉ dựa trên mô tả công khai** của lỗ hổng và định nghĩa 20 luật (Bảng 3.1), trước khi
nhìn mã của APK:
- `co_che`: luật mà nếu cảnh báo đúng chỗ thì mô tả đúng cơ chế lỗ hổng.
- `dieu_kien`: luật chỉ nêu điều kiện tiếp cận (ví dụ thành phần exported) hoặc `be-mat` (thành phần nằm trong mục bề mặt
  tiếp nhận intent).
- Mục không có luật nào là **ngoài phạm vi**: phân tích tĩnh dựa trên dấu hiệu của apiscan không có luật cho cơ chế đó
  (ví dụ SQL injection, TrustManager tự viết, cài đặt WebView ngoài JavaScript, lỗi logic ICC).

## Cách chấm
Ba mức cho mỗi mục:
1. **Đúng cơ chế**: có cảnh báo (mọi tầng) của một luật trong `co_che`, đúng vị trí.
2. **Chỉ đúng điều kiện / thành phần**: không đạt mức 1, nhưng có cảnh báo của luật trong `dieu_kien`, hoặc thành phần của
   mục nằm trong bề mặt tiếp nhận, đúng vị trí.
3. **Bỏ sót**.

Vị trí: mục cấp Manifest/NSC chấm tự động theo luật. Mục cấp mã (`lop`): cảnh báo phải nằm ở lớp/tệp ứng với bài tập hoặc
thành phần mà README nêu; mỗi lần chấm tay được ghi kèm `tệp:dòng` và đoạn bằng chứng trong `KET_QUA.md`. Ghera: mỗi app
Benign chỉ chứa một lỗ hổng nên cảnh báo của luật `co_che` ở bất kỳ đâu trong phạm vi app đều tính.

Báo cáo:
- Recall trên **mục trong phạm vi** (có `co_che`) — đại lượng chính; kèm số ở ngưỡng ≥ medium.
- Tỉ lệ mục được chỉ ra ở mức 1 hoặc 2 trên **toàn bộ** danh sách — để thấy phần nằm ngoài khả năng của công cụ.
- Ghera thêm: với mỗi benchmark trong phạm vi, cảnh báo cùng luật **có còn trên bản Secure** không (không phân biệt được bản
  đã sửa = một báo nhầm).

## Tiêu chí kết luận (ghi trước)
- Recall mục trong phạm vi ≥ 80% → luật dựa trên dấu hiệu khái quát được sang ứng dụng chưa dùng để chỉnh luật.
- 50–80% → khái quát một phần; < 50% → kết quả 6/6 trên InsecureBankv2 không khái quát được.
- Mọi sai lệch so với tệp này được ghi riêng trong `KET_QUA.md`, không sửa tệp này sau khi quét.
