const path = require("path");
const pptxgen = require("pptxgenjs");

const ROOT = path.join(__dirname, "..");
const A = (f) => path.join(__dirname, "assets", f);
const H = (f) => path.join(ROOT, "05_bao-cao", "hinh", f);
const OUT = process.argv[2] || path.join(__dirname, "BaoVe_apiscan_NguyenDucTam.pptx");

const F = "Times New Roman";
const C = { dark: "145DA0", light: "DAE3F3", mid: "9FCDFF", pale: "F3F6FB", pink: "FBE3E3", red: "AE0000", grey: "D3D3D3", head: "3F3F3F", black: "000000", white: "FFFFFF" };

const pres = new pptxgen();
pres.defineLayout({ name: "KMA", width: 20, height: 11.25 });
pres.layout = "KMA";
pres.theme = { headFontFace: F, bodyFontFace: F };
pres.author = "Nguyễn Đức Tâm";
pres.title = "Nghiên cứu công cụ tự động phát hiện lỗ hổng bảo mật API của ứng dụng Android";

const PAGE_NO = { x: 9.4, y: 10.45, w: 1.2, h: 0.6, fontFace: F, fontSize: 28, bold: true, color: C.black, align: "center" };

pres.defineSlideMaster({
  title: "NOI_DUNG",
  background: { color: C.white },
  objects: [
    { image: { x: 1.12, y: 0.07, w: 1.65, h: 1.58, path: A("logo_kma.png") } },
    { line: { x: 2.95, y: 0.92, w: 15.2, h: 0, line: { color: C.grey, width: 3 } } },
  ],
  slideNumber: PAGE_NO,
});

pres.defineSlideMaster({
  title: "TRANG_TRI",
  background: { color: C.white },
  objects: [{ image: { x: -1.2, y: 4.2, w: 4.7, h: 7.03, path: A("tam_giac.png") } }],
  slideNumber: PAGE_NO,
});

function rich(src, base = {}) {
  const lines = src.split("\n");
  const runs = [];
  lines.forEach((line, li) => {
    let bullet = false;
    if (line.startsWith("- ")) { bullet = true; line = line.slice(2); }
    const parts = line.split("**");
    const lineRuns = [];
    parts.forEach((p, k) => { if (p) lineRuns.push({ text: p, options: { bold: k % 2 === 1 ? true : !!base.bold } }); });
    if (!lineRuns.length) lineRuns.push({ text: " ", options: {} });
    if (bullet) Object.assign(lineRuns[0].options, { bullet: { indent: 22 } });
    if (li < lines.length - 1) lineRuns[lineRuns.length - 1].options.breakLine = true;
    runs.push(...lineRuns);
  });
  return runs;
}

function noiDung(chuong, muc) {
  const s = pres.addSlide({ masterName: "NOI_DUNG" });
  s.addText(chuong, { x: 2.95, y: 0.22, w: 16.6, h: 0.66, fontFace: F, fontSize: 32, bold: true, color: C.black, valign: "bottom", margin: 0, isTextBox: true });
  if (muc) s.addText(muc, { x: 2.95, y: 1.0, w: 16.4, h: 0.6, fontFace: F, fontSize: 28, bold: true, color: C.dark, valign: "top", margin: 0, isTextBox: true });
  return s;
}

function the(s, x, y, w, h, fill, text, o = {}) {
  s.addText(rich(text, { bold: o.bold }), {
    shape: pres.ShapeType.roundRect, rectRadius: o.r ?? 0.22, x, y, w, h,
    fill: { color: fill }, line: { color: fill, width: 0.5 },
    fontFace: F, fontSize: o.fs || 22, color: o.color || C.black, bold: !!o.bold,
    align: o.align || "left", valign: o.valign || "middle", margin: o.m ?? [14, 18, 14, 18],
    paraSpaceAfter: o.gap ?? 6, objectName: o.name,
  });
}

function nhan(s, x, y, w, h, text, o = {}) {
  the(s, x, y, w, h, o.fill || C.light, text, { bold: true, align: "center", fs: o.fs || 25, color: o.color, r: 0.5, m: [4, 8, 4, 8], gap: 0 });
}

function chu(s, x, y, w, h, text, o = {}) {
  s.addText(rich(text, { bold: o.bold }), {
    x, y, w, h, fontFace: F, fontSize: o.fs || 22, color: o.color || C.black, bold: !!o.bold, italic: !!o.italic,
    align: o.align || "left", valign: o.valign || "top", margin: o.m ?? 0, paraSpaceAfter: o.gap ?? 6, isTextBox: true,
  });
}

function so(s, x, y, text, d = 1.2) {
  s.addText(text, { shape: pres.ShapeType.ellipse, x, y, w: d, h: d, fill: { color: C.white }, line: { color: C.mid, width: 2.5 }, fontFace: F, fontSize: 28, color: C.black, align: "center", valign: "middle", margin: 0 });
}

function muiTen(s, x, y, w) {
  s.addShape(pres.ShapeType.line, { x, y, w, h: 0, line: { color: C.dark, width: 2, endArrowType: "triangle" } });
}

function hinh(s, file, x, y, w, h, caption) {
  s.addImage({ path: H(file), x, y, w, h, altText: caption || file });
  if (caption) chu(s, x, y + h + 0.08, w, 0.45, caption, { fs: 20, italic: true, align: "center" });
}

function bang(s, rows, x, y, colW, o = {}) {
  const hl = o.hl ?? -1;
  const data = rows.map((r, ri) => r.map((c, ci) => {
    const head = ri === 0;
    let fill = head ? C.mid : ri % 2 ? C.pale : C.white;
    let color = C.black;
    if (ci === hl) { fill = head ? C.dark : C.light; color = head ? C.white : C.black; }
    return { text: c, options: { fill: { color: fill }, color, bold: head || ci === 0 || ci === hl, align: ci === 0 ? "left" : "center", valign: "middle", fontFace: F, fontSize: o.fs || 21, margin: [4, 10, 4, 10] } };
  }));
  s.addTable(data, { x, y, w: colW.reduce((a, b) => a + b, 0), colW, h: rows.length * (o.rowH || 0.62), rowH: o.rowH || 0.62, border: { type: "solid", color: C.white, pt: 2 } });
}

// 1. Bìa
{
  const s = pres.addSlide();
  s.background = { color: C.white };
  s.addImage({ path: A("tam_giac.png"), x: -0.28, y: 0.31, w: 7.32, h: 10.94 });
  s.addImage({ path: A("logo_kma.png"), x: 18.12, y: 0.07, w: 1.81, h: 1.73 });
  s.addImage({ path: A("chu_kma.png"), x: 13.18, y: 0.51, w: 4.94, h: 0.74 });
  chu(s, 2.3, 1.75, 15.4, 3.6, "ĐỀ TÀI\nNGHIÊN CỨU CÔNG CỤ TỰ ĐỘNG PHÁT HIỆN LỖ HỔNG BẢO MẬT API CỦA ỨNG DỤNG ANDROID", { fs: 40, bold: true, color: C.head, align: "center", valign: "middle", gap: 10 });
  chu(s, 7.6, 6.0, 4.6, 1.8, "Sinh viên thực hiện:\nNgười hướng dẫn:", { fs: 32, bold: true, gap: 18 });
  chu(s, 12.3, 6.0, 7.2, 1.8, "Nguyễn Đức Tâm – AT19A\nThS. Trần Quang Kỳ", { fs: 32, gap: 18 });
}

