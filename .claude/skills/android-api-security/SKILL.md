---
name: android-api-security
description: >
  Skill chuyên biệt cho đồ án "Nghiên cứu công cụ tự động phát hiện lỗ hổng bảo mật API của ứng dụng Android".
  Dùng skill này BẤT CỨ KHI NÀO người dùng làm việc liên quan đến đồ án bảo mật Android, bao gồm:
  nghiên cứu lỗ hổng API Android, so sánh tool bảo mật (MobSF, Burp Suite, OWASP ZAP, Frida, drozer, objection),
  viết báo cáo benchmark, phân tích kết quả test, thiết kế test case cho OWASP Mobile Top 10,
  tìm target app dễ bị tấn công, viết script automation, cài đặt môi trường lab,
  viết luận văn, làm slide bảo vệ đồ án, hay bất kỳ câu hỏi nào dạng "tool nào phát hiện được lỗ hổng X",
  "benchmark kết quả thế nào", "viết section X cho luận văn", "cách cài MobSF", "bypass SSL pinning thế nào".
  Trigger ngay cả khi user chỉ nói "đồ án", "bảo mật API", "Android security", "tool phát hiện lỗ hổng".
---

# Android API Security Research Skill

Đây là skill hỗ trợ đồ án **"Nghiên cứu công cụ tự động phát hiện lỗ hổng bảo mật API của ứng dụng Android"**.

## Đọc ngay khi bắt đầu session

Luôn đọc `CLAUDE.md` trong thư mục đồ án (`/Users/ductampro/Desktop/Đồ án/CLAUDE.md`) để nhớ lại:
- Hướng đi, tiến độ hiện tại
- Các quyết định đã được đưa ra
- TODO tiếp theo

**Ngôn ngữ**: trả lời bằng tiếng Việt.

---

## Ngữ cảnh đồ án

**Hướng**: Nghiên cứu & đánh giá công cụ (không build tool mới)
**Mục tiêu chính**: So sánh hiệu quả phát hiện lỗ hổng API trên Android của các tool phổ biến, rút ra kết luận thực tiễn.

### Phạm vi lỗ hổng cần test

> Chuẩn dùng cho đồ án: **OWASP Mobile Top 10 – 2024** và **OWASP API Security Top 10 – 2023**.
> Xem `references/vulnerabilities.md` để có danh sách đầy đủ. Các lỗ hổng ưu tiên cao:

| Mã | Tên (chuẩn 2024/2023) | Độ ưu tiên |
|----|-----|-----------|
| M5 | Insecure Communication (cleartext HTTP, thiếu TLS/SSL pinning) | Cao |
| M3 | Insecure Authentication/Authorization (token yếu, session không hết hạn) | Cao |
| M1 | Improper Credential Usage (hardcoded credentials/API keys trong APK) | Cao |
| API1 | BOLA - Broken Object Level Authorization (IDOR) | Cao |
| API2 | Broken Authentication (weak tokens, no expiry, no brute-force lockout) | Cao |
| API8 | Security Misconfiguration (CORS *, missing security headers) | Cao |
| M9 | Insecure Data Storage (secret/token trong SharedPreferences/SQLite) | Trung bình |
| API5 | Broken Function Level Authorization | Trung bình |
| API4 | Unrestricted Resource Consumption (thiếu rate limit) | Trung bình |
| API3 | Broken Object Property Level Authorization (Excessive Data Exposure) | Trung bình |

> ⚠️ Lưu ý: KHÔNG dùng đánh số OWASP Mobile 2016 (ở bản 2016: M3=Insecure Communication, M4=Insecure Authentication...). Ở bản 2024 nghĩa của các mã đã khác hoàn toàn — luôn đối chiếu `references/vulnerabilities.md`.

### Công cụ được nghiên cứu

Xem `references/tools.md` để có hướng dẫn cài đặt và đặc điểm từng tool.

| Tool | Phương pháp | Điểm mạnh | Hạn chế |
|------|-------------|-----------|---------|
| **MobSF** | Static + Dynamic | Tự động hoàn toàn, báo cáo chi tiết | Dynamic cần AVD thêm setup |
| **Burp Suite** | Dynamic (proxy) | Intercept/modify API, nhiều extension | Thủ công, cần cấu hình proxy |
| **OWASP ZAP** | Dynamic (proxy) | Open source, có API automation | Kém hơn Burp về UX |
| **Frida** | Dynamic (instrumentation) | Bypass SSL pinning, hook runtime | Yêu cầu kỹ năng scripting |
| **objection** | Dynamic (Frida-based) | Dễ dùng hơn Frida raw | Phụ thuộc Frida |
| **JADX / apktool** | Static (decompile) | Xem source, tìm hardcoded secret | Thủ công |
| **drozer** | Dynamic | Android attack framework cũ | Ít maintained |

