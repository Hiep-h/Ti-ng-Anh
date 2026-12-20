# Lô 21 — Bộ phương pháp học và chiến thuật VSTEP (v1, draft)

## Phạm vi
30 micro-lesson tự soạn (A1:3, A2:7, B1:12, B2:8), 30 ví dụ có lời giải, 30 câu tự kiểm, 30 nhiệm vụ áp dụng, 48 liên kết học liệu (35 link unit VSTEP exact ID/version), 4 ngân sách học ngày và lịch ôn theo quy tắc. 6 foundation / 8 Reading / 6 Listening / 5 Writing / 5 Speaking. Mục tiêu: biết học như thế nào, hiểu chiến thuật, luyện được theo kế hoạch; không thêm câu hỏi ngân hàng thi hay đổi đáp án hiện có.

- `lessons.json`: mỗi lesson có prerequisite IDs, objective, estimated_minutes, steps, worked_example, formative_check, common_errors, apply và practice_links. Các ví dụ và tự kiểm công khai là tài liệu dạy; không phải đề thi kín, không làm evidence tăng mastery hoặc dự báo CEFR. UI có thể che lời giải cho tới lúc chọn đáp án, nhưng không coi file JSON là bảo mật. Đáp án VLE thật vẫn ở private/server.
- `policy.json`: format tham khảo, thứ tự level, ngân sách 15/30/45/60 phút, vòng học 7 ngày, review/mastery/planner, lỗi cần chữa, mode eligibility và nguồn.
- `tools/vstep_strategy.py`: kiểm catalogue + link ID/version trực tiếp từ content-src (không phụ thuộc content/ đã build); hàm thuần next_review và mastery là reference cho Claude port sang JS/server, không chạy production, không thay thế quy tắc RLS.
- `tools/test_vstep_strategy.py`: 8 test catalogue, SRS ngày, hard/again/easy/cap, thiếu bằng chứng, trùng family, score invalid. Chạy được ngay trên clean checkout; không cần build.
- Tất cả draft chờ Anti/Hiệp kiểm định; các lesson không tự xuất vào manifest hiện hành. Claude cần thêm adapter/schema mới sau review, giữ nguyên contract legacy. Không thêm API.

## Cách học và chữa lỗi

1. Đọc mục tiêu và ví dụ ngắn, làm câu tự kiểm không nhìn lời giải; nếu sai xem giải thích, tự nói lại vì sao, làm lại sau vài mục. Bước học có gợi ý không tính vào năng lực độc lập.
2. Bấm áp dụng để mở unit thực sự eligible, hoặc tự tạo câu/tự thu âm theo nhiệm vụ. Trước khi mở, xác minh ID/version, quyền và trạng thái approved/được chủ repo cho phép; Listening còn cần audio ready đúng hash. Không có bài hợp lệ → hiện thiếu học liệu, cho tiếp tục lesson hoặc chọn bài khác có cùng skill/tag và mức phù hợp, không tự sinh bài.
3. Sau nộp hợp lệ: xem evidence/giải thích, phân loại lỗi, đưa vào hàng ôn. Ghi lỗi có nguyên nhân cụ thể, ví dụ không hiểu từ vs tìm sai đoạn vs paraphrase vs thiếu thời gian; Writing/Speaking sửa theo rubric v2 và mẫu đúng version sau nộp. Không suy phát âm từ transcript.
4. Khi quay lại, dùng câu mới khác family để kiểm tra chuyển giao; không chỉ làm lại chính câu cũ. Ôn mục cũ thì có thể dùng lại câu cũ, nhưng tách khỏi mastery.
5. Kết thúc mỗi buổi: xác định một điểm đã học, một lỗi ưu tiên, một việc ngày mai. Luôn giữ attempt/draft dở. Nếu hôm nay nghỉ, lấy ngày thực tế khi ôn tiếp, không reset lịch sử.

## Gợi ý lộ trình
A1: tự nhớ, cụm từ, lịch ôn; kết hợp giáo trình grammar/vocab đã có. A2: ngữ pháp vận dụng, sổ sai, hiểu ý chính, nghe từ khóa, Task 1, Part 1. B1: paraphrase/evidence, inference, Part 1–2 Listening, Task 2, Speaking 2–3; đi từ guided đến independent. B2: NOT/purpose, insertion exemplar (kho chưa có item insertion đúng format), bài dài, cohesion, giới hạn thời gian, luyện đủ form. Giữ prerequisite, người học đầu vào tốt có thể bỏ học lại khi đã có bằng chứng; không gán CEFR tự động.

### Buổi học 30 phút ví dụ
6 phút ôn thẻ đến hạn; 5 phút sửa lỗi grammar/error; 12 phút luyện kỹ năng yếu theo tag; 5 phút kỹ năng bổ trợ; 2 phút tổng kết. Kế hoạch 15 phút không bắt buộc cả 4 kỹ năng mỗi ngày. Nếu đang thi thử hoặc attempt dở thì ưu tiên hoàn tất, không cắt ngang giữa bài. Lịch 7 ngày là gợi ý xoay vòng, không bắt buộc luyện 4 skill trong một buổi; điều chỉnh dựa vào năng lực và thời gian người học.

