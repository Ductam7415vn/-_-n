# Danh sách bài đọc để mở rộng mục 1.5 (2026-12-11)

Thông tin xuất bản (tác giả, nơi đăng, năm, trang, DOI) đã kiểm qua Crossref. Cột "Vì sao liên quan" là định hướng để
đọc, viết theo hiểu biết chung về bài — **chưa đối chiếu với toàn văn**. Đọc ít nhất abstract và phần đánh giá của từng bài
trước khi trích; khi viết vào luận văn, chỉ khẳng định điều chính bạn đã đọc thấy trong bài.

## Nhóm A — Dẫn đường từ phân tích tĩnh sang tầng API (liên quan khoảng trống 2)

| Bài | Xuất bản | Vì sao liên quan |
|---|---|---|
| Mendoza, A., Gu, G. *Mobile Application Web API Reconnaissance: Web-to-Mobile Inconsistencies & Vulnerabilities* (WARDroid) | IEEE S&P 2018, pp. 756–769, DOI 10.1109/SP.2018.00039 | Dùng phân tích tĩnh app Android để tìm lời gọi web API rồi kiểm phía máy chủ — gần nhất với ý tưởng `apiscan dynamic`. Cần nêu apiscan khác ở đâu |
| Choi, H. và cộng sự. *Extractocol* | ACM SIGCOMM 2015, pp. 593–594 (bản 2 trang theo Crossref), DOI 10.1145/2785956.2790003 | Tái dựng yêu cầu/phản hồi HTTP từ mã app — gần với `request_extract.py`. Kiểm xem có bản đầy đủ ở nơi khác không |
| Zuo, C., Zhao, Q., Lin, Z. *AUTHSCOPE: Towards Automatic Discovery of Vulnerable Authorizations in Online Services* | ACM CCS 2017, pp. 799–813, DOI 10.1145/3133956.3134089 | Tự động tìm lỗi phân quyền ở dịch vụ phía sau app — đúng nhóm lỗi API1 mà ZAP không tự tìm được (mục 3.7) |
| Zuo, C., Lin, Z., Zhang, Y. *Why Does Your Data Leak? Uncovering the Data Leakage in Cloud from Mobile Apps* (LeakScope) | IEEE S&P 2019, pp. 1296–1310, DOI 10.1109/SP.2019.00009 | Phân tích tĩnh app để tìm khoá/cấu hình dịch vụ đám mây bị lộ — liên quan luật KEY-SERVICE, CRY-KEYLIT |

## Nhóm B — Báo nhầm và việc dùng công cụ phân tích tĩnh (liên quan khoảng trống 1, 3)

| Bài | Xuất bản | Vì sao liên quan |
|---|---|---|
| Johnson, B., Song, Y., Murphy-Hill, E., Bowdidge, R. *Why don't software developers use static analysis tools to find bugs?* | ICSE 2013, pp. 672–681, DOI 10.1109/ICSE.2013.6606613 | Nghiên cứu phỏng vấn về lý do lập trình viên bỏ công cụ tĩnh; báo nhầm là một lý do — cơ sở cho động lực "precision trên app thật" |
| Christakis, M., Bird, C. *What developers want and need from program analysis: an empirical study* | ASE 2016, pp. 332–343, DOI 10.1145/2970276.2970347 | Khảo sát mong muốn của lập trình viên với công cụ phân tích, gồm mức báo nhầm chấp nhận được — có thể dùng làm mốc cho mục tiêu precision |

## Nhóm C — Phân tích tĩnh Android theo luồng dữ liệu (liên quan hạn chế "luồng dữ liệu chỉ trong một tệp")

| Bài | Xuất bản | Vì sao liên quan |
|---|---|---|
| Arzt, S. và cộng sự. *FlowDroid* | PLDI 2014 (ACM SIGPLAN Notices), pp. 259–269, DOI 10.1145/2666356.2594299 | Phân tích taint toàn ứng dụng, có mô hình vòng đời Android — đối chiếu với phân tích luồng trong một tệp của CRY-KEYHARD |
| Li, L. và cộng sự. *IccTA: Detecting Inter-Component Privacy Leaks in Android Apps* | ICSE 2015, pp. 280–291, DOI 10.1109/ICSE.2015.48 | Phân tích luồng qua intent giữa các thành phần — liên quan nhóm lỗi logic ở bề mặt tiếp nhận intent (mục 3.6) |

## Gợi ý cách viết vào luận văn (sau khi đã đọc)

- Khoảng trống 2 hiện viết "trong bảy công cụ đã khảo sát, kết quả phân tích tĩnh chưa được dùng để dẫn đường" — đúng
  nhưng hẹp. Sau khi đọc nhóm A, thêm 2–3 câu: các nghiên cứu này đã làm gì, và apiscan khác ở điểm nào (ví dụ: gói vào
  một công cụ dùng được cùng bước quét tĩnh, có cổng an toàn chỉ quét máy chủ được phép, đánh giá precision trên app thật).
- Khoảng trống 1: dùng nhóm B để dẫn chứng rằng báo nhầm là rào cản thực tế, thay cho câu khẳng định chưa có nguồn.
- Thêm các bài vào Bảng 1.5 với cột "Hạn chế so với đồ án" do chính bạn viết.
