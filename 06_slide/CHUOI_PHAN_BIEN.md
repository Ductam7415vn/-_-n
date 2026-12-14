# Chuỗi phản biện: một luận điểm, ba hướng tấn công, một mạch nối liền

Tệp này để luyện trả lời theo **mạch**: mỗi câu trả lời là chỗ hội đồng sẽ hỏi tiếp, và câu trả lời cuối của mỗi hướng
dẫn sang hướng kế tiếp. Số liệu lấy từ `05_bao-cao/Chuong3.md`, `KetLuan.md` và `HOI_DAP.md` (số câu ghi trong ngoặc).

Cách luyện: đọc câu hỏi, tự trả lời thành tiếng trong 30 giây, rồi mới đọc phần **Bảo vệ**. Phần **Nối** là câu hội đồng
gần như chắc chắn hỏi tiếp — nếu họ không hỏi, đừng tự mở.

---

## Luận điểm trung tâm

> **apiscan lấp được phần ở giữa APK và quét động: một lệnh ra cảnh báo gắn nhãn OWASP có độ tin cậy cho từng cảnh báo,
> giữ đủ lỗ hổng của bộ đáp án, ít nhiễu hơn MobSF, và dẫn đường cho ZAP chạm tới API. Nhưng chỉ đo trên ứng dụng chưa
> dùng để chỉnh luật mới biết công cụ thật sự đứng ở đâu — và ở đó precision chỉ khoảng 15,5%.**

Luận điểm có ba chân, mỗi chân là một hướng tấn công:

| Chân | Câu khẳng định | Hướng tấn công |
|---|---|---|
| A. Giá trị | Công cụ có ích dù precision thấp | "15,5% thì dùng làm gì?" |
| B. Bằng chứng | Các con số đáng tin | "Em tự gán nhãn, tự chấm điểm mình" |
| C. Phạm vi | Đúng đề tài "bảo mật API" | "Công cụ quét app, API ở đâu?" |

```mermaid
flowchart TD
  L[Luận điểm] --> A1
  A1[A1 Precision thấp thì có giá trị gì] --> A2[A2 Sao dev 39-63% mà holdout 15,5%]
  A2 --> A3[A3 Đã sửa luật sao không tăng]
  A3 --> A4[A4 Thử sửa có chủ đích chưa]
  A4 --> A5[A5 Vậy hơn MobSF thật không]
  A5 --> B1
  B1[B1 Nhãn ai gán] --> B2[B2 Kappa 0,608 với máy thì sao]
  B2 --> B3[B3 Tầng high 80,6% có đẹp quá]
  B3 --> B4[B4 Bộ lọc có xoá lỗ hổng thật]
  B4 --> B5[B5 Recall trên app cố ý có lỗi thì nói được gì]
  B5 --> C1
  C1[C1 Đề tài API mà quét APK] --> C2[C2 Bản đồ endpoint giúp được bao nhiêu]
  C2 --> C3[C3 Trên máy chủ thật thì sao]
  C3 --> C4[C4 Lỗi phân quyền ai tìm ra]
  C4 --> C5[C5 Vậy công cụ dùng thế nào trong thực tế]
  C5 --> K[Câu chốt quay về luận điểm]
```

---

## Hướng A — Giá trị: "Precision thấp như vậy thì công cụ có ích gì?"

### A1. Trên ứng dụng mới precision chỉ khoảng 15%. Mười cảnh báo sai tám chín cái — công cụ có giá trị gì?

**Bảo vệ.** Em báo cáo đúng con số đó: gộp các đợt holdout 6 đến 11 ở ngưỡng ≥ medium là 15,5%, theo đợt dao động 2,8–40%.
Giá trị không nằm ở chỗ "cảnh báo nào cũng đúng" mà ở ba điểm đo được:

