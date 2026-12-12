# An • Trợ lý nộp bài Day 26

## 1. Luồng hội thoại

An giúp học viên K5 kiểm tra yêu cầu nộp lab, tiêu chí đánh giá và cách chia sẻ demo.
Không tra cứu tài khoản, điểm cá nhân hay lịch của khóa khác.

Cấu hình dùng để đánh giá là Gemini Live. Khi đặt `GEMINI_LIVE_MODEL=gemini-3.8-live`,
Pipecat chuyển âm thanh trực tiếp cho model và nhận lại tiếng nói. Silero chạy
trên máy. Bot tắt VAD của Gemini để chỉ dùng một nguồn quyết định lúc kết thúc lượt.
Chiến lược SpeechTimeout không cộng thêm thời gian chờ sau Silero.

```text
Mic → WebRTC → Silero + bộ gom lượt → Gemini Live ⇄ search_knowledge → FAQ
                                         ↓
Loa ← WebRTC ←────────────────────── tiếng nói
```

`on_user_turn_message_added` lưu bản chép lời khi model gửi về, có thể sau
sự kiện hết lượt. `on_assistant_turn_stopped` lưu câu bot và cờ bị ngắt.
Observer ghi độ trễ vào cùng tệp JSONL trong logs.

## 2. Cấu hình

| Thành phần | Lựa chọn | Lý do |
| --- | --- | --- |
| Gemini Live | gemini-3.8-live, giọng Kore | Một phiên xử lý giọng nói hai chiều và gọi tool |
| Phát hiện giọng nói | Silero, confidence 0,7, cho phép chen ngang | Thử ba thời gian chờ trên cùng âm thanh |
| FAQ | 20 mục, top 3, ngưỡng 0,32 | Ngưỡng tốt nhất trong ba mức thử offline |

### Bonus E — Speech-to-speech

Để trống `GEMINI_LIVE_MODEL` để quay lại cascade OpenAI
(gpt-4o-transcribe → gpt-4.1-mini → gpt-realtime-2.1-mini, marin).
Hai chế độ dùng chung tool, FAQ và quy tắc từ chối. Gemini còn nhận danh sách
tiêu đề để tìm kiếm từng ý riêng. Nội dung trả lời phải lấy từ tool.
OpenAI trả HTTP 429 credit_balance_exhausted trước khi đo. Vì vậy chưa thể
so sánh thực nghiệm độ trễ, chi phí và chất lượng giữa hai nhà cung cấp.
Cả hai chế độ đều gửi giọng nói cho nhà cung cấp tương ứng.

## 3. Grounding và bonus A

Tài liệu lấy từ [quy định](RULES.md), [hướng dẫn nộp](SUBMISSION.md),
[rubric](RUBRIC.md) và [checkpoints](CHECKPOINTS.md).
Prompt yêu cầu tra cứu trước mọi câu hỏi kiến thức, từ chối khi không tìm được
hoặc kết quả lệch ý. Đây là chỉ dẫn cho LLM, vẫn cần nghe lại để xác minh.

`KeywordKnowledgeBase` giữ thuật toán IDF trên âm tiết và cặp âm tiết.
`KnowledgeBase.search` lấy điểm cao hơn giữa điểm cũ và cosine trên vector thưa
của câu hỏi và tiêu đề. Trong `vectors.py`, các cụm tương đương như “deadline”
và “hạn nộp” dùng chung một chiều. Trọng số IDF tính trên tiêu đề, vector được
chuẩn hóa L2 và lưu trong RAM. Chỉ dùng cosine khi hai bên có chung khái niệm.
Đây là biểu diễn thủ công theo miền, không có mô hình embedding huấn luyện sẵn.
Từ đồng nghĩa chưa khai báo có thể bị bỏ sót.

## 4. Tuning

Đã thử ba ngưỡng trên cùng 33 câu trong [bảng đánh giá](docs/EVALUATION.md).
Chọn 0,32 vì loại được ba kết quả ngoài phạm vi ở 0,2 và giữ được bốn câu bị bỏ ở 0,4.

