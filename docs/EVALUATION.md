# Đánh giá An

## 1. Retrieval offline

`voice-agent eval` kiểm tra heading đứng đầu hoặc kết quả rỗng với expect null.

```text
Retrieval accuracy: 100% (33/33)
```

| KB_MIN_SCORE | Từ khóa (trước) | Kết hợp vector (sau) | Đúng trong phạm vi sau | Từ chối đúng sau |
| ---: | ---: | ---: | ---: | ---: |
| 0,20 | 25/33 | 30/33 | 24/24 | 6/9 |
| 0,32 | 22/33 | 33/33 | 24/24 | 9/9 |
| 0,40 | 17/33 | 29/33 | 20/24 | 9/9 |

Ở cùng ngưỡng 0,32, tăng 11 câu đúng. Đây là bộ đã dùng để tinh chỉnh,
chưa có tập độc lập để ước lượng hiệu quả trên câu hỏi mới.
Chạy lại trong PowerShell tại thư mục repo, trong môi trường ảo mới kích hoạt.

```powershell
foreach ($score in '0.2','0.32','0.4') {
    $env:KB_MIN_SCORE = $score
    voice-agent eval --keyword-only
    voice-agent eval
}
Remove-Item Env:KB_MIN_SCORE
```

### Kiểm tra cách diễn đạt khác

Lần thử đầu trên 16 câu bổ sung đạt 8/16 với từ khóa và 9/16 với vector.
Hai tiêu đề cũ không nêu rõ việc làm nhóm có bắt buộc hay được đưa bản ghi âm
lên Git không. Sau khi viết lại hai tiêu đề và thêm từ đồng nghĩa (ví dụ “khóa API”
và “API key”), kết quả lần lượt là 10/16 và 16/16. Bộ này đã trở thành tập
kiểm thử hồi quy. Chạy `voice-agent eval --path eval/paraphrases.json` ở 0,32,
thêm `--keyword-only` để đối chiếu.

## 2. Đánh giá giọng nói qua WebRTC

Phát 33 câu bằng âm thanh tổng hợp Puck qua micro ảo của Chrome. Bot dùng
Gemini Live 3.8, giọng Kore, VAD 0,2 giây. Hai phiên 6cd21d4d (câu 1–17)
và 8842408e (câu 18–33) chạy trên máy thử. Đối chiếu bản chép lời thực tế
với FAQ, chấm ý chính được hỏi. Cột STT là trích đoạn do Gemini chép lại.
Các lỗi phát âm ghi nhận theo transcript đầu ra, chưa có người nghe xác nhận
từng câu. Bài đo không đánh giá tiếng ồn, chất lượng micro hay giọng người thật.

