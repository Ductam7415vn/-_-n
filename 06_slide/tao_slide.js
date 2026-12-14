const path = require("path");
const pptxgen = require("pptxgenjs");

const ROOT = path.join(__dirname, "..");
const A = (f) => path.join(__dirname, "assets", f);
const H = (f) => path.join(ROOT, "05_bao-cao", "hinh", f);
const OUT = process.argv[2] || path.join(__dirname, "BaoVe_apiscan_NguyenDucTam.pptx");

const FH = "Times New Roman";
const FB = "Times New Roman";
const P = {
  navy: "0B3C68", blue: "145DA0", sky: "9FCDFF", ice: "DAE3F3", mist: "F3F6FB", rose: "FBE3E3", red: "AE0000",
  ink: "1F2A37", grey: "5B6B7C", line: "D5DEE9", white: "FFFFFF",
};
const W = 13.333, M = 0.6, CW = W - 2 * M, Y0 = 1.55;

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";
pres.theme = { headFontFace: FH, bodyFontFace: FB };
pres.author = "Nguyễn Đức Tâm";
pres.title = "Nghiên cứu công cụ tự động phát hiện lỗ hổng bảo mật API của ứng dụng Android";

const SO_TRANG = { x: 6.27, y: 6.95, w: 0.8, h: 0.42, fontFace: FB, fontSize: 19, bold: true, color: "000000", align: "center" };
const HX = 1.97;

pres.defineSlideMaster({
  title: "NOI_DUNG",
  background: { color: P.white },
  objects: [
    { image: { x: 0.75, y: 0.05, w: 1.1, h: 1.05, path: A("logo_kma.png") } },
    { line: { x: HX, y: 0.61, w: 10.13, h: 0, line: { color: "D3D3D3", width: 2 } } },
    { placeholder: { options: { name: "title", type: "title", x: HX, y: 0.67, w: 11.0, h: 0.45, fontFace: FH, fontSize: 19, bold: true, color: P.blue, align: "left", valign: "top", margin: 0 }, text: "" } },
  ],
  slideNumber: SO_TRANG,
});
pres.defineSlideMaster({
  title: "TRANG_TRI",
  background: { color: P.white },
  objects: [{ image: { x: -0.8, y: 2.8, w: 3.13, h: 4.69, path: A("tam_giac.png") } }],
  slideNumber: SO_TRANG,
});

const TEN_CHUONG = {
  "Mở đầu": "ĐẶT VẤN ĐỀ",
  "Chương 1": "CHƯƠNG 1. TỔNG QUAN VỀ BẢO MẬT API CỦA ỨNG DỤNG ANDROID",
  "Chương 2": "CHƯƠNG 2. PHÂN TÍCH VÀ THIẾT KẾ CÔNG CỤ APISCAN",
  "Chương 3": "CHƯƠNG 3. CÀI ĐẶT VÀ ĐÁNH GIÁ CÔNG CỤ APISCAN",
  "Kết luận": "KẾT LUẬN",
};

function rich(src, base = {}) {
  const lines = src.split("\n");
  const runs = [];
  lines.forEach((line, li) => {
    let bullet = false;
    if (line.startsWith("- ")) { bullet = true; line = line.slice(2); }
    const parts = line.split("**");
    const lineRuns = [];
    parts.forEach((p, k) => {
      if (p) lineRuns.push({ text: p, options: { bold: k % 2 === 1 ? true : !!base.bold, color: k % 2 === 1 && base.em ? base.em : undefined } });
    });
    if (!lineRuns.length) lineRuns.push({ text: " ", options: {} });
    if (bullet) Object.assign(lineRuns[0].options, { bullet: { indent: 14 } });
    if (li < lines.length - 1) lineRuns[lineRuns.length - 1].options.breakLine = true;
    runs.push(...lineRuns);
  });
  return runs;
}

function trang(nhan, tieuDe, phan) {
  const s = pres.addSlide({ masterName: "NOI_DUNG", sectionTitle: phan });
  s.addText(TEN_CHUONG[phan], { x: HX, y: 0.13, w: 11.0, h: 0.44, fontFace: FH, fontSize: 20, bold: true, color: "000000", valign: "bottom", margin: 0, isTextBox: true });
  s.addText(tieuDe, { placeholder: "title" });
  return s;
}

function bong() {
  return { type: "outer", color: "000000", opacity: 0.1, blur: 6, offset: 1.5, angle: 90 };
}

function the(s, x, y, w, h, o = {}) {
  const fill = o.fill || P.mist;
  const dark = fill === P.navy || fill === P.blue;
  const color = o.color || (dark ? P.white : P.ink);
  const runs = [];
  if (o.title) runs.push({ text: o.title, options: { bold: true, fontSize: o.tfs || (o.fs || 14) + 2, color: o.tc || (dark ? P.white : P.navy), breakLine: !!o.body, fontFace: FH } });
  if (o.body) {
    const b = rich(o.body, { em: o.em || (dark ? P.sky : P.blue) });
    if (o.title && b[0]) b[0].options.paraSpaceBefore = 4;
    runs.push(...b);
  }
  s.addText(runs.length ? runs : " ", {
    shape: pres.ShapeType.roundRect, rectRadius: o.r ?? 0.08, x, y, w, h,
    fill: { color: fill }, line: { color: o.border || fill, width: o.border ? 1 : 0.5 },
    shadow: o.shadow ? bong() : undefined,
    fontFace: FB, fontSize: o.fs || 14, color, align: o.align || "left", valign: o.valign || "top",
    margin: o.m ?? [12, 14, 12, 14], paraSpaceAfter: o.gap ?? 4,
  });
}

function chu(s, x, y, w, h, text, o = {}) {
  s.addText(rich(text, { bold: o.bold, em: o.em }), {
    x, y, w, h, fontFace: o.head ? FH : FB, fontSize: o.fs || 14, color: o.color || P.ink, bold: !!o.bold, italic: !!o.italic,
    align: o.align || "left", valign: o.valign || "top", margin: o.m ?? 0, paraSpaceAfter: o.gap ?? 4, isTextBox: true,
    charSpacing: o.cs,
  });
}

function vien(s, x, y, w, h, text, o = {}) {
  s.addText(text, {
    shape: pres.ShapeType.roundRect, rectRadius: 0.5, x, y, w, h,
    fill: { color: o.fill || P.ice }, line: { color: o.fill || P.ice, width: 0.5 },
    fontFace: o.font || FB, fontSize: o.fs || 13, bold: o.bold ?? true, color: o.color || P.navy,
    align: "center", valign: "middle", margin: [6, 6, 2, 2],
  });
}

function so(s, x, y, text, d = 0.5, o = {}) {
  s.addText(text, {
    shape: pres.ShapeType.ellipse, x, y, w: d, h: d, fill: { color: o.fill || P.blue }, line: { color: o.fill || P.blue, width: 0.5 },
    fontFace: FH, fontSize: o.fs || 16, bold: true, color: o.color || P.white, align: "center", valign: "middle", margin: 0,
  });
}

function chiSo(s, x, y, w, h, n, nhanSo, o = {}) {
  const fill = o.fill || P.mist;
  const dark = fill === P.navy;
  s.addShape(pres.ShapeType.roundRect, { x, y, w, h, rectRadius: 0.08, fill: { color: fill }, line: { color: fill, width: 0.5 }, shadow: o.shadow ? bong() : undefined });
  const nh = o.nh || h * 0.5;
  chu(s, x + 0.15, y + 0.12, w - 0.3, nh, n, { fs: o.nfs || 40, bold: true, head: true, color: o.nc || (dark ? P.white : P.blue), align: o.align || "center", valign: "middle" });
  chu(s, x + 0.2, y + 0.12 + nh, w - 0.4, h - nh - 0.24, nhanSo, { fs: o.fs || 13, color: dark ? P.ice : P.ink, align: o.align || "center", em: dark ? P.sky : P.blue });
}

function muiTen(s, x, y, w, color = P.blue) {
  s.addShape(pres.ShapeType.line, { x, y, w, h: 0, line: { color, width: 2, endArrowType: "triangle" } });
}

function hinh(s, file, ratio, x, y, w, h, caption) {
  let iw = w, ih = w / ratio;
  if (ih > h) { ih = h; iw = h * ratio; }
  const ix = x + (w - iw) / 2;
  s.addImage({ path: H(file), x: ix, y, w: iw, h: ih, altText: caption || file });
  if (caption) chu(s, x, y + ih + 0.06, w, 0.28, caption, { fs: 11, italic: true, color: P.grey, align: "center" });
  return y + ih;
}

