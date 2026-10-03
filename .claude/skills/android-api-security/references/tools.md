# Công cụ phân tích bảo mật API Android

## 1. MobSF (Mobile Security Framework)

**Loại**: Static Analysis + Dynamic Analysis  
**License**: Apache 2.0 (miễn phí)  
**Link**: https://github.com/MobSF/Mobile-Security-Framework-MobSF

### Cài đặt
```bash
# Docker (khuyến nghị)
docker pull opensecurity/mobile-security-framework-mobsf
docker run -it --rm -p 8000:8000 opensecurity/mobile-security-framework-mobsf:latest

# Hoặc pip
pip3 install mobsf
mobsf
```

### Khả năng phát hiện (Static)
- Hardcoded secrets, API keys, passwords
- Insecure permissions trong AndroidManifest.xml
- Weak crypto (MD5, SHA1)
- Insecure data storage patterns
- Cleartext traffic (network_security_config)
- Exported components nguy hiểm

### Khả năng phát hiện (Dynamic)
- SSL/TLS issues (cần AVD hoặc thiết bị thật)
- Network traffic analysis
- Runtime behavior

### Hạn chế
- Dynamic analysis cần setup Android emulator thêm
- Có thể có false positive cao với static analysis
- Không tốt bằng Burp cho manual API testing

---

## 2. Burp Suite

**Loại**: Dynamic Analysis (HTTP Proxy)  
**License**: Community (miễn phí, hạn chế) / Professional ($449/năm)  
**Link**: https://portswigger.net/burp

### Setup để intercept Android traffic
```
1. Burp Suite → Proxy → Options → Add listener (port 8080, all interfaces)
2. Android emulator → WiFi Settings → Proxy → Manual → 10.0.2.2:8080
3. Cài Burp CA cert: http://burp → Download cert
4. Android: Settings → Security → Install cert → burp.der
5. Với Android 7+: cần thêm network_security_config.xml vào target app
```

### Khả năng phát hiện
- BOLA/IDOR (intercept + modify object IDs)
- Broken Authentication (test token expiry, brute force)
- Security Misconfiguration (CORS headers, response headers)
- Business logic bugs
- Rate limiting issues

### Extensions hữu ích
- `AuthMatrix` — test authorization matrix
- `Autorize` — auto-detect IDOR
- `Logger++` — advanced logging
- `JWT Editor` — test JWT vulnerabilities

### Hạn chế
- Thủ công nhiều
- Community bị giới hạn scanner
- Cần bypass SSL pinning riêng

---

## 3. OWASP ZAP (Zed Attack Proxy)

**Loại**: Dynamic Analysis (HTTP Proxy)  
**License**: Apache 2.0 (miễn phí)  
**Link**: https://www.zaproxy.org/

### Setup
```bash
# Docker
docker pull ghcr.io/zaproxy/zaproxy:stable
docker run -u zap -p 8080:8080 ghcr.io/zaproxy/zaproxy:stable zap.sh -daemon -host 0.0.0.0 -port 8080

# Desktop
# Download từ zaproxy.org
```

### Khả năng phát hiện (automated)
- Active scanning: SQL injection, XSS qua API
- Passive scanning: Missing security headers, information disclosure
- Spider / crawler API endpoints

### Automation (tốt hơn Burp cho CI/CD)
```python
from zapv2 import ZAPv2
zap = ZAPv2(apikey='your-api-key', proxies={'http': 'http://localhost:8080'})
zap.spider.scan(target='http://your-api-server')
```

### Hạn chế
- UX kém hơn Burp
- False positive nhiều
- Cần manual review kết quả

---

## 4. Frida

**Loại**: Dynamic Instrumentation  
**License**: wxWindows Library License (miễn phí)  
**Link**: https://frida.re/

### Cài đặt
```bash
pip install frida-tools
# Cài frida-server trên emulator/thiết bị Android
adb push frida-server /data/local/tmp/
adb shell chmod 755 /data/local/tmp/frida-server
adb shell /data/local/tmp/frida-server &
```

### Bypass SSL Pinning (use case chính)
```javascript
// ssl_bypass.js
Java.perform(function() {
    var TrustManager = Java.use('javax.net.ssl.X509TrustManager');
    // ... bypass implementation
});
```
```bash
frida -U -f com.target.app -l ssl_bypass.js --no-pause
```

### Khả năng
- Bypass SSL certificate pinning
- Hook Android APIs ở runtime
- Dump memory, intercept method calls
- Đọc được API requests/responses sau khi bypass SSL

### Hạn chế
- Yêu cầu kỹ năng JavaScript + Android internals
- Cần rooted device hoặc custom setup
- Mỗi app bypass khác nhau

---

## 5. objection (Frida-based)

**Loại**: Dynamic (wrapper của Frida)  
**License**: MIT  
**Link**: https://github.com/sensepost/objection

### Cài đặt
```bash
pip3 install objection
```

### Dùng nhanh
```bash
# Explore app
objection -g com.target.app explore

# Bypass SSL pinning
android sslpinning disable

# List activities, services
android hooking list activities

# Dump keystore
android keystore list
```

### Ưu điểm so với Frida raw
- Không cần viết script
- CLI interactive
- Nhiều lệnh built-in

---

## 6. JADX / apktool

**Loại**: Static Analysis (Reverse Engineering)  
**License**: Apache 2.0 / MIT (miễn phí)

### apktool
```bash
# Decompile APK
apktool d target.apk -o target_decompiled/

# Tìm hardcoded secrets
grep -r "api_key\|password\|secret\|token" target_decompiled/
grep -r "http://" target_decompiled/   # cleartext URLs
```

### JADX (decompile sang Java)
```bash
jadx -d output/ target.apk
# Hoặc dùng GUI: jadx-gui target.apk
```

### Tìm nhanh secrets với regex
```bash
# API keys patterns
grep -rE "(api[_-]?key|secret[_-]?key|private[_-]?key)\s*[=:]\s*['\"][^'\"]{10,}" .

# JWT tokens
grep -rE "eyJ[A-Za-z0-9_-]*\." .

# AWS keys
grep -rE "AKIA[0-9A-Z]{16}" .
```

---

## So sánh tổng quan

| Tiêu chí | MobSF | Burp Suite | OWASP ZAP | Frida | objection | JADX/apktool |
|----------|-------|-----------|-----------|-------|-----------|--------------|
| Phương pháp | Static+Dynamic | Dynamic | Dynamic | Dynamic | Dynamic | Static |
| Tự động hóa | Cao | Thấp | Trung bình | Thấp | Trung bình | Thấp |
| SSL Pinning Bypass | Có (dynamic) | Cần kết hợp Frida | Cần kết hợp Frida | Có | Có | N/A |
| Hardcoded secrets | Có | Không | Không | Không | Không | Có |
| IDOR/BOLA | Hạn chế | Tốt | Trung bình | Không trực tiếp | Không trực tiếp | Không |
| Dễ sử dụng | ⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐ |
| Chi phí | Free | Free/Paid | Free | Free | Free | Free |
| Output chất lượng | Cao | Cao | Trung bình | Thấp (raw) | Trung bình | Thấp (raw) |
