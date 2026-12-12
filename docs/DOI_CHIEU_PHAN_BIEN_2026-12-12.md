# Đối chiếu phản biện 2026-12-10 với luận văn hiện tại (2026-12-12)

Bản đọc: `05_bao-cao/DoAnTotNghiep_NguyenDucTam.docx` (sửa lúc 16:09 ngày 12/12, sau commit d509a1a).
Nguồn phản biện: `docs/PHAN_BIEN_2026-12-10.md`. Ký hiệu: ✅ đã xử lý · 🔶 xử lý một phần · ❌ còn mở.

## Ba điểm yếu lớn

| # | Điểm yếu | Trạng thái | Bằng chứng trong luận văn | Còn thiếu |
|---|---|---|---|---|
| 1 | Chữ "API" trong tên đề tài, nhưng không tự động phát hiện được lỗi API | ✅ | 3.8 có đoạn "Phạm vi đóng góp ở tầng API: dẫn đường, không phải phát hiện". 3.9 "Thứ ba" và 1.2 nêu rõ luật tĩnh chỉ nhắm M1/M4/M5/M8/M9/M10 | — |
| 2 | Các con số đẹp nằm trên dữ liệu phát triển | 🔶 | 3.4.1 ghi "6/6 là recall trên dữ liệu phát triển". 3.9 và Kết luận đã đổi sang ba thông điệp, không còn mở đầu bằng 17,2/39,1/80,6. Kết luận nêu holdout 2,8–40% | Kết luận "Về kết quả đánh giá" vẫn dùng các số trên 19 app phát triển (MobSF +5,0–28,3 điểm %, ≥ medium bỏ 69,3% FP) mà không ghi rõ là tập phát triển. Precision holdout ở ngưỡng ≥ medium (đợt 11: 24,0%; đợt 7–9: 10%) chưa có trong Kết luận |
| 3 | Chỉ một người gán nhãn | 🔶 | 3.8 nêu là hạn chế. Có mốc tạm bằng LLM gán mù: kappa 0,608 (KTC 0,424–0,772). Hiệu lực nội tại có ghi người gán nhãn MobSF đã biết nhãn của apiscan | Chưa có người gán thứ hai là người thật, đây vẫn là đòn nặng nhất. Hội đồng có thể hỏi "LLM có phải người gán độc lập không?" |

## Mục a–m

| # | Vấn đề | Trạng thái | Ghi chú |
|---|---|---|---|
| a | Khoảng trống 3 bỏ qua CodeQL/Semgrep | ✅ | 1.5 trích CodeQL [35] và nói rõ precision của CodeQL là theo luật, còn apiscan là theo từng cảnh báo |
| b | Thiếu WARDroid, Extractocol, AuthScope, LeakScope | ❌ | Không tìm thấy tên nào trong luận văn. Khoảng trống 2 vẫn chỉ nói "trong bảy công cụ đã khảo sát" |
| c | Tổng quan chỉ có 3 công trình học thuật | ❌ | Bảng 1.5 vẫn chỉ có [18], [19], [20] |
| d | Ghera 25 so với 30/42 | ✅ | Đã thêm "ban đầu gồm 25 lỗ hổng, đến thời điểm đánh giá ở [19] đã mở rộng lên 42" |
| e | [20] chỉ ghi "nghiên cứu trên IEEE 2024" | 🔶 | TLTK đã có tác giả Khan và cộng sự, nhưng thân bài vẫn ghi "Nghiên cứu công bố trên IEEE năm 2024". Các ý về Janus/SQLi/root chưa đối chiếu với bài gốc |
| f | URL OWASP Mobile 2024 trỏ tới trang 2023 | ✅ | [1] giờ là `owasp.org/www-project-mobile-top-10/` |
| g | [25] Wohlin không được trích | ✅ | 3.8 dùng làm khung bốn loại đe doạ hiệu lực |
| h | CVE-2026-65993…65997 thiếu link advisory | ❌ | Luận văn chỉ trích chung [29] (trang Advisories). Link từng mục đã có sẵn ở `03_benchmark/recall_cve/KET_QUA.md` (GHSL-2026-101, -109…), chỉ cần chép sang |
| i | "Đúng cơ chế" với lỗ hổng SQLi qua provider | ✅ | 3.6.2 giải thích luật chỉ nêu điều kiện tiếp cận, không nêu chính lỗi SQLi |
| j | "Bỏ sót 0" chỉ vì liệt kê toàn bộ | ✅ | 3.6.2 ghi danh sách dài 6–10 mục/app. "Bỏ sót 0/7" chỉ có nghĩa là thành phần bị ảnh hưởng không nằm ngoài báo cáo |
| k | 589/695 dòng nhãn đã gộp IB | ✅ | 3.3.3 tách 24 (IB) + 565 (19 app) + 19 (đợt 10) + 87 (đợt 11) = 695 |
| l | Số app ghi 19/28/29 ở các chỗ khác nhau | ✅ | Lời nói đầu ghi 29. 3.3.2 giải thích 29 app, 28 có nhãn, 19 là tập đánh giá chính |
| m | Phụ lục E sót đoạn của hướng benchmark cũ | ✅ (nhỏ) | Đoạn mở đầu đã viết lại. Đoạn thứ ba vẫn ghi "nguyên tắc xuyên suốt **của chương**", nên đổi thành "của phụ lục" |