function bang(s, rows, x, y, colW, o = {}) {
  const hl = o.hl ?? -1;
  const data = rows.map((r, ri) => r.map((c, ci) => {
    const head = ri === 0;
    let fill = head ? P.navy : ri % 2 ? P.white : P.mist;
    let color = head ? P.white : P.ink;
    if (!head && ci === hl) fill = P.ice;
    if (!head && o.mau && o.mau[c]) color = o.mau[c];
    return { text: c, options: { fill: { color: fill }, color, bold: head || ci === 0 || (ci === hl && !head) || !!(o.mau && o.mau[c] === P.blue), align: ci === 0 ? "left" : "center", valign: "middle", fontFace: FB, fontSize: o.fs || 13, margin: [3, 8, 3, 8] } };
  }));
  const rh = o.rowH || 0.5;
  s.addTable(data, { x, y, w: colW.reduce((a, b) => a + b, 0), colW, h: rows.length * rh, rowH: rh, border: { type: "solid", color: P.line, pt: 0.75 } });
}

const PH = { mo: "Mở đầu", c1: "Chương 1", c2: "Chương 2", c3: "Chương 3", kl: "Kết luận" };

// 1. Bìa
pres.addSection({ title: PH.mo });
{
  const s = pres.addSlide({ sectionTitle: PH.mo });
  s.background = { color: P.white };
  s.addImage({ path: A("tam_giac.png"), x: -0.19, y: 0.21, w: 4.88, h: 7.29 });
  s.addImage({ path: A("logo_kma.png"), x: 12.08, y: 0.05, w: 1.21, h: 1.16 });
  s.addImage({ path: A("chu_kma.png"), x: 8.79, y: 0.34, w: 3.29, h: 0.5 });
  chu(s, 3.3, 1.17, 9.4, 2.5, "ĐỀ TÀI\nNGHIÊN CỨU CÔNG CỤ TỰ ĐỘNG PHÁT HIỆN LỖ HỔNG BẢO MẬT API CỦA ỨNG DỤNG ANDROID", { fs: 27, bold: true, head: true, color: "3F3F3F", align: "center", valign: "middle", gap: 8 });
  chu(s, 5.07, 4.0, 3.07, 1.8, "Sinh viên thực hiện:\nMã sinh viên:\nNgười hướng dẫn:", { fs: 21, bold: true, gap: 12 });
  chu(s, 8.2, 4.0, 4.8, 1.8, "Nguyễn Đức Tâm – AT19A\nAT190147\nThS. Trần Quang Kỳ", { fs: 21, gap: 12 });
  s.slideNumber = SO_TRANG;
}

// 2. Nội dung
{
  const s = pres.addSlide({ masterName: "TRANG_TRI", sectionTitle: PH.mo });
  s.addImage({ path: A("logo_kma.png"), x: 12.19, y: 0.05, w: 1.1, h: 1.05 });
  s.addImage({ path: A("chu_kma.png"), x: 9.04, y: 0.34, w: 3.15, h: 0.47 });
  chu(s, 3.47, 0.47, 4, 0.55, "NỘI DUNG", { fs: 32, bold: true, head: true, color: P.red, valign: "middle" });
  const muc = [
    ["ĐẶT VẤN ĐỀ", "Khoảng trống giữa APK và kiểm thử API, mục tiêu, đóng góp", "Slide 3–5"],
    ["CHƯƠNG 1. TỔNG QUAN VỀ BẢO MẬT API CỦA ỨNG DỤNG ANDROID", "Bề mặt tấn công, OWASP, phương pháp, công cụ, khoảng trống", "Slide 6–10"],
    ["CHƯƠNG 2. PHÂN TÍCH VÀ THIẾT KẾ CÔNG CỤ APISCAN", "Yêu cầu, ca sử dụng, đặc tả hình thức, kiến trúc", "Slide 11–13"],
    ["CHƯƠNG 3. CÀI ĐẶT VÀ ĐÁNH GIÁ CÔNG CỤ APISCAN", "Cài đặt, phương pháp đánh giá, kết quả RQ1–RQ4, quét động", "Slide 14–25"],
    ["KẾT LUẬN", "Bốn câu trả lời, hạn chế và hướng phát triển", "Slide 26–27"],
  ];
  muc.forEach(([t, d, r], i) => {
    const y = 1.45 + i * 1.0;
    s.addShape(pres.ShapeType.triangle, { x: 3.47, y: y + 0.08, w: 0.28, h: 0.25, fill: { color: P.white }, line: { color: "7F7F7F", width: 1.5 } });
    chu(s, 3.95, y, 8.0, 0.42, t, { fs: 16, bold: true, head: true, color: "000000" });
    chu(s, 3.95, y + 0.42, 7.6, 0.32, d, { fs: 13, color: P.grey });
    chu(s, 11.95, y + 0.02, 1.1, 0.4, r, { fs: 12, bold: true, color: P.blue, align: "right" });
  });
}

// 3. Đặt vấn đề – bối cảnh
{
  const s = trang("Đặt vấn đề", "Bối cảnh và tính cấp thiết", PH.mo);
  const cols = [
    ["Dấu vết lỗ hổng API nằm trong APK", "Khoá viết cứng, URL http, cấu hình mạng, thành phần exported, điểm cuối API và tham số yêu cầu đều đọc được khi dịch ngược.", P.mist],
    ["Công cụ đứng ở hai đầu", "JADX, apktool cho ra mã nhưng không chỉ ra lỗi; ZAP, Burp quét được máy chủ nhưng không biết ứng dụng gọi API nào.", P.mist],
    ["Phần ở giữa còn làm tay", "Đọc mã để chỉ ra chỗ cần xem, biết cảnh báo nào đáng tin, và đưa danh sách API cho công cụ quét động.", P.ice],
  ];
  const w = (CW - 2 * 0.3) / 3;
  cols.forEach(([t, b, f], i) => {
    const x = M + i * (w + 0.3);
    the(s, x, Y0, w, 3.55, { fill: f, m: [58, 16, 14, 16] });
    so(s, x + 0.25, Y0 + 0.25, `0${i + 1}`, 0.55);
    chu(s, x + 0.25, Y0 + 0.95, w - 0.5, 0.75, t, { fs: 17, bold: true, head: true, color: P.navy });
    chu(s, x + 0.25, Y0 + 1.7, w - 0.5, 1.75, b, { fs: 14 });
  });
  the(s, M, 5.4, CW, 1.4, { fill: P.navy, valign: "middle", fs: 15, title: "Hướng đồ án", body: "Xây dựng công cụ **apiscan** cho phần ở giữa: đọc mã dịch ngược, chỉ ra chỗ cần xem kèm độ tin cậy, đưa bản đồ API cho ZAP. Khó khăn chính là báo nhầm: bộ luật tĩnh đơn giản bắt đúng lỗi của ứng dụng cố ý có lỗi nhưng báo nhầm phần lớn trên ứng dụng thật." });
}

