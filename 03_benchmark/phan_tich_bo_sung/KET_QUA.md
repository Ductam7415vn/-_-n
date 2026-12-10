# Phân tích bổ sung: baseline cho điểm tin cậy và khoảng tin cậy theo ứng dụng (2026-12-10)

Tính lại từ kết quả quét đã có (`ket-qua-test/final/`, `m3_holdout10/v1/`, `m3_holdout11/v1/`) và nhãn ở
`ground-truth/`; không quét lại, không gán nhãn mới. Script: `phan_tich.py`; output đầy đủ: `ket_qua.txt`.
Kiểm tra khớp: 19 app = 331 cảnh báo / 57 TP (Bảng 3.7); holdout 10–11 = 101 / 14, ≥ medium 14/63 = 22,2% (Bảng 3.12).

## 1. Điểm tin cậy có hơn việc tắt luật precision thấp không?

Baseline: bỏ hẳn các luật có precision thấp thay vì chấm tin cậy từng cảnh báo. Danh sách luật được chọn trên 19 app,
nên bảng 19 app thiên vị baseline; bảng holdout 10–11 là phép so công bằng.

| Chiến lược | 19 app: giữ / TP / mất TP / precision | Holdout 10–11: giữ / TP / mất TP / precision |
|---|---|---|
| Mọi cảnh báo | 331 / 57 / 0 / 17,2% | 101 / 14 / 0 / 13,9% |
| **Điểm tin cậy ≥ medium** | 138 / 54 / **3** / 39,1% | 63 / 14 / **0** / 22,2% |
| Tắt 3 luật (STO-EXT, LOG-SENS, CRY-KEYLIT) | 180 / 51 / 6 / 28,3% | 66 / 13 / 1 / 19,7% |
| Tắt 8 luật precision < 10% trên 19 app | 134 / 51 / 6 / 38,1% | 56 / 13 / 1 / 23,2% |
| Tắt 3 luật và ≥ medium | 127 / 50 / 7 / 39,4% | 53 / 13 / 1 / 24,5% |

Đọc kết quả:
- Về **precision**, điểm tin cậy **không hơn** baseline tắt luật: 39,1% so với 38,1% trên 19 app, 22,2% so với 23,2%
  trên holdout. Phần lớn tác dụng của tầng low đến từ việc nó trùng với các luật precision thấp.
- Về **giữ lỗ hổng thật**, điểm tin cậy tốt hơn: mất 3 TP so với 6 trên 19 app, và 0 so với 1 trên holdout. Điểm tin
  cậy giữ được những TP hiếm của các luật tệ (ví dụ khoá API thật trong CRY-KEYLIT) mà tắt cả luật sẽ đánh mất.
- Số TP chênh nhau rất nhỏ (3 trên 19 app, 1 trên holdout), nên ưu thế này là gợi ý, chưa phải kết luận chắc.
- Trên holdout, nguồn báo nhầm lớn nhất là CFG-EXPORT (2/35) — không chiến lược nào ở đây xử lý được nhóm này.

Cách phát biểu RQ3 đứng vững trước câu hỏi này: điểm tin cậy cho precision tương đương việc tắt các luật precision
thấp, nhưng giữ lại được nhiều lỗ hổng thật hơn, vì nó lọc theo tín hiệu của từng cảnh báo thay vì bỏ cả luật.

## 2. Khoảng tin cậy khi tính theo ứng dụng

Wilson coi mỗi cảnh báo là một quan sát độc lập. Thực tế cảnh báo dồn theo app (Gadgetbridge 100, Nextcloud 46,
KeePassDX 50), nên bootstrap theo app (rút có hoàn lại 19 app, B = 10.000, seed 1) phản ánh độ bất định đúng hơn.

| Chỉ số | Ước lượng | Wilson 95% | Bootstrap theo app 95% |
|---|---|---|---|
| apiscan, mọi cảnh báo | 17,2% (57/331) | 13,5–21,7% | **9,1–34,7%** |
| apiscan, ≥ medium | 39,1% (54/138) | 31,4–47,5% | **23,0–61,3%** |
| MobSF, mẫu 100 | 5,0% (5/100) | 2,2–11,2% | 1,0–9,2% |
| Hiệu apiscan − MobSF (ghép cặp theo app) | +12,2 điểm % | — | **+5,0 … +28,3 điểm %** |

Đọc kết quả:
- Khoảng tin cậy thật rộng gấp khoảng 2–3 lần so với Wilson. Ví dụ, khoảng của 39,1% ở ngưỡng ≥ medium chạm tới 61%,
  tức là dữ liệu này không loại trừ được mức 50%, nhưng cũng không chứng minh được là đã đạt.
- Câu "hai khoảng tin cậy không chồng nhau" ở mục 3.5 **không còn đúng** khi tính theo app: 9,1–34,7% và 1,0–9,2%
  chạm nhau ở biên. Cách nói đúng là dùng khoảng của **hiệu số** ghép cặp theo app: +5,0 … +28,3 điểm %, luôn dương
  trong 10.000 mẫu. Kết luận "apiscan có precision cao hơn MobSF trên tập này" vẫn đứng vững.
- Các hạn chế cũ của phép đối chứng vẫn giữ nguyên: cùng một người gán nhãn, và apiscan đã được chỉnh luật trên chính
  19 app này.
- Mẫu ngẫu nhiên 100 cảnh báo của MobSF không rút trúng Briar và Catima; trong mỗi mẫu bootstrap, hai app này chỉ góp
  vào phía apiscan.

## 3. Precision holdout có xu hướng tăng theo thời gian không? (RQ2)

Script: `phan_tich_rq2.py`; output: `ket_qua_rq2.txt`. Đợt 1–9 lấy số của từng app từ output chấm điểm lúc đo (bộ luật
đóng băng của đợt đó); đợt 10–11 chấm lại `v1/*/report.json`. Tổng theo đợt khớp Bảng 3.6.

| Phép kiểm | Kết quả |
|---|---|
| Spearman(thứ tự đợt, precision từng app), 27 app | rho = −0,14, p hoán vị = 0,48 |
| Precision gộp đợt 1–5 / đợt 6–11 | 13,3% (43/323) / 8,4% (24/285) |
| Hiệu (sau − đầu), KTC 95% bootstrap theo app | −4,9 điểm % (−23,7 … +5,5) |
| Precision từng app | 0% – 70%, trung vị 10% |

Đọc kết quả: không có xu hướng tăng; dữ liệu loại trừ được mức cải thiện lớn hơn khoảng 5,5 điểm % giữa hai nửa, nhưng
không đủ để phát hiện xu hướng nhỏ hơn. Câu "không hội tụ" trong luận văn được thay bằng phát biểu đo được này.
