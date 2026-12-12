# Thực nghiệm 3 — mã app bị R8 dời ra ngoài phạm vi (2026-12-12)

Script `r8_pham_vi.py`, output `r8_ket_qua.txt`, `r8_ket_qua.json`. 32 app: 28 app thật + AndroGoat, OVAA, InsecureShop, DVBA.

- **Dấu hiệu A (ghi trước): tệp ngoài phạm vi tham chiếu lớp R của package trong phạm vi** — 2.299 tệp, 11 cảnh báo v1.
  Kiểm tra hai app có nhiều tệp nhất (Aegis, Conversations): các tệp này nằm ở `com/google`, `androidx/appcompat`,
  `androidx/preference`… tức là **mã thư viện**. JADX quy đổi mọi mã tài nguyên về lớp R của app (R không còn tách theo thư
  viện sau khi dựng), nên tham chiếu R không phân biệt được mã app với mã thư viện. **Dấu hiệu A không đo được điều cần đo.**
- **Dấu hiệu B (thăm dò, thêm sau khi ghi tiêu chí): tệp ở package làm rối (mọi đoạn tên ≤ 2 ký tự) ngoài phạm vi, được mã
  trong phạm vi import trực tiếp** — chỉ 2/32 app có: Tusky (408 tệp, 1 cảnh báo v1: MD5 ở `ha/g.java`) và DVBA (31 tệp,
  0 cảnh báo; chứa lớp `c.b.a.e` với khoá XOR "amazing", vốn không có luật nào bắt được dù nằm trong phạm vi).

Kết luận: trên tập ứng dụng F-Droid, việc R8 dời mã app ra ngoài phạm vi chỉ xảy ra ở 2/32 app và chỉ làm mất tối đa 1
cảnh báo của bộ luật hiện tại. Hạn chế này nhỏ về số lượng trên tập đã đo, nhưng sẽ lớn hơn ở ứng dụng thương mại làm rối
mạnh (chưa đo được). Ca bỏ sót ở đối chứng MobSF (mục 3.5) và DV01 cho thấy khi nó xảy ra, nó che đúng mã nhạy cảm.