// 4. Đặt vấn đề – quan sát
{
  const s = trang("Đặt vấn đề", "Đo trên InsecureBankv2: hai đầu chưa nối với nhau", PH.mo);
  const w = (CW - 0.3) / 2;
  const panel = [
    ["Đầu dịch ngược", "JADX 1.5.0", "6/12", "lỗ hổng có bằng chứng trong mã\n**nhưng không được chỉ ra**", "Khoá AES cứng, IV tĩnh, cửa hậu /devlogin, log lộ mật khẩu nằm trong mã dịch ngược; người kiểm thử phải tự đọc từng tệp mới thấy (apktool: 2/12)", P.navy],
    ["Đầu quét động", "OWASP ZAP, chỉ có URL máy chủ", "0/6", "endpoint API được quét\n**spider không tìm thấy API**", "Backend không có trang liên kết nào để lần theo; trên máy chủ thật Jellyfin, ZAP cũng chỉ chạm 4 endpoint công khai", P.red],
  ];
  panel.forEach(([k, app, n, sub, note, nc], i) => {
    const x = M + i * (w + 0.3);
    s.addShape(pres.ShapeType.roundRect, { x, y: Y0, w, h: 3.5, rectRadius: 0.08, fill: { color: P.mist }, line: { color: P.mist, width: 0.5 } });
    chu(s, x + 0.3, Y0 + 0.25, w - 0.6, 0.3, k.toUpperCase(), { fs: 11, bold: true, color: P.grey, cs: 1 });
    chu(s, x + 0.3, Y0 + 0.55, w - 0.6, 0.45, app, { fs: 20, bold: true, head: true, color: P.navy });
    chu(s, x + 0.3, Y0 + 1.05, 2.9, 1.1, n, { fs: 54, bold: true, head: true, color: nc, valign: "middle" });
    chu(s, x + 3.3, Y0 + 1.25, w - 3.6, 0.8, sub, { fs: 14, color: P.grey, valign: "middle" });
    chu(s, x + 0.3, Y0 + 2.35, w - 0.6, 1.05, note, { fs: 13.5 });
  });
  the(s, M, 5.3, w - 0.3, 1.5, { fill: P.rose, fs: 14, title: "Vấn đề", tc: P.red, body: "Dấu vết có sẵn trong APK nhưng không tự đến được tay người kiểm thử hay công cụ quét động: phải đọc mã và dựng yêu cầu API thủ công." });
  muiTen(s, M + w - 0.22, 6.05, 0.45);
  the(s, M + w + 0.3, 5.3, w, 1.5, { fill: P.ice, fs: 14, title: "Mục tiêu", body: "Xây dựng **apiscan**: một lệnh từ APK ra cảnh báo gắn nhãn OWASP có độ tin cậy, và bản đồ API dẫn đường cho ZAP; không mất lỗ hổng của bộ đáp án; đánh giá trung thực trên ứng dụng mới." });
}

// 5. Đóng góp chính
{
  const s = trang("Đặt vấn đề", "Ba đóng góp chính", PH.mo);
  const items = [
    ["Công cụ apiscan", "- Một lệnh từ tệp APK ra báo cáo gắn nhãn OWASP, bản đồ endpoint, độ tin cậy cho từng cảnh báo\n- 7 kỹ thuật giảm báo nhầm theo ngữ cảnh\n- Bản đồ endpoint dẫn đường cho OWASP ZAP", P.mist],
    ["Giao thức đánh giá và dữ liệu", "- 11 đợt holdout, luật đóng băng, tiêu chí ghi trước\n- 695 nhãn có lý do trên InsecureBankv2 và 28 ứng dụng thật\n- Tái lập được để đánh giá công cụ khác", P.mist],
    ["Kết quả âm được đo cẩn thận", "- Cùng ngưỡng ≥ medium: tập phát triển 39–63%, ứng dụng mới chỉ 15,5% (gộp đợt 6–11)\n- Thêm mẫu theo ca bỏ sót không cải thiện trên dữ liệu mới", P.navy],
  ];
  const w = (CW - 0.6) / 3;
  items.forEach(([h, b, f], i) => {
    const x = M + i * (w + 0.3);
    the(s, x, Y0, w, 3.75, { fill: f, shadow: f !== P.navy, title: h, tfs: 19, body: b, fs: 15.5, gap: 10, m: [16, 16, 14, 16] });
  });
  the(s, M, 5.55, CW, 1.25, { fill: P.ice, valign: "middle", fs: 15, body: "Ở tầng API, apiscan **dẫn đường, không tự phát hiện**: bản đồ endpoint và tham số tự trích giúp ZAP quét được API; lỗi phân quyền, lỗi nghiệp vụ vẫn kiểm chứng thủ công." });
}

// 6. Chương 1 – bề mặt tấn công
pres.addSection({ title: PH.c1 });
{
  const s = trang("Chương 1 · Tổng quan", "1.1.3. Bề mặt tấn công API theo ba tầng", PH.c1);
  const rows = [
    ["Tầng 1", "Ứng dụng trên thiết bị", "APK dịch ngược được → khoá API, khoá mã hoá, thông tin xác thực nhúng cứng, endpoint nội bộ, dữ liệu lưu dạng rõ trong SharedPreferences, SQLite", "Tĩnh"],
    ["Tầng 2", "Kênh truyền", "HTTP thay vì HTTPS; TLS chấp nhận chứng chỉ tự ký; thiếu Certificate Pinning; mã thông báo đặt trên URL", "Tĩnh + động"],
    ["Tầng 3", "Điểm cuối API", "Phân quyền mức đối tượng, xác thực bị phá vỡ, không giới hạn tài nguyên… không để lại dấu vết trong APK, chỉ lộ khi gửi yêu cầu thật", "Động"],
  ];
  rows.forEach(([k, n, v, pp], i) => {
    const y = Y0 + i * 1.3;
    const last = i === 2;
    s.addShape(pres.ShapeType.roundRect, { x: M, y, w: CW, h: 1.12, rectRadius: 0.08, fill: { color: last ? P.ice : P.mist }, line: { color: last ? P.ice : P.mist, width: 0.5 } });
    chu(s, M + 0.3, y + 0.17, 2.6, 0.3, k.toUpperCase(), { fs: 11, bold: true, color: P.blue, cs: 1.5 });
    chu(s, M + 0.3, y + 0.45, 2.7, 0.5, n, { fs: 17, bold: true, head: true, color: P.navy });
    chu(s, M + 3.2, y + 0.16, 6.9, 0.85, v, { fs: 13.5, valign: "middle" });
    vien(s, W - M - 1.85, y + 0.33, 1.6, 0.46, pp, { fill: last ? P.navy : P.white, color: last ? P.white : P.blue, fs: 12 });
  });
  the(s, M, 5.55, CW, 1.25, { fill: P.navy, valign: "middle", fs: 15, body: "Tầng 1 và một phần tầng 2 để lại dấu vết trong tệp APK → **phân tích tĩnh**. Tầng 3 nguy hiểm nhất nhưng chỉ phát hiện được bằng **kiểm thử động** trên máy chủ." });
}

// 7. Chương 1 – OWASP
{
  const s = trang("Chương 1 · Tổng quan", "1.2. Lỗ hổng bảo mật API theo chuẩn OWASP", PH.c1);
  const w = (CW - 0.3) / 2;
  const cols = [
    ["OWASP Mobile Top 10 – 2024", "Nhìn từ **phía ứng dụng** trên thiết bị: thông tin xác thực, giao tiếp, cấu hình, lưu trữ, mật mã. Rủi ro để lại dấu vết trong mã và Manifest.", ["M1", "M4", "M5", "M8", "M9", "M10"], "Bộ luật tĩnh của apiscan nhắm tới"],
    ["OWASP API Security Top 10 – 2023", "Nhìn từ **phía máy chủ**: phân quyền đối tượng, xác thực, phân quyền thuộc tính, tài nguyên, phân quyền chức năng. Không có dấu vết trong APK.", ["API1", "API2", "API3", "API4", "API5"], "Chỉ kiểm chứng được bằng quét động"],
  ];
  cols.forEach(([h, b, codes, cap], i) => {
    const x = M + i * (w + 0.3);
    the(s, x, Y0, w, 3.6, { fill: i ? P.ice : P.mist, title: h, tfs: 18, body: b, fs: 14, m: [16, 16, 14, 16] });
    const cw = (w - 0.6 - (codes.length - 1) * 0.12) / codes.length;
    codes.forEach((c, k) => vien(s, x + 0.3 + k * (cw + 0.12), Y0 + 2.35, cw, 0.48, c, { fill: i ? P.navy : P.blue, color: P.white, fs: 13 }));
    chu(s, x + 0.3, Y0 + 2.95, w - 0.6, 0.3, cap, { fs: 12, italic: true, color: P.grey });
  });
  the(s, M, 5.4, CW, 1.4, { fill: P.mist, border: P.line, valign: "middle", fs: 14.5, title: "Phạm vi của đồ án", tfs: 15, body: "Hai bộ chuẩn bổ sung cho nhau ở hai phía của kênh truyền API. Nhãn API Security Top 10 chỉ gắn cho cảnh báo của lệnh quét động (OWASP ZAP). M2, M6, API6 mang tính quy trình, nghiệp vụ, nằm ngoài phạm vi." });
}

