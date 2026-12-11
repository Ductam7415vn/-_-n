# Kết quả đối chứng apiscan v1 với mobsfscan 1.2.0 trên AndroGoat, OVAA, Ghera (2026-12-11)

Tiêu chí và ánh xạ khoá lúc 15:35 (`KHOA_TRUOC_QUET.txt`). Output: `ket_qua_raw/` (121 tệp JSON), chấm: `cham_mobsfscan.py`
→ `ket_qua.txt`. Môi trường: Python 3.12 (uv), mobsfscan 1.2.0, semgrep 1.172.0.

**Sai lệch khi chạy:** lượt đầu gọi mobsfscan không có semgrep trong PATH → mọi output có `errors: semgrep not found` và 0
cảnh báo. Lượt đó bị bỏ; lượt chạy lại (PATH đúng, dừng nếu có lỗi) cho 121/121 tệp không lỗi, 771 s. Ánh xạ không đổi.

| Tập | mobsfscan: trong phạm vi / phát hiện | apiscan v1: trong phạm vi / phát hiện | Ít nhất một công cụ | Cả hai |
|---|---|---|---|---|
| AndroGoat (33) | 8 / 5 | 16 / 10 | 12 | 3 |
| OVAA (18) | 7 / 5 | 3 / 1 | 5 | 1 |
| Ghera (60) | 20 / 13 | 10 / 7 | 19 | 1 |
| **Gộp (111)** | **35 / 23 (65,7%)** | **29 / 18 (62,1%)** | **36 (32,4%)** | **5** |

- Không tính mức INFO, mobsfscan còn 19/35 (`android_logging` và `hardcoded_*` ở mức INFO trong một số trường hợp).
- Bản Secure của Ghera: trong các benchmark mỗi công cụ phát hiện, mobsfscan vẫn cảnh báo cùng luật ở 10/13 bản đã sửa,
  apiscan 1/7 — mobsfscan gần như không phân biệt được bản đã sửa.
- Số cảnh báo: mobsfscan 30 (AndroGoat), 14 (OVAA), 131 (Ghera bản lỗi) cặp luật–tệp; apiscan 18, 10, 166 (46 nếu bỏ
  CFG-DEBUG và NET-SDK — hai cảnh báo có ở mọi app Ghera vì là bản dựng debug với targetSdk cũ).
- Hai công cụ bổ sung nhau: mobsfscan mạnh ở kiểm tra chứng chỉ TLS tự viết (5 benchmark Networking), cài đặt WebView,
  PendingIntent, chuyển hướng intent, SQL injection; apiscan mạnh ở cấu hình Manifest/NSC (mobsfscan không đọc), bộ nhớ ngoài,
  http://, JavaScript interface.

Hạn chế: ánh xạ do cùng một người lập; mobsfscan chỉ là phần quét mã của MobSF, nên các lỗi cấu hình mà MobSF đầy đủ đọc từ
Manifest không được tính cho phía mobsfscan.

Ghi chú: giá trị khoá giả (AWS, OpenAI của AndroGoat) và khoá Google API (DVBA) trong output được che để GitHub push protection không chặn; luật, vị trí, mức không đổi.
