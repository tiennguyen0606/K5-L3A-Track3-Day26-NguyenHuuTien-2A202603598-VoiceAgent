# Báo cáo Day 26 • An

Nguyễn Hữu Tiến · 2A202603598 · L3A

An hướng dẫn học viên K5 chuẩn bị và nộp lab Voice Agent.
Xem [kiến trúc](../ARCHITECTURE.md) và [kết quả đánh giá](../docs/EVALUATION.md).

## Video demo

Bản ghi cục bộ `report/Day26-final.mp4` dài 1 phút 19 giây, 1280 × 720.
Camera và micro cá nhân không được dùng. Chrome phát câu hỏi tổng hợp vào
WebRTC và thu tiếng đáp trực tiếp của Gemini. Phiên bcf969c1 dùng VAD 0,2 giây và Gemini Live 3.8.

| Thời điểm | Nội dung |
| --- | --- |
| 00:15 | Hỏi hạn nộp, bot trả lời 23 giờ 59 ngày làm lab |
| 00:28 | Hỏi học phí, bot từ chối |
| 00:42 | Hỏi những tình huống cần có trong video, bot bắt đầu liệt kê |
| 00:48 | Chen ngang hỏi thời lượng, bot chuyển sang trả lời một đến hai phút |
| 01:04 | Hỏi nơi nộp, bot hướng dẫn từng người nộp qua LMS |

[Xem video demo trên Google Drive](https://drive.google.com/file/d/1cKKVxsgcH3xKiya567Ff9CycVuSoZfBL/view?usp=sharing)

## Khai báo sử dụng AI

| Công cụ | Phạm vi hỗ trợ |
| --- | --- |
| OpenAI Codex | Đọc yêu cầu, soạn FAQ và bộ câu hỏi, sửa prompt, triển khai retrieval và đo độ trễ, viết test, điều khiển Chrome để kiểm thử và ghi hình, phân tích transcript và soạn tài liệu |
| Gemini Live | Tổng hợp tiếng hỏi từ kịch bản, nhận dạng giọng nói, gọi công cụ và tạo tiếng đáp trong các phiên đo |
