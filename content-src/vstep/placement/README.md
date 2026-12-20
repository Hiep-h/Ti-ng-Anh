# Lô 22 — placement, lộ trình cá nhân hóa và ôn lỗi (draft)

## Ngân hàng kiểm tra đầu vào
diagnostic.public.json: 36 MCQ tự soạn — ngữ pháp, từ vựng, Reading × 4 mức A1/A2/B1/B2 × 3 câu/mức. 4 đoạn đọc nguyên bản. 6 link Listening (12 MCQ từ L19: mỗi B1/B2 6 câu, audio đã qua Anti nhưng chỉ dùng khi DB đã approved/ready). 4 nhiệm vụ Writing/Speaking (A2/B1) tự kiểm; không tự chấm hay suy CEFR từ transcript. Thời lượng 35 phút chỉ ước tính phần core + Listening nếu đủ điều kiện, W/S tự chọn làm riêng. Không phải chứng chỉ hay mock holdout. B2/C1 không được phân loại chính xác bằng số item ít này; cần pilot và thêm mẫu independent sau.
- Core có đáp án riêng tại Hiep-h/English-Learning-Private, work/lot22-placement, handoff/lot22/placement/diagnostic.keys.json. Hash projection exact; giữ private, không đưa key/giải thích vào frontend trước khi nộp. Server lưu attempt ID/version, lựa chọn theo ID và canonical choices; nếu shuffle phải map đúng index gốc. Không trả đáp án trong start. Chấm một lần idempotent, no API. Khóa/nộp phần core trước khi xem review. Diagnostic dùng public practice, không gọi là bảo mật holdout.
- Listening chỉ tái sử dụng unit được duyệt và chưa xem transcript/đáp án; nếu đã làm trước thì đánh dấu không độc lập hoặc chọn bộ khác cân đúng số câu; thiếu unit giữ chưa đủ bằng chứng. Không dùng TTS tạm làm bằng chứng. Không có screening Listening A1/A2; nếu B1 chưa đạt, gợi ý luyện A2, không kết luận A2.
- 3 câu/mức, >=2/3 là dấu hiệu pass band nội bộ; phải quan sát đủ 3 câu. Chỉ lấy chuỗi mức pass liên tục từ A1; nếu fail/unknown thì dừng, gợi ý mức kế tiếp. Listening 4/6 mỗi band B1/B2, cùng nguyên tắc. Chưa trả lời = unknown, không tự tính sai; hiện confidence incomplete nếu thiếu. Không tổng hợp thành một CEFR hoặc điểm đỗ. Tách grammar/vocab/reading/listening, W/S chưa có điểm tin cậy nếu chỉ tự check. Kết quả đầu vào không tính là mastery; có thể tự chọn mục tiêu A1–B2 và đổi lộ trình.
- Reference: tools/vstep_placement.py validate, grade_core, listening_profile, band_summary. Server phải validate SHA256 khi load pair public/private; không chạy grade_core với key từ client. Dùng thang đề xuất, chưa hiệu chuẩn.

## Daily plan
Policy.json là hợp đồng đề xuất, tools/vstep_placement.py là hàm tham chiếu thuần, không sửa app/DB. Claude port JS/server nếu phù hợp và kiểm tương đương. 
1. Candidate adapter lấy danh mục lesson L21 + bank thật, metadata id/version/skill/level/kind/minutes/tags/family_id/prerequisites; projected eligibility gồm approved, authorized, exact_version, requires_audio/audio_ready. Không tin cờ eligibility từ client; derive tại server. Chỉ 1 version/candidate ID. completed là cặp (lesson_id, version), không tự pass prereq theo kết quả diagnostic.
2. Resume attempt đã mở hợp lệ trước; nếu còn nhiều hơn budget thì resume-only với over_budget rõ, không cắt giữa bài. 
3. Due queue: cũ nhất trước, cùng ngày ưu tiên lỗi; cap 3/5/8/10 item cho 15/30/45/60 phút và tối đa 1/3 budget, có thể carry forward. Không quá tải nếu bỏ nhiều ngày. 
4. Chọn bài yếu theo điểm independent gần nhất (ratio 0–1; thiếu = ưu tiên thăm dò, không gán điểm cho người học), trong entry_level sàng lọc; unknown fallback A1 cho grammar/vocab/reading/foundation, A2 cho W/S/L, chỉ là điểm bắt đầu. Giải prerequisite trước; không auto đánh dấu đã học. Chọn tối đa 2 bài mới, nếu có cơ hội xen kẽ kỹ năng khác, không lặp family trong phiên. Tiebreak ổn định theo level/id. Không đủ thời gian/bài hợp lệ thì dùng phần còn lại cho recap hoặc hiện thiếu học liệu; không sinh đề mới. 
5. Lưu plan user_id/date/timezone Asia/Ho_Chi_Minh, policy_version, item/version, sequence; giữ cùng plan khi refresh, không tạo nhiều attempt trùng; đổi mục tiêu hoặc budget cần user xác nhận, không đổi item giữa bài. Các cap là MVP, cần pilot. Lộ trình L21 vẫn dùng A1–B2 và các prerequisite ID; không đưa VSTEP timed/locked vào daily practice nếu chưa đủ quyền.

