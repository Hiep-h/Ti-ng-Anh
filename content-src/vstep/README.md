# VSTEP Learning Engine — lô 10, draft

**Không phải đề thi chính thức, không phải mock bảo mật.** Tất cả nội dung tự soạn, chưa hiệu chuẩn hoặc duyệt độc lập. Tuân format luyện trong gói VSTEP Learning Engine v1.1 đã dùng cho VLE; không sao chép đề thật. 28 unit mới, 75 MCQ, không thay đổi 43 unit cũ. Đây là bản nguồn editorial, không tự nhập DB hoặc dựng vào content/manifest.json.

- Reading: 4 passage, mỗi bài 10 câu; 2 B1, 2 B2, 366–433 từ; câu hỏi chi tiết, suy luận, từ vựng, tham chiếu, ý chính. Evidence gắn đoạn đúng.
- Listening: 8 Part 1 × 1 câu, 3 Part 2 × 4, 3 Part 3 × 5; script 22–240 từ; audio tạo offline, chờ nghe duyệt.
- Speaking: 2 bộ mỗi Part 1/2/3, đúng cấu trúc prompt/3 lựa chọn/3 ý + follow-up.
- Writing: 2 Task 1 (120 từ, 3 yêu cầu) + 2 Task 2 (250 từ). Có bài tự kiểm dàn ý, cụm từ, checklist trong gói riêng, chưa phải mẫu B1/B2 hoàn chỉnh.

## Tách dữ liệu

`lo10.public.json` chỉ có đề, phương án và payload công khai an toàn theo schema VLE v1; không có đáp án, evidence, script nghe, giải thích hoặc self-check guide. Không đưa file này vào UI trước khi duyệt. Tập này là practice; nếu có mock/holdout trong tương lai thì KHÔNG lưu cả đề trên GitHub/public assets.

Chủ repo giữ gói **VSTEP-Lot10-private-handoff.zip** ngoài repo (Đốm gửi trực tiếp). Gói có units.json, units.public.json, units.private.json, seed_lot10.sql, self-check-guides.json, audio-preview và SHA256. Không commit seed/đáp án/script/audio vào GitHub hay Cloudflare Pages. Không chứa dữ liệu học viên hoặc key.

```sh
python3 tools/vstep_draft.py check-public content-src/vstep/lo10.public.json
python3 tools/test_vstep_draft.py
VSTEP_PRIVATE_INPUT=/path/outside/repo/units.json python3 tools/test_vstep_draft.py
python3 tools/vstep_draft.py export /path/outside/repo/units.json /path/outside/repo/export
```

## Claude tích hợp

1. Lấy gói riêng từ Hiệp. Kiểm hash, schema, đối chiếu projection và GitHub; chạy staging với migration VLE đang có. SQL additive chỉ insert draft, idempotent nếu payload trùng; fail transaction nếu ID/version đã chứa nội dung khác. Không import production cho đến khi Hiệp duyệt. Không thay đổi RLS và không đưa đáp án vào frontend.
2. Audio MP3 là bản máy đọc local FFmpeg/libflite, không API. Gói có 14 clip mới và 14 clip làm từ transcript cũ của gói v1.1. Với clip cũ phải đối chiếu script/unit_version thực tế trong DB trước. Kiểm tra phát âm, ngắt câu, phân biệt giọng, số/tên riêng, âm lượng và file trên mobile; chỉ sau khi đạt mới upload lên storage có quyền phù hợp, tạo version mới với audio_status=ready và audio_path theo contract Claude xác định. Seed lô 10 vẫn missing/null. Không gắn URL storage public nếu cần giữ đề kín.
3. `vleRoom` hiện chỉ hiện chữ "Bài nghe: bấm phát audio" khi không có text; cần Claude nối player thật (URL được cấp theo quyền/attempt), cleanup khi thoát, không lộ script, hỗ trợ mạng lỗi. Không kích hoạt audio_status ready khi player chưa QA. TTS trực tiếp ở trình duyệt với transcript không phù hợp cho mock kín vì lộ script.
4. Thêm adapter cho 10 self-check guides theo id/version, chỉ dùng sau nộp ở practice và không chấm tự động Speaking/Writing bằng checklist. AI chấm tùy chọn theo rubric/cap sẵn, không tự gọi lại. Không đưa guides vào registry 25 đề cũ trước khi Claude thống nhất prompt/version.
5. Các unit có thể ghép một lượt luyện theo blueprint 40 Reading + 35 Listening + 3 Speaking + 2 Writing bằng danh sách ID trong gói. Chưa có phiên thi 4 kỹ năng, timer, tổng điểm hay holdout. Chỉ dùng làm bài luyện từng unit; nếu muốn mock riêng cần các family mới không trùng practice và cơ chế session.
6. Chạy kiểm thử VLE SQL, browser mobile, kiểm đáp án không lộ trước nộp; quản trị viên phản biện → pilot → published theo docs/VLE.md. Anti làm bài đọc mù từ public projection rồi đối chiếu đáp án gói riêng.

