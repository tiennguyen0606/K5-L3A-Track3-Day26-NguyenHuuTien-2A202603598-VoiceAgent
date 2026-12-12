# Hướng dẫn nộp lab Voice Agent K5

Nguồn nội bộ: SUBMISSION.md, RULES.md, CHECKPOINTS.md và RUBRIC.md.

## Làm theo nhóm có bắt buộc không, quy mô nhóm thế nào?
Bạn có thể làm cá nhân hoặc lập nhóm hai đến ba người.

## Đặt tên repo cá nhân thế nào?
Dùng mẫu K5-L3A-Track3-Day26-HoTen-MSSV-VoiceAgent. Thay lớp, họ tên và mã sinh viên của bạn. Viết tên không dấu, không khoảng trắng.

## Nhóm dùng repo của ai?
Cả nhóm dùng chung một repo của trưởng nhóm. Thay phần họ tên và mã sinh viên trong mẫu cá nhân bằng tên nhóm.

## Phân công trong TEAM.md cần ghi gì?
Nếu làm nhóm, ghi rõ từng thành viên và phần việc của người đó trong TEAM.md.

## Hạn nộp bài lúc nào?
Hạn là 23 giờ 59 ngày làm lab theo giờ Việt Nam.

## Gia hạn tối đa bao lâu?
Coach có thể gia hạn tối đa 48 giờ.

## Nộp link repo lên LMS ra sao?
Từng người tự nộp đường dẫn repo lên LMS. Các thành viên cùng nhóm nộp cùng một đường dẫn.

## Video demo dài bao lâu?
Quay màn hình có tiếng từ một đến hai phút.

## Video demo cần tình huống nào?
Cho thấy bot trả lời đúng, từ chối câu ngoài phạm vi và phản ứng khi bạn ngắt lời.

## Chia sẻ video trên Google Drive thế nào?
Bật quyền xem cho bất kỳ ai có đường liên kết. Thử mở bằng cửa sổ ẩn danh trước khi nộp.

## Dán link video ở đâu, có đưa bản ghi âm lên Git không?
Dán liên kết tệp Google Drive vào report/README.md. Không đưa video hay bản ghi âm vào Git.

## Khai báo sử dụng AI ở đâu?
Trong report/README.md, ghi tên công cụ AI và phần việc được hỗ trợ. Bạn phải giải thích được nội dung đã nộp.

## Bảo vệ API key thế nào?
Chỉ lưu khóa trong tệp .env và không commit tệp này. Nếu lỡ commit, hãy thu hồi khóa tại nhà cung cấp ngay, chỉ xóa commit là chưa đủ.

## Được trích transcript vào báo cáo không?
Chỉ đưa trích đoạn vào docs/EVALUATION.md sau khi xóa thông tin cá nhân. Phải dùng dữ liệu đo thật.

## Knowledge base tối thiểu bao nhiêu mục?
Viết ít nhất 15 mục trong knowledge/faq.md. Mỗi mục có tiêu đề cấp hai và câu trả lời bên dưới.

## Bộ câu hỏi eval cần bao nhiêu câu?
Chuẩn bị ít nhất 15 câu trong eval/questions.json. Ít nhất ba câu ngoài phạm vi có giá trị expect là null.

## Ngưỡng retrieval accuracy là bao nhiêu?
Cần đạt ít nhất 80 phần trăm khi chạy voice-agent eval. Lệnh này chỉ đo khả năng tìm đúng mục hoặc không trả kết quả.

## Tuning cần thử bao nhiêu cấu hình?
Thử ít nhất ba cấu hình với cùng năm câu hỏi trở lên. Ghi số đo thật và lý do lựa chọn ở mục bốn của ARCHITECTURE.md.

## Điểm bonus tối đa bao nhiêu?
Phần nâng cao cộng tối đa mười điểm. Tổng điểm sau khi cộng không vượt quá một trăm.

## Kiểm tra trước khi nộp bằng lệnh nào?
Chạy ruff check ., pytest -q và voice-agent submission-check. Kiểm tra thêm trạng thái CI trên GitHub và quyền xem video.