// 2. Nội dung
{
  const s = pres.addSlide({ masterName: "TRANG_TRI" });
  s.addImage({ path: A("logo_kma.png"), x: 18.28, y: 0.07, w: 1.65, h: 1.58 });
  s.addImage({ path: A("chu_kma.png"), x: 13.56, y: 0.51, w: 4.72, h: 0.71 });
  chu(s, 5.2, 0.7, 6, 0.82, "NỘI DUNG", { fs: 48, bold: true, color: C.red, valign: "middle" });
  const muc = [
    ["ĐẶT VẤN ĐỀ", 2.05, 0.62],
    ["CHƯƠNG 1. TỔNG QUAN VỀ BẢO MẬT API CỦA ỨNG DỤNG ANDROID", 3.07, 1.14],
    ["CHƯƠNG 2. PHÂN TÍCH VÀ THIẾT KẾ CÔNG CỤ APISCAN", 4.61, 1.14],
    ["CHƯƠNG 3. CÀI ĐẶT VÀ ĐÁNH GIÁ CÔNG CỤ APISCAN", 6.15, 1.14],
    ["KẾT LUẬN", 7.69, 0.62],
  ];
  for (const [t, y, h] of muc) {
    s.addShape(pres.ShapeType.triangle, { x: 5.2, y: y + 0.1, w: 0.42, h: 0.38, fill: { color: C.white }, line: { color: "7F7F7F", width: 1.5 } });
    chu(s, 6.3, y, 12.4, h, t, { fs: 30, bold: true });
  }
}

// 3a. Đặt vấn đề – bối cảnh
{
  const s = noiDung("ĐẶT VẤN ĐỀ", "Bối cảnh và tính cấp thiết");
  chu(s, 0.6, 3.6, 3.8, 2.0, "Vì sao cần\ncông cụ mới?", { fs: 32, bold: true, align: "center", valign: "middle" });
  const rows = [
    ["Rủi ro nằm ở lớp giao tiếp API:** ứng dụng Android gọi API của máy chủ; thông tin xác thực lưu và truyền không an toàn, kết nối không mã hoá, thành phần mở cho ứng dụng khác gọi tới không kiểm soát.", 4.6, C.light],
    ["Đã có chuẩn và công cụ:** OWASP Mobile Top 10 (2024), API Security Top 10 (2023) hệ thống hoá lỗ hổng; MobSF, Burp Suite, OWASP ZAP, Frida, JADX, apktool hỗ trợ kiểm tra.", 5.2, C.light],
    ["Nhưng công cụ tĩnh khó dùng trên ứng dụng thật:** thường chỉ được kiểm chứng trên ứng dụng có lỗ hổng cố ý; trên ứng dụng thật sinh nhiều cảnh báo, tỉ lệ đúng thấp, người kiểm thử phải rà soát thủ công.", 4.6, C.mid],
  ];
  rows.forEach(([t, x, f], i) => {
    const y = 1.85 + i * 2.35;
    so(s, x, y + 0.4, `0${i + 1}`);
    the(s, x + 1.55, y, 19.3 - x - 1.55, 2.0, f, "**" + t);
  });
  the(s, 0.9, 8.95, 18.4, 1.2, C.pale, "**Hướng đồ án:** ban đầu so sánh 7 công cụ trên InsecureBankv2 → chuyển sang xây công cụ **apiscan** (giáo viên hướng dẫn đồng ý); phần benchmark giữ lại để chọn kỹ thuật và đối chứng.", { fs: 21 });
}

// 3. Đặt vấn đề
{
  const s = noiDung("ĐẶT VẤN ĐỀ");
  chu(s, 2.95, 1.3, 16.35, 0.6, "Ứng dụng Android gọi API của máy chủ → khoá nhúng cứng, kênh truyền không mã hoá, thành phần exported… làm lộ API và dữ liệu người dùng", { fs: 23, italic: true, color: C.dark, align: "right" });
  nhan(s, 0.9, 2.2, 8.9, 0.95, "Ứng dụng có lỗ hổng cố ý (InsecureBankv2)");
  the(s, 0.9, 3.35, 8.9, 3.95, C.light, "**Bộ luật tĩnh ban đầu:** 24 cảnh báo, 24 cảnh báo đúng\n**Precision:** 100%\n**Nhận xét:** mỗi cảnh báo chỉ đúng một điểm yếu có thật", { gap: 14 });
  nhan(s, 10.4, 2.2, 8.9, 0.95, "Ứng dụng thật (NewPipe 0.29.1)", { fill: C.dark, color: C.white });
  the(s, 10.4, 3.35, 8.9, 3.95, C.mid, "**Cùng bộ luật:** 19 cảnh báo, chỉ 1 cảnh báo đúng\n**Precision:** 5,3%\n**Báo nhầm:** mã nâng cấp http→https, namespace XML, thành phần buộc phải exported, log có chữ “secret”", { gap: 14 });
  the(s, 0.9, 7.6, 8.9, 2.45, C.pink, "**Vấn đề:** công cụ tĩnh bắt được lỗ hổng trên tập chuẩn nhưng báo nhầm quá nhiều trên ứng dụng thật, người kiểm thử không dùng được báo cáo.");
  muiTen(s, 9.9, 8.82, 0.4);
  the(s, 10.4, 7.6, 8.9, 2.45, C.mid, "**Mục tiêu:** xây dựng công cụ **apiscan** – một lệnh từ tệp APK ra báo cáo gắn nhãn OWASP, bản đồ endpoint và điểm tin cậy; đánh giá trung thực trên ứng dụng mới.");
}

// 3b. Đóng góp chính
{
  const s = noiDung("ĐÓNG GÓP CHÍNH");
  const items = [
    ["Công cụ apiscan", "- Một lệnh từ tệp APK ra báo cáo gắn nhãn OWASP, bản đồ endpoint, độ tin cậy cho từng cảnh báo\n- 7 kỹ thuật giảm báo nhầm theo ngữ cảnh\n- Bản đồ endpoint dẫn đường cho OWASP ZAP", C.mid, C.black],
    ["Giao thức đánh giá và dữ liệu", "- 11 đợt holdout, luật đóng băng, tiêu chí ghi trước\n- 695 nhãn có lý do trên InsecureBankv2 và 28 ứng dụng thật\n- Tái lập được để đánh giá công cụ khác", C.mid, C.black],
    ["Kết quả âm được đo cẩn thận", "- Precision tập phát triển (39–63% ở ≥ medium) không phản ánh ứng dụng mới (2,8–40%)\n- Thêm mẫu theo ca bỏ sót không cải thiện trên dữ liệu mới", C.dark, C.white],
  ];
  items.forEach(([h, b, f, c], i) => {
    const x = 0.9 + i * 6.2;
    nhan(s, x, 1.9, 5.85, 0.95, h, { fill: f, color: c, fs: 24 });
    the(s, x, 3.05, 5.85, 4.95, C.light, b, { fs: 21, valign: "top", gap: 12 });
  });
  the(s, 0.9, 8.25, 18.4, 1.8, C.pale, "Ở tầng API, apiscan **dẫn đường, không tự phát hiện**: bản đồ endpoint và tham số tự trích giúp ZAP quét được API; lỗi phân quyền, lỗi nghiệp vụ vẫn kiểm chứng thủ công.");
}