## Lô 11 – mở rộng (draft)
`lo11.public.json`: +40 unit, 95 MCQ (6 Reading/60, 14 Listening/35 theo 8+12+15, 12 Speaking và 8 Writing). Tự soạn, B1–B2 ước tính. 20 self-check guides, 7 bài mẫu minh hoạ (3 Speaking, 4 Writing) và 14 MP3 synthetic preview bàn giao riêng cho Hiệp trong gói VSTEP-Lot11-private-handoff.zip; không commit đáp án, transcript hoặc model vào repo. Seed vẫn draft, missing/null cho audio, chưa chạy DB. Xem README trong ZIP để tích hợp staging, bảo mật, kiểm hash và nghe duyệt. Exporter nhận cả lô 10 và 11, kiểm cấu trúc từng lô và tách private/public, không xuất vào repo. Chạy check-public với lo11.public.json; test_vstep_draft.py kiểm cả hai lô, và VSTEP_PRIVATE_INPUT tùy chọn lần lượt cho từng owner-only source. 6 bài Reading dài 321–342 từ: luyện B1/B2, không kết luận độ khó ngang kỳ thi. Một chuỗi luyện 4 kỹ năng và 17 unit bổ sung; chưa có phiên mock/timer/scoring. Nếu nhập lô 10+11, tổng dự kiến 111 unit (14 Reading/140 MCQ, 42 Listening/105 MCQ, 33 Speaking, 22 Writing), chưa đối chiếu DB. Các bài mẫu tự kiểm không được tính là 50 mẫu legacy trong manifest.

**Cập nhật theo Anti lô 10 (871d87b):** `audio_path` null là placeholder của schema editorial v1; **không** dùng làm contract UI. Theo C07 trong docs/qa/sprint2-contract-final.md trên work/backend-claude: bucket private `vle-audio`, object `units/<unit_id>/<version>.mp3`; RPC trả `unit.audio_key`, `unit.seg_times` (tuỳ chọn, giây), `unit.audio_status`. Claude map sang migration thực tế; helper `vleAudioUrl(attempt)` lấy signed URL hạn 10 phút; lỗi/null thì báo thử lại, chặn nộp khi chưa nghe được audio. Policy storage chỉ cho người đang làm unit, script chỉ trả sau nộp khi không locked. Không đổi schema SQL hay phát hành audio trong lô này.

**Chặn phát hành audio (review độc lập Anti 19/12 23:36):** libflite của lô 10 bị nhận xét giọng Nam rè, giọng Nữ phẳng, tốc độ một số đoạn vượt mục tiêu 135–155 wpm. Giữ cả lô 10 và 11 là draft, audio_status=missing; các MP3 trong hai ZIP chỉ là preview nội bộ, không upload lên storage production. Tạo lại bằng neural TTS ngoại tuyến (Piper/voice model có giấy phép phù hợp) hoặc bản thu do chủ repo cho phép, nghe đối chiếu đầy đủ transcript và kiểm tốc độ, số liệu, phân biệt giọng trước khi đổi status. Môi trường Đốm chưa có Piper/voice model, không tự gọi dịch vụ online hoặc phát sinh phí. Reading lô 10–11 là practice từng bài, độ dài dưới chuẩn tổng 1.900–2.050 từ theo review Anti; blueprint không phải đề full chuẩn hóa. 

## Lô 12 (draft)
33 unit mới: 4 Reading/40 MCQ, tổng 2.039 từ (không tính số đoạn), 14 Listening/35 MCQ, 9 Speaking, 6 Writing, 15 hướng dẫn tự kiểm. Độ dài Reading nằm trong mốc review Anti nhưng vẫn practice, chưa hiệu chuẩn độ khó, không phải mock. Gói VSTEP-Lot12-private-handoff.zip ngoài repo bao gồm nguồn đầy đủ và SQL seed draft; audio vẫn missing/null. [Piper offline](PIPER-OFFLINE.md) có pipeline kiểm tra kế hoạch 56 unit nghe (gốc, 10, 11, 12), không gọi API; chưa render neural thật do thiếu dependencies và model, không phát hành libflite. Dữ liệu projection không lộ answer/script/evidence. Nếu nhập cả lô 10–12: 144 unit (18 Reading/180 câu, 56 Listening/140 câu, 42 Speaking, 28 Writing), chưa xác minh DB.

## Lô 13 — dựa trên ngân hàng chủ đề thi thật 2023–2026 (draft)
`lo13.public.json`: 33 unit mới/75 MCQ: 4 Reading (2 B1 + 2 B2; 1.931 từ), 14 Listening (8/12/15 câu), 9 Speaking (3/part), 6 Writing (3/task). `lo13.references.json` liên kết đủ 33 unit với 36 chủ đề, 53 lượt ghi nhận trong hai ngân hàng chủ đề VSTEP 2023–2026 đã thu thập, có ID chủ đề/lượt ghi nhận, ngày/trường theo nguồn, URL và locator. Đa số là recall thí sinh, không phải đề gốc kiểm chứng; không khẳng định part Reading/Listening khi nguồn không ghi. Passage/script, phương án và prompt mới hoàn toàn, độ khó ước tính, không ghi tên trường/ngày lên đề như đề thật. Không xuất vào content/ hay DB. 15 dàn ý tự kiểm, blueprint luyện một vòng đủ form và 10 unit mở thêm; chưa có phiên mock. Gói riêng VSTEP-Lot13-private-handoff.zip có đáp án, evidence, transcript, guide, seed draft và tài liệu cho Claude; không commit các file private. Audio missing/null; Piper kiểm plan 70 unit (gốc + 10–13), chưa có model/âm thanh neural, không dùng libflite. Tích lũy dự kiến nếu nhập tất cả: 177 unit (22 Reading/220 MCQ, 70 Listening/175 MCQ, 51 Speaking, 34 Writing), DB chưa xác minh. Tập trung VSTEP, không thêm vocab/TOEIC lô này.