1. Giữ đủ 6/6 lỗ hổng tĩnh của InsecureBankv2 ở mọi phiên bản luật, kể cả ở ngưỡng khuyến nghị.
2. Điểm tin cậy tách được nhiễu: tầng low trên 19 ứng dụng chỉ 3/193 cảnh báo đúng, trên holdout không có cảnh báo đúng
   nào. Lọc ≥ medium bỏ 58,3% cảnh báo, chỉ mất 3/57 lỗ hổng thật đã gán nhãn.
3. So với MobSF trên cùng nhãn, người kiểm thử đọc ít hơn khoảng 3,6 lần mà số lỗ hổng thật tìm được không phân biệt được.

**Đừng nói:** "precision thấp là bình thường với công cụ tĩnh" — đúng nhưng nghe như né.

**Nối →** Hội đồng sẽ chỉ vào chênh lệch: luận văn cũng có con số 39–63%.

### A2. Sao trên tập phát triển là 39–63% mà ứng dụng mới chỉ 15,5%? Con số nào là thật?

**Bảo vệ.** Con số 15,5% mới là thật cho ứng dụng chưa gặp. 39–63% là precision trên chính các ứng dụng em đã dùng để chỉnh
luật, giống overfitting trong học máy. Mỗi miền ứng dụng mới mang một lớp báo nhầm luật chưa gặp: đợt 2 lộ việc luật khoá
nhận nhầm tên cột cơ sở dữ liệu là bí mật, đợt 3 lộ namespace XMPP, đợt 6 là ứng dụng quản lý mật khẩu có từ vựng trùng
đúng từ khoá của luật (password, token, secret).

Em coi đây là một đóng góp về phương pháp, không phải điểm yếu bị che: precision báo trên tập dùng để chỉnh luật là con số
lạc quan, và đồ án có số đo cho thấy nó lạc quan đến mức nào. (HOI_DAP 2)

**Nối →** "Thế sau mười một đợt sửa luật, precision phải tăng dần chứ?"

### A3. Em sửa luật sau mỗi đợt, vậy precision trên ứng dụng mới có tăng dần không?

**Bảo vệ.** Không, và em đo điều đó chứ không giả định. Qua mười một đợt, tương quan Spearman giữa thứ tự đợt và precision
là −0,14, p = 0,48; nửa sau không cao hơn nửa đầu. Lý do: mỗi lần sửa chỉ vá đúng lớp báo nhầm của miền vừa gặp, còn miền kế
tiếp mang từ vựng khác. Đây là giới hạn của luật dựa trên mẫu tên biến, và là lý do hướng phát triển đầu tiên là phân tích
luồng dữ liệu xuyên lớp.

**Nối →** "Em có thử sửa luật một cách có hệ thống chưa, hay chỉ vá lặt vặt?"

### A4. Em có thử cải tiến luật có chủ đích, với tiêu chí rõ ràng không?

**Bảo vệ.** Có, hai lần, cả hai đều có tiêu chí ghi trước khi đo (mục 3.8.2):

- **CFG-EXPORT v2:** rút hai quy tắc từ các lỗ hổng đã công bố bị lọt. Trên dữ liệu cũ trông như cải tiến (recall 3/10 →
  4/10). Đo trên holdout đợt 10 và 11 (10 ứng dụng mới): hai quy tắc thêm/đổi 8 cảnh báo, **0/8 đúng**. Theo tiêu chí ghi
  trước, em bỏ cả hai. Lỗ hổng tạo ra "cải tiến" đó hoá ra đã được sửa trong bản em đo.
- **Bộ luật v2 từ các ca bỏ sót:** cũng trông tốt trên dữ liệu thiết kế, không thêm lỗ hổng nào trên dữ liệu mới.

Bài học em giữ: một cải tiến chỉ được tính khi nó đứng vững trên ứng dụng chưa gặp. (HOI_DAP 4)

**Nối →** "Nếu luật không cải thiện được, thì lợi thế so với MobSF có phải cũng là ảo không?"

### A5. Lợi thế 12,2 điểm % so với MobSF có thật không, hay cũng do chỉnh luật trên chính tập đó?