// 4. Chương 1 – bề mặt tấn công
{
  const s = noiDung("CHƯƠNG 1. TỔNG QUAN VỀ BẢO MẬT API CỦA ỨNG DỤNG ANDROID", "1.1. Bề mặt tấn công API của ứng dụng Android theo ba tầng");
  const rows = [
    ["Tầng 1\nỨng dụng trên thiết bị", "APK dịch ngược được → khoá API, khoá mã hoá, thông tin xác thực nhúng cứng, endpoint nội bộ, dữ liệu lưu dạng rõ trong SharedPreferences, SQLite", C.light],
    ["Tầng 2\nKênh truyền", "HTTP thay vì HTTPS; TLS chấp nhận chứng chỉ tự ký; thiếu Certificate Pinning; mã thông báo đặt trên URL", C.light],
    ["Tầng 3\nĐiểm cuối API", "Phân quyền mức đối tượng, xác thực bị phá vỡ, không giới hạn tài nguyên… không để lại dấu vết trong APK, chỉ lộ khi gửi yêu cầu thật", C.mid],
  ];
  rows.forEach(([k, v, fill], i) => {
    const y = 2.0 + i * 2.05;
    nhan(s, 0.9, y + 0.2, 4.6, 1.45, k, { fill: i === 2 ? C.dark : C.mid, color: i === 2 ? C.white : C.black, fs: 24 });
    the(s, 5.8, y, 13.5, 1.85, fill, v);
  });
  the(s, 0.9, 8.3, 18.4, 1.75, C.pale, "Tầng 1 và một phần tầng 2 để lại dấu vết trong tệp APK → **phân tích tĩnh**. Tầng 3 nguy hiểm nhất nhưng chỉ phát hiện được bằng **kiểm thử động** trên máy chủ.", { m: [14, 24, 14, 24] });
}

// 5. Chương 1 – OWASP
{
  const s = noiDung("CHƯƠNG 1. TỔNG QUAN VỀ BẢO MẬT API CỦA ỨNG DỤNG ANDROID", "1.2. Các lỗ hổng bảo mật API theo chuẩn OWASP");
  nhan(s, 0.9, 1.95, 8.9, 0.85, "OWASP Mobile Top 10 – 2024");
  nhan(s, 10.4, 1.95, 8.9, 0.85, "OWASP API Security Top 10 – 2023");
  the(s, 0.9, 3.0, 8.9, 2.4, C.light, "Nhìn từ **phía ứng dụng** trên thiết bị: thông tin xác thực, giao tiếp, cấu hình, lưu trữ, mật mã. Rủi ro để lại dấu vết trong mã và Manifest.", { valign: "top" });
  the(s, 10.4, 3.0, 8.9, 2.4, C.light, "Nhìn từ **phía máy chủ**: phân quyền đối tượng, xác thực, phân quyền thuộc tính, tài nguyên, cấu hình. Không có dấu vết trong APK.", { valign: "top" });
  const m = ["M1", "M4", "M5", "M8", "M9", "M10"];
  m.forEach((t, i) => nhan(s, 0.9 + i * 1.5, 5.65, 1.3, 0.75, t, { fill: C.mid, fs: 22 }));
  const api = ["API1", "API2", "API3", "API4", "API8"];
  api.forEach((t, i) => nhan(s, 10.4 + i * 1.8, 5.65, 1.6, 0.75, t, { fill: C.light, fs: 22 }));
  chu(s, 0.9, 6.55, 8.9, 0.5, "Nhóm rủi ro bộ luật tĩnh của apiscan nhắm tới", { fs: 20, italic: true });
  chu(s, 10.4, 6.55, 8.9, 0.5, "Nhóm rủi ro chỉ kiểm chứng được bằng quét động", { fs: 20, italic: true });
  the(s, 0.9, 7.45, 18.4, 2.6, C.mid, "**Phạm vi của đồ án:** hai bộ tiêu chuẩn bổ sung cho nhau ở hai phía của kênh truyền API. Bộ luật tĩnh phủ M1, M4, M5, M8, M9, M10; nhãn API Security Top 10 chỉ gắn cho cảnh báo của lệnh quét động (OWASP ZAP). M2, M6, API6 mang tính quy trình, nghiệp vụ, nằm ngoài phạm vi.");
}

// 6. Chương 1 – ba phương pháp
{
  const s = noiDung("CHƯƠNG 1. TỔNG QUAN VỀ BẢO MẬT API CỦA ỨNG DỤNG ANDROID", "1.3. So sánh ba phương pháp kiểm tra bảo mật API");
  bang(s, [
    ["Loại lỗ hổng", "Phân tích tĩnh", "Động – uỷ nhiệm", "Động – thời gian chạy"],
    ["M1 – Thông tin xác thực nhúng trong mã", "Tốt", "Trung bình", "Trung bình"],
    ["M8 – Cấu hình bảo mật sai", "Tốt", "Trung bình", "Trung bình"],
    ["M10 – Mật mã không đủ mạnh", "Tốt", "Không", "Trung bình"],
    ["M5 – Giao tiếp không an toàn", "Một phần", "Tốt", "Tốt"],
    ["API1 – Phân quyền mức đối tượng (BOLA)", "Không", "Tốt", "Không"],
    ["API2 – Xác thực bị phá vỡ", "Một phần", "Tốt", "Trung bình"],
    ["Vượt qua Certificate Pinning", "Không", "Không", "Tốt"],
  ], 0.9, 1.95, [7.0, 3.8, 3.8, 3.8], { hl: 1, rowH: 0.7 });
  the(s, 0.9, 7.85, 18.4, 2.2, C.mid, "**Không phương pháp nào phủ hết:** phân tích tĩnh mạnh với rủi ro phía ứng dụng, kiểm thử động mạnh với rủi ro phía máy chủ. Hướng của đồ án: phân tích tĩnh trước để khoanh vùng lỗ hổng và lập **bản đồ endpoint**, dùng bản đồ này dẫn đường cho kiểm thử động.");
}