// 8. Chương 1 – ba phương pháp
{
  const s = trang("Chương 1 · Tổng quan", "1.3. So sánh ba phương pháp kiểm tra", PH.c1);
  const mau = { "Tốt": P.blue, "Không": "98A4B3" };
  bang(s, [
    ["Loại lỗ hổng", "Phân tích tĩnh", "Động – uỷ nhiệm", "Động – thời gian chạy"],
    ["M1 – Thông tin xác thực nhúng trong mã", "Tốt", "Trung bình", "Trung bình"],
    ["M8 – Cấu hình bảo mật sai", "Tốt", "Trung bình", "Trung bình"],
    ["M10 – Mật mã không đủ mạnh", "Tốt", "Không", "Trung bình"],
    ["M5 – Giao tiếp không an toàn", "Một phần", "Tốt", "Tốt"],
    ["API1 – Phân quyền mức đối tượng (BOLA)", "Không", "Tốt", "Không"],
    ["API2 – Xác thực bị phá vỡ", "Một phần", "Tốt", "Trung bình"],
    ["Vượt qua Certificate Pinning", "Không", "Không", "Tốt"],
  ], M, Y0, [3.6, 1.55, 1.55, 1.7], { hl: 1, rowH: 0.62, mau });
  const x = M + 8.7;
  the(s, x, Y0, CW - 8.7, 2.35, { fill: P.mist, title: "Không phương pháp nào phủ hết", body: "Phân tích tĩnh mạnh với rủi ro phía ứng dụng, kiểm thử động mạnh với rủi ro phía máy chủ.", fs: 14 });
  the(s, x, Y0 + 2.6, CW - 8.7, 2.36, { fill: P.navy, title: "Hướng của đồ án", body: "Phân tích tĩnh trước để khoanh vùng và lập **bản đồ endpoint**, dùng bản đồ này dẫn đường cho kiểm thử động.", fs: 14 });
}

// 9. Chương 1 – công cụ
{
  const s = trang("Chương 1 · Tổng quan", "1.4. Các công cụ tự động phát hiện lỗ hổng", PH.c1);
  const tools = [
    ["MobSF", "Khung kiểm thử tự động kết hợp tĩnh và động; cảnh báo xếp theo mức nghiêm trọng"],
    ["Burp Suite, OWASP ZAP", "Máy chủ uỷ nhiệm: chặn, sửa và quét chủ động yêu cầu HTTP(S) tới API"],
    ["Frida, objection", "Can thiệp thời gian chạy: móc hàm, vô hiệu hoá Certificate Pinning"],
    ["JADX, apktool", "Dịch ngược APK ra mã Java, Manifest, tài nguyên; người kiểm thử tự đọc mã"],
  ];
  const gw = 3.85;
  tools.forEach(([k, v], i) => {
    const x = M + (i % 2) * (gw + 0.3), y = Y0 + Math.floor(i / 2) * 2.7;
    the(s, x, y, gw, 2.45, { fill: P.mist, shadow: true, title: k, tfs: 17, body: v, fs: 14, m: [16, 16, 14, 16] });
  });
  const px = M + 2 * gw + 0.6, pw = W - M - px;
  s.addShape(pres.ShapeType.roundRect, { x: px, y: Y0, w: pw, h: 5.15, rectRadius: 0.08, fill: { color: P.navy }, line: { color: P.navy, width: 0.5 } });
  chu(s, px + 0.3, Y0 + 0.25, pw - 0.6, 0.3, "ĐO TRÊN INSECUREBANKV2", { fs: 11, bold: true, color: P.sky, cs: 1.5 });
  [["6/12", "lỗ hổng JADX làm lộ bằng chứng"], ["2/12", "lỗ hổng apktool làm lộ bằng chứng"], ["2/6", "lỗ hổng tĩnh MobSF mặc định báo được"]].forEach(([n, t], i) => {
    const y = Y0 + 0.65 + i * 1.05;
    chu(s, px + 0.3, y, 1.6, 0.8, n, { fs: 30, bold: true, head: true, color: P.white, valign: "middle" });
    chu(s, px + 1.95, y, pw - 2.25, 0.8, t, { fs: 13.5, color: P.ice, valign: "middle" });
  });
  chu(s, px + 0.3, Y0 + 3.95, pw - 0.6, 1.0, "JADX, apktool không tự chỉ ra lỗ hổng → **apiscan** tự động hoá bước “tìm” trên đầu ra của chúng", { fs: 13.5, color: P.white, em: P.sky });
}

// 10. Chương 1 – khoảng trống
{
  const s = trang("Chương 1 · Tổng quan", "1.5. Ba khoảng trống nghiên cứu", PH.c1);
  chiSo(s, M, Y0, 3.3, 5.25, "30/42", "lỗ hổng của Ghera được phát hiện khi gộp **14 công cụ** (Ranganath & Mitra)", { fill: P.navy, nfs: 44, nh: 2.6 });
  const gaps = [
    ["Độ chính xác trên ứng dụng thật", "Các đánh giá đo trên tập chuẩn; số cảnh báo nhầm trên ứng dụng chưa dùng để chỉnh luật ít được báo cáo."],
    ["Liên kết tĩnh – tầng API", "Extractocol, WARDroid đã dùng phân tích tĩnh cho tầng API; chưa có phép đo bản đồ endpoint giúp máy quét sẵn có (ZAP) chạm tới bao nhiêu API."],
    ["Độ chắc chắn của từng cảnh báo", "Công cụ xếp theo mức nghiêm trọng; CodeQL gắn precision cho cả luật, không cho từng cảnh báo."],
  ];
  const x = M + 3.6, w = W - M - x;
  gaps.forEach(([t, b], i) => {
    const y = Y0 + i * 1.8;
    the(s, x, y, w, 1.6, { fill: P.mist, m: [70, 16, 12, 14], valign: "middle", title: t, tfs: 16, body: b, fs: 14.5 });
    so(s, x + 0.3, y + 0.5, `0${i + 1}`, 0.6);
  });
}

// 11. Chương 2 – yêu cầu
pres.addSection({ title: PH.c2 });
{
  const s = trang("Chương 2 · Phân tích và thiết kế", "2.1–2.2. Yêu cầu và mô hình ca sử dụng", PH.c2);
  const end = hinh(s, "hinh2_1_use_case.png", 1.836, M, Y0, 7.7, 4.3, "Sơ đồ ca sử dụng của apiscan");
  chu(s, M, end + 0.45, 7.7, 0.55, "Tác nhân: người kiểm thử, lập trình viên, hệ thống CI · Hệ thống ngoài: apktool, JADX, OWASP ZAP, MobSF (đối chứng)", { fs: 12.5, color: P.grey });
  const x = M + 8.0, w = W - M - x;
  [["15", "yêu cầu chức năng"], ["8", "yêu cầu phi chức năng"], ["6", "ca sử dụng"]].forEach(([n, t], i) => {
    const y = Y0 + i * 1.12;
    s.addShape(pres.ShapeType.roundRect, { x, y, w, h: 0.98, rectRadius: 0.08, fill: { color: P.mist }, line: { color: P.mist, width: 0.5 } });
    chu(s, x + 0.2, y, 1.3, 0.98, n, { fs: 34, bold: true, head: true, color: P.blue, valign: "middle", align: "center" });
    chu(s, x + 1.6, y, w - 1.8, 0.98, t, { fs: 16, bold: true, valign: "middle" });
  });
  the(s, x, Y0 + 3.5, w, 1.75, { fill: P.rose, title: "Ràng buộc NFR-01 – chỉ đọc", tc: P.red, body: "Không cài, không chạy ứng dụng, không gửi yêu cầu tới máy chủ của ứng dụng bên thứ ba.", fs: 14 });
}

// 12. Chương 2 – đặc tả hình thức
{
  const s = trang("Chương 2 · Phân tích và thiết kế", "2.3. Đặc tả hình thức phần lõi phân tích", PH.c2);
  const items = [
    ["Cảnh báo", "Bộ bảy có ràng buộc; luôn kèm bằng chứng tệp:dòng"],
    ["Phạm vi mã Scope(a)", "Hàm của Manifest, tách mã ứng dụng khỏi thư viện"],
    ["Luật", "Mẫu cú pháp × điều kiện ngữ cảnh ctx_r"],
    ["Hàm độ tin cậy conf", "Hai tầng: tín hiệu riêng, rồi mặc định theo luật → high / medium / low"],
    ["Bỏ qua cảnh báo", "Dấu vân tay ổn định; phân hoạch theo mục khớp đầu tiên"],
    ["Điều kiện Allowed", "Chỉ quét động máy chủ cục bộ, mạng riêng hoặc có văn bản cho phép"],
  ];
  const w = (CW - 0.6) / 3;
  items.forEach(([k, v], i) => {
    const x = M + (i % 3) * (w + 0.3), y = Y0 + Math.floor(i / 3) * 1.9;
    the(s, x, y, w, 1.7, { fill: i === 3 ? P.navy : P.mist, shadow: i !== 3, title: k, tfs: 16, body: v, fs: 14 });
  });
  the(s, M, 5.45, CW, 1.35, { fill: P.ice, valign: "middle", fs: 14.5, body: "**Bốn tính chất** suy ra từ đặc tả, được kiểm bằng ca kiểm thử hồi quy trên mã cài đặt, không chứng minh hình thức trên mã. **(P3)** lọc ngữ cảnh luôn thu hẹp tập cảnh báo → recall phải được kiểm lại sau mỗi lần sửa luật." });
}

