# Danh sách lỗ hổng API Android cần test

## OWASP Mobile Top 10 (2024)

| Mã | Tên | Mô tả ngắn | Cách phát hiện |
|----|-----|-----------|----------------|
| M1 | Improper Credential Usage | Hardcoded credentials, insecure credential storage | Static: tìm trong code/resources |
| M2 | Inadequate Supply Chain Security | Thư viện third-party có lỗ hổng | Static: dependency scan |
| M3 | Insecure Authentication/Authorization | Thiếu xác thực, token yếu, session không hết hạn | Dynamic: intercept API calls |
| M4 | Insufficient Input/Output Validation | SQL injection, XSS qua API | Dynamic: fuzzing API endpoints |
| M5 | Insecure Communication | Cleartext HTTP, thiếu certificate pinning, TLS cũ | Dynamic: proxy + MitM |
| M6 | Inadequate Privacy Controls | Lộ PII, log sensitive data | Static + Dynamic |
| M7 | Insufficient Binary Protections | Không obfuscate, dễ reverse engineering | Static: phân tích APK |
| M8 | Security Misconfiguration | Debug mode bật, backup enabled, permissive CORS | Static + Dynamic |
| M9 | Insecure Data Storage | Lưu secret/token trong SharedPreferences, SQLite không mã hóa | Static + Dynamic |
| M10 | Insufficient Cryptography | Dùng MD5/SHA1, IV cố định, key yếu | Static: phân tích code crypto |

## OWASP API Security Top 10 (2023)

| Mã | Tên | Mô tả | Cách phát hiện |
|----|-----|-------|----------------|
| API1 | Broken Object Level Authorization (BOLA/IDOR) | Truy cập object của user khác bằng cách thay ID | Dynamic: thay ID trong request |
| API2 | Broken Authentication | Token không hết hạn, brute-force không bị chặn | Dynamic: test auth flows |
| API3 | Broken Object Property Level Authorization | Trả về field nhạy cảm thừa (mass assignment) | Dynamic: xem response |
| API4 | Unrestricted Resource Consumption | Không rate limit, có thể DoS | Dynamic: gửi request hàng loạt |
| API5 | Broken Function Level Authorization | User thường gọi được admin endpoint | Dynamic: test với role thấp |
| API6 | Unrestricted Access to Sensitive Business Flows | Abuse workflow (spam, fake order) | Dynamic: test business logic |
| API7 | Server Side Request Forgery (SSRF) | Gọi internal services qua API | Dynamic: inject URL |
| API8 | Security Misconfiguration | CORS *, missing security headers, debug endpoints | Dynamic: check headers/response |
| API9 | Improper Inventory Management | Endpoint cũ/deprecated không xóa | Static + Dynamic: crawl API |
| API10 | Unsafe Consumption of APIs | Tin tưởng response từ 3rd party API | Static: review code |

## Phân loại theo độ ưu tiên cho đồ án

### Ưu tiên CAO (phải test)
- M5 / M3 → Insecure Communication + SSL pinning
- M1 → Hardcoded credentials/API keys
- API1 → BOLA/IDOR
- API2 → Broken Authentication
- API8 → Security Misconfiguration

### Ưu tiên TRUNG BÌNH (nên test nếu có thời gian)
- M9 → Insecure Data Storage
- API4 → Rate limiting
- API5 → Broken Function Level Authorization
- API3 → Excessive Data Exposure

### Ưu tiên THẤP (tham khảo)
- M7 → Binary protection (ít liên quan API)
- API6 → Business logic
- API7 → SSRF