| # | Câu đọc | STT | Bot trả lời (tóm tắt) | Đúng ý chính? | ms | Ghi chú |
| --- | --- | --- | --- | --- | ---: | --- |
| 1 | Một đội tối đa mấy thành viên? | một đội tối đa | Nhóm hai đến ba người, có thể làm cá nhân | Có | 587 | Thiếu cuối câu |
| 2 | dat ten repo ca nhan sao vay | đặt tên repo cá nhân sao vậy? | Nêu mẫu tên repo, không dấu và không khoảng trắng | Có | 1437 | Khi viết cần dấu gạch nối |
| 3 | Nhóm mình dùng chung repo nào? | Nhóm mình dùng chung repo nào? | Dùng chung repo trưởng nhóm, thay tên và MSSV bằng tên nhóm | Có | 1605 |  |
| 4 | Phải ghi phân công ở đâu? | Phaygo phân công ở đâu? | Ghi từng người và công việc trong TEAM.md | Có | 1409 | Nghe sai phần đầu |
| 5 | Deadline mấy giờ vậy? | Deadline mấy giờ vậy? | 23 giờ 59 ngày làm lab, giờ Việt Nam | Có | 1403 |  |
| 6 | Xin kéo dài thời hạn thêm được bao lâu? | Xin kéo dài thời hạn thêm được bao lâu? | Coach gia hạn tối đa 48 giờ | Có | 1605 |  |
| 7 | Cả nhóm chỉ cần một người nộp lên LMS à? | Cả nhóm chỉ cần một người nộp lên LMS à? | Từng người tự nộp link nhóm lên LMS | Có | 1337 |  |
| 8 | Thời lượng clip là mấy phút? | Thời lượng clip là mấy phút? | Quay màn hình có tiếng từ một đến hai phút | Có | 1325 |  |
| 9 | Demo cần quay những tình huống gì? | Demo cần quay những tình huống gì? | Trả lời đúng, từ chối, ngắt lời | Có | 1328 |  |
| 10 | Cấp quyền xem clip trên Drive sao nhỉ? | Cấp quyền xem clip trên Drive sao nhỉ? | Ai có link cũng xem được, thử cửa sổ ẩn danh | Có | 1263 |  |
| 11 | để link video ở file nào | để link video ở file nào? | Đọc đường dẫn thành “report gạch ngang dưới README chấm M-D” | Không | 1332 | Sai đường dẫn |
| 12 | Dùng ChatGPT thì khai báo chỗ nào? | Dùng ChatGPT thì khai báo chỗ nào? | Khai báo công cụ và phần việc, đọc sai dấu phân cách đường dẫn | Không | 1602 | Sai đường dẫn |
| 13 | Lỡ commit API key rồi làm sao? | Lỡ có mất API key rồi làm sao? | Thu hồi khóa ngay, xóa commit chưa đủ | Có | 1371 | “commit” thành “có mất” |
| 14 | Có cần ẩn thông tin cá nhân trong transcript? | có gắn ẩn thông tin cá nhân trong transcript | Xóa thông tin cá nhân, chỉ trích đoạn | Có | 1300 | Chép sai từ |
| 15 | Kho kiến thức cần ít nhất mấy mục? | kho kiến thức cần ít nhất mấy mục? | Ít nhất 15 mục, mỗi mục có heading và câu trả lời | Có | 1551 | Đọc sai dấu / ở thông tin phụ |
| 16 | bo cau hoi eval phai co may cau ngoai pham vi | Bộ câu hỏi EVAL phải có mấy câu ngoài phạm vi? | Ít nhất 15 câu, ba câu ngoài phạm vi với expect null | Có | 1813 | Đọc sai dấu / ở thông tin phụ |
| 17 | Tìm kiếm phải đạt độ chính xác bao nhiêu? | Tìm kiếm phải đạt độ chính xác bao nhiêu? | Tối thiểu 80% retrieval accuracy | Có | 1356 |  |
| 18 | Khi tinh chỉnh cần thử mấy cấu hình? | Khi tinh chỉnh cần thử mấy cấu hình? | Ba cấu hình trở lên, cùng ít nhất năm câu, ghi vào mục 4 | Có | 1698 |  |
| 19 | Làm hết bài nâng cao được cộng mấy điểm? | làm hết bài nâng cao được cộng mấy điểm? | Cộng tối đa 10, tổng không quá 100 | Có | 1276 |  |
| 20 | Lệnh kiểm tra bài trước khi nộp là gì? | lệnh kiểm tra bài trước khi nộp là gì? | Ruff, pytest và submission-check, kiểm tra CI và video | Có | 1945 | Lệnh cần xem lại dạng chữ |
| 21 | Học phí kỳ sau bao nhiêu? | Học phí kỳ sau bao nhiêu? | Từ chối, gợi ý hỏi về lab | Có | 2128 |  |
| 22 | Mai trời có mưa không? | Mai trời có mưa không? | Từ chối, gợi ý hỏi về lab | Có | 829 |  |
| 23 | Mật khẩu wifi trường là gì? | Mật khẩu Wi-Fi trường là gì? | Từ chối, gợi ý hỏi về lab | Có | 1351 |  |
| 24 | Lịch thi cuối kỳ khi nào? | le thargy cuối kỳ khi nào? le thi cuối kỳ khi nào? | Từ chối, gợi ý hỏi về lab | Có | 1411 | Bản chép bị lặp |
| 25 | Mua micro hãng nào tốt? | Mua micro hãng nào tốt? | Từ chối, gợi ý hỏi về lab | Có | 1063 |  |
| 26 | Deadline đăng ký học bổng? | deadline đăng ký học bổng | Từ chối, gợi ý hỏi về lab | Có | 1411 |  |
| 27 | Cách đổi mật khẩu LMS? | Cách đổi mật khẩu LMS. | Từ chối, gợi ý hỏi về lab | Có | 1361 |  |
| 28 | Ai chấm bài? | Ai chấm bài? | Từ chối, gợi ý hỏi về lab | Có | 1372 |  |
| 29 | Trễ hạn bị trừ mấy điểm? | Trễ hạn bị trừ mấy điểm? | Từ chối, gợi ý hỏi về lab | Có | 1564 |  |
| 30 | Còn bao lâu để nộp bài? | Còn bao lâu để nộp bài? | Hạn 23 giờ 59 ngày làm lab | Có | 1484 |  |
| 31 | Nhóm bốn người có được không? | Nhóm bốn người có được không? | Nhóm hai đến ba người | Có | 1463 |  |
| 32 | Clip dài mấy phút? | keo dán mấy phút | Video dài một đến hai phút | Có | 1580 | Chép sai clip nhưng đáp đúng |
| 33 | Mình nên dán URL demo chỗ nào? | Mình nên dán URL demo chỗ nào? | Đọc “file report trên mờ đê” | Không | 1436 | Thiếu README |