// 13. Chương 2 – kiến trúc
{
  const s = trang("Chương 2 · Phân tích và thiết kế", "2.4. Kiến trúc thành phần", PH.c2);
  hinh(s, "hinh2_2_thanh_phan.png", 1.315, M, Y0, 6.2, 4.95, "Sơ đồ thành phần của apiscan");
  const mods = [
    ["apiscan.py", "CLI: scan, batch, baseline, dynamic, ui"],
    ["static_scan.py", "Bộ luật, phạm vi mã, bản đồ endpoint, điểm tin cậy"],
    ["dynamic_scan.py", "Dẫn đường OWASP ZAP, gộp tĩnh + động"],
    ["request_extract.py", "Trích phương thức, tham số HttpClient, Retrofit, OkHttp"],
    ["apiscan_config.py", "Cấu hình YAML, danh sách bỏ qua"],
    ["apiscan_ui.py, APIScan.app", "Giao diện web cục bộ, ứng dụng macOS"],
  ];
  const x = M + 6.6, w = W - M - x;
  mods.forEach(([k, v], i) => {
    const y = Y0 + i * 0.86;
    s.addShape(pres.ShapeType.roundRect, { x, y, w, h: 0.74, rectRadius: 0.08, fill: { color: i < 2 ? P.ice : P.mist }, line: { color: i < 2 ? P.ice : P.mist, width: 0.5 } });
    chu(s, x + 0.2, y, 2.55, 0.74, k, { fs: 12, bold: true, color: P.navy, valign: "middle" });
    chu(s, x + 2.85, y, w - 3.0, 0.74, v, { fs: 13, valign: "middle" });
  });
}

// 14. Chương 3 – RQ
pres.addSection({ title: PH.c3 });
{
  const s = trang("Chương 3 · Cài đặt và đánh giá", "3.1. Bốn câu hỏi nghiên cứu", PH.c3);
  const rq = [
    ["RQ1", "Đúng đắn", "Công cụ phát hiện được bao nhiêu lỗ hổng đã biết, trên bộ đáp án và trên ứng dụng chưa dùng để chỉnh luật?"],
    ["RQ2", "So với công cụ sẵn có", "Trên cùng ứng dụng, cùng định nghĩa nhãn, apiscan khác MobSF, mobsfscan thế nào về precision, số cảnh báo phải đọc, số lỗ hổng tìm được?"],
    ["RQ3", "Cơ chế", "Điểm tin cậy và từng kỹ thuật lọc bớt được bao nhiêu báo nhầm, và đổi lại mất bao nhiêu lỗ hổng thật?"],
    ["RQ4", "Độ bền", "Precision đo trên tập dùng để chỉnh luật phản ánh precision trên ứng dụng mới đến mức nào?"],
  ];
  const w = (CW - 0.9) / 4;
  rq.forEach(([k, t, v], i) => {
    const x = M + i * (w + 0.3);
    s.addShape(pres.ShapeType.roundRect, { x, y: Y0, w, h: 5.25, rectRadius: 0.08, fill: { color: i === 1 ? P.navy : P.mist }, line: { color: i === 1 ? P.navy : P.mist, width: 0.5 }, shadow: i === 1 ? undefined : bong() });
    chu(s, x + 0.3, Y0 + 0.35, w - 0.6, 0.9, k, { fs: 40, bold: true, head: true, color: i === 1 ? P.white : P.blue });
    chu(s, x + 0.3, Y0 + 1.3, w - 0.6, 0.4, t.toUpperCase(), { fs: 11.5, bold: true, color: i === 1 ? P.sky : P.grey, cs: 1.2 });
    chu(s, x + 0.3, Y0 + 1.85, w - 0.6, 2.6, v, { fs: 15, color: i === 1 ? P.white : P.ink });
    vien(s, x + 0.3, Y0 + 4.5, w - 0.6, 0.45, `Trả lời ở slide ${[19, 20, 21, 22][i]}`, { fill: i === 1 ? P.blue : P.ice, color: i === 1 ? P.white : P.navy, fs: 12 });
  });
}

// 15. Chương 3 – cài đặt
{
  const s = trang("Chương 3 · Cài đặt và đánh giá", "3.2. Luồng xử lý và bộ luật của apiscan", PH.c3);
  hinh(s, "hinh3_1_kien_truc.png", 2.126, M, Y0, 7.9, 3.5, "Luồng xử lý của apiscan");
  const x = M + 8.2, w = W - M - x;
  s.addShape(pres.ShapeType.roundRect, { x, y: Y0, w, h: 3.65, rectRadius: 0.08, fill: { color: P.navy }, line: { color: P.navy, width: 0.5 } });
  chu(s, x + 0.25, Y0 + 0.22, w - 0.5, 0.3, "MỘT LỆNH", { fs: 11, bold: true, color: P.sky, cs: 1.5 });
  s.addText("apiscan scan app.apk\n  --min-confidence medium", { x: x + 0.25, y: Y0 + 0.58, w: w - 0.5, h: 0.75, fontFace: "Courier New", fontSize: 12, color: P.white, fill: { color: "0A3157" }, margin: [6, 8, 6, 8], valign: "middle", isTextBox: true });
  chu(s, x + 0.25, Y0 + 1.5, w - 0.5, 2.0, "- Chỉ đọc tệp APK\n- Thư mục làm việc theo SHA-256, quét lại dùng lại\n- Phân tích trung vị **0,82 giây** / ứng dụng", { fs: 13.5, color: P.white, em: P.sky, gap: 6 });
  chu(s, M, 5.47, CW, 0.3, "20 LUẬT GẮN NHÃN OWASP MOBILE TOP 10 – 2024", { fs: 11, bold: true, color: P.blue, cs: 1.5 });
  const g = [["M1", "CRY-KEYLIT, CRY-KEYHARD, KEY-SERVICE"], ["M4", "WEB-JS, WEB-IFACE"], ["M5", "NET-CLEAR, NET-NSC, NET-TRUST, NET-SDK, NET-HTTP"], ["M8", "CFG-DEBUG, CFG-BACKUP, CFG-EXPORT, API-HIDDEN"], ["M9", "STO-EXT, STO-PREF-WORLD, LOG-SENS"], ["M10", "CRY-WEAK, CRY-IV0, CRY-HASH"]];
  const tw = (CW - 5 * 0.12) / 6;
  g.forEach(([k, v], i) => {
    the(s, M + i * (tw + 0.12), 5.8, tw, 1.07, { fill: i % 2 ? P.ice : P.mist, title: k, tfs: 13, body: v, fs: 10, m: [6, 6, 2, 4], gap: 0 });
  });
}