// 7. Chương 1 – công cụ
{
  const s = noiDung("CHƯƠNG 1. TỔNG QUAN VỀ BẢO MẬT API CỦA ỨNG DỤNG ANDROID", "1.4. Tổng quan các công cụ tự động phát hiện lỗ hổng");
  const tools = [
    ["MobSF", "Khung kiểm thử tự động kết hợp tĩnh và động; cảnh báo xếp theo mức nghiêm trọng"],
    ["Burp Suite, OWASP ZAP", "Máy chủ uỷ nhiệm: chặn, sửa và quét chủ động yêu cầu HTTP(S) tới API"],
    ["Frida, objection", "Can thiệp thời gian chạy: móc hàm, vô hiệu hoá Certificate Pinning"],
    ["JADX, apktool", "Dịch ngược APK ra mã Java, Manifest, tài nguyên; người kiểm thử tự đọc mã"],
  ];
  tools.forEach(([k, v], i) => {
    const x = 0.9 + (i % 2) * 9.5, y = 2.0 + Math.floor(i / 2) * 2.75;
    nhan(s, x, y, 8.9, 0.85, k, { fill: i === 3 ? C.dark : C.light, color: i === 3 ? C.white : C.black });
    the(s, x, y + 1.0, 8.9, 1.5, C.pale, v);
  });
  nhan(s, 0.9, 7.75, 4.2, 2.3, "Đo trên\nInsecureBankv2", { fill: C.mid, fs: 25 });
  the(s, 5.4, 7.75, 13.9, 2.3, C.light, "- JADX làm lộ bằng chứng 6/12 lỗ hổng, apktool 2/12 – nhưng không tự chỉ ra lỗ hổng\n- MobSF cấu hình mặc định chỉ báo được 2/6 lỗ hổng tĩnh\n→ **apiscan** tự động hoá bước “tìm” trên đầu ra của JADX và apktool", { gap: 4 });
}

// 8. Chương 1 – khoảng trống
{
  const s = noiDung("CHƯƠNG 1. TỔNG QUAN VỀ BẢO MẬT API CỦA ỨNG DỤNG ANDROID", "1.5. Tình hình nghiên cứu liên quan và khoảng trống nghiên cứu");
  chu(s, 0.6, 3.9, 3.6, 2.0, "Ba khoảng trống nghiên cứu", { fs: 32, bold: true, align: "center", valign: "middle" });
  chu(s, 0.6, 6.4, 3.6, 2.6, "Ranganath & Mitra: gộp 14 công cụ chỉ phát hiện 30/42 lỗ hổng của Ghera", { fs: 20, italic: true, align: "center", color: C.dark });
  const gaps = [
    ["Độ chính xác trên ứng dụng thật:** các đánh giá đo trên tập chuẩn; số cảnh báo nhầm trên ứng dụng chưa dùng để chỉnh luật ít được báo cáo.", 4.0],
    ["Liên kết tĩnh – tầng API:** danh sách endpoint có trong mã chưa được dùng để dẫn đường cho công cụ kiểm thử động.", 4.9],
    ["Độ chắc chắn của từng cảnh báo:** công cụ xếp theo mức nghiêm trọng; CodeQL gắn precision cho cả luật, không cho từng cảnh báo.", 4.6],
  ];
  gaps.forEach(([t, x], i) => {
    const y = 2.1 + i * 2.75;
    so(s, x, y + 0.45, `0${i + 1}`);
    the(s, x + 1.55, y, 19.3 - x - 1.55, 2.1, C.mid, "**" + t);
  });
}

// 9. Chương 2 – yêu cầu
{
  const s = noiDung("CHƯƠNG 2. PHÂN TÍCH VÀ THIẾT KẾ CÔNG CỤ APISCAN", "2.1–2.2. Phân tích yêu cầu và mô hình ca sử dụng");
  hinh(s, "hinh2_1_use_case.png", 0.8, 2.2, 11.0, 5.99, "Sơ đồ ca sử dụng của apiscan");
  const st = [["15", "yêu cầu chức năng"], ["8", "yêu cầu phi chức năng"], ["6", "ca sử dụng"]];
  st.forEach(([n, t], i) => {
    const y = 1.95 + i * 1.75;
    the(s, 12.4, y, 6.9, 1.5, i === 2 ? C.mid : C.light, "", {});
    chu(s, 12.7, y, 1.9, 1.5, n, { fs: 54, bold: true, color: C.dark, valign: "middle", align: "center" });
    chu(s, 14.7, y, 4.5, 1.5, t, { fs: 25, bold: true, valign: "middle" });
  });
  the(s, 12.4, 7.3, 6.9, 2.75, C.pink, "**Ràng buộc NFR-01 – chỉ đọc:** không cài, không chạy ứng dụng, không gửi yêu cầu tới máy chủ của ứng dụng bên thứ ba.", { valign: "middle" });
  chu(s, 0.8, 8.9, 11.0, 1.2, "Tác nhân: người kiểm thử, lập trình viên, hệ thống CI; hệ thống ngoài: apktool, JADX, OWASP ZAP", { fs: 21 });
}

// 10. Chương 2 – đặc tả hình thức
{
  const s = noiDung("CHƯƠNG 2. PHÂN TÍCH VÀ THIẾT KẾ CÔNG CỤ APISCAN", "2.3. Đặc tả hình thức phần lõi phân tích");
  const items = [
    ["Cảnh báo", "Bộ bảy có ràng buộc; luôn kèm bằng chứng tệp:dòng"],
    ["Phạm vi mã Scope(a)", "Hàm của Manifest, tách mã ứng dụng khỏi thư viện"],
    ["Luật", "Mẫu cú pháp × điều kiện ngữ cảnh ctx_r"],
    ["Hàm độ tin cậy conf", "Hai tầng: tín hiệu riêng, rồi mặc định theo luật → high / medium / low"],
    ["Bỏ qua cảnh báo", "Dấu vân tay ổn định; phân hoạch theo mục khớp đầu tiên"],
    ["Điều kiện Allowed", "Chỉ quét động máy chủ cục bộ, mạng riêng hoặc có văn bản cho phép"],
  ];
  items.forEach(([k, v], i) => {
    const x = 0.9 + (i % 3) * 6.25, y = 1.95 + Math.floor(i / 3) * 2.95;
    nhan(s, x, y, 5.9, 0.85, k, { fill: i === 3 ? C.dark : C.mid, color: i === 3 ? C.white : C.black, fs: 23 });
    the(s, x, y + 0.98, 5.9, 1.75, C.light, v, { align: "center" });
  });
  the(s, 0.9, 8.0, 18.4, 2.05, C.pale, "**Bốn tính chất** suy ra từ đặc tả, mỗi tính chất có ca kiểm thử hồi quy trên mã cài đặt. **(P3):** lọc ngữ cảnh luôn thu hẹp tập cảnh báo → recall phải được kiểm lại sau mỗi lần sửa luật.");
}

