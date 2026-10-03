# Cấu trúc luận văn gợi ý

## Tiêu đề: Nghiên cứu công cụ tự động phát hiện lỗ hổng bảo mật API của ứng dụng Android

---

## Chương 1: Giới thiệu (~10 trang)

1.1 Đặt vấn đề
- Tầm quan trọng của bảo mật API trong ứng dụng Android
- Thống kê về lỗ hổng bảo mật Android hiện tại
- Hạn chế của kiểm tra thủ công

1.2 Mục tiêu nghiên cứu
- Khảo sát và đánh giá các công cụ tự động phát hiện lỗ hổng API Android
- Xác định điểm mạnh/yếu của từng công cụ
- Đề xuất quy trình kiểm tra phù hợp

1.3 Phạm vi nghiên cứu
- Loại lỗ hổng được xem xét (OWASP Mobile Top 10, API Security Top 10)
- Công cụ được đánh giá
- Môi trường thử nghiệm

1.4 Phương pháp nghiên cứu
- Nghiên cứu tài liệu
- Thực nghiệm benchmark
- Phân tích so sánh

1.5 Cấu trúc luận văn

---

## Chương 2: Cơ sở lý thuyết (~20 trang)

2.1 Tổng quan bảo mật API trong ứng dụng Android
- Kiến trúc giao tiếp API của Android app
- REST API và các vấn đề bảo mật đặc thù
- SSL/TLS và Certificate Pinning

2.2 Các lỗ hổng bảo mật API phổ biến
- OWASP Mobile Top 10 (2024) — mô tả chi tiết từng mục
- OWASP API Security Top 10 (2023) — các mục liên quan API
- Phân tích mức độ nguy hiểm và ảnh hưởng

2.3 Các phương pháp kiểm tra bảo mật
- Static Analysis: khái niệm, ưu nhược điểm
- Dynamic Analysis: khái niệm, ưu nhược điểm
- Hybrid approach

2.4 Công trình nghiên cứu liên quan
- Các nghiên cứu về Android security testing tools
- So sánh với công trình này

---

## Chương 3: Công cụ và môi trường thử nghiệm (~15 trang)

3.1 Tổng quan các công cụ được nghiên cứu
- MobSF: giới thiệu, tính năng, kiến trúc
- Burp Suite: giới thiệu, tính năng
- OWASP ZAP: giới thiệu, tính năng
- Frida / objection: giới thiệu, tính năng
- JADX / apktool: giới thiệu, tính năng

3.2 Môi trường thử nghiệm
- Cấu hình máy host
- Android Emulator setup (AVD / Genymotion)
- Ứng dụng đích (target app): mô tả InsecureBankv2 / Damn Vulnerable Bank
  - Danh sách lỗ hổng đã biết trong target app
  - Lý do chọn app này

3.3 Thiết kế test case
- Ma trận test (tool × lỗ hổng)
- Quy trình thực hiện mỗi test case

---

## Chương 4: Thực nghiệm và kết quả (~25 trang)

4.1 Kết quả kiểm thử từng công cụ
- MobSF: kết quả, ảnh chụp màn hình, nhận xét
- Burp Suite: kết quả, ảnh chụp màn hình, nhận xét
- OWASP ZAP: kết quả, ảnh chụp màn hình, nhận xét
- Frida/objection: kết quả, ảnh chụp màn hình, nhận xét
- JADX/apktool: kết quả, ảnh chụp màn hình, nhận xét

4.2 Phân tích kết quả
- Bảng so sánh Detection Rate theo từng loại lỗ hổng
- Bảng so sánh False Positive Rate
- Biểu đồ radar/heatmap tổng hợp

4.3 Đánh giá theo tiêu chí benchmark
- Bảng tổng hợp 7 tiêu chí cho tất cả tool
- Nhận xét về từng tiêu chí

---

## Chương 5: Thảo luận và đề xuất (~10 trang)

5.1 Phân tích điểm mạnh/yếu của từng công cụ

5.2 Đề xuất quy trình kiểm tra tổng hợp
- Kết hợp tool nào cho kết quả tốt nhất?
- Quy trình đề xuất (flowchart)

5.3 Hạn chế của nghiên cứu

5.4 Hướng phát triển tiếp theo

---

## Chương 6: Kết luận (~5 trang)

6.1 Tóm tắt kết quả đạt được

6.2 Đóng góp của đồ án

6.3 Kết luận

---

## Tài liệu tham khảo

## Phụ lục
- A: Hướng dẫn cài đặt môi trường lab
- B: Script automation (nếu có)
- C: Kết quả test chi tiết (raw data)
- D: Danh sách lỗ hổng target app