### Thi VSTEP
ULIS format: Reading 60 phút / 40 câu, Listening khoảng 40 phút / 35 câu, Writing 60 phút / hai task, Speaking 12 phút / ba phần. W1/W2 practice tuân tối thiểu 120/250 từ và trọng số 1:2. Chiến thuật phân bổ thời gian là đề xuất luyện, không phải quy định của trường thi. Luôn tuân hướng dẫn kỳ thi thực tế, không giả định kiểm soát phát lại/di chuyển câu nếu UI không cho. Bộ 10 blueprints là practice form, không hiệu chuẩn và Listening ngắn hơn thật; không tuyên bố điểm đỗ/CEFR.

## Contract tích hợp đề xuất (Claude)
- Học liệu static versioned, chỉ expose khi review pass. Không gửi private payload. Mỗi lesson route lấy dữ liệu theo ID; trạng thái completion per user + lesson_id + version; hoàn thành khi tự kiểm đúng và tự xác nhận nhiệm vụ, chưa đồng nghĩa mastery. Không ghi đè vstep-state, att_*, draft_*.
- `practice_links` kinds: vstep_unit (exact unit/version + eligibility, requires_audio), grammar/vocab_deck (manifest + owner-authorized pilot/static), drill_level (select approved dictation/shadowing in requested level), review_queue/error_queue/daily_plan/blueprint_selector (logical selectors, **không phải route hiện có**; Claude nối adapter; nếu chưa có chức năng, hiện chưa sẵn sàng).
- Review store sau event idempotent: user_id, item_kind, item_id/version, due_date (Asia/Ho_Chi_Minh), step, lapse_count, independent_successes, last_result, last_review_event_id; giữ lịch sử; sync per user, RLS. Chỉ khi có lượt tự trả lời mới đánh giá. Sai reset step, một lần retry trong buổi cách ít nhất 2 mục khác nếu khả thi; hẹn ngày mai; nếu không đủ thời gian carry-forward; retry trong buổi không được đẩy ngày ôn tiếp xa hơn ngày mai. Hard giảm một step; Good lần đầu 1 ngày, sau tăng một step; Easy chỉ tăng hai khi đủ hai thành công độc lập trước đó, nếu không như Good. Cap 30 ngày. Đây là heuristic MVP, **không phải Anki/FSRS chính thức**.
- Mastery per skill/tag/estimated level: EWMA alpha .25 trên attempt complete, independent, đủ evidence, khác family; bỏ hinted/formative/repeat/missing. >=2 family, hai family hợp lệ gần nhất đều >=.8 và EWMA >=.8 là điều kiện thử tăng độ khó, không phải điểm chứng chỉ. Review lại ngưỡng sau pilot. Bài nói thiếu audio: chỉ đánh giá phần có bằng chứng, không cấp điểm pronunciation/fluency.
- Planner priority: resume → đến hạn theo quota thời gian → prerequisite → kỹ năng yếu → bổ trợ → recap. Nếu nhiều ứng viên, ổn định tie-break bằng ID; không tạo đề mới mỗi lượt. Plan ngày/timezone có version, serialize; không thay khi refresh; respect mode và RLS. Nếu thiếu bằng chứng ghi “chưa đánh giá”, không tạo chart fake. Học liệu được duyệt sau này mới nối V4.
- Không tự động chấm W/S bằng AI; chỉ user chọn qua cơ chế cap/cache hiện hành. MCQ server, tự kiểm/public feedback offline. Không thêm model/endpoint.

## QA và bàn giao
```sh
python3 tools/build_content.py
python3 tools/validate_content.py
python3 tools/test_content.py
python3 tools/vstep_strategy.py
python3 tools/test_vstep_strategy.py
```
Anti review tiếng Việt, tính đúng ví dụ, phương án tự kiểm, sự phù hợp A1–B2, prerequisite, link/tag và chiến thuật. Claude kiểm adapter, gating draft/audio/locked, idempotency, cập nhật lịch đúng timezone, cả hai user riêng, mobile V4 và số request API = 0 cho daily planner/SRS. Chỉ merge/publish sau Hiệp duyệt.
Nguồn tham khảo và ranh giới: URL trong policy.json, ULIS format và Dunlosky et al. 2013 (review practice testing/distributed practice); nội dung diễn giải và ví dụ nguyên bản. Không khẳng định bằng chứng nghiên cứu xác nhận chính xác các mốc 1/3/7/14/30 hoặc threshold .8; cần pilot theo người học.

Tag Speaking: discourse_management khớp rubric v2; task_coverage chỉ là tag dạy học (không phải tiêu chí chấm Speaking), không map thành điểm. Claude chuẩn hóa discourse cũ khi đọc, không xóa lịch sử.