// 11. Chương 2 – kiến trúc
{
  const s = noiDung("CHƯƠNG 2. PHÂN TÍCH VÀ THIẾT KẾ CÔNG CỤ APISCAN", "2.4. Kiến trúc thành phần");
  hinh(s, "hinh2_2_thanh_phan.png", 0.9, 1.85, 9.6, 7.3, "Sơ đồ thành phần của apiscan");
  const mods = [
    ["apiscan.py", "CLI: scan, batch, baseline, dynamic"],
    ["static_scan.py", "Bộ luật, phạm vi mã, bản đồ endpoint, điểm tin cậy"],
    ["dynamic_scan.py", "Dẫn đường OWASP ZAP, gộp tĩnh + động"],
    ["request_extract.py", "Trích phương thức, tham số HttpClient, Retrofit, OkHttp"],
    ["apiscan_config.py", "Cấu hình YAML, danh sách bỏ qua"],
    ["apiscan_ui.py, APIScan.app", "Giao diện web cục bộ, ứng dụng macOS"],
  ];
  mods.forEach(([k, v], i) => {
    const y = 1.95 + i * 1.38;
    nhan(s, 11.0, y, 3.9, 1.1, k, { fill: i < 2 ? C.mid : C.light, fs: 20 });
    chu(s, 15.1, y, 4.3, 1.1, v, { fs: 21, valign: "middle" });
  });
}

// 12. Chương 3 – RQ
{
  const s = noiDung("CHƯƠNG 3. CÀI ĐẶT VÀ ĐÁNH GIÁ CÔNG CỤ APISCAN", "3.1. Câu hỏi nghiên cứu");
  chu(s, 0.6, 4.4, 3.8, 2.0, "Ba câu hỏi\nnghiên cứu", { fs: 32, bold: true, align: "center", valign: "middle" });
  const rq = [
    ["RQ1. ", "Các kỹ thuật giảm báo nhầm theo ngữ cảnh có giữ được recall trên bộ đáp án không?", 5.0],
    ["RQ2. ", "Precision đo trên tập ứng dụng dùng để phát triển luật phản ánh precision trên ứng dụng mới đến mức nào?", 5.6],
    ["RQ3. ", "Điểm tin cậy theo từng cảnh báo có giúp lọc báo nhầm mà không làm mất lỗ hổng thật không?", 5.0],
  ];
  rq.forEach(([k, v, x], i) => {
    const y = 2.1 + i * 2.75;
    so(s, x, y + 0.45, `0${i + 1}`);
    the(s, x + 1.55, y, 19.3 - x - 1.55, 2.1, C.mid, `**${k}**${v}`);
  });
}

// 13. Chương 3 – cài đặt
{
  const s = noiDung("CHƯƠNG 3. CÀI ĐẶT VÀ ĐÁNH GIÁ CÔNG CỤ APISCAN", "3.2. Luồng xử lý và bộ luật của apiscan");
  hinh(s, "hinh3_1_kien_truc.png", 0.9, 1.9, 11.2, 5.27, "Luồng xử lý của apiscan");
  the(s, 12.6, 1.9, 6.7, 5.8, C.light, "**Một lệnh:**\napiscan scan app.apk --min-confidence medium\n- Chỉ đọc tệp APK\n- Thư mục làm việc theo SHA-256, quét lại dùng lại\n- Phân tích trung vị **0,82 giây** / ứng dụng", { valign: "top", gap: 8 });
  chu(s, 0.9, 7.95, 18.4, 0.5, "20 luật gắn nhãn OWASP Mobile Top 10 – 2024", { fs: 24, bold: true });
  const g = [["M1", "CRY-KEYLIT, CRY-KEYHARD, KEY-SERVICE"], ["M4", "WEB-JS, WEB-IFACE"], ["M5", "NET-CLEAR, NET-NSC, NET-TRUST, NET-SDK, NET-HTTP"], ["M8", "CFG-DEBUG, CFG-BACKUP, CFG-EXPORT, API-HIDDEN"], ["M9", "STO-EXT, STO-PREF-WORLD, LOG-SENS"], ["M10", "CRY-WEAK, CRY-IV0, CRY-HASH"]];
  g.forEach(([k, v], i) => {
    const x = 0.9 + i * 3.1;
    the(s, x, 8.55, 2.95, 1.6, i % 2 ? C.light : C.mid, `**${k}**\n${v}`, { fs: 16, align: "center", m: [6, 8, 6, 8], gap: 2 });
  });
}

// 14. Chương 3 – bảy kỹ thuật
{
  const s = noiDung("CHƯƠNG 3. CÀI ĐẶT VÀ ĐÁNH GIÁ CÔNG CỤ APISCAN", "3.2.3, 3.4.8. Bảy kỹ thuật giảm báo nhầm và ablation");
  const k = [
    ["NET-HTTP theo ngữ cảnh chuỗi", "loại 42/42 báo nhầm namespace XMPP", false],
    ["CFG-EXPORT tách bề mặt tiếp nhận", "LAUNCHER, VIEW chuyển sang danh sách rà soát", true],
    ["LOG-SENS chỉ khi ghi giá trị", "loại 9/9 báo nhầm ở K-9 Mail", true],
    ["STO-EXT chỉ khi tạo tệp", "bỏ thư mục gốc của bộ chọn tệp", true],
    ["CRY-KEYLIT: tên khoá ≠ bí mật", "KEY_*, PREF_*, tên cột cơ sở dữ liệu", false],
    ["CRY-KEYHARD: luồng dữ liệu trong tệp", "loại 14/14 báo nhầm", false],
    ["NET-NSC, NET-TRUST theo phạm vi", "bỏ debug-overrides, domain nội bộ", false],
  ];
  k.forEach(([a, b, doi], i) => {
    the(s, 0.9, 1.95 + i * 1.17, 7.6, 1.05, doi ? C.pink : C.light, `**(${i + 1}) ${a}**\n${b}`, { fs: 17, gap: 2, m: [4, 12, 4, 12] });
  });
  hinh(s, "hinh3_5_ablation.png", 8.9, 1.95, 10.4, 4.55, "Cảnh báo thêm trên 28 ứng dụng khi tắt từng kỹ thuật");
  the(s, 8.9, 7.2, 10.4, 1.25, C.mid, "**Ràng buộc:** mọi kỹ thuật phải giữ đủ 6/6 lỗ hổng tĩnh của InsecureBankv2", { fs: 20 });
  the(s, 8.9, 8.65, 10.4, 1.5, C.pale, "**Ablation:** 4/7 kỹ thuật (xanh) không mất lỗ hổng đã biết; 3 kỹ thuật (cam, ô hồng bên trái) mỗi kỹ thuật đổi 1 lỗ hổng lấy 42–218 báo nhầm ít hơn", { fs: 19 });
}