Dùng Chrome headless trên Windows và WebRTC cục bộ. Phát cùng năm bản ghi
tổng hợp tiếng Việt (giọng Puck) cho các câu 1, 5, 9, 16 và 26 theo thứ tự.
Mỗi lần khởi động lại server với một giá trị `VAD_STOP_SECS`.
Độ trễ ở bảng tính từ sự kiện hết lượt, vì vậy cần cộng thời gian VAD khi
so sánh cảm giác chờ từ lúc thực sự ngừng nói. Kiểm tra nội dung trả lời
và cờ interrupted trong transcript, không suy ra chất lượng micro thật.

| VAD (s) | TB / p90 (ms) | Bot bị ngắt | Đúng / 5 | Phiên |
| ---: | ---: | ---: | ---: | --- |
| 0,2 | 1313,5 / 1432,0 | 0 | 5/5 | 865b3263 |
| 0,4 | 1383,3 / 1749,7 | 0 | 5/5 | a9dd93eb |
| 0,6 | 1507,7 / 1798,2 | 0 | 5/5 | 8177adf7 |

Chọn **0,2 giây** vì có trung bình và p90 thấp nhất khi cùng đạt 5/5 ý chính.
Câu 16 hỏi số lượng câu ngoài phạm vi. Phiên 0,6 trả đúng ba nhưng nói
“giá trị rỗng” thay vì đọc rõ null. Không lượt nào có cờ interrupted.
Cờ này đo bot bị ngắt, không đo trực tiếp bot cắt lời người dùng.
Chưa có bài thử người thật ngập ngừng giữa câu. Khi nghỉ dài, 0,2 giây
có thể tách sớm hơn 0,4 giây. Với năm lượt, p90 là giá trị lớn nhất.
Các phiên chạy khác thời điểm, có lúc chạy đồng thời với phiên khác,
nên chênh lệch còn chịu ảnh hưởng của tải máy, mạng và dịch vụ.

Tái tính từng phiên bằng `voice-agent latency logs/transcript-865b3263.jsonl`
và thay ID tương ứng ở máy đã đo. Bỏ những phiên lỗi khởi động không đủ năm lượt.

## 5. Xử lý lỗi và bonus C

- Ngoài phạm vi trả về found=false nếu mọi điểm dưới ngưỡng. Khi STT mơ hồ, hỏi lại.
- Cho phép ngắt lời. Kiểm tra cờ interrupted trong log và nghe xem loa có dừng.
- Nếu lỗi 401, kiểm tra khóa cục bộ. Nếu 429 hoặc timeout, kiểm tra quota và mạng.
  Chưa có cơ chế tự đổi nhà cung cấp hoặc tự kết thúc khi im lặng.
- Observer ghép UserStoppedSpeakingFrame với BotStartedSpeakingFrame tiếp theo.
  Chỉ nhận lần chuyển đầu theo chiều downstream, hủy lượt chờ khi người dùng nói tiếp, bỏ lời chào không có cặp.
  Chênh lệch đồng hồ pipeline tính bằng nano giây, đổi sang ms. P90 là quan sát
  thứ ceil(0,9 × n) sau khi sắp tăng dần. Phép đo không gồm thời gian VAD chờ trước
  sự kiện dừng hay thời gian truyền và phát trên máy khách.
- Không đọc khóa thành tiếng. Log cục bộ chứa lời nói chuyển thành chữ, có thể có
  thông tin cá nhân. Chỉ đưa trích đoạn đã ẩn thông tin vào báo cáo.

## 6. Chạy lại

Windows, Python 3.14, pipecat-ai 1.18.0. Cài bằng `python -m pip install -e ".[dev]"`.
Chạy `ruff check .`, `pytest -q` và `voice-agent eval`.
Để thử giọng nói, làm theo [hướng dẫn Gemini Live](README.md).
Phiên đo dùng Python 3.14.5, Pipecat 1.18.0, google-genai 3.9.0 và Chrome.
WebRTC chạy trên loopback. Kết nối Gemini dùng mạng Internet của máy thử,
không kiểm soát băng thông. Không có bản ghi âm hoặc video trong Git.