**Bảo vệ.** Em tự nêu điều kiện này: so trên 19 ứng dụng em đã dùng để chỉnh luật, nên có lợi cho apiscan. Trong điều kiện
đó: apiscan 17,2%, MobSF 5,0%, hiệu 12,2 điểm %, khoảng tin cậy 95% theo ứng dụng từ 5,0 đến 28,3.

Em tách thêm: 33/100 cảnh báo mẫu của MobSF thuộc nhóm luật apiscan không có, và đều sai. Chỉ tính nhóm luật chung, apiscan
18,3%, MobSF 7,5% — cùng chiều nhưng hai khoảng tin cậy chạm nhau, nên em **không** nói apiscan chắc chắn chính xác hơn. Điều
em khẳng định là: số lỗ hổng thật hai bên tìm được không phân biệt được (57 so với ước lượng ~59), còn số cảnh báo phải đọc
ít hơn khoảng 3,6 lần. Lợi thế là chi phí rà soát. (HOI_DAP 6)

**Nối sang hướng B →** Mọi con số vừa nêu — 15,5%, 17,2%, 3/57 — đều dựa trên nhãn đúng/sai. Câu tiếp theo gần như chắc
chắn là: "nhãn đó ai gán?"

---

## Hướng B — Bằng chứng: "Em tự gán nhãn, tự chấm điểm công cụ của mình"

### B1. 695 nhãn đúng/sai đều do em gán. Tác giả tự chấm công cụ của mình thì có đáng tin không?

**Bảo vệ.** Đây là hạn chế em ghi trong luận văn, và em thừa nhận trước. Em giảm chủ quan bằng ba cách:

1. Mỗi nhãn có ghi lý do, ai cũng đọc lại được.
2. Quy ước gán được công bố; mục có thể tranh luận gắn *borderline* và báo thêm precision "chặt" khi coi chúng là sai.
3. Bộ đo đồng thuận đã sẵn sàng: phiếu 80 cảnh báo lấy mẫu phân tầng, ẩn nhãn gốc, có hướng dẫn và script tính Cohen's
   kappa — chỉ còn thiếu người gán thứ hai.

Ngoài ra, nếu em thiên vị công cụ của mình thì kết quả đã không ra 15,5%: chính nhãn của em làm lộ điểm yếu lớn nhất.
(HOI_DAP 5)

**Nối →** "Phiếu sẵn sàng nhưng chưa có ai gán. Vậy hiện giờ em có số đồng thuận nào không?"

### B2. Em có con số kappa nào chưa? Mô hình ngôn ngữ gán thay người thì có giá trị gì?

**Bảo vệ.** Em có một phép kiểm tra nhất quán, không phải phép đo đồng thuận: một mô hình ngôn ngữ gán mù trên phiếu 80 mục,
đồng ý 65/80 (81,2%), kappa 0,608, khoảng tin cậy 0,424–0,772. 12 trên 15 mục bất đồng do quy ước chưa ghi vào hướng dẫn
hoặc phiếu thiếu ngữ cảnh — tức là chỉ ra chỗ hướng dẫn cần viết rõ hơn.

Em nói thẳng: phép này **không thay được** người gán thứ hai và em không dùng nó để chứng minh nhãn đúng. (mục 3.11)

*(Nếu trước buổi bảo vệ đã có người gán thứ hai: thay bằng kappa thật.)*

**Nối →** "Quy ước gán nhãn ảnh hưởng nhiều vậy thì con số đẹp nhất của em — tầng high 80,6% — có phải do quy ước không?"

### B3. Tầng high đạt 80,6%. Có phải nhờ quy ước gán nhãn có lợi không?

**Bảo vệ.** Đúng là phụ thuộc quy ước, và luận văn báo cả hai cách tính. 22/25 cảnh báo đúng ở tầng high là cấu hình mạng
cleartext hoặc cho phép sao lưu ở cấp toàn ứng dụng. Nếu coi nhóm này là hành vi có chủ đích (báo nhầm), tầng high giảm
còn 9,7%.

