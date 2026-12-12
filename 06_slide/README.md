# Slide bảo vệ đồ án

## Bản PPTX (thiết kế lại 2026-12-12)

`BaoVe_apiscan_NguyenDucTam.pptx` — 28 slide, khổ 16:9 (13,33 × 7,5 in), font Times New Roman. Khung theo mẫu trường
`DID_Registration_slide.pptx`: bìa và trang cảm ơn có tam giác trang trí, logo KMA; trang nội dung có logo, tên chương, đường
kẻ xám, tên mục màu xanh và số trang ở giữa đáy. Bên trong khung là bố cục thẻ, số liệu lớn, bảng theo bảng màu xanh.
`BaoVe_apiscan_NguyenDucTam.pdf` là bản xem trước (LibreOffice qua Gotenberg). Sinh lại bằng:

```bash
NODE_PATH=<thư mục node_modules có pptxgenjs> node 06_slide/tao_slide.js
```

Kịch bản nói từng slide (khoảng 21 phút) ở `KICH_BAN_THUYET_TRINH.md`; script chép lời nói vào ghi chú người nói của PPTX.

Hình lấy từ `05_bao-cao/hinh/`, logo và hình trang trí ở `06_slide/assets/`. Số liệu khớp `05_bao-cao/KetLuan.md` và `Chuong3.md`.

Bản Artifact Slides trên claude.ai (28 trang, cùng nội dung, khung KMA, màu và font với PPTX, có ghi chú người nói)
— riêng tư, chỉ chủ tài khoản mở được cho tới khi chia sẻ từ menu Share; tải về PPTX/PDF từ menu Export:

https://claude.ai/artifact/TAWUJAhmRypZvsxXwGENQB

Bản Artifact cũ (22 trang, https://claude.ai/artifact/BCDwgDnJMVf2aW1pz11XqB) nằm ở tài khoản claude.ai khác, không còn
cập nhật.

Nguồn số liệu: `05_bao-cao/Chuong2_dac_ta.md`, `05_bao-cao/Chuong3.md`, `05_bao-cao/KetLuan.md`, `03_benchmark/ket-qua-test/final/summary.txt`.