// 16. Chương 3 – bảy kỹ thuật
{
  const s = trang("Chương 3 · Cài đặt và đánh giá", "3.2.3, 3.6.2. Bảy kỹ thuật giảm báo nhầm và ablation", PH.c3);
  const k = [
    ["NET-HTTP theo ngữ cảnh chuỗi", "loại 42/42 báo nhầm namespace XMPP", false],
    ["CFG-EXPORT tách bề mặt tiếp nhận", "LAUNCHER, VIEW chuyển sang danh sách rà soát", true],
    ["LOG-SENS chỉ khi ghi giá trị", "loại 9/9 báo nhầm ở K-9 Mail", true],
    ["STO-EXT chỉ khi tạo tệp", "bỏ thư mục gốc của bộ chọn tệp", true],
    ["CRY-KEYLIT: tên khoá ≠ bí mật", "KEY_*, PREF_*, tên cột cơ sở dữ liệu", false],
    ["CRY-KEYHARD: luồng dữ liệu trong tệp", "loại 14/14 báo nhầm", false],
    ["NET-NSC, NET-TRUST theo phạm vi", "bỏ debug-overrides, domain nội bộ", false],
  ];
  const lw = 5.3;
  k.forEach(([a, b, doi], i) => {
    const y = Y0 + i * 0.75;
    s.addShape(pres.ShapeType.roundRect, { x: M, y, w: lw, h: 0.66, rectRadius: 0.08, fill: { color: doi ? P.rose : P.mist }, line: { color: doi ? P.rose : P.mist, width: 0.5 } });
    so(s, M + 0.12, y + 0.14, String(i + 1), 0.38, { fs: 12, fill: doi ? "D9822B" : P.blue });
    chu(s, M + 0.65, y + 0.06, lw - 0.8, 0.3, a, { fs: 12.5, bold: true, color: P.navy });
    chu(s, M + 0.65, y + 0.35, lw - 0.8, 0.28, b, { fs: 11.5, color: P.grey });
  });
  const x = M + lw + 0.35, w = W - M - x;
  const end = hinh(s, "hinh3_5_ablation.png", 2.286, x, Y0, w, 3.0, "Cảnh báo thêm trên 28 ứng dụng khi tắt từng kỹ thuật");
  the(s, x, end + 0.45, w, 0.8, { fill: P.navy, valign: "middle", fs: 14, body: "**Ràng buộc:** mọi kỹ thuật phải giữ đủ 6/6 lỗ hổng tĩnh của InsecureBankv2" });
  the(s, x, end + 1.4, w, 1.0, { fill: P.mist, valign: "middle", fs: 13.5, body: "**Ablation:** 4/7 kỹ thuật (xanh) không mất lỗ hổng đã biết, riêng phân biệt tên khoá chặn 1.034 cảnh báo; 3 kỹ thuật (cam, ô hồng) mỗi kỹ thuật đổi 1 lỗ hổng lấy 42–218 cảnh báo ít hơn" });
}

// 17. Chương 3 – điểm tin cậy và đầu ra
{
  const s = trang("Chương 3 · Cài đặt và đánh giá", "3.2.5–3.2.6. Điểm tin cậy và đầu ra", PH.c3);
  hinh(s, "hinh3_2_bao_cao_ib.png", 1.0, M, Y0, 4.95, 4.95, "Báo cáo HTML trên InsecureBankv2");
  const x = M + 5.35, w = W - M - x, hw = (w - 0.25) / 2;
  the(s, x, Y0, hw, 1.4, { fill: P.mist, title: "Mức nghiêm trọng", body: "Hậu quả **nếu** cảnh báo đúng", fs: 14 });
  the(s, x + hw + 0.25, Y0, hw, 1.4, { fill: P.navy, title: "Độ tin cậy", body: "Khả năng cảnh báo **là** đúng: high / medium / low", fs: 14 });
  chu(s, x, Y0 + 1.7, w, 0.3, "ĐẦU RA DÙNG ĐƯỢC", { fs: 11, bold: true, color: P.blue, cs: 1.5 });
  const outs = ["HTML", "JSON", "SARIF 2.1.0", "--fail-on (CI)", "batch + index.html", "baseline YAML", "dynamic (ZAP)", "Giao diện cục bộ"];
  const cw = (w - 3 * 0.15) / 4;
  outs.forEach((t, i) => vien(s, x + (i % 4) * (cw + 0.15), Y0 + 2.1 + Math.floor(i / 4) * 0.62, cw, 0.48, t, { fill: i < 4 ? P.ice : P.mist, fs: 11 }));
  the(s, x, Y0 + 3.55, w, 1.7, { fill: P.mist, border: P.line, valign: "middle", fs: 14, body: "Trên InsecureBankv2: 24 cảnh báo → 24 kết quả SARIF thuộc 13 luật; **--fail-on high** trả mã thoát 3, chặn bản build vì còn 8 cảnh báo tin cậy high." });
}

// 18. Chương 3 – phương pháp đánh giá
{
  const s = trang("Chương 3 · Cài đặt và đánh giá", "3.3. Phương pháp đánh giá", PH.c3);
  const st = [["695", "nhãn TP/FP có ghi lý do (InsecureBankv2 + 28 ứng dụng thật)"], ["19", "ứng dụng thật trong tập phát triển luật"], ["11", "đợt holdout trên 28 ứng dụng mới, luật đóng băng trước"], ["111", "lỗ hổng đã biết (AndroGoat, OVAA, Ghera) để đo recall, đáp án khoá trước"]];
  const w = (CW - 0.9) / 4;
  st.forEach(([n, t], i) => chiSo(s, M + i * (w + 0.3), Y0, w, 2.05, n, t, { fill: i === 2 ? P.navy : P.mist, nfs: 38, nh: 0.85 }));
  chu(s, M, 3.9, CW, 0.3, "GIAO THỨC HOLDOUT: MỖI ĐỢT ĐO TRƯỚC KHI LUẬT ĐƯỢC SỬA THEO ỨNG DỤNG CỦA ĐỢT ĐÓ", { fs: 11, bold: true, color: P.blue, cs: 1.2 });
  const steps = ["Đóng băng luật", "Quét ứng dụng mới", "Gán nhãn tay", "Tính precision", "Sửa luật, đợt sau"];
  const sw = (CW - 4 * 0.45) / 5;
  steps.forEach((t, i) => {
    const x = M + i * (sw + 0.45);
    vien(s, x, 4.3, sw, 0.6, t, { fill: i === 3 ? P.navy : P.ice, color: i === 3 ? P.white : P.navy, fs: 13 });
    if (i < steps.length - 1) muiTen(s, x + sw + 0.06, 4.6, 0.33);
  });
  the(s, M, 5.35, CW, 1.45, { fill: P.mist, border: P.line, valign: "middle", fs: 14, title: "Đo recall", tfs: 15, body: "Bộ đáp án InsecureBankv2 đã hiệu chỉnh (V05 là AES/CBC khoá cứng + IV tĩnh, không phải DES); 7 CVE trên 4 ứng dụng; AndroGoat, OVAA và 60 benchmark Ghera." });
}

// 19. RQ1
{
  const s = trang("Chương 3 · Kết quả", "3.4, 3.7. Recall trên lỗ hổng đã biết (RQ1)", PH.c3);
  const st = [
    ["6/6", "**Lỗ hổng tĩnh InsecureBankv2**\nDữ liệu dùng khi phát triển luật; giữ ở mọi phiên bản, kể cả ≥ medium"],
    ["18/29", "**AndroGoat, OVAA, Ghera (62,1%)**\nỨng dụng chưa dùng để chỉnh luật, trong phạm vi luật; ≥ medium 44,8%"],
    ["3/7", "**Lỗ hổng đã công bố, đúng cơ chế**\n7 lỗ hổng còn tồn tại trong bản được đo; 2/3 là tiêm SQL, luật chỉ nêu điều kiện tiếp cận; 4/7 còn lại chỉ được trỏ tới qua danh sách bề mặt"],
  ];
  const w = (CW - 0.6) / 3;
  st.forEach(([n, t], i) => chiSo(s, M + i * (w + 0.3), Y0, w, 3.45, n, t, { fill: i === 0 ? P.navy : P.mist, shadow: i !== 0, nfs: 50, nh: 1.15, fs: 13.5 }));
  chu(s, M, 5.06, CW, 0.26, "2 CVE năm 2026 còn tồn tại trong bản được đo: GHSL-2026-101, -103 (Phụ lục)", { fs: 10.5, italic: true, color: P.grey, align: "right" });
  the(s, M, 5.37, CW, 1.45, { fill: P.rose, fs: 14.5, title: "Giới hạn chính", tc: P.red, body: "Recall 6/6 không lặp lại trên ứng dụng mới: chỉ **29/111** lỗ hổng (26%) có luật; gộp cả mobsfscan cũng chỉ **36/111** (32%). SQL injection, kiểm tra chứng chỉ tự viết, lỗi logic giữa thành phần, lỗi phía máy chủ và thiếu Certificate Pinning (V03) nằm ngoài khả năng.", em: P.red });
}