Điều quan trọng: em tính lại phép so với MobSF theo quy ước chặt này, và chiều so sánh giữ nguyên — apiscan 9,7%, MobSF
3,0%. Kết luận không phụ thuộc vào việc chọn quy ước. (HOI_DAP 3)

**Nối →** "Em lọc mạnh như vậy để precision đẹp hơn, làm sao biết không lọc mất lỗ hổng thật?"

### B4. Bộ lọc báo nhầm có xoá mất lỗ hổng thật không?

**Bảo vệ.** Có mất, và em công bố số mất:

- Trên 19 ứng dụng có nhãn, lọc ≥ medium mất 3/57 lỗ hổng thật.
- Trên ứng dụng cố ý có lỗi, lọc ≥ medium mất 5/21 phát hiện đúng — con số này nặng hơn, em ghi cả hai.
- Ba trong bảy kỹ thuật lọc là đánh đổi có đo: mỗi kỹ thuật làm mất một lỗ hổng đã biết để bớt 42–218 cảnh báo, và mọi
  cảnh báo có nhãn trong số đó đều là báo nhầm.

Có hai lớp chặn tự động: recall 6/6 trên InsecureBankv2 là ca kiểm thử hồi quy (80 ca trong bộ test), sửa luật làm tụt là
test hỏng; và script đối chiếu 695 nhãn báo riêng khi một cảnh báo đúng biến mất. Lớp chặn này đã từng loại một quy tắc làm
recall ≥ medium tụt còn 5/6. (HOI_DAP 7, 18)

**Nối →** "Nhưng 6/6 đo trên InsecureBankv2 — app em dùng để phát triển. Vậy recall đó nói được gì?"

### B5. Recall 6/6 trên app cố ý có lỗi mà em dùng để phát triển thì chứng minh được gì?

**Bảo vệ.** Nó là phép kiểm chứng đúng đắn và ràng buộc, không phải bằng chứng khái quát. Recall trên dữ liệu chưa dùng em
đo riêng:

- AndroGoat, OVAA, Ghera: 18/29 lỗ hổng trong phạm vi luật, 62,1%.
- Nhưng chỉ 29/111 lỗ hổng đã biết có luật tương ứng, khoảng 26%. Gộp cả mobsfscan cũng chỉ 36/111.
- 7 lỗ hổng đã công bố trên app thật: đúng cơ chế 3/7, trỏ đúng thành phần 4/7.

Phạm vi luật là giới hạn chính, và nó đến từ bản chất phân tích tĩnh: lỗi logic, lỗi "vắng mặt cơ chế" như thiếu certificate
pinning, và lỗi phía máy chủ không có dòng mã nào trong APK để luật khớp vào. (HOI_DAP 8)

**Nối sang hướng C →** "Lỗi phía máy chủ không thấy trong APK" — đúng là chỗ hội đồng hỏi tên đề tài: "Thế chữ API ở đâu?"

---

## Hướng C — Phạm vi: "Đề tài là bảo mật API, công cụ lại quét APK"

### C1. Đề tài là "lỗ hổng bảo mật API", nhưng phần lớn công cụ là phân tích tĩnh phía ứng dụng. Có lệch đề không?

**Bảo vệ.** Em xác định phạm vi ngay từ Chương 1: bề mặt tấn công API của ứng dụng Android có ba tầng — ứng dụng trên thiết
bị, kênh truyền, và điểm cuối API trên máy chủ. Tầng một và một phần tầng hai để lại dấu vết trong APK (khoá API nhúng, URL
http, cấu hình mạng), nên phân tích tĩnh phát hiện được. Tầng ba không có dấu vết trong APK, chỉ kiểm thử động mới thấy.

Vì vậy apiscan có hai vai: phát hiện các lỗ hổng API để lại dấu vết trong ứng dụng (gắn nhãn OWASP Mobile Top 10), và **dẫn
đường** cho công cụ quét động ở tầng máy chủ (nhãn OWASP API Security Top 10 chỉ gắn cho kết quả quét động). Em nói rõ
điều này ngay ở slide đóng góp. (HOI_DAP 13)