## Bảy giả định

| # | Giả định | Trạng thái | Ghi chú |
|---|---|---|---|
| 1 | Precision là thước đo đúng của tính dùng được | 🔶 | 3.8 thừa nhận "3,6 lần" phụ thuộc đơn vị đếm. Chưa nêu là hạn chế việc không đo với người dùng (thời gian rà soát) |
| 2 | Coi cảnh báo là quan sát độc lập | ✅ | Đã dùng bootstrap theo ứng dụng [33] và hiệu số ghép cặp với MobSF; nêu rõ hai khoảng chạm nhau ở biên |
| 3 | Điểm tin cậy chỉ phản ánh danh tính luật | ✅ | Có baseline tắt 8 luật kém: 38,1% (mất 6 TP) so với 39,1% (mất 3 TP). 3.4.4 nói thẳng "không hơn về precision, chỉ hơn ở việc giữ TP" |
| 4 | Holdout là dữ liệu chưa thấy | ✅ | Đã nêu trong hiệu lực nội tại (cùng một người chọn app, đợt 10–11 chọn có chủ đích) và hiệu lực kết luận (2–6 app/đợt) |
| 5 | App F-Droid đại diện cho app thật | ✅ | Đã nêu trong hiệu lực ngoại tại và Hạn chế |
| 6 | "Bài học phương pháp" là đóng góp | 🔶 | Đóng góp 3 đã đổi thành "kết quả âm được đo cẩn thận", nhưng chưa trích tài liệu nào để chỉ ra điểm mới so với nguyên tắc tách tập phát triển/kiểm tra đã biết |
| 7 | Hai lỗ hổng "đang công bố có trách nhiệm" | ❌ | Luận văn và repo đều chưa có ngày gửi hay bằng chứng đã gửi cho nhà phát triển (cert4android/DAVx5, Money Manager Ex) |

## Việc còn lại, theo mức ưu tiên

1. **Mục 7, công bố có trách nhiệm**: gửi báo cáo cho hai nhà phát triển (nếu chưa gửi) và ghi ngày vào luận văn. Hội đồng gần như chắc chắn sẽ hỏi.
2. **Điểm yếu 3**: tìm một người thật gán bộ phiếu 80 mục (`03_benchmark/ground-truth/dong_thuan/`).
3. **Mục b + c**: thêm WARDroid, Extractocol (và AuthScope/LeakScope nếu phù hợp) vào 1.5, nói rõ apiscan khác ở đâu. Nhớ đọc bài gốc trước khi viết.
4. **Mục h**: chép link advisory từng CVE từ `recall_cve/KET_QUA.md` vào Bảng 3.12 hoặc Phụ lục F.
5. **Điểm yếu 2**: trong Kết luận, gắn nhãn "trên 19 ứng dụng phát triển" cho các số MobSF và ≥ medium, và thêm số precision holdout ở ngưỡng ≥ medium.
6. Sửa nhỏ: mục e (tên tác giả [20] trong thân bài), mục m ("của chương" → "của phụ lục"), giả định 1 (thêm một dòng hạn chế về việc chưa đo với người dùng).

## Cập nhật 2026-12-12 (sau khi sửa câu chữ)

Đã sửa trong nguồn (`Chuong3.md`, `KetLuan.md`, `PhuLucF.md`, `ghep_luan_van.py`) và sinh lại docx:
- **h → ✅**: Phụ lục F thêm link advisory của 5 CVE-2026. Mục 3.6.1 vốn đã ghi mã GHSL cho từng CVE; lần đối chiếu đầu đọc sót.
- **e → ✅ (câu chữ)**: thân bài 1.5 ghi "Khan và cộng sự (hội nghị ICECT của IEEE, 2024)"; Bảng 1.5 ghi "Khan và cộng sự [20]".
  Nội dung (Janus/SQLi/root) vẫn chưa đối chiếu với bài gốc.
- **m → ✅**: "Nguyên tắc xuyên suốt của phụ lục".
- **Điểm yếu 2 → ✅**: 3.9 và Kết luận ghi rõ số MobSF và ≥ medium là trên 19 ứng dụng đã dùng để chỉnh luật, đồng thời
  thêm precision holdout ở ngưỡng ≥ medium: đợt 6–11 là 3,8–30,8%, gộp 15,5% (23/148, tính từ dữ liệu Hình 3.3b).
- **Giả định 1 → ✅**: 3.8 (hiệu lực cấu trúc) và phần Hạn chế thêm "chưa đo với người dùng".

Còn mở: công bố có trách nhiệm (7), người gán thứ hai (điểm yếu 3), WARDroid/Extractocol (b), tổng quan mỏng (c), giả định 6.