// 15. Chương 3 – điểm tin cậy và đầu ra
{
  const s = noiDung("CHƯƠNG 3. CÀI ĐẶT VÀ ĐÁNH GIÁ CÔNG CỤ APISCAN", "3.2.5–3.2.6. Điểm tin cậy theo từng cảnh báo và đầu ra");
  hinh(s, "hinh3_2_bao_cao_ib.png", 0.9, 1.85, 7.6, 7.6, "Báo cáo HTML trên InsecureBankv2");
  nhan(s, 9.1, 1.95, 4.95, 0.85, "Mức nghiêm trọng", { fill: C.light });
  nhan(s, 14.35, 1.95, 4.95, 0.85, "Độ tin cậy", { fill: C.dark, color: C.white });
  the(s, 9.1, 2.95, 4.95, 1.6, C.light, "Hậu quả **nếu** cảnh báo đúng", { align: "center" });
  the(s, 14.35, 2.95, 4.95, 1.6, C.mid, "Khả năng cảnh báo **là** đúng: high / medium / low", { align: "center" });
  chu(s, 9.1, 4.85, 10.2, 0.5, "Đầu ra dùng được", { fs: 24, bold: true });
  const outs = ["HTML", "JSON", "SARIF 2.1.0", "--fail-on (CI)", "batch + index.html", "baseline YAML", "dynamic (ZAP)", "Giao diện cục bộ"];
  outs.forEach((t, i) => nhan(s, 9.1 + (i % 4) * 2.6, 5.5 + Math.floor(i / 4) * 1.0, 2.45, 0.8, t, { fill: i < 4 ? C.mid : C.light, fs: 18 }));
  the(s, 9.1, 7.75, 10.2, 2.3, C.pale, "Trên InsecureBankv2: 24 cảnh báo → 24 kết quả SARIF thuộc 13 luật; **--fail-on high** trả mã thoát 3, chặn bản build vì còn 8 cảnh báo tin cậy high.", { fs: 21 });
}

// 16. Chương 3 – phương pháp đánh giá
{
  const s = noiDung("CHƯƠNG 3. CÀI ĐẶT VÀ ĐÁNH GIÁ CÔNG CỤ APISCAN", "3.3. Phương pháp đánh giá");
  const st = [["695", "nhãn TP/FP có ghi lý do (InsecureBankv2 + 28 ứng dụng thật)"], ["19", "ứng dụng thật trong tập phát triển luật"], ["11", "đợt holdout trên 28 ứng dụng mới, luật đóng băng trước"], ["111", "lỗ hổng đã công bố để đo recall, đáp án khoá trước khi quét"]];
  st.forEach(([n, t], i) => {
    const x = 0.9 + i * 4.65;
    the(s, x, 1.95, 4.45, 3.6, i === 2 ? C.mid : C.light, "", {});
    chu(s, x, 2.1, 4.45, 1.3, n, { fs: 60, bold: true, color: C.dark, align: "center", valign: "middle" });
    chu(s, x + 0.25, 3.45, 3.95, 2.0, t, { fs: 20, align: "center" });
  });
  chu(s, 0.9, 6.0, 18.4, 0.5, "Giao thức holdout: mỗi đợt đo trước khi luật được sửa theo ứng dụng của đợt đó", { fs: 24, bold: true });
  const steps = ["Đóng băng luật", "Quét ứng dụng mới", "Gán nhãn tay", "Tính precision", "Sửa luật, đợt sau"];
  steps.forEach((t, i) => {
    const x = 0.9 + i * 3.75;
    nhan(s, x, 6.85, 3.2, 1.15, t, { fill: i === 3 ? C.mid : C.light, fs: 21 });
    if (i < steps.length - 1) muiTen(s, x + 3.22, 7.42, 0.5);
  });
  the(s, 0.9, 8.45, 18.4, 1.6, C.pale, "Recall: bộ đáp án InsecureBankv2 đã hiệu chỉnh (V05 là AES/CBC khoá cứng + IV tĩnh, không phải DES); 7 CVE trên 4 ứng dụng; AndroGoat, OVAA và 60 benchmark Ghera.", { fs: 21 });
}

// 17. RQ1
{
  const s = noiDung("CHƯƠNG 3. CÀI ĐẶT VÀ ĐÁNH GIÁ CÔNG CỤ APISCAN", "3.4.1, 3.6. Recall trên bộ đáp án và lỗ hổng đã công bố (RQ1)");
  const st = [
    ["6/6", "lỗ hổng tĩnh InsecureBankv2", "Dữ liệu dùng khi phát triển luật; giữ ở mọi phiên bản, kể cả ≥ medium"],
    ["18/29", "AndroGoat, OVAA, Ghera (62,1%)", "Ứng dụng chưa dùng để chỉnh luật, trong phạm vi luật; ≥ medium 44,8%"],
    ["3/7", "CVE đúng cơ chế", "4/7 còn lại được trỏ đúng thành phần qua danh sách bề mặt 6–10 mục; bỏ sót 0"],
  ];
  st.forEach(([n, a, b], i) => {
    const x = 0.9 + i * 6.25;
    the(s, x, 1.95, 5.9, 5.2, i === 0 ? C.mid : C.light, "", {});
    chu(s, x, 2.15, 5.9, 1.6, n, { fs: 66, bold: true, color: C.dark, align: "center", valign: "middle" });
    chu(s, x + 0.3, 3.85, 5.3, 0.9, a, { fs: 24, bold: true, align: "center" });
    chu(s, x + 0.3, 4.85, 5.3, 2.1, b, { fs: 21, align: "center" });
  });
  the(s, 0.9, 7.5, 18.4, 2.55, C.pink, "**Giới hạn chính:** recall 6/6 không lặp lại trên ứng dụng mới – chỉ 29/111 lỗ hổng (26%) có luật; gộp cả mobsfscan cũng chỉ 36/111 (32%). SQL injection, kiểm tra chứng chỉ tự viết, lỗi logic giữa thành phần, lỗi phía máy chủ và thiếu Certificate Pinning (V03) nằm ngoài khả năng.");
}

// 20. Đối chứng
{
  const s = noiDung("CHƯƠNG 3. CÀI ĐẶT VÀ ĐÁNH GIÁ CÔNG CỤ APISCAN", "3.5. Đối chứng với công cụ sẵn có");
  bang(s, [
    ["Chỉ số (cùng định nghĩa nhãn)", "apiscan", "MobSF 4.5.4"],
    ["Recall tĩnh InsecureBankv2", "6/6", "2/6"],
    ["Số cảnh báo trên 19 ứng dụng", "331", "1.182"],
    ["Precision mọi cảnh báo", "17,2%", "5,0% (mẫu 100)"],
    ["Hiệu precision (KTC 95% theo ứng dụng)", "+12,2 điểm %", "(+5,0 … +28,3)"],
    ["Thời gian mỗi ứng dụng (trung vị)", "0,82 s", "84 s"],
  ], 0.9, 1.95, [5.7, 2.6, 2.9], { hl: 1, rowH: 0.78 });
  nhan(s, 12.6, 1.95, 6.7, 0.85, "So với mobsfscan (111 lỗ hổng)", { fill: C.dark, color: C.white, fs: 23 });
  the(s, 12.6, 2.95, 6.7, 3.05, C.light, "- mobsfscan 23/35 (65,7%), apiscan 18/29 (62,1%) trong phạm vi luật\n- Chỉ trùng 5 lỗ hổng; gộp 36/111\n- Bản đã sửa của Ghera: mobsfscan còn cảnh báo 10/13, apiscan 1/7", { fs: 20, valign: "top", gap: 6 });
  the(s, 12.6, 6.2, 6.7, 3.85, C.mid, "**Bộ luật v2** sửa 4 nguyên nhân bỏ sót, tiêu chí ghi trước:\n- Tập kiểm tra mới: 3/6, bằng v1\n- 9 cảnh báo mới trên 28 ứng dụng: 0 đúng\n→ giữ v1 mặc định", { fs: 20, valign: "top", gap: 6 });
  the(s, 0.9, 7.0, 11.2, 3.05, C.pale, "**Nhận xét:** số lỗ hổng thật hai công cụ tìm được tương đương, nhưng apiscan đưa ra ít cảnh báo hơn khoảng 3,6 lần. MobSF mặc định bỏ qua mã của InsecureBankv2 do danh sách SKIP_CLASS_PATH.", { fs: 21 });
}

