# Tự gán nhãn lại (đo độ nhất quán của chính người gán — intra-rater)

Người gán nhãn thứ nhất gán lại 80 cảnh báo **mà không xem nhãn cũ**, để đo nhãn có ổn định theo thời gian không. Kết quả
là intra-rater kappa: cho biết nhãn nhất quán, **không** cho biết nhãn không thiên lệch (việc đó cần người gán thứ hai).

- Mở `phieu_tu_gan_lai.html` (thứ tự đã xáo, mã mục đổi thành S001–S080 để khó nhớ lại nhãn cũ).
- Điền `phieu_tu_gan_lai.csv`: cột `label` (TP/FP), `fp_type`, `borderline`, `reason` — theo đúng quy ước ở `../HUONG_DAN.md`.
- **Không** mở `../dap_an_an.json`, các tệp `*_labels.json` hay báo cáo kết quả trong lúc gán.
- Gán xong, chấm: `python3 03_benchmark/ground-truth/dong_thuan/tu_gan_lai/cham_tu_gan_lai.py <tệp CSV đã điền>`

Thứ tự xáo dùng seed 20261212; `anh_xa_S_M.json` chỉ chứa ánh xạ mã mục, không chứa nhãn.
