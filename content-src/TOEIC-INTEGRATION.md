# TOEIC practice v1 — hợp đồng dữ liệu cho Claude và Anti

Nguồn tự soạn, tham chiếu [cấu trúc TOEIC Listening & Reading của ETS](https://www.ets.org/toeic/about/listening-reading.html) (chỉ format, không sao chép câu hỏi). B1/B2 là nhãn ước tính, không quy đổi điểm TOEIC. Tất cả là pilot, chưa người duyệt độc lập. Kho này không phải đề thi chính thức hoặc đề mock kín; đáp án nằm trong JSON phía client.

## Build và tải theo nhu cầu

```sh
python3 tools/build_content.py
python3 tools/validate_content.py
python3 tools/test_content.py
```

- Đọc `content/manifest.json`, giữ nguyên schema v1 và các bank cũ. `banks.toeic` mới là mảng entry gồm path, sha256, bytes, id, part, level, title, count, split, version (thêm từ lô 9). Lọc catalog theo part/level, tải đúng path dưới content/ khi bắt đầu bài. Không tải cả kho (43 bộ sau lô 10).
- Mỗi set có id, version (integer), part, skill, level, title, split=practice, audio_mode (tts hoặc null), sources, items. Item gồm id, q, options, answer (index 0-based), explain_vi, tag; Part 6 có blank (1–4); Part 3/4/6/7 có evidence (mảng source_id, quote nguyên văn). Sources có id, title, turns (speaker, text) cho Listening, hoặc text cho Reading.
- Không dùng id hoặc đường dẫn từ đầu vào tùy ý; chỉ chọn từ manifest. Dùng content_revision hoặc hash để tránh dùng mẫu cũ sau update. Nếu cache cũ thiếu banks.toeic, hiển thị chưa có kho, không gọi AI sinh đề. Không dùng bank này làm đề VSTEP.
- Ngân hàng từ điển: `dict/index.json` giữ entries[form] -> danh sách card ID, decks[deckID] -> đường dẫn tương đối, thêm card_deck[cardID] -> deckID (tên chuẩn theo nhánh Claude từ lô 10; loader tương thích bản cũ qua ix.card_deck || ix.card_decks). Chỉ fetch các deck cần thiết. Nếu map chưa có (bản cũ), fallback an toàn theo cơ chế hiện tại. Với grammar chỉ fetch `grammar/<id>.json` sau khi kiểm path có trong manifest. Không tải cả ngân hàng trên mobile. Giữ metadata vocab/grammar (id, version, n, status và lvl/level; vocab có cat/topic) theo nhánh tích hợp Claude; Claude thêm /content/toeic/* vào _headers khi deploy.

## UI làm bài

| Part | Render / audio |
| --- | --- |
| 2 | TTS câu q, tiếp theo 3 phương án theo thứ tự lưu; hiển thị A/B/C, không lộ chữ trước khi nộp. |
| 3 | TTS lần lượt theo turns; khác giọng khi thiết bị hỗ trợ; 3 câu hỏi dùng chung hội thoại. |
| 4 | TTS một người nói; 3 câu hỏi cùng bài nghe. |
| 5 | Hiển thị câu có _____ và 4 đáp án. |
| 6 | Hiển thị cả văn bản có [1]–[4], ánh xạ item.blank; không điền đáp án trước khi nộp. |
| 7 | Hiển thị 1–3 tài liệu cùng bộ câu hỏi. |

- Luyện nghe: dùng SpeechSynthesis hiện sẵn trong trình duyệt; không tích hợp API TTS trả phí. Kiểm tra hỗ trợ và en voice; nếu không có audio, cho xem script ở chế độ đọc hỗ trợ, không ghi như kết quả nghe chuẩn. Dừng TTS khi rời bài; tránh tự playback khi resume; transcript hiện sau nộp hoặc tự chọn chế độ hỗ trợ. 
- Chấm offline `selectedIndex === item.answer`, trả số đúng/tổng, giải thích tiếng Việt, hiển thị evidence tương ứng sau nộp. Không quy đổi 10–990, không khẳng định CEFR qua số đúng. Nếu UI shuffle options phải remap đáp án; Part 2 không shuffle độc lập với audio. 
- Lưu bài dở, selectedIndex theo ID + version, điểm lần đầu/làm lại, thời gian, lỗi sai theo tag, chế độ TTS/hỗ trợ. Định danh phiên học `toeic:<set-id>:v<version>`, lưu tách VSTEP; Claude chọn adapter tiến độ hiện có thay vì tự thêm schema. Không lưu đáp án vào lịch sử trước khi nộp. Từ lô 9, sáu set Part 3/4 lô 8 có version 2 do đổi thứ tự phương án, giữ nguyên câu hỏi và đáp án đúng theo nội dung. Nếu version của bài dở khác version mới, giữ bản dở theo snapshot cũ hoặc cho người học bắt đầu lại có thông báo; tuyệt đối không áp dụng selectedIndex cũ vào thứ tự mới. Với catalog cũ thiếu version, lấy version từ set đã tải. Không thêm Gemini call.
- Part 1 chưa có ảnh hợp lệ; Part 3/4 hiện chưa có graphic-based questions và audio thật; Part 7 có single/double/triple ở quy mô mini. Chưa có bộ mock 200 câu, điểm chuẩn hóa, Speaking & Writing TOEIC. Không gọi kho này là full test.

## Các bước duyệt trước phát hành

1. Claude rebuild content/ trên nhánh tích hợp, giữ nguyên kiểm prompt_version kiểu int khi giải quyết conflict với main; test cache, version, self_check câu mở và lưu tiến độ. Không đổi runtime từ nhánh học liệu.
2. Anti test mobile 360/390/430px, khi có/không có giọng máy, playback/cancel, nộp bài và reveal, điều hướng Part 6/7, resume, dữ liệu offline, không phát sinh API AI.
3. Người duyệt đọc độc lập IPA, CEFR, độ tự nhiên và tính duy nhất của đáp án, script/ngữ cảnh; không nâng status tự động chỉ vì validator pass.