## Sổ lỗi và ôn lỗi tự động
Source event từ bài diagnostic/VLE/grammar chấm server; không tin đáp án client. Lưu per user + item/version, family, skill, tag, due_date, step, lapse_count, success_days, resolved, event ledger, last_date; tuyệt đối không nhét key hoặc transcript vào hàng ôn. Event id ổn định attempt/item/version; transaction idempotent, RLS và unique constraint theo user, dedupe retry mạng. 
- Sai: tạo/active lỗi; reset step, ngày mai ôn; cùng ngày sửa đúng không giãn lịch. Lượt đúng có gợi ý hoặc trước hạn không kéo dài lịch; chỉ event independent=true do server xác thực mới được tiến step. Hai lượt đúng độc lập đúng hạn ở hai ngày khác nhau và step>=2 mới resolved; nếu sai lại reopen; lịch vẫn theo 1/3/7/14/30 của L21. Sai mới tăng lapse (duplicate không tăng). Nếu resolved, đúng tiếp không thay đổi. Event ledger phải persist ngay cả khi không tạo lỗi. 
- select_variant: tìm bài authorized/approved/exact version có cùng skill/tag, khác family; chỉ trong max_level được cấp hoặc level của lỗi; không xác định mức thì không chọn variant. Claude filter thêm candidate history trước, không dùng cùng câu để tăng mastery. Nếu thiếu variant thì ôn cùng item đã mở hợp lệ, không tính mastery. Đối với review event, chỉ record đúng/sai của item được chấm, không tự gán kết quả biến thể sang item gốc; nếu muốn chuyển giao thì thêm evidence rõ ràng sau review. 
- Chỉ hiển thị lời giải của attempt đủ điều kiện; locked/mocks không có key/guide. Open skills để người học sửa bài theo rubric v2; chỉ tạo lỗi tự động khi có feedback hợp lệ đã duyệt, không suy diễn phát âm từ text. Alias discourse -> discourse_management; task_coverage là tag dạy học không phải tiêu chí chấm Speaking.
- Khi triển khai, giữ dữ liệu cũ, timezone, resume, auth/group; query server ở đâu thì chỉ đọc dữ liệu chính user. Test hai user, pending audio, draft, key version, re-submit, refresh, đổi day/timezone, mất mạng. Không phát sinh API.

## QA
```sh
python3 tools/test_vstep_strategy.py
python3 tools/test_vstep_placement.py
PLACEMENT_KEYS=/path/private/diagnostic.keys.json python3 tools/test_vstep_placement.py
python3 tools/vstep_placement.py --keys /path/private/diagnostic.keys.json
```
Không cần build content/ để chạy validator mới. Test public có fixture đáp án tổng hợp vô nghĩa để kiểm thuật toán, không là key thật. Không auto export học liệu draft vào content/manifest. Anti review câu hỏi, đáp án, độ khó ước tính, coverage, logic và bias, Claude tích hợp sau khi Hiệp duyệt; không merge main.

## Bản sửa L23 (diagnostic v2)
4 câu D22-31/32/34/35 cân lại distractor, không đổi vị trí key. Public/policy version 2; key v2 từ English-Learning-Private / work/lot23-srs / handoff/lot23/placement. Giữ v1 cho attempt lịch sử; cấm trộn key/hash. Candidate planner nhận exact prerequisite [{id,version}] hoặc registry prerequisite_versions cho ID string (trusted server), đã học hợp lệ dù bài prerequisite không còn trong candidates. Nếu không biết version phải chặn. Contract SRS L23: ../srs/README.md; không cộng thêm quota khi dùng review_queue. 
