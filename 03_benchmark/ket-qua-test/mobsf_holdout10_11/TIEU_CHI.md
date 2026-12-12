# Đối chứng MobSF trên 10 ứng dụng holdout đợt 10–11 — tiêu chí ghi TRƯỚC khi quét (2026-12-12)

## Mục đích
Phép đối chứng ở mục 3.5 (MobSF 5,0% so với apiscan 17,2%, hiệu +12,2 điểm %, KTC +5,0 … +28,3) đo trên 19 ứng dụng mà
apiscan **đã dùng để chỉnh luật**, nên nghiêng về phía apiscan. Thực nghiệm này lặp lại phép so trên 10 ứng dụng holdout
đợt 10–11, nơi luật apiscan đã đóng băng trước khi gặp ứng dụng (`m3_holdout10/`, `m3_holdout11/`, bộ luật v1). Cả hai công
cụ đều chưa từng được chỉnh trên 10 ứng dụng này.

## Đối tượng (đóng băng)
| Ứng dụng | APK | SHA-256 |
|---|---|---|
| Organic Maps | `app.organicmaps_26092932.apk` | `654a736d43317084f13560281fe7013f869800610e9d6036b6789d9c9e07f8bc` |
| OpenTracks | `de.dennisguse.opentracks_6766.apk` | `f63ed60e2a4f1b3d878671bfde2150ceaa89e484618b91390500e1a583694cc1` |
| FlorisBoard | `dev.patrickgold.florisboard_117.apk` | `d8ef30b212730e7c005250f3f9a8bcee4afd1605b66efaa15f7f59a89cffa9b5` |
| Etar | `ws.xsoh.etar_57.apk` | `dae01d93c8920aa63845868db2190bcc4aa6ff8410b1289de1ce27b1bb89c599` |
| MuPDF viewer | `com.artifex.mupdf.viewer.app_270.apk` | `18c1f0b47d89870ddbf3b93d4f4d444e479c686377c696ef54dbe0e73a7b0a0e` |
| Binary Eye | `de.markusfisch.android.binaryeye_182.apk` | `6dd3737392fe2df47caa70a4df735fc7ea37c00e4fc328b7980aea428268cd3f` |
| KDE Connect | `org.kde.kdeconnect_tp_13702.apk` | `277b31e8e4ffa50e1f7d157bcefe5f41d7050675a2d554b81a6a47e97d2d3aab` |
| OpenKeychain | `org.sufficientlysecure.keychain_60400.apk` | `f88374b9113aa9ddba865258bd989eb3ac2ca1577d92e59d6e84228e080674ce` |
| Tasks.org | `org.tasks_151202.apk` | `ed972cc1cec3456a11992435a3fcf132d1311f1e8dfd27758265122fbc206ce0` |
| VLC | `org.videolan.vlc_13070206.apk` | `e748c3e0bb9ec447f3e49f71d5c73e0b48c2c0309faa7fb79806d3afb5601b66` |

- **MobSF v4.5.3**, Docker `opensecurity/mobile-security-framework-mobsf:v4.5.3`, cấu hình mặc định, chỉ phân tích tĩnh qua
  REST API ở 127.0.0.1 (`04_code/scripts/mobsf_batch.py`). Phép so trên 19 ứng dụng dùng v4.5.4 (khi đó là `latest`);
  Docker Hub không còn tag v4.5.4, v4.5.3 là bản gần nhất có tag. Ghi rõ khác biệt này khi báo cáo.
- **apiscan**: không chạy lại; dùng nguyên `m3_holdout10/v1/*/report.json` và `m3_holdout11/v1/*/report.json` cùng nhãn đã
  gán lúc đo holdout (`03_benchmark/ground-truth/<app>_labels.json`). Gộp hai đợt: 14/101 (13,9%), ≥ medium 14/63 (22,2%).

## Đơn vị và mẫu
- Đơn vị cảnh báo MobSF giống mục 3.5 (`compare_mobsf.mobsf_units`): mỗi cặp (luật, tệp) ở phần mã, mỗi mục manifest, NSC,
  chứng chỉ; chỉ mức high/warning. Cờ "trong phạm vi" theo `meta.scope` trong báo cáo v1 của apiscan cho cùng ứng dụng.
- Nếu tổng số đơn vị ≤ 100: gán nhãn tất cả. Nếu > 100: rút ngẫu nhiên 100 đơn vị không hoàn lại, `random.Random(42)`, từ
  danh sách xếp theo thứ tự ứng dụng như bảng trên rồi theo thứ tự MobSF trả về (giống `compare_mobsf.py sample`).

## Gán nhãn
- Cùng định nghĩa TP/FP và cùng quy ước như `ground-truth/mobsf_sample_labels.json` và nhãn apiscan: TP = điểm yếu có thật
  trong bản phát hành; cấu hình cleartext/tin CA người dùng ở cấp toàn ứng dụng tính là TP (quy ước chính); mục có thể tranh
  luận gắn `borderline`. Mỗi nhãn kèm lý do đọc từ mã dịch ngược hoặc Manifest.
- Nhãn được đề xuất kèm lý do, sinh viên (người gán nhãn của đồ án) xác nhận trước khi tính kết quả cuối. Hạn chế đã biết,
  giống mục 3.5: người gán nhãn biết nhãn apiscan của cùng ứng dụng.
- Một đơn vị MobSF trùng đúng vị trí với một cảnh báo apiscan đã có nhãn thì lấy lại nhãn đó (ghi `nhan_tu_apiscan: true`).

## Chỉ số và cách kết luận (ghi trước)
1. Precision MobSF trên mẫu: Wilson 95% và bootstrap theo ứng dụng (B = 10.000, seed 1, như `phan_tich_bo_sung`).
2. Hiệu precision apiscan (v1, mọi cảnh báo, 14/101) − MobSF, bootstrap ghép cặp theo ứng dụng, cùng B và seed.
   - KTC 95% của hiệu > 0: "apiscan cao hơn MobSF trên ứng dụng chưa chỉnh luật".
   - KTC chứa 0: "không phân biệt được trên 10 ứng dụng này".
   - KTC < 0: "MobSF cao hơn".
   Báo cáo cả ba trường hợp như nhau; không đổi đơn vị, mẫu hay quy ước sau khi thấy kết quả.
3. Phụ: số đơn vị high/warning của MobSF so với 101 cảnh báo apiscan; trong 14 TP của apiscan, bao nhiêu MobSF báo ở mức
   high/warning; thời gian quét mỗi ứng dụng.
4. Phép phụ (không dùng để kết luận): như (2) nhưng apiscan ở ngưỡng ≥ medium (14/63).