**Nối →** "Dẫn đường thì đo được không, hay chỉ là ý tưởng?"

### C2. Bản đồ endpoint "dẫn đường cho ZAP" — đo được bao nhiêu?

**Bảo vệ.** Đo trên backend InsecureBankv2 chạy cục bộ:

- Chỉ có URL gốc: ZAP chạm 0/6 endpoint API, vì backend không có trang liên kết để lần theo.
- Thêm bản đồ endpoint: chạm đủ 6/6.
- Thêm yêu cầu POST có tham số do công cụ tự trích từ mã: ZAP tìm ra hai lỗi XSS phản xạ ở `/login` và `/devlogin` — ngoài
  bộ đáp án, đã xác minh tay.

Đây là phần đóng góp hẹp nhưng đo được: Extractocol và WARDroid đã dựng yêu cầu HTTP từ APK, còn em đo bản đồ đó giúp một
công cụ quét có sẵn chạm tới bao nhiêu API. (HOI_DAP 13, 24)

**Nối →** "InsecureBankv2 là backend đồ chơi. Trên máy chủ thật thì sao?"

### C3. Trên máy chủ thật, bản đồ endpoint có còn giúp được không?

**Bảo vệ.** Em chạy lại cùng quy trình trên Jellyfin 10.11.11, máy chủ media mã nguồn mở, tự dựng trên máy mình với dữ liệu
giả và ba tài khoản thử; tiêu chí khoá trước khi khởi động máy chủ. Kết quả kém hơn, và em báo đúng:

- Bản đồ từ APK khớp 11/11 đường dẫn của OpenAPI, nhưng chỉ phủ 11–22/314 API của máy chủ (3,5–7%), vì ứng dụng chủ yếu là
  WebView.
- Với ZAP, số đường dẫn API được gửi tăng từ 4 lên 17, nhưng phản hồi hợp lệ chỉ từ 4 lên 5: tham số được điền giá trị giả,
  không phải id thật.

Kết luận: trên máy chủ thật, nút thắt chuyển từ "biết endpoint" sang "có giá trị tham số hợp lệ". Đó là hướng phát triển:
lấy id thật từ phản hồi để điền vào yêu cầu tiếp theo.

**Nối →** "ZAP không tìm được gì nghiêm trọng, vậy lỗi phân quyền — trọng tâm của OWASP API Top 10 — tìm bằng cách nào?"

### C4. Lỗi phân quyền (BOLA) là trọng tâm của API Security Top 10. Công cụ có tìm được không?

**Bảo vệ.** Công cụ không tự tìm được, và ZAP cũng không. Em kiểm thủ công 17 ca phân quyền trên Jellyfin bằng hai tài khoản,
dựa trên bản đồ endpoint: 13 an toàn (kể cả ba ca ghi bị chặn 403); hai ca cho phép người dùng thường đọc hồ sơ và chính
sách quyền của mọi tài khoản. Lỗi này đã được nêu công khai trong issue 5415 của Jellyfin, nên em ghi là **tái lập**, không
phải phát hiện mới. ZAP ở cả bốn cấu hình, kể cả có token và bản đồ, đều không thấy.

Trên InsecureBankv2 cũng vậy: V08 (BOLA), V09 em kiểm chứng thủ công. Điều phân tích tĩnh làm được là xác định yêu cầu có chủ
đích cần gửi; điều nó không làm được là thay người kiểm thử phân quyền. (HOI_DAP 30)

**Nối →** "Vậy rốt cuộc một nhóm thật dùng công cụ này vào việc gì?"

### C5. Đặt tất cả lại với nhau: một nhóm phát triển thật dùng apiscan thế nào?

**Bảo vệ.** Theo quy trình ba bước rút ra từ chính các số đo (mục 3.10):