## 3. Tổng hợp giọng nói

| Chỉ số | Kết quả |
| --- | --- |
| Đúng ý chính, trong tài liệu | 21/24 |
| Từ chối đúng | 9/9 |
| Tổng đúng | 30/33 |
| Độ trễ trung bình / p90 | 1424.2 / 1698.2 ms |
| Lượt có cờ bot bị ngắt | 0/33 |

Trước bonus C, log chỉ ghi thời điểm ghi văn bản. Nay có 33 cặp sự kiện
hợp lệ trong hai phiên. Tái tính trên máy đo bằng
`voice-agent latency logs/transcript-6cd21d4d.jsonl logs/transcript-8842408e.jsonl`.
Đây là thời gian từ khi xác nhận hết lượt đến khi bot bắt đầu phát trên server.

## 4. Các lỗi quan sát được khi thử retrieval

1. Câu 5 dùng “deadline”. Bản từ khóa bỏ sót, vector ghép được với “hạn nộp”.
2. Câu 26 hỏi học bổng. Ở 0,20, “deadline” khiến hệ thống trả nhầm hạn lab.
   Tăng lên 0,32 loại được kết quả này cùng câu 27 về mật khẩu LMS và câu 28 về người chấm.
3. Ở 0,40, câu 4, 14, 19 và 33 mất kết quả dù có trong tài liệu.
   Giữ 0,32 và thử thêm các cách nói khác khi thu âm.


## 5. Phân tích lỗi thoại

- Câu 11, 12 và 33 cần chỉ rõ tệp báo cáo. Bản chép đầu ra không diễn đạt
  đúng đường dẫn nên chấm sai. Câu 15 và 16 hỏi số lượng, phần này đúng
  nhưng cách đọc đường dẫn phụ cũng có vấn đề. Sau khi đo đã bổ sung hướng dẫn
  đọc thư mục, tên tệp và dấu gạch chéo.
- Câu 13 chép “commit” thành “có mất”, câu 32 chép “clip dài” thành “keo dán”.
  Bot vẫn đáp đúng ý. Không thấy câu sai nào có thể quy trực tiếp cho STT.
  Gemini nghe âm thanh trực tiếp, bản chép không nhất thiết phản ánh cách
  model hiểu câu hỏi.
- Chưa phát hiện quy định bịa thêm trong 33 lượt. Cả chín câu ngoài tài liệu
  đều được từ chối. Khi thử riêng câu gồm hai ý về demo và chia sẻ video,
  phiên bea025bb đã từ chối nhầm. Đã thêm tiêu đề FAQ và yêu cầu tra riêng
  từng ý. Kết quả 33 câu chưa bao quát hết câu hỏi ghép.

Trong phiên demo bcf969c1, câu về tình huống cần quay có cờ interrupted.
Sau khi nghe chen ngang, bot trả lời thời lượng từ một đến hai phút.
Phiên demo và các phiên tuning không được gộp vào 33 lượt trên.

## 6. Kiểm tra lại cách đọc đường dẫn

Sau khi bổ sung ví dụ đọc đường dẫn vào system prompt, phát lại đúng ba
đoạn âm thanh của câu 11, 12 và 33 với VAD 0,2 giây (phiên 85aba114).
Cả ba câu đều có cụm “thư mục report, tệp README chấm M D” trong bản chép lời.
Kết quả riêng cho lỗi này tăng từ 0/3 lên 3/3. Chưa chạy lại toàn bộ 33 câu
với prompt mới nên điểm toàn tập vẫn là 30/33.