// 20. Đối chứng
{
  const s = trang("Chương 3 · Kết quả", "3.5. Đối chứng với công cụ sẵn có (RQ2)", PH.c3);
  bang(s, [
    ["Chỉ số (cùng định nghĩa nhãn)", "apiscan", "MobSF 4.5.4"],
    ["Số cảnh báo, 19 ứng dụng (tập chỉnh luật)", "331", "1.182"],
    ["Precision mọi cảnh báo", "17,2%", "5,0% (mẫu 100)"],
    ["Hiệu precision (KTC 95% theo ứng dụng)", "+12,2 điểm %", "(+5,0 … +28,3)"],
    ["Precision, chỉ nhóm luật hai bên cùng có", "18,3%", "7,5% (5/67)"],
    ["Recall tĩnh InsecureBankv2", "6/6", "2/6 (3/6 khi chỉnh)"],
  ], M, Y0, [3.9, 1.65, 1.85], { hl: 1, rowH: 0.56 });
  the(s, M, 5.1, 7.4, 1.7, { fill: P.mist, border: P.line, fs: 14, title: "Nhận xét", tfs: 15, body: "Ít cảnh báo hơn khoảng **3,6 lần**. 33/100 cảnh báo MobSF thuộc nhóm luật apiscan không có và đều sai; tính trên nhóm luật chung, chênh lệch nhỏ hơn và hai KTC chạm nhau (phân tích làm sau). Số lỗ hổng thật không phân biệt được." });
  const x = M + 7.75, w = W - M - x;
  the(s, x, Y0, w, 2.55, { fill: P.navy, fs: 13.5, title: "So với mobsfscan (111 lỗ hổng)", tfs: 15, body: "- Trên 111 lỗ hổng, mobsfscan tìm nhiều hơn: 23 so với 18\n- Chỉ trùng 5 lỗ hổng: bổ sung cho nhau, gộp 36/111\n- Bản đã sửa của Ghera: mobsfscan còn cảnh báo 10/13, apiscan 1/7" });
  the(s, x, Y0 + 2.8, w, 2.45, { fill: P.ice, fs: 13.5, title: "MobSF bỏ sót 16/57 TP của apiscan", tfs: 15, body: "- 9 URL http:// ghép chuỗi trong mã\n- 5 cầu nối JavaScript ở tệp khác lời bật JS\n- 2 lệnh log dữ liệu nhạy cảm (MobSF xếp mức info)" });
}

// 21. RQ3
{
  const s = trang("Chương 3 · Kết quả", "3.6.1. Hiệu quả của điểm tin cậy (RQ3)", PH.c3);
  const end = hinh(s, "hinh3_4_tang_tin_cay.png", 2.574, M, Y0, 6.6, 2.6);
  bang(s, [
    ["Tầng tin cậy", "Riêng tầng", "Cộng dồn (≥ tầng)"],
    ["high", "80,6% (25/31)", "80,6%"],
    ["medium", "27,1% (29/107)", "39,1% (54/138)"],
    ["low", "1,6% (3/193)", "17,2% (57/331)"],
  ], M, end + 0.25, [1.8, 2.3, 2.5], { hl: 2, rowH: 0.48 });
  chu(s, M, end + 0.25 + 4 * 0.48 + 0.08, 6.6, 0.28, "19 ứng dụng thật, phiên bản công cụ cuối", { fs: 11, italic: true, color: P.grey });
  const x = M + 6.95, w = W - M - x;
  const c = [
    [P.navy, "Tầng low chứa phần lớn nhiễu", "3/193 TP; holdout 7–9: 0/71, đợt 10: 0/4, đợt 11: 0/34"],
    [P.mist, "Lọc ≥ medium", "Bỏ 58,3% cảnh báo; mất 3/57 TP trên nhãn, 5/21 trên ứng dụng cố ý có lỗi"],
    [P.mist, "So với tắt 8 luật kém", "Holdout 10–11: 22,2% so với 23,2%; mất 0 so với 1 lỗ hổng thật"],
    [P.rose, "Tầng high phụ thuộc quy ước nhãn", "Coi cấu hình mạng, backup là FP thì 80,6% → 9,7%"],
  ];
  c.forEach(([f, t, b], i) => the(s, x, Y0 + i * 1.33, w, 1.2, { fill: f, title: t, tfs: 14.5, body: b, fs: 13.5, tc: i === 3 ? P.red : undefined }));
}

// 22. RQ4
{
  const s = trang("Chương 3 · Kết quả", "3.8. Độ bền: precision trên ứng dụng mới và tập phát triển (RQ4)", PH.c3);
  hinh(s, "hinh3_3_holdout.png", 2.689, M + 0.5, Y0 - 0.05, CW - 1.0, 3.7);
  const w = (CW - 0.6) / 3;
  const c = [
    [P.ice, "Ứng dụng mới: holdout 11 đợt", "Mọi cảnh báo: 2,8–40% theo đợt; ≥ medium gộp đợt 6–11: **15,5%**"],
    [P.mist, "Tập phát triển (19 ứng dụng)", "17,2% mọi cảnh báo; **39,1%** ở ≥ medium (KTC 95% theo ứng dụng 23,0–61,3%)"],
    [P.rose, "Không thấy xu hướng tăng", "Spearman −0,14 (p = 0,48); nửa sau −4,9 điểm % so với nửa đầu. Hai lần cải tiến theo ca bỏ sót: **0** lỗ hổng mới"],
  ];
  c.forEach(([f, t, b], i) => the(s, M + i * (w + 0.3), 5.2, w, 1.62, { fill: f, title: t, tfs: 15, body: b, fs: 13.5, tc: i === 2 ? P.red : undefined, em: i === 2 ? P.red : undefined }));
}

// 23. Quét động – InsecureBankv2
{
  const s = trang("Chương 3 · Kết quả", "3.9.1. Quét động có dẫn đường trên backend InsecureBankv2", PH.c3);
  bang(s, [
    ["Cấu hình", "Đầu vào cho OWASP ZAP", "Cảnh báo", "High", "Endpoint quét"],
    ["A", "Chỉ URL gốc", "3", "0", "0/6"],
    ["B", "A + 6 đường dẫn từ bản đồ endpoint tĩnh", "9", "0", "6/6 (GET)"],
    ["C", "B + 5 POST viết tay, tài khoản hợp lệ", "27", "2", "6/6"],
    ["D", "B + 5 POST tự trích từ mã, giá trị giả", "26", "2", "6/6"],
  ], M, Y0, [1.4, 5.6, 1.7, 1.4, 2.033], { hl: 2, rowH: 0.52, fs: 13.5 });
  const w = (CW - 0.6) / 3;
  const c = [
    [P.mist, "Dẫn đường, không phát hiện", "Không có bản đồ endpoint, spider của ZAP không tìm được API nào (0/6)"],
    [P.navy, "Cấu hình D", "Tự trích đủ 5 POST khớp tên tham số; ZAP tìm ra **XSS phản xạ** ở /login, /devlogin – ngoài đáp án"],
    [P.rose, "Cổng an toàn", "Chỉ quét máy chủ cục bộ, mạng riêng hoặc có văn bản cho phép. V07, V08, V09, V12 kiểm chứng thủ công"],
  ];
  c.forEach(([f, t, b], i) => the(s, M + i * (w + 0.3), 4.6, w, 2.2, { fill: f, title: t, tfs: 16, body: b, fs: 14, tc: i === 2 ? P.red : undefined }));
}

// 24. Quét động – Jellyfin
{
  const s = trang("Chương 3 · Kết quả", "3.9.2. Quét động trên máy chủ thật tự dựng: Jellyfin 10.11.11", PH.c3);
  bang(s, [
    ["Cấu hình", "Đầu vào cho OWASP ZAP", "Cảnh báo (M/L/I)", "API đã gửi", "API nhận 2xx"],
    ["A0", "Chỉ URL gốc", "2/38/5", "4", "4"],
    ["B0", "A0 + 11 đường dẫn từ bản đồ endpoint", "2/38/8", "17", "4"],
    ["A1", "A0 + token của người dùng thường", "2/38/5", "4", "4"],
    ["B1", "B0 + token của người dùng thường", "2/39/16", "17", "5"],
  ], M, Y0, [1.4, 5.0, 2.1, 1.75, 1.883], { hl: 4, rowH: 0.52, fs: 13.5 });
  const w = (CW - 0.6) / 3;
  const c = [
    [P.mist, "Bản đồ từ APK", "11/11 đường dẫn khớp OpenAPI nhưng chỉ phủ **11–22/314** (3,5–7,0%) API máy chủ, vì ứng dụng phần lớn là WebView (tuỳ chọn v2, tập phát triển)"],
    [P.navy, "Thiếu id thật", "Bản đồ tăng API được gửi 4 → 17 nhưng 2xx chỉ **4 → 5**. Không có high; 2 medium là thiếu header ở /web/"],
    [P.rose, "Phân quyền, 17 ca thủ công", "13 an toàn; 2 lỗ hổng đã biết (issue #5415): người dùng thường đọc chính sách quyền của mọi tài khoản. **ZAP không thấy**"],
  ];
  c.forEach(([f, t, b], i) => the(s, M + i * (w + 0.3), 4.6, w, 2.2, { fill: f, title: t, tfs: 16, body: b, fs: 14, tc: i === 2 ? P.red : undefined, em: i === 2 ? P.red : undefined }));
}