// 18. RQ2
{
  const s = noiDung("CHƯƠNG 3. CÀI ĐẶT VÀ ĐÁNH GIÁ CÔNG CỤ APISCAN", "3.4.2–3.4.3. Precision trên tập phát triển và trên holdout (RQ2)");
  hinh(s, "hinh3_3_holdout.png", 2.3, 1.8, 15.4, 5.73);
  the(s, 0.9, 7.75, 5.9, 2.3, C.light, "**Tập phát triển (19 ứng dụng):** 17,2% mọi cảnh báo; **39,1%** ở ≥ medium", { fs: 21 });
  the(s, 7.15, 7.75, 5.9, 2.3, C.mid, "**Holdout 11 đợt (28 ứng dụng):** 2,8–40% theo đợt; ≥ medium đợt 10–11: **22,2%** (14/63)", { fs: 21 });
  the(s, 13.4, 7.75, 5.9, 2.3, C.pink, "**Không có xu hướng tăng:** Spearman −0,14 (p = 0,48) → mục tiêu ≥ 50% trên ứng dụng mới **chưa đạt**", { fs: 21 });
}

// 19. RQ3
{
  const s = noiDung("CHƯƠNG 3. CÀI ĐẶT VÀ ĐÁNH GIÁ CÔNG CỤ APISCAN", "3.4.4. Hiệu quả của điểm tin cậy (RQ3)");
  hinh(s, "hinh3_4_tang_tin_cay.png", 0.9, 1.85, 10.6, 4.12);
  bang(s, [
    ["Tầng tin cậy", "Riêng tầng", "Cộng dồn (≥ tầng)"],
    ["high", "80,6% (25/31)", "80,6%"],
    ["medium", "27,1% (29/107)", "39,1% (54/138)"],
    ["low", "1,6% (3/193)", "17,2% (57/331)"],
  ], 0.9, 6.35, [3.4, 3.6, 3.6], { hl: 2, rowH: 0.72 });
  chu(s, 0.9, 9.35, 10.6, 0.5, "19 ứng dụng thật, phiên bản công cụ cuối", { fs: 18, italic: true });
  the(s, 12.0, 1.95, 7.3, 2.0, C.mid, "**Tầng low là bộ lọc nhiễu:** 3/193 TP; holdout 7–9: 0/71, đợt 10: 0/4, đợt 11: 0/34", { fs: 21 });
  the(s, 12.0, 4.15, 7.3, 1.75, C.light, "**Lọc ≥ medium:** bỏ 58,3% cảnh báo, chỉ mất 3/57 lỗ hổng thật", { fs: 21 });
  the(s, 12.0, 6.1, 7.3, 1.85, C.light, "**So với tắt 8 luật kém** (holdout 10–11): 22,2% vs 23,2%, mất 0 vs 1 lỗ hổng thật", { fs: 21 });
  the(s, 12.0, 8.15, 7.3, 1.9, C.pink, "**Tầng high phụ thuộc quy ước nhãn:** coi cấu hình mạng, backup là FP thì 80,6% → 9,7%", { fs: 21 });
}

// 21. Quét động
{
  const s = noiDung("CHƯƠNG 3. CÀI ĐẶT VÀ ĐÁNH GIÁ CÔNG CỤ APISCAN", "3.7.1. Quét động có dẫn đường trên backend InsecureBankv2");
  bang(s, [
    ["Cấu hình", "Đầu vào cho OWASP ZAP", "Cảnh báo", "High", "Endpoint quét"],
    ["A", "Chỉ URL gốc", "3", "0", "0/6"],
    ["B", "A + 6 đường dẫn từ bản đồ endpoint tĩnh", "9", "0", "6/6 (GET)"],
    ["C", "B + 5 POST viết tay, tài khoản hợp lệ", "27", "2", "6/6"],
    ["D", "B + 5 POST tự trích từ mã, giá trị giả", "26", "2", "6/6"],
  ], 0.9, 1.95, [2.2, 8.6, 2.6, 2.0, 3.0], { rowH: 0.85, fs: 21 });
  the(s, 0.9, 6.55, 5.9, 3.5, C.light, "**Dẫn đường, không phát hiện:** không có bản đồ endpoint, spider của ZAP không tìm được API nào (0/6)", { fs: 21 });
  the(s, 7.15, 6.55, 5.9, 3.5, C.mid, "**Cấu hình D:** tự trích đủ 5 POST khớp tên tham số; ZAP tìm ra **XSS phản xạ** ở /login, /devlogin – ngoài đáp án", { fs: 21 });
  the(s, 13.4, 6.55, 5.9, 3.5, C.pink, "**Cổng an toàn:** chỉ quét máy chủ cục bộ, mạng riêng hoặc có văn bản cho phép. V07, V08, V09, V12 kiểm chứng thủ công", { fs: 21 });
}

// 21b. Quét động trên máy chủ thật Jellyfin
{
  const s = noiDung("CHƯƠNG 3. CÀI ĐẶT VÀ ĐÁNH GIÁ CÔNG CỤ APISCAN", "3.7.2. Quét động trên máy chủ thật tự dựng: Jellyfin 10.11.11");
  bang(s, [
    ["Cấu hình", "Đầu vào cho OWASP ZAP", "Cảnh báo (M/L/I)", "API đã gửi", "API nhận 2xx"],
    ["A0", "Chỉ URL gốc", "2/38/5", "4", "4"],
    ["B0", "A0 + 11 đường dẫn từ bản đồ endpoint", "2/38/8", "17", "4"],
    ["A1", "A0 + token của người dùng thường", "2/38/5", "4", "4"],
    ["B1", "B0 + token của người dùng thường", "2/39/16", "17", "5"],
  ], 0.9, 1.95, [1.6, 7.6, 3.2, 3.0, 3.0], { rowH: 0.72, fs: 21 });
  the(s, 0.9, 5.95, 5.9, 4.1, C.light, "**Bản đồ từ APK:** 11/11 đường dẫn khớp OpenAPI nhưng chỉ phủ 11/314 API máy chủ, vì ứng dụng phần lớn là WebView (tuỳ chọn v2, tập phát triển)", { fs: 21 });
  the(s, 7.15, 5.95, 5.9, 4.1, C.mid, "**Thiếu id thật:** bản đồ tăng API được gửi 4 → 17 nhưng 2xx chỉ 4 → 5. Không có high; 2 medium là thiếu header ở /web/", { fs: 21 });
  the(s, 13.4, 5.95, 5.9, 4.1, C.pink, "**Phân quyền, 17 ca thủ công:** 13 an toàn; 2 lỗ hổng đã biết (issue #5415): người dùng thường đọc chính sách quyền của mọi tài khoản. ZAP không thấy", { fs: 21 });
}