---

## Tiêu chí benchmark

Khi đánh giá kết quả của mỗi tool, dùng framework này:

```
Tiêu chí 1: Detection Rate
  - Số lỗ hổng phát hiện đúng / tổng số lỗ hổng đã biết
  - Tính riêng cho từng loại lỗ hổng

Tiêu chí 2: False Positive Rate
  - Số cảnh báo sai / tổng cảnh báo
  - Tool báo nhiều nhưng sai = điểm thấp

Tiêu chí 3: Ease of Use (1–5)
  - Cài đặt dễ không? Cần setup nhiều không?
  - Kết quả có actionable không?

Tiêu chí 4: Analysis Speed
  - Thời gian scan một APK trung bình

Tiêu chí 5: Coverage
  - Bao nhiêu loại lỗ hổng trong danh sách mà tool có khả năng phát hiện?

Tiêu chí 6: Output Quality
  - Báo cáo rõ ràng, có đề xuất khắc phục không?

Tiêu chí 7: Cost / License
  - Free / Community / Commercial
```

---

## Target App để test

**Quyết định của đồ án: dùng InsecureBankv2** (đã chốt trong CLAUDE.md — 25+ lỗ hổng documented, nhiều paper tham chiếu, backend Python đơn giản). Các app khác chỉ để tham khảo/đối chứng nếu cần.

| App | Lỗ hổng có sẵn | Link | Vai trò |
|-----|---------------|------|---------|
| **InsecureBankv2** | Auth bypass, cleartext, IDOR, hardcoded key | github.com/dineshshetty/Android-InsecureBankv2 | **Chính** |
| DIVA Android | Hardcoded, insecure storage, logging | github.com/payatu/diva-android | Đối chứng |
| Damn Vulnerable Bank | API vulnerabilities, banking context | github.com/rewanthtammana/Damn-Vulnerable-Bank | Tham khảo (đã cân nhắc, không chọn) |
| Custom app | Kiểm soát hoàn toàn | Tự build với Flask/FastAPI backend | Tuỳ chọn mở rộng |

---

## Workflow đề xuất

### Giai đoạn 1: Nghiên cứu lý thuyết (01_nghien-cuu/)
1. Đọc OWASP Mobile Top 10 (2024) và API Security Top 10 (2023)
2. Thu thập papers về Android API security testing (ưu tiên skill `deep-research`)
3. Xác định final list tool và lỗ hổng sẽ test

### Giai đoạn 2: Dựng môi trường lab (02_cong-cu/)
1. Setup Android emulator: **Android Studio AVD (ARM64, Android 13 / API 33)** — KHÔNG dùng Genymotion (host là Apple Silicon)
2. Cài từng tool theo hướng dẫn trong `references/tools.md`
3. Deploy target app InsecureBankv2 + backend Flask (port 8888), verify lab hoạt động
4. Chi tiết trong `02_cong-cu/lab-setup.md`

### Giai đoạn 3: Benchmark (03_benchmark/)
1. Tạo test case matrix (tool × lỗ hổng) → `03_benchmark/so-sanh-tool/`
2. Chạy từng tool, ghi raw output vào `03_benchmark/ket-qua-test/<tool>/`
3. Tổng hợp vào bảng so sánh

### Giai đoạn 4: Phân tích & viết báo cáo (05_bao-cao/)
1. Phân tích kết quả benchmark
2. Rút ra kết luận, đề xuất
3. Viết luận văn theo cấu trúc trong `references/thesis_structure.md`

### Giai đoạn 5: Slide bảo vệ (06_slide/)
1. Tóm tắt kết quả nghiên cứu
2. Làm slide với `pptx` skill

---

## Hướng dẫn dùng các skill khác

- **Viết luận văn** → `docx` skill + `references/thesis_structure.md`
- **Làm slide** → `pptx` skill
- **Vẽ diagram** (kiến trúc lab, flowchart) → `canvas-design` skill hoặc `mcp__visualize__show_widget`
- **Visualize kết quả benchmark** → `data:create-viz` hoặc `data:build-dashboard`
- **Nghiên cứu tài liệu** → `deep-research` skill

---

## Reference files

- `references/vulnerabilities.md` — Danh sách đầy đủ lỗ hổng API Android (chuẩn 2024/2023)
- `references/tools.md` — Hướng dẫn cài đặt và so sánh từng tool
- `references/thesis_structure.md` — Cấu trúc luận văn gợi ý