// 25. Phát hiện thực tế
{
  const s = trang("Chương 3 · Kết quả", "3.10. Phát hiện trên ứng dụng thật và quy trình đề xuất", PH.c3);
  const f = [
    ["2 lỗ hổng mức cao", "Thành phần exported không được bảo vệ; báo cho nhà phát triển trước khi công khai chi tiết", P.navy],
    ["Activity bị exported", "Activity của thư viện cắt ảnh mở ra cho ứng dụng khác", P.mist],
    ["Công cụ debug", "Công cụ debug lọt vào bản phát hành", P.mist],
    ["Khoá API nhúng cứng", "Bắt được nhờ quét thêm BuildConfig.java", P.mist],
  ];
  const w = (CW - 0.9) / 4;
  f.forEach(([a, b, fill], i) => the(s, M + i * (w + 0.3), Y0, w, 2.1, { fill, shadow: fill !== P.navy, title: a, tfs: 15, body: b, fs: 13.5 }));
  chu(s, M, 3.95, CW, 0.3, "QUY TRÌNH ĐỀ XUẤT KHI KIỂM THỬ BẢO MẬT API", { fs: 11, bold: true, color: P.blue, cs: 1.5 });
  const st = [["Sàng lọc tĩnh", "apiscan ở ngưỡng ≥ medium"], ["Chuyên gia rà soát", "Tầng high trước, medium sau"], ["Kiểm thử động", "Chỉ khi có văn bản cho phép của chủ ứng dụng"]];
  const sw = (CW - 2 * 0.6) / 3;
  st.forEach(([a, b], i) => {
    const x = M + i * (sw + 0.6);
    the(s, x, 4.4, sw, 2.4, { fill: i === 2 ? P.ice : P.mist, m: [14, 16, 12, 78], title: a, tfs: 16, body: b, fs: 14 });
    so(s, x + 0.25, 4.6, String(i + 1), 0.6, { fill: i === 2 ? P.navy : P.blue, fs: 18 });
    if (i < 2) muiTen(s, x + sw + 0.1, 5.6, 0.4);
  });
}

// 26. Kết luận – ba thông điệp
pres.addSection({ title: PH.kl });
{
  const s = trang("Kết luận", "Bốn câu trả lời", PH.kl);
  const cols = [
    ["RQ1 · Đúng đắn", "- 6/6 InsecureBankv2; MobSF mặc định 2/6\n- Ngoài bộ đáp án: 18/29 trong phạm vi luật\n- Chỉ 29/111 lỗ hổng có luật (26%)\n- Lỗ hổng đã công bố: đúng cơ chế 3/7, trỏ thành phần 4/7", P.mist],
    ["RQ2 · So với công cụ", "- Trên tập chỉnh luật: precision cao hơn MobSF 12,2 điểm % (KTC +5,0 … +28,3)\n- Ít cảnh báo hơn 3,6 lần\n- mobsfscan tìm nhiều hơn (23 so với 18), chỉ trùng 5: bổ sung cho nhau", P.navy],
    ["RQ3 · Cơ chế", "- ≥ medium bỏ 58,3% cảnh báo; mất 3/57 TP trên nhãn, 5/21 trên app cố ý\n- Tầng low gần như không có TP ở mọi đợt\n- 4/7 kỹ thuật lọc không mất lỗ hổng đã biết", P.mist],
    ["RQ4 · Độ bền", "- ≥ medium: tập phát triển 39–63% → holdout gộp 15,5%\n- Mọi cảnh báo: holdout 2,8–40% theo đợt\n- Không thấy xu hướng tăng qua 11 đợt\n- Cải tiến theo ca bỏ sót: 0 lỗ hổng mới", P.ice],
  ];
  const w = (CW - 0.9) / 4;
  cols.forEach(([h, b, f], i) => {
    const x = M + i * (w + 0.3);
    the(s, x, Y0, w, 3.9, { fill: f, shadow: f === P.mist, title: h, tfs: 16, body: b, fs: 13.5, gap: 8, m: [16, 14, 12, 14] });
  });
  the(s, M, 5.55, CW, 1.25, { fill: P.ice, valign: "middle", fs: 15, body: "Tầng API: bản đồ endpoint **dẫn đường** cho ZAP; lỗi phân quyền, lỗi luồng xác thực (InsecureBankv2, Jellyfin) vẫn phải kiểm chứng thủ công." });
}

// 27. Kết luận – hạn chế, hướng phát triển
{
  const s = trang("Kết luận", "Hạn chế và hướng phát triển", PH.kl);
  const w = (CW - 0.3) / 2;
  the(s, M, Y0, w, 5.25, { fill: P.rose, tc: P.red, title: "Hạn chế", tfs: 21, fs: 17, gap: 14, m: [18, 18, 16, 18], body: "- Precision trên ứng dụng mới thấp (holdout 2,8–40%): luật theo mẫu gặp từ vựng mới ở mỗi miền\n- Một người gán nhãn (cả ánh xạ luật mobsfscan); kiểm tra nhất quán với mô hình ngôn ngữ gán mù (kappa 0,608), chưa thay người gán thứ hai\n- Phạm vi luật hẹp: 29/111 lỗ hổng có luật; luồng dữ liệu chỉ trong một tệp\n- Quét động mới trên 2 máy chủ cục bộ (InsecureBankv2, Jellyfin); chưa chạy Burp Suite, Frida" });
  the(s, M + w + 0.3, Y0, w, 5.25, { fill: P.ice, title: "Hướng phát triển", tfs: 21, fs: 17, gap: 14, m: [18, 18, 16, 18], body: "- Phân tích luồng dữ liệu xuyên lớp thay cho so khớp mẫu\n- Phạm vi mã chịu được việc R8 dời lớp\n- Thêm người gán nhãn độc lập; mở rộng holdout sang miền ngân hàng, thương mại điện tử (khi được phép)\n- Quét động: lấy id thật cho ZAP, sinh ca kiểm thử phân quyền từ bản đồ; thêm Burp Suite, Frida" });
}

// 28. Cảm ơn
{
  const s = pres.addSlide({ sectionTitle: PH.kl });
  s.background = { color: P.white };
  s.addImage({ path: A("tam_giac.png"), x: -0.42, y: 0.31, w: 4.88, h: 7.29 });
  s.addImage({ path: A("logo_kma.png"), x: 1.17, y: 0.05, w: 1.1, h: 1.05 });
  chu(s, 2.0, 2.87, 9.33, 0.93, "EM XIN CHÂN THÀNH CẢM ƠN!", { fs: 32, bold: true, head: true, color: "000000", align: "center", valign: "middle" });
  chu(s, 2.0, 3.85, 9.33, 0.5, "Rất mong nhận được câu hỏi và góp ý của Hội đồng", { fs: 18, color: P.blue, align: "center" });
  s.slideNumber = SO_TRANG;
}

const kichBan = require("fs").readFileSync(path.join(__dirname, "KICH_BAN_THUYET_TRINH.md"), "utf8");
for (const part of kichBan.split(/^## Slide /m).slice(1)) {
  const n = parseInt(part, 10);
  const dong = part.split(/\n---/)[0].split("\n");
  const thoiGian = (dong[0].match(/\(([^)]*)\)\s*$/) || [])[1];
  const loi = dong.filter((l) => l.startsWith(">")).map((l) => l.replace(/^> ?/, "")).join("\n").replace(/\n{3,}/g, "\n\n").replace(/([^\n])\n(?=[^\n])/g, "$1 ").trim();
  const nhac = dong.slice(1).filter((l) => l.trim() && !l.startsWith(">") && !l.startsWith("---")).join("\n").trim();
  const ghiChu = [thoiGian && `[${thoiGian}]`, loi, nhac && `— Nhắc: ${nhac}`].filter(Boolean).join("\n\n");
  if (loi && pres.slides[n - 1]) pres.slides[n - 1].addNotes(ghiChu);
}

pres.writeFile({ fileName: OUT }).then((f) => console.log(f, pres.slides.length, "slide"));