// 22. Phát hiện thực tế
{
  const s = noiDung("CHƯƠNG 3. CÀI ĐẶT VÀ ĐÁNH GIÁ CÔNG CỤ APISCAN", "3.4.6. Phát hiện trên ứng dụng thật và quy trình sử dụng đề xuất");
  const f = [
    ["2 lỗ hổng mức cao", "Thành phần exported không được bảo vệ; báo cho nhà phát triển trước khi công khai chi tiết", C.pink],
    ["Activity bị exported", "Activity của thư viện cắt ảnh mở ra cho ứng dụng khác", C.light],
    ["Công cụ debug", "Công cụ debug lọt vào bản phát hành", C.light],
    ["Khoá API nhúng cứng", "Bắt được nhờ quét thêm BuildConfig.java", C.light],
  ];
  f.forEach(([a, b, fill], i) => {
    const x = 0.9 + i * 4.65;
    nhan(s, x, 1.95, 4.45, 0.85, a, { fill: i === 0 ? C.dark : C.mid, color: i === 0 ? C.white : C.black, fs: 22 });
    the(s, x, 2.95, 4.45, 2.6, fill, b, { fs: 21, align: "center" });
  });
  chu(s, 0.9, 6.0, 18.4, 0.5, "Quy trình đề xuất khi kiểm thử bảo mật API", { fs: 24, bold: true });
  const st = [["1. Sàng lọc tĩnh", "apiscan ở ngưỡng ≥ medium"], ["2. Chuyên gia rà soát", "Tầng high trước, medium sau"], ["3. Kiểm thử động", "Chỉ khi có văn bản cho phép của chủ ứng dụng"]];
  st.forEach(([a, b], i) => {
    const x = 0.9 + i * 6.25;
    nhan(s, x, 6.75, 5.6, 0.95, a, { fill: i === 2 ? C.dark : C.mid, color: i === 2 ? C.white : C.black, fs: 23 });
    the(s, x, 7.85, 5.6, 2.2, C.light, b, { fs: 21, align: "center" });
    if (i < 2) muiTen(s, x + 5.65, 7.22, 0.55);
  });
}

// 23. Kết luận – ba thông điệp
{
  const s = noiDung("KẾT LUẬN", "Kết quả đạt được: ba thông điệp chính");
  const cols = [
    ["Công cụ dùng được", C.mid, C.black, C.light, "- Một lệnh, khoảng 1 giây phân tích / ứng dụng\n- Recall 18/29 tương đương mobsfscan 23/35; bản đã sửa: 1/7 so với 10/13\n- 4/7 kỹ thuật lọc không mất lỗ hổng đã biết\n- Hơn MobSF 5,0–28,3 điểm % precision, ít cảnh báo hơn 3,6 lần"],
    ["Precision trên ứng dụng mới thấp", C.dark, C.white, C.light, "- Tập phát triển 39–63% (≥ medium), holdout 2,8–40%\n- Không có xu hướng tăng qua 11 đợt\n- Hai lần cải tiến theo ca bỏ sót: 0 lỗ hổng mới trên dữ liệu mới\n- Mục tiêu ≥ 50% không đạt"],
    ["Phạm vi luật là giới hạn chính", C.dark, C.white, C.pink, "- 6/6 InsecureBankv2 không lặp lại trên ứng dụng mới\n- 26% lỗ hổng có luật; gộp với mobsfscan 32%\n- CVE: đúng cơ chế 3/7, chỉ trỏ thành phần 4/7\n- Tầng API: bản đồ endpoint giúp ZAP chạm tới API; lỗi phân quyền (InsecureBankv2, Jellyfin) vẫn kiểm thủ công"],
  ];
  cols.forEach(([h, hf, hc, bf, b], i) => {
    const x = 0.9 + i * 6.2;
    nhan(s, x, 2.0, 5.85, 0.95, h, { fill: hf, color: hc, fs: 24 });
    the(s, x, 3.2, 5.85, 6.85, bf, b, { fs: 21, valign: "top", gap: 12 });
  });
}

// 24. Kết luận – hạn chế, hướng phát triển
{
  const s = noiDung("KẾT LUẬN");
  nhan(s, 1.3, 2.45, 4.0, 0.95, "Hạn chế", { fs: 26 });
  the(s, 6.2, 1.3, 13.1, 4.4, C.light, "- Precision ≥ 50% trên ứng dụng mới chưa đạt (holdout 2,8–40%)\n- Một người gán nhãn (cả ánh xạ luật mobsfscan); mốc tạm: mô hình ngôn ngữ gán mù, kappa 0,61 – chưa thay người gán thứ hai\n- Phạm vi luật hẹp: 29/111 lỗ hổng có luật; luồng dữ liệu chỉ trong một tệp\n- Quét động mới trên 2 máy chủ cục bộ (InsecureBankv2, Jellyfin); chưa chạy Burp Suite, Frida", { fs: 22, gap: 8 });
  nhan(s, 1.3, 7.45, 4.0, 0.95, "Hướng phát triển", { fs: 26 });
  the(s, 6.2, 6.0, 13.1, 4.1, C.mid, "- Phân tích luồng dữ liệu xuyên lớp thay cho so khớp mẫu\n- Phạm vi mã chịu được việc R8 dời lớp\n- Thêm người gán nhãn độc lập; mở rộng holdout sang miền ngân hàng, thương mại điện tử (khi được phép)\n- Quét động: lấy id thật cho ZAP, sinh ca kiểm thử phân quyền từ bản đồ; thêm Burp Suite, Frida", { fs: 22, gap: 8 });
}

// 25. Cảm ơn
{
  const s = pres.addSlide();
  s.background = { color: C.white };
  s.addImage({ path: A("tam_giac.png"), x: -0.63, y: 0.47, w: 7.32, h: 10.94 });
  s.addImage({ path: A("logo_kma.png"), x: 1.75, y: 0.08, w: 1.65, h: 1.58 });
  chu(s, 3.0, 4.3, 14.0, 1.4, "EM XIN CHÂN THÀNH CẢM ƠN!", { fs: 44, bold: true, align: "center", valign: "middle" });
  s.slideNumber = PAGE_NO;
}

const kichBan = require("fs").readFileSync(path.join(__dirname, "KICH_BAN_THUYET_TRINH.md"), "utf8");
for (const part of kichBan.split(/^## Slide /m).slice(1)) {
  const n = parseInt(part, 10);
  const loi = part.split("\n").filter((l) => l.startsWith(">")).map((l) => l.replace(/^> ?/, "")).join("\n").replace(/\n{3,}/g, "\n\n").trim();
  if (loi && pres.slides[n - 1]) pres.slides[n - 1].addNotes(loi);
}

pres.writeFile({ fileName: OUT }).then((f) => console.log(f));
