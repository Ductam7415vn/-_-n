# Đối chứng recall apiscan với mobsfscan trên AndroGoat, OVAA, Ghera — ghi TRƯỚC khi chạy (2026-12-11)

## Mục đích
Đối chứng MobSF ở mục 3.5 bị lệch vì apiscan đã được chỉnh luật trên chính 19 app. AndroGoat, OVAA, Ghera chưa dùng để chỉnh
luật của apiscan v1 và không liên quan tới mobsfscan, nên so recall trên cùng 111 lỗ hổng là phép so công bằng hơn.

## Công cụ
mobsfscan 1.2.0 (PyPI, phần phân tích mã tĩnh tách riêng của MobSF, tác giả Ajin Abraham), cấu hình mặc định,
`mobsfscan --json --type android <thư mục mã>`. **mobsfscan chỉ quét mã nguồn**: không đọc Manifest, network security config
hay tài nguyên — các mục đó trong MobSF đầy đủ do module khác đảm nhiệm. Đầu vào là mã JADX của chính lần giải nén mà apiscan
đã dùng, giới hạn trong cùng phạm vi package mà apiscan tự suy (để so cùng phạm vi mã).

## Đáp án và ánh xạ
Dùng lại 111 mục của `../dap_an.json` (đã khoá). `anh_xa_mobsfscan.json` ghi, cho mỗi mục, các luật mobsfscan mô tả đúng cơ
chế — chọn **chỉ từ mã luật mobsfscan và mô tả lỗ hổng**, trước khi chạy. Mục không có trong ánh xạ là ngoài phạm vi của
mobsfscan.

## Cách chấm
Mục trong phạm vi được tính phát hiện nếu có cảnh báo của một luật đã ánh xạ ở đúng vị trí: Ghera — bất kỳ đâu trong phạm vi
app; AndroGoat/OVAA — ở lớp của bài tập/thành phần đã xác định khi chấm apiscan (`../KET_QUA.md`, mục "Chấm tay"), hoặc lớp
mà README nêu. Báo cáo cho mỗi công cụ: số mục trong phạm vi, số phát hiện, recall; số mục được ít nhất một công cụ phát
hiện; tổng số cảnh báo mỗi công cụ đưa ra trên ba tập (chi phí đọc). Ghera Secure: luật đã ánh xạ còn cảnh báo hay không.