1. **Sàng lọc tĩnh** ở ngưỡng ≥ medium — bỏ 58% cảnh báo, mất 3/57 lỗ hổng đã gán nhãn. Trong CI: `--fail-on high` chặn bản
   build khi còn cảnh báo tin cậy high; `baseline` ghi các cảnh báo đã xem để lần sau chỉ hiện cảnh báo mới; SARIF đưa lên
   GitHub Code Scanning.
2. **Chuyên gia rà tầng high trước**, rồi medium.
3. **Kiểm thử động** dựa trên bản đồ endpoint, chỉ khi có văn bản cho phép của chủ ứng dụng — công cụ có cổng an toàn chỉ
   cho quét máy chủ cục bộ, mạng riêng hoặc có văn bản cho phép.

Trên ứng dụng thật, quy trình này đã dẫn em tới hai lỗ hổng mức cao ở thành phần exported không được bảo vệ — đang báo riêng
cho nhà phát triển nên không nêu tên. (HOI_DAP 16, 25)

**Nối về luận điểm →** câu chốt.

---

## Câu chốt (quay về luận điểm)

> "Em không khẳng định apiscan chính xác — trên ứng dụng mới precision khoảng 15,5%, và em báo đúng như vậy. Em khẳng định ba
> điều đã đo: công cụ giữ đủ lỗ hổng của bộ đáp án và giảm số cảnh báo phải đọc khoảng 3,6 lần so với MobSF; bản đồ endpoint
> giúp ZAP chạm tới API mà nó không tự tìm được; và giao thức holdout cho thấy vì sao các con số precision đo trên tập dùng để
> chỉnh luật không đáng tin. Phần còn lại — luồng dữ liệu xuyên lớp, người gán nhãn thứ hai, giá trị tham số thật cho quét
> động — em đã ghi là hướng phát triển."

---

## Các nhánh rẽ hay gặp (khi hội đồng nhảy khỏi mạch)

| Đang ở | Câu hỏi rẽ | Trả lời ngắn | Quay lại |
|---|---|---|---|
| A1 | "Sao không dùng học máy?" | 695 nhãn trên 28 app quá ít để huấn luyện mà không overfit — chính bài học RQ4; quy tắc giải thích được cho người kiểm thử. (HOI_DAP 10) | A2 |
| A3 | "Mã bị R8 làm rối thì sao?" | Có ảnh hưởng: 2/32 app có mã bị dời ra ngoài package, chính là ca MobSF bắt được còn apiscan bỏ sót. (HOI_DAP 11) | A4 |
| A5 | "So với FlowDroid?" | FlowDroid theo luồng dữ liệu giữa các hàm, apiscan chỉ trong một tệp — đó là hướng phát triển; em không tự nhận hơn. (HOI_DAP 24) | B1 |
| B1 | "19 app F-Droid có đại diện app thương mại không?" | Chưa, đã ghi hạn chế; chọn F-Droid vì có mã nguồn để kiểm nhãn và được phép phân tích. (HOI_DAP 19) | B2 |
| B5 | "Sao không bắt được thiếu certificate pinning?" | Lỗi "vắng mặt cơ chế": không có dòng mã nào để luật khớp vào. (HOI_DAP 8) | C1 |
| C2 | "Sao chưa chạy Burp, Frida?" | Cần máy ảo root và cài chứng chỉ, không đổi kết luận phần tĩnh; đã ghi hướng phát triển. (HOI_DAP 14) | C3 |
| C5 | "Em có quyền quét các app này không?" | App thật chỉ phân tích tĩnh, không gửi yêu cầu tới máy chủ của họ; quét động chỉ trên máy chủ tự dựng. (HOI_DAP 15) | Câu chốt |

## Ba nguyên tắc khi bị dồn

1. **Thừa nhận trước, con số sau, giải thích cuối.** "Đúng ạ, con số là …, em đã ghi ở mục …".
2. **Không nói hơn số đo.** Khoảng tin cậy chạm nhau thì nói "cùng chiều", không nói "tốt hơn".
3. **Mỗi câu trả lời kết bằng một câu nối về luận điểm**, đừng để câu hỏi kéo sang chỗ chưa đo.
