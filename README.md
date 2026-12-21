# Tự học Tiếng Anh

Web tự ôn VSTEP (mục tiêu B1–B2) rồi TOEIC 4 kỹ năng, dùng cho 2 người học cùng nhau. Có lộ trình theo ngày, bài Viết/Nói trong Kho đề chỉ gửi AI chấm khi người học bấm yêu cầu, kho đề chung theo nhóm và lưu lại mọi bài đã làm.

- Web chính: https://tu-hoc-tieng-anh.pages.dev
- Bản dự phòng: https://hiep-h.github.io/Ti-ng-Anh

## Review 21/12/2026 — Đốm, Claude và Anti

**Trạng thái mở.** Đối chiếu web công khai ở chế độ khách với [main effc049](https://github.com/Hiep-h/Ti-ng-Anh/tree/effc0493a61931beeddd37e8ecd7730a71bbfbe5). Đây là danh sách việc cần làm. Chưa xác nhận bản triển khai trùng SHA, chưa đọc dữ liệu học viên, nhật ký tính phí hay cấu hình production. Các kết quả SQL và kiểm kê private bên dưới lấy từ biên bản bàn giao có sẵn. Không chạy thử trên dữ liệu thật.

**Quyết định sử dụng** — Có thể tự ôn B1. Ưu tiên quyền riêng tư và kiểm soát phí trước khi mời thêm người. Sau đó thống nhất nút học và bảo toàn đề thi thử chưa gặp. Tạm hoãn tăng số lượng đề cho tới khi kiểm xong chất lượng. P0 cần kiểm trước khi mở rộng, P1 ảnh hưởng trực tiếp việc học, P2 cải tiến. Mã việc để đối chiếu khi bàn giao.

### Claude — giao diện, đồng bộ và máy chủ

- [ ] **C01 · P0 · Chia sẻ ngoài dự kiến.** `index.html` dòng 1221 và 2740–2748. Có nhóm và chưa đặt tuỳ chọn thì `autoShare!==false` bật chia sẻ. Nhãn chỉ nói về đề, nhưng đường nạp tài liệu cũng gọi `shareMat` ghi cả dữ liệu và tên hiển thị vào kho nhóm. Đặt mặc định riêng tư cho cả thiết lập cũ chưa thể hiện đồng ý rõ ràng. Tách đề và tài liệu, xem trước tên nhóm và nội dung, hiển thị thành công hoặc lỗi, có danh sách đã chia sẻ và thu hồi. Không tự xoá dữ liệu cũ. Đạt khi tài khoản B không thấy tài liệu của A trước khi A chủ động chia sẻ, sau thu hồi không còn đọc được bản trên máy chủ.
- [ ] **C02 · P0 · Micro và việc gửi giọng nói.** Ở luồng Speaking cũ, `s-prep` hết giờ gọi click `s-mic` (2051–2072), bắt đầu ghi và nhận dạng nếu trình duyệt cho phép. Hết giờ chỉ báo sẵn sàng. Tách thao tác ghi trên máy, nhận dạng, lưu lên tài khoản và gửi chấm. Mặc định tắt nhận dạng trực tuyến. [MDN](https://developer.mozilla.org/en-US/docs/Web/API/SpeechRecognition) lưu ý một số trình duyệt gửi audio đến dịch vụ nhận dạng. Bấm Dừng, rời bài hoặc từ chối quyền phải kết thúc cả ghi và tự kết nối lại. Cho phép nhập chữ thay thế.
- [ ] **C03 · P0 · Giữ chính sách AI theo yêu cầu.** Đã có `noAI` (1355–1368), `vleGrade` đòi thao tác bấm (4292–4295, 4376). Edge Function `supabase/functions/ai/index.ts` chỉ nhận `grade_ws`, xác thực, kiểm bài Viết/Nói đã nộp, có cache, khoá và quota. Không mở lại tạo đề, OCR, dịch hay chữa tự động. Trước khi gửi phải nêu rõ dữ liệu gửi Gemini, đặc biệt audio. Hạn mức mặc định trong mã là 20 lượt/người/ngày, chặn từ 5 bản đánh giá/bài, danh sách email chỉ giới hạn khi có cấu hình. Kiểm tra giá trị thực riêng tư. Đề xuất giới hạn cho hai người học, trần chung, công tắc tắt máy chủ, đếm cả lần thử lại và đổi model. Một lần bấm có thể phát sinh nhiều yêu cầu. Không ghi bài, audio, token hoặc bản phản hồi lỗi thô vào log. Khi AI tắt hoặc hết hạn mức vẫn nộp, lưu và tự soát được.
- [ ] **C04 · P0 · Tách dữ liệu khách và tài khoản.** `loadState` (1147–1159) có thể lấy `vstep-state` của khách khi tài khoản chưa có bản cục bộ. Đây là nguy cơ trộn tiến độ trên máy chung, chưa có bằng chứng lộ dữ liệu. Chỉ nhập bản khách sau khi cho xem số mục và xác nhận, giữ bản sao trước khi gộp. Phân biệt hồ sơ học với tài khoản đăng nhập. Tách cả tuỳ chọn thời lượng `vle-daily-budget`. Xác minh đổi tài khoản, mất mạng rồi đồng bộ lại, hai thiết bị sửa cùng lúc. Không ghi đè lịch cũ bằng trạng thái rỗng.
- [ ] **C05 · P1 · Một kế hoạch cho Trang chủ và Hôm nay.** Quan sát phiên khách mới báo 1/5, 0 bài đã làm, 0 thẻ đến hạn, nút Tiếp tục học. Hiển thị “Không có thẻ đến hạn” và loại mục trống khỏi mẫu số. Chỉ báo Tiếp tục khi có hoạt động thật. Nêu rõ chế độ khách và kế hoạch VSTEP cần đăng nhập. Ưu tiên bài dở, không tự thay bài lúc tải lại. Nút Xong thủ công chỉ xác nhận checklist, không tăng điểm hay thành thạo.
- [ ] **C06 · P1 · Chọn bài đúng từng kỹ năng.** `vleDailyBuild` (4955–4972) dùng đầu vào Reading để chọn B1/B2 cho cả bốn kỹ năng, chưa có dữ liệu dùng 0,5, hết bài phù hợp thì lấy theo ID và bỏ một số điều kiện lọc. Tách mục tiêu thi khỏi mức luyện từng kỹ năng, giữ lọc họ đề, audio và đề dự trữ ở mọi nhánh. Khi chưa đo thì cho bài chẩn đoán. Nếu Đọc B2, Nghe B1, Nói chưa đo thì đề xuất đúng từng mức, giải thích lý do và cho đổi bài tương đương.
- [ ] **C07 · P1 · Thời lượng thực.** Cùng hàm có thể thu nhãn bài Viết 25 phút xuống 4 phút mà không đổi nội dung. Ví dụ ngân sách 15 phút có lỗi và thẻ đến hạn có thể xếp 5 + 5 phút ôn, còn 5 phút vẫn xếp 4 phút luyện rồi thiếu 2 phút tổng kết. Gộp ngân sách ôn lỗi và từ, giới hạn tổng ôn theo chính sách 1/3, dành 2 phút cuối trước khi xếp bài. Nếu thiếu giờ thì dùng hoạt động ngắn thực sự hoặc dời bài. Kiểm đủ 15/30/45/60 phút và báo số mục còn nợ. Đầu vào ở web khách ghi khoảng 40 phút nhưng tổng các mục 12 + 12 + 10 + 20 + 2–3 là 56–57 phút. Tính từ cấu hình, cho lưu từng phần.
- [ ] **C08 · P1 · Thi thử và tiến độ.** Dùng danh sách dự trữ của Đốm để loại đề thi thử khỏi gợi ý, luyện nhanh và ôn thông thường. Nếu đã gặp thì đánh dấu trước khi thi, tách khỏi kết quả làm mới. Thay lời hứa “Mỗi lần là một đề mới” ở Phòng học bằng trạng thái thực. Bảng tuần phân biệt chưa đủ mẫu, điểm 0, làm lại, tự soát và đã chấm. Khi chưa chấm Viết/Nói vẫn xem được tiến độ từng phần, không suy ra đỗ hoặc ép dùng AI.
- [ ] **C09 · P1 · Cấu hình bảo vệ.** `_headers` chủ yếu cấu hình cache. Xác minh phản hồi thật cả web chính và dự phòng. Kiểm CSP, chống nhúng trang, giới hạn micro, chính sách referrer, nosniff và cache riêng cho dữ liệu cá nhân. Thử CSP ở chế độ báo cáo trước vì giao diện có script nội tuyến. Kiểm thời hạn giữ, cách xoá audio, quyền truy cập bản sao lưu và khả năng khôi phục bằng dữ liệu giả. Chưa kết luận thiếu header trên production.

### Đốm — học liệu và kiểm tra tự động trong content-src, tools

- [ ] **D01 · P1 · Kiểm kê độc lập.** Đường cơ sở từ biên bản release và cập nhật 26–27 là 60 bài Đọc, 140 đơn vị Nghe kèm audio, 60 Viết, 60 Nói, 950 câu Đọc/Nghe, 10 đề thi thử mỗi đề 23 đơn vị. Đối chiếu bản private theo ID, phiên bản và họ đề. Mỗi đề đủ Nghe 35 câu/3 phần, Đọc 40 câu/4 bài, Viết 2 nhiệm vụ, Nói 3 phần theo [định dạng VSTEP.3–5](https://vstep.vnu.edu.vn/files/uploads/2022/04/486TB_SV-va-HV-DHQG-thi_tu-01.5.22-30.4.23-1.pdf#page=6). Báo trùng nội dung kể cả khác ID, đề xuất giữ riêng ít nhất 2 bộ chưa gặp. Phân loại rõ đề mô phỏng và nguồn tham khảo. Không gắn nhãn đề thật 2023–2026 khi thiếu chứng cứ.
- [ ] **D02 · P1 · Chất lượng đề.** Duyệt theo phần và độ khó. Mỗi câu Đọc/Nghe phải có một đáp án tốt nhất, dẫn chứng đúng đoạn hoặc mốc nghe và giải thích phương án nhiễu. Kiểm 140 file về khả năng phát, thời lượng, khoảng lặng, khớp bản ghi, chuyển Anti nghe độc lập. Ghi ID, phiên bản, lý do và trạng thái duyệt trong repo riêng. Không đưa khoá, transcript, đường dẫn ký tạm hoặc audio riêng vào README công khai.
- [ ] **D03 · P1 · Tự soát Viết/Nói.** Bàn giao ghi 95 hướng dẫn và 63 bài mẫu riêng cho 120 nhiệm vụ. Đối chiếu ID và các nhánh chưa gộp trước khi viết thêm, không cộng 50 bài mẫu chung vào độ phủ. Ưu tiên B1 thiếu cả hai. Mỗi mục cần checklist bám đề, dàn ý, bài mẫu phù hợp mức, lỗi thường gặp và bài viết/nói lại. Tách tự nhận xét khỏi điểm thi. Xác nhận phiên bản rubric giữa dữ liệu và hàm chấm trước khi thay.
- [ ] **D04 · P1 · Kiểm thử lịch ôn.** Lịch thẻ hiện hành 1/3/7/14/30 ngày, Quên/Khó/Nhớ/Dễ. Soạn ca Quên sau khi đã nhớ, ôn sớm, xem gợi ý, đúng hai lần cùng ngày, đúng độc lập ở hai ngày đến hạn, qua nửa đêm giờ Việt Nam, gửi lại sự kiện, lỡ học 7 ngày. So lịch máy và máy chủ. Theo bàn giao có 968/1.440 câu ngữ pháp có khoá, 472 câu còn lại cần phân loại tự soát, không tự gán sai. Đo tiến bộ bằng câu mới cùng dạng sau ôn.
- [ ] **D05 · P2 · Kho nền và TOEIC.** Manifest main có 2.294 thẻ, trong đó 2.282 A1–B2 và 12 C1–C2, 48 bài ngữ pháp, 100 dictation, 100 shadowing, 50 bộ nhỏ TOEIC với 277 câu. Kiểm cấp độ, IPA, trùng nghĩa, nhãn VSTEP/TOEIC, báo theo Part. Không tính 50 bộ nhỏ là 50 đề đủ.

### Anti — nghiệm thu độc lập trên staging

- [ ] **A01 · P0 · Phí và đồng ý.** Dùng nhà cung cấp giả lập, đếm riêng yêu cầu từ trình duyệt tới hàm AI và từ hàm tới nhà cung cấp. Mở web, đăng nhập, đồng bộ, xếp lịch, làm đầu vào, ôn, nộp cả bốn kỹ năng, xem lịch sử và tải lại phải cho 0 ở cả hai bộ đếm khi chưa bấm chấm. Một lượt chấm mới thành công bình thường cho 1 và 1. Bấm lặp cùng nội dung đã có cache cho 0 yêu cầu mới tới nhà cung cấp. Ghi riêng số lần thử lại khi bận, hết hạn mức hoặc mất mạng. Xác minh không tự bật micro khi đếm ngược xong.
- [ ] **A02 · P0 · Quyền riêng tư.** Kiểm bằng fixture khách, hai tài khoản, cùng nhóm, khác nhóm, rời nhóm trên staging. Chỉ chủ sở hữu đọc và sửa tiến độ, bài làm, nháp và audio riêng. Chỉ thành viên được xem mục chia sẻ rõ ràng. Kiểm liên kết nghe hết hạn, quyền sau thu hồi, đăng xuất và đăng nhập lại trên cùng máy. Kiểm RLS, quyền hàm và Storage theo [hướng dẫn Supabase](https://supabase.com/docs/guides/database/postgres/row-level-security). Ghi kết quả đã che thông tin riêng, không dán bản ghi mạng thô.
- [ ] **A03 · P1 · Học thật.** Chạy C05–C08 và D04 bằng dữ liệu giả trên điện thoại và máy tính, thêm tình huống đổi thời lượng giữa bài, mất mạng và mở lại hôm sau. So số đã làm, lịch đến hạn và bài tiếp theo giữa hai máy. Xác nhận giữ được lộ trình cũ trước khi chuyển đổi.
- [ ] **A04 · P1 · Duyệt đề.** Kiểm cả 10 cấu trúc, làm mù ít nhất 2 bộ đủ bốn kỹ năng, nghe mẫu đủ từng phần và mức, nghe lại toàn bộ clip bị đánh dấu. Báo số đã kiểm trên tổng số, không suy rộng từ mẫu. Chạy lại test_content, build và validate trên bản sạch. Ghi riêng lỗi nội dung và lỗi kỹ thuật.

**Bàn giao** — Claude xử lý C01–C04 trước, Đốm làm song song D01–D04 trên nhánh học liệu, Anti chạy A01–A02 trước khi mở rộng và A03–A04 sau tích hợp. Dùng nhánh riêng, báo theo mã việc, SHA, môi trường, kết quả mong đợi/thực tế và bằng chứng đã ẩn dữ liệu. Chỉ đánh dấu xong sau khi kiểm lại. Không tự gộp main hoặc chạy migration production.

## Cách web chạy

Không có server riêng. Mọi thứ là trang tĩnh cộng dịch vụ miễn phí:

| Phần | Ở đâu | Làm gì |
| --- | --- | --- |
| Giao diện | `index.html` (một file: HTML + CSS + JS) | Cloudflare Pages tự build lại khoảng 1 phút sau mỗi lần push lên `main` |
| Tài khoản, dữ liệu | Supabase: Auth + bảng `docs`, `groups`, `group_members`, `shared` (bật RLS) | Đồng bộ tiến độ, bài làm, kho đề giữa các máy |
| AI chấm bài | Supabase Edge Function `supabase/functions/ai/index.ts` gọi Gemini API | Key Gemini nằm trong secret của Supabase, không nằm trong HTML. Chỉ chấm Viết/Nói theo yêu cầu, có thể phát sinh phí |

Trong `index.html` chỉ có Project URL và publishable key (`sb_publishable_…`) của Supabase. Quyền đọc/ghi do RLS quyết định.

## Chức năng chính

- **Lộ trình theo ngày:** tự sang bài mới khi hôm trước đã làm ít nhất một bài; bài chưa xong được dời sang hôm sau; danh sách "Bài đã học" xem lại được.
- **4 kỹ năng:** Đọc, Nghe (trắc nghiệm), Viết, Nói. Có thể luyện Nói và tự soát. Chấm AI trong Kho đề là tuỳ chọn.
- **Lưu bài:** mọi lần làm (đề, bài làm, ghi âm, phần chữa) được lưu để xem lại. Bài đang làm dở có nháp, thoát ra vào lại vẫn đúng đề cũ.
- **Tài liệu chuẩn:** tài liệu người dùng tải lên được dùng làm chuẩn cho đề và bài tập của cả web.
- **Nhóm:** tạo/nhập mã nhóm để dùng chung kho đề.
- **Cập nhật:** có bản mới thì hiện thanh thông báo, không tự tải lại giữa lúc đang làm bài.
- **Ngân hàng đề** (Thêm → Ngân hàng đề): đề tự soạn qua duyệt draft → phản biện → thử nghiệm → xuất bản; chấm trắc nghiệm ở máy chủ, AI chấm Viết/Nói theo rubric khi người học yêu cầu, lịch sử, ôn lỗi lặp lại, tiến độ theo dạng câu. Chi tiết: [docs/VLE.md](docs/VLE.md).

## Thư mục

```
index.html                       toàn bộ web (bản đã build)
supabase/functions/ai/index.ts   Edge Function gọi Gemini (và chấm Viết/Nói của ngân hàng đề)
supabase/migrations/             SQL ngân hàng đề (bảng vle_*, hàm chấm, quyền)
supabase/tests/                  kiểm thử SQL và script gỡ (chỉ chạy ở staging)
docs/VLE.md                      tài liệu ngân hàng đề
content/                         học liệu tĩnh đã dựng (web đọc trực tiếp); KHÔNG sửa tay
content-src/                     nguồn soạn học liệu (sửa ở đây)
tools/build_content.py           dựng content/ từ content-src/
tools/validate_content.py        kiểm định content/ (phải 0 lỗi trước khi đẩy)
README.md                        file này
AGENTS.md                        quy tắc cho trợ lý AI (Codex/ChatGPT, Antigravity, Claude)
KE-HOACH.md                      nơi đề xuất và phản biện kế hoạch phát triển
```

## Quyết định của Hiệp — lộ trình học tự động VSTEP (20/12/2026)

**ĐÃ CHỐT PHƯƠNG ÁN, CHƯA TRIỂN KHAI.** Kết hợp ôn tập ngắt quãng lấy cảm hứng từ Anki, lộ trình cá nhân hóa lấy cảm hứng từ Duolingo và luyện đề VSTEP chuyên sâu. Mục tiêu: người học mở web, bấm “Bắt đầu học hôm nay”, hệ thống chọn bài, ôn lỗi và tăng độ khó; không cần tự tìm bài. Ưu tiên B1 rồi B2, sau đó TOEIC. Thiết kế riêng cho web, không sao chép giao diện hoặc dữ liệu độc quyền.

### Thứ tự thực hiện (cổng kiểm định)

| Mốc | Đầu ra | Điều kiện chuyển tiếp |
| --- | --- | --- |
| 21 — Chốt ngân hàng VSTEP | Hoàn thành bàn giao 56 audio L19, xử lý review L18–20, kiểm nguồn, rubric, template, 10 blueprint luyện 4 kỹ năng | Anti review, Hiệp duyệt; xác nhận version/hash, không gán nhãn đề thật hoặc mock chuẩn hóa cho practice |
| 22 — Chiến thuật & bài học | Mỗi kỹ năng có bài hướng dẫn, ví dụ giải từng bước, bài áp dụng, ôn lỗi; lộ trình A1→A2→B1→B2 có prerequisites | Nội dung gắn ID học liệu thực tế; Anti kiểm độ khó, đáp án và hướng dẫn |
| 23 — SRS & mastery | Quy tắc ôn từ, ngữ pháp, lỗi sai; lịch ôn và điểm thành thạo theo kỹ năng/dạng câu | Test lịch đến hạn, sai lại, bỏ ngày, không lặp đề vô hạn |
| 24 — Daily planner | Kiểm tra đầu vào, thời lượng theo ngày, kế hoạch cá nhân, tiếp tục buổi dở, dashboard năng lực | Mobile QA, đồng bộ đa thiết bị, dữ liệu 2 người tách riêng đúng RLS |
| 25 — Luyện thi & readiness | Luyện theo Part/Task, bài có timer, đề đủ 4 kỹ năng đã duyệt, báo cáo lỗi và kế hoạch ôn trước thi | Kiểm chấm điểm, bảo mật, audio, liệu pháp không dùng API; không dự báo đỗ khi thiếu hiệu chuẩn |
| 26+ — Mở rộng | Vocabulary lên 4.000 mục tiêu; TOEIC LR rồi SW, chương trình riêng | Không làm suy giảm lộ trình VSTEP hoặc tăng chi phí API mặc định |

Mốc là thứ tự đề xuất để triển khai, không phải cam kết đã hoàn thành hoặc ngày giao. Có thể chia nhỏ PR theo quyền hiện có; chỉ bắt đầu sau khi qua cổng kiểm định tương ứng.

### Nội dung lộ trình và phương pháp

- Reading: skimming/scanning, tìm evidence, chi tiết, suy luận, vocabulary/reference, NOT/EXCEPT, purpose/tone, insertion nếu có; phân tích distractor và luyện giới hạn thời gian.
- Listening: đọc trước câu hỏi, dự đoán ngữ cảnh, paraphrase, bẫy phủ định/sửa ý, số liệu/tên, dictation/shadowing. Chỉ dùng audio đã duyệt; transcript/đáp án sau nộp.
- Writing: phân tích yêu cầu, Task 1 thư/email (tối thiểu 120 từ), Task 2 luận (tối thiểu 250 từ); dàn ý theo dạng, mẫu ở mức B1/B2, checklist và sửa lỗi. Không đánh đồng thuộc template với đạt điểm.
- Speaking: Part 1 giao tiếp, Part 2 thảo luận giải pháp, Part 3 phát triển chủ đề; luyện phản xạ, mở rộng ý, ví dụ, cách xử lý bí ý, ghi âm tự so sánh. Không suy đoán phát âm hoặc độ trôi chảy từ văn bản.
- Từ vựng/ngữ pháp: học theo ngữ cảnh, từ/cụm, collocation, word family, vận dụng ở 4 kỹ năng; bài ngắn, gắn prerequisite và lỗi thực tế.
- Mỗi lesson cần mục tiêu đo được, trình độ ước tính, thời lượng, prerequisite ID, skill/tag, hướng dẫn, ví dụ, bài thực hành, kiểm tra và tiêu chí hoàn thành; không tạo ID trùng, liên kết bằng version có sẵn.

### Luồng “Bắt đầu học hôm nay”

1. Thi đầu vào ngắn theo kỹ năng; thiếu dữ liệu thì dùng default A1/A2/B1 phù hợp mục tiêu người học tự chọn, đánh dấu chưa đủ bằng chứng (không tự kết luận CEFR).
2. Chọn giờ học (15/30/45/60 phút), mục tiêu B1/B2, ngày thi tùy chọn; kế hoạch ưu tiên lỗi và ôn đến hạn, kỹ năng yếu, prerequisite, mức độ chưa làm; vẫn phân bổ các kỹ năng còn lại.
3. Ví dụ 60 phút: 10 phút từ đến hạn + 10 phút ngữ pháp/sổ lỗi + 20 phút kỹ năng yếu + 15 phút kỹ năng bổ trợ + 5 phút kiểm tra/tổng kết. Giảm hoặc co giãn theo thời lượng và lịch ôn, không ép học hết backlog.
4. Persist kế hoạch theo user/date/timezone Asia/Ho_Chi_Minh; tiếp tục attempt/draft dở, không đổi đề giữa bài. Nếu bỏ ngày: dời nhiệm vụ chưa xong, tính lại review đến hạn, không phạt do streak.
5. Sau mỗi bài: chấm MCQ bằng server/code, cập nhật mastery và lỗi theo ID; chỉ mở giải thích/guide/mẫu khi đủ điều kiện; tạo nhiệm vụ ôn lại. Cho phép người học chọn lại hoặc bỏ qua bài với lý do.
6. Định kỳ làm bài timed từ bank đã duyệt; so sánh tiến bộ theo từng kỹ năng, dạng câu, mức độ và thời gian. Bốn kỹ năng đầy đủ mới báo cáo kết quả tổng hợp, và chỉ là ước tính luyện tập nếu chưa hiệu chuẩn độc lập.

### MVP thuật toán không gọi API (đề xuất để Anti phản biện, Claude triển khai)

- SRS đơn giản, chưa tuyên bố FSRS/SM-2 chính xác: các mốc thành công 1/3/7/14/30 ngày, có thể điều chỉnh. Sai → lặp trong buổi với khoảng cách ít nhất 2 mục khác, rồi ôn ngày sau; khó → giữ hoặc giảm interval; đúng → tăng bậc; dễ → tăng khi đủ lịch sử. Lưu due_at, interval/step, lapse, last_result, attempts. Thẻ mới giới hạn theo thời lượng; ưu tiên đến hạn và lỗi lặp.
- Mastery theo skill/tag + CEFR estimate: ghi nhận số lần làm độc lập, kết quả và lần gần nhất; tách attempt học có gợi ý khỏi bài độc lập. MVP có thể dùng EWMA điểm (trọng số mới 0,25) và yêu cầu >=80% trên ít nhất 2 lần độc lập từ những câu/bài khác nhau trước khi tăng mức; nhãn chỉ là mastery nội bộ, không phải điểm VSTEP chính thức. Các ngưỡng là giả thuyết cần pilot, không cứng nhắc.
- Planner deterministic: due review → prerequisite → weak skill/error tags → kỹ năng bổ trợ; chọn trong các học liệu đủ quyền, approved, phù hợp level, không vừa làm lại cùng item. Tie-break ổn định theo ID/seed của buổi; giữ khoảng ôn và thời lượng; fallback nếu bank thiếu. Không dùng AI sinh lại đề.
- Error notebook: item/version, tag, câu trả lời, lỗi/giải thích có sẵn, ngày sai, số lần lặp, trạng thái ôn; không tiết lộ nội dung locked trước submit. Với W/S chỉ dùng self-check/feedback đã có hoặc bài AI chấm theo yêu cầu người dùng, không suy diễn điểm nếu chưa có bằng chứng.
- Chi phí: SRS, scheduler, MCQ, thống kê, từ/mẫu, hướng dẫn offline/DB. W/S AI tự chọn, dùng cache/cap hiện hành, không gọi AI tự động mỗi ngày; lưu kết quả theo attempt/version, không gọi lại khi xem lịch sử. Piper offline, signed URLs theo hợp đồng hiện có. Không thêm API trả phí.
- QA: determinism, mốc ngày/timezone, nghỉ ngày, đổi mục tiêu, due backlog, resume, điểm/đáp án server, bài thiếu evidence, thiếu audio, dữ liệu người dùng tách riêng/RLS, mobile yếu mạng, idempotency/import và tương thích tiến độ cũ.

### Phân công và phạm vi

- Đốm: theo từng lô xây học liệu/chiến thuật/rubric, catalogue bài học và quy tắc SRS/mastery/planner (content-src, tools và tài liệu được chủ repo cấp quyền); kiểm test/build/validate rồi push nhánh riêng.
- Anti: kiểm định nội dung, tham chiếu format, độ khó, rubric, nghe định tính audio, phản biện các ngưỡng và kiểm thử độc lập; ghi review README.
- Claude: phản biện hợp đồng tích hợp, thực hiện code planner/UI tiến độ/DB/RLS/sync, lazy-load và kiểm thử staging. Dùng ID, version, manifest đã duyệt; không import/publish draft, không tự merge.
- Hiệp: duyệt mỗi cổng, quyết định merge main. Mọi người giữ nguyên dữ liệu học viên, không đưa private keys, đáp án, transcript, audio hoặc seed lên public. Tuân AGENTS.md. 

## FRONTEND V4 — thiết kế đã chốt với Hiệp (handoff cho Claude)

**Quyết định UX:** dùng bản Hybrid V4 đã trao đổi ngày 19/12/2026, kết hợp Home bản 1 (xanh lá/phong cảnh), quản lý và tiến độ bản 2 (navy/trắng/xám), phòng học bản 3 (Editorial tối giản). Mobile dùng bottom navigation. Không quay lại chọn một trong ba bản, không redesign theo một template dashboard chung. V4 là định hướng thiết kế, chưa phải giao diện production. 

- **Demo tham chiếu của chính Hiệp/Đốm:** https://vstep-hoc-moi-ngay.hiep-sworksp-9512.chatgpt.site/ — bản demo độc lập, không nối backend. Gallery: https://vstep-hoc-moi-ngay.hiep-sworksp-9512.chatgpt.site/#gallery. Theo trao đổi lúc tạo demo, có 21 phong cảnh (3 cũ + 18 mới), thư viện tìm kiếm chủ đề và 42 lượt Reading B1/B2 minh họa. Demo chỉ tham chiếu visual, không dùng dữ liệu demo làm dữ liệu production, không sao chép bộ đếm demo. Nếu không truy cập được demo/ảnh gốc, báo Hiệp trước khi thay phương án.
- **Chốt nội dung:** một nút Bắt đầu học hôm nay dẫn đến kế hoạch tự động (Anki-style SRS + Duolingo-style lộ trình + VSTEP chuyên sâu). Cảm giác học tập yên tĩnh, có chiều sâu, tự nhiên; đẹp như sản phẩm được thiết kế thật, không trang trí dư thừa hay “AI slop”. Tham chiếu Anki/Duolingo về cơ chế học, không sao chép UI thương hiệu.
- Các token, kích thước, nhóm điều hướng, tiêu chí bên dưới là **đặc tả triển khai đề xuất của Đốm**, bổ sung cho thiết kế đã chốt; không phải thông số được đo từ demo. Claude ưu tiên visual demo khi truy cập được, giữ phong cách V4; muốn đổi lớn về layout/màu/luồng thì trình Hiệp duyệt.

### 1. Visual system đồng nhất

| Khu vực | Vai trò thị giác | Quy tắc |
| --- | --- | --- |
| Home | xanh lá tự nhiên, ảnh theo topic, thoáng | 1 hero chính có CTA rõ; ảnh không che nội dung |
| Shell / Dashboard / Kho học liệu | navy, trắng, xám ấm | sidebar desktop, grid/table có phân cấp rõ, không chia mọi thứ thành card |
| Phòng học / thi thử | giấy trắng ngà, chữ đen, đỏ gạch điểm xuyết | ưu tiên reading, câu hỏi và thao tác; bỏ hero, hình trang trí, sidebar dư |
| Semantic | xanh thành công, đỏ lỗi, amber cảnh báo | luôn thêm icon/nhãn, không chỉ dùng màu; feedback không gây phân tâm |

Token khởi điểm để Claude tinh chỉnh dựa trên demo: navy #172B3A; xanh rừng #285B46; xanh dịu #E5EEE6; nền dashboard #F5F7F8; paper #FAF8F3; ink #242B29; muted #63716C; stroke #DFE5E0; điểm đỏ gạch #A54836. Màu chữ/nút phải kiểm contrast thật, không dùng token mù quáng. Dùng font sans hỗ trợ tiếng Việt (system stack hoặc font local có license, fallbacks), tiêu đề gọn, trọng lượng vừa; passage có thể dùng serif dễ đọc nếu hợp demo, không trộn nhiều font. Heading có phân cấp, 16px trở lên cho body mobile, passage khoảng 17–18px/line-height 1.65–1.8 có điều chỉnh; đủ khoảng trắng. Khoảng cách theo thang 4/8/12/16/24/32; viền mảnh, bo nhẹ 8–16px, shadow tối thiểu; tránh neon/gradient hàng loạt, glassmorphism quá đà, icon emoji rải rác, thẻ/badge không có tác dụng. Dùng icon nhất quán, có label; chuyển động ngắn và hữu ích, tôn trọng prefers-reduced-motion.

### 2. Kiến trúc điều hướng

Desktop: shell dùng sidebar thu gọn (gợi ý 220–256px khi mở), khu nội dung linh hoạt, header nhẹ tên trang và tài khoản; không đổi URL/route/state bừa bãi. Mobile: bottom navigation tối đa 5 mục rõ tên: Hôm nay · Lộ trình · Ôn tập · Luyện thi · Thêm (gợi ý), trong Thêm chứa Thống kê, Từ vựng, Ngữ pháp, Tài liệu, Nhóm, Cài đặt và các chức năng cũ không nằm ở 4 mục chính; không làm mất lối truy cập. Các nhóm trên là IA đề xuất, có thể điều chỉnh sau khi inventory chức năng thực tế. Active state rõ, nút back có logic; tránh hai thanh điều hướng cạnh tranh. Trong phòng thi/học focus mode giảm chrome, có nút thoát/lưu nháp rõ; không để navbar che nút nộp bài.

### 3. Trang chủ — Hôm nay (Bản 1)

- Màn hình đầu tiên ưu tiên một hero phong cảnh theo topic của bài học chính, tiêu đề “Bài học hôm nay”, tên topic thật, mục tiêu/Thời lượng dự kiến, progress; CTA chính: Bắt đầu học hôm nay hoặc Tiếp tục học nếu có attempt dở. Không nhồi ảnh ở tất cả card. Có vùng chữ trên nền solid/overlay tương phản; hero responsive, crop có focal point; không để text trên vùng ảnh rối. 
- Ngay sau hero: kế hoạch hôm nay dạng timeline/list ngắn có trình tự: ôn đến hạn → lỗi cũ/ngữ pháp → kỹ năng yếu → kỹ năng bổ trợ → tổng kết. Mỗi hàng có thời lượng, trạng thái, tên bài và resume; nội dung lấy từ planner thực tế (roadmap các lô 22–24), không gọi AI để tạo lịch.
- Tóm tắt 4 kỹ năng, tiến độ mục tiêu B1/B2, từ cần ôn, lỗi lặp; số liệu có nguồn, chưa đủ dữ liệu hiển thị trạng thái chưa đánh giá, không giả điểm. Nếu planner chưa có, dùng adapter luồng học hằng ngày hiện có và ghi rõ, không trình bày lịch giả.
- Cho phép thay mục tiêu/thời lượng học trong cài đặt, bài bị thiếu audio/version chưa duyệt phải thay bằng bài hợp lệ hoặc báo chưa có. Màn hình ít nhất phải thấy CTA và phần kế hoạch đầu tiên ở viewport mobile; không mở đầu bằng banner marketing.

### 4. Phong cảnh động (điểm nhận diện đã chốt)

- Dùng **thư viện 21 ảnh của demo nếu có quyền và có thể lấy đúng nguồn**; mục tiêu ban đầu 15–20 phong cảnh theo chủ đề VSTEP. Một ảnh dùng cho một nhóm chủ đề/nhiều bài, **không cần ảnh mới cho từng câu hay từng bài**. Không gọi ImageGen hoặc dịch vụ tạo ảnh runtime; không phụ thuộc hotlink ảnh bên ngoài. Ảnh đúng bối cảnh, ảnh thực/quality cao, tự nhiên, không chữ dính ảnh hay nhân vật AI kỳ quặc. Tài nguyên copy phải có quyền, giữ attribution/nguồn/license; nếu thiếu asset lập danh sách để Hiệp duyệt, không khẳng định đã migrate khi chưa có.
- Gợi ý map nhóm: environment/nature (rừng, hồ, đồi); education (campus, thư viện); work/career (phố/văn phòng); technology (đô thị hiện đại); travel/transport (ven biển, nhà ga); health/sport (công viên/đường chạy); food/shopping (chợ/phố); culture/art (kiến trúc/phố cổ); community/family (khu dân cư); science (cảnh quan nghiên cứu); leisure/media (không gian sự kiện); housing/lifestyle (khu phố); climate/energy (đồi gió/năng lượng). Danh sách map là gợi ý, cần đối chiếu tag thật và ảnh demo; không gắn nhãn nghe/đọc ảo.
- Asset manifest proposal: asset_id, path, topic_tags[], alt_vi, focal_point, attribution/license, variants; resolve từ primary lesson topic_id/tags → nhóm tương ứng → fallback phong cảnh mặc định. Nếu nhiều ảnh phù hợp dùng stable hash của topic + ngày hoặc chọn cố định theo bài; không nhảy ảnh mỗi lần render, reload, đổi tab hoặc đóng mở. Khi tiếp tục attempt dở giữ ảnh theo lesson đó. Chỉ trang chủ/cover thư viện dùng ảnh lớn; trong phòng học không tải ảnh trang trí.
- Ảnh WebP/AVIF local, có kích thước phù hợp thumbnail/hero, srcset/sizes, width/height tránh CLS, lazy-load ngoài màn hình; preload tối đa hero đang dùng khi cần, không tải 21 file khi mở home. Gợi ý ngân sách hero 150–300 KB mobile, thumbnail nhỏ hơn, đo trên thiết bị thật. Có fallback màu/ảnh local, alt mô tả khi ảnh mang ý nghĩa; không phát sinh CDN/API mới.

### 5. Lộ trình, Ôn tập, Kho học liệu, Luyện thi (Bản 2)

| Trang | Bố cục và tương tác |
| --- | --- |
| Lộ trình | A1 → A2 → B1 → B2 (TOEIC riêng khi sẵn sàng); unit theo thứ tự, prerequisite, trạng thái chưa học/đang học/đã qua/đến hạn, bài tiếp theo nổi bật; ưu tiên list/path dễ xem mobile chứ không ép skill tree phức tạp. |
| Ôn tập | Số mục đến hạn, từ vựng, ngữ pháp, sổ lỗi sai; CTA ôn ngay. Flashcard mặt trước hỏi và mặt sau đáp án/IPA/ví dụ; tự đánh giá Sai/Khó/Đúng/Dễ; lưu SRS thật, không chỉ animation. Lỗi sai có bộ lọc skill/tag, lần sai, thời điểm đến hạn, luyện lại item hoặc biến thể phù hợp. |
| Từ vựng/Ngữ pháp | Search, level A1–B2, chủ đề, tiến độ; lười tải deck/lesson theo ID; từ/IPA/nghĩa/collocation/ví dụ; grammar lý thuyết ngắn + ví dụ + bài tập. Giữ dictionary, popup, dictation, shadowing hiện có. |
| Luyện thi | VSTEP/TOEIC phân nhóm rõ; VSTEP 4 kỹ năng, Part/Task, level, thời lượng, lịch sử; filter dễ dùng; nút luyện theo dạng / luyện timed / bộ đủ 4 kỹ năng khi thực sự có. Không dùng nhãn đề thi thật nếu tự soạn/recall, không quảng cáo mock chuẩn hóa khi chưa hiệu chuẩn. |
| Thống kê | Mục tiêu, xu hướng theo 4 kỹ năng, điểm luyện và lỗi thường gặp, progress từng dạng, thời gian học và lịch sử; biểu đồ ít nhưng có ý nghĩa; chỉ dùng dữ liệu user; thiếu dữ liệu hiển thị rỗng có hướng dẫn. |
| Thêm / cài đặt | Tài liệu chuẩn, nhóm 2 người, lịch sử, profile, mục tiêu, tùy chọn API, cài đặt audio, đăng nhập/đăng xuất và các mục legacy; không mất tính năng. |

### 6. Phòng học / phòng thi — Editorial (Bản 3)

- Shell focus: nền paper, typography rõ, tiêu đề nhỏ, bộ đếm câu/tiến độ, timer chỉ khi mode cần, nộp/lưu thoát rõ. Desktop Reading: passage trái, câu hỏi phải, scroll hợp lý (có thể 55/45), giữ số đoạn và vị trí đang đọc; mobile 1 cột, tab/chip “Bài đọc / Câu hỏi” hoặc split theo chiều dọc, không buộc cuộn ngược nhiều lần, giữ vị trí mỗi pane. Tra từ, highlight dẫn chứng, dịch, ghi chú nếu chế độ học cho phép. Locked/timed phải tuân quy tắc hiện có, không tự mở hint/đáp án trước nộp.
- Listening: audio player gọn, state loading/ready/error/retry, rõ đoạn/part và quy định phát lại theo mode, thời gian/tiến độ; signed URL theo contract, chặn nộp khi yêu cầu audio chưa đáp ứng. Không gửi transcript tới client trước thời điểm được phép; không phát libflite lỗi hoặc preview Piper chưa duyệt. Transcript, evidence/giải thích sau nộp khi được phép.
- Writing: đề + requirements, editor đủ rộng, đếm từ trực tiếp, autosave, timer khi cần; dàn ý/template/checklist trong practice, không lộ mẫu khi locked; sau nộp hiển thị rubric, lỗi và bài mẫu. AI chấm chỉ khi user chọn/đúng quyền, không tự phát sinh request.
- Speaking: prompt theo Part, preparation/recording controls, trạng thái permission/capture, timer đúng mode, nghe lại và lưu; hướng dẫn dàn ý khi practice, bài mẫu sau nộp. Không chấm phát âm từ text; lỗi mic có hướng dẫn khôi phục, giữ draft.
- Kết quả: tổng điểm luyện theo skill, từng câu đã làm, lý do đúng/sai/dẫn chứng, các dạng lỗi, nút “Ôn lỗi này” và “Tiếp tục lộ trình”. Mẫu và hướng dẫn hiện theo version/eligible attempt, không gọi API lại khi xem lịch sử.

### 7. Responsive, accessibility, performance & bảo toàn chức năng

- Thiết kế mobile-first (Hiệp học chủ yếu điện thoại); test viewport 360, 390, 430, 768, 1280, 1440px. Không horizontal overflow; safe-area cho navbar/footer, bàn phím mở không che editor/CTA, tap target gợi ý >=44px; hỗ trợ zoom, focus visible, keyboard, label form, aria state/role phù hợp. Font tiếng Việt không lỗi, text contrast WCAG AA, chế độ tương phản cao usable.
- Không đổi kiến trúc web static HTML/JS/CSS sang framework hay server mới chỉ vì UI. Dùng CSS tokens/layers/component styles và module JS theo cấu trúc repo; đọc AGENTS.md, xác định nguồn build đúng, không sửa file artifact rồi bị overwrite. Ưu tiên DOM gọn, lazy-load bank/audio/ảnh theo route/ID, không tải toàn bộ dictionary và MP3 đầu trang; giữ cache đúng version. Không thêm thư viện nặng, font/ảnh remote runtime hoặc paid API.
- Trước khi sửa, Claude lập inventory UI hiện có (route, DOM ID, handler, storage, auth, RPC, data contract), map cũ→mới. Không đổi schema, ID, RLS, grading, timer, signed audio, localStorage vstep-state, att_*, draft_* hoặc account/group semantics nếu chưa có migration được duyệt; không xóa tính năng vì demo chưa có. Không gọi API tự động từ trang chủ. Không đưa private seed, key, đáp án, transcript, audio lên public. 
- State thật: skeleton nhẹ/loading, offline/network error, thiếu học liệu, no due items, empty history, permission denied, resume draft, stale data, cập nhật app đang thi; không mock số liệu hoặc nút chết. Giữ draft và scroll, refresh không sinh đề mới; update thông báo không tự reload giữa bài.

### 8. Quy trình giao Claude và Anti

1. Claude đọc V4 demo, mục roadmap lộ trình học tự động, AGENTS, current README, docs VLE và source thực; gửi Hiệp inventory/map và bản layout desktop + mobile trước khi thay production. Nếu demo unavailable báo rõ, dùng spec này làm fallback; không tùy tiện đổi style. 
2. Thực hiện trên nhánh frontend riêng (ví dụ work/frontend-v4, xác nhận nhánh đang dùng); tách PR shell/home + phòng học + các trang còn lại để không xung đột với work/content-dom/backend. Kế hoạch học đang xây có thể nối adapter khi contract ổn định. Chỉ owner duyệt merge main; giữ nhánh content và private độc lập.
3. Anti QA: so sánh screenshot desktop/mobile theo tinh thần demo (Home xanh/phong cảnh, Dashboard navy, Focus editorial), kiểm mọi nav/CTA, đúng active state, contrast/overflow, loading/offline, resume, auth/nhóm, chấm/lưu/đọc kết quả, audio signed URL, bảo mật đáp án, API count, lazy-load. Test smoke chức năng cũ và regression; test UI từ dữ liệu thật staging, không dùng fake metrics. 
4. Definition of Done: Hiệp duyệt visual preview; không mất chức năng hoặc dữ liệu, mọi CTA có thật, các bài không approved bị chặn, không tăng API cho tác vụ thường ngày, không merge main khi còn P0/P1. Claude ghi commit, screenshots/preview, test và tồn đọng trong README. Anti ghi review độc lập.

**Phân công không đổi:** Đốm ưu tiên phương pháp học/ôn tập, xử lý review học liệu và hoàn thiện audio; không nhận triển khai UI trong đợt này. Claude phụ trách frontend V4 + tích hợp lộ trình; Anti kiểm định. 

## STAGING REVIEW — nhánh `review/web-staging` (chưa gộp main, chờ Hiệp duyệt)

Nơi Hiệp, Đốm, Claude và Antigravity cùng review web trực tiếp theo [WEB-REVIEW.md](content-src/vstep/review/WEB-REVIEW.md). Ghi lỗi theo mẫu issue `[WEB-Rxx]` trong file đó, kèm commit bên dưới.

| Mục | Giá trị |
| --- | --- |
| Preview theo nhánh (luôn là bản mới nhất) | https://review-web-staging.tu-hoc-tieng-anh.pages.dev |
| Preview cố định của commit | xem bình luận Cloudflare trong PR #11 (mỗi commit một link) |
| Commit đã deploy | `29b3fe5` (sửa 4 P1 + 5 P2 review Anti 22:22); trước đó `ff2ab85` |
| Gốc | `main` @ `8375c1a` (VSTEP v1.0 + Zero AI, PR #10) |
| Thêm so với main | Học liệu Lô 26 Anti đã duyệt (`893e1db`, duyệt `a93865c`): 26 thẻ từ (2.268 → 2.294), 2 set TOEIC 12 câu (265 → 277); WEB-REVIEW.md; tools/validate_vstep_model_addendum.py |
| Backend | **Chưa có Supabase staging riêng.** Mọi bản preview `*.tu-hoc-tieng-anh.pages.dev` không nối CSDL production (index.html: `IS_STAGING`, `STAGING_SUPA` để trống, chặn cấu hình trỏ về `cuhuatjgrskpafdebgpb`), góc trên có nhãn STAGING. Dữ liệu chỉ lưu trong trình duyệt. Web chính `tu-hoc-tieng-anh.pages.dev` vẫn dùng CSDL thật như cũ. |
| AI | Không gọi AI tự động (giữ từ PR #10). Khi chưa có backend staging thì nút "Yêu cầu AI chấm bài này" cũng không gửi được gì. |

**Giới hạn hiện tại:** gói Supabase miễn phí đã đủ 2 dự án nên chưa tạo được CSDL staging. Khi chưa có, preview chỉ review được giao diện, mobile, học liệu tĩnh (từ vựng, ngữ pháp, TOEIC, dictation) và zero AI. Các phần cần máy chủ (Kho đề, Thi thử, Đầu vào, Kế hoạch VSTEP, SRS đồng bộ, RLS 2 tài khoản) chưa review được trên preview. Có CSDL staging thì điền `STAGING_SUPA` rồi nạp migration 001–008 + học liệu v1.0 + 12 bài mẫu Lô 26 (private) bằng tài khoản giả lập.

### Nghiệm thu R01–R09 (cập nhật theo từng commit)

| ID | Trạng thái @ `ff2ab85` | Ghi chú |
|---|---|---|
| R01 Zero AI | Claude: ĐẠT phần tĩnh; đã gỡ link key Gemini (`29b3fe5`) | E2E 65/65 (có 3 ca ZERO-AI). Mở preview ở 360/390/768/1280px: 0 request tới Supabase/functions/Gemini, 0 lỗi JS. Chờ Anti kiểm network; luồng W/S chờ backend staging. |
| R02 Tách staging, RLS | Một phần | Preview không thể ghi production (đã kiểm). RLS 2 tài khoản chờ backend staging. |
| R03 Mobile V4 | Chờ Anti retest `29b3fe5` | Đã sửa P1 thanh chọn bị cắt + P2 TOEIC Part, nhãn, nút 44px. 360/390/768px không tràn ngang. |
| R04 Học hôm nay | Chờ Anti retest `29b3fe5` (phần khách) | Đã sửa lệch 0/5–1/5, tab Hôm nay, khoá Phòng học cho khách. Kế hoạch VSTEP lưu máy chủ chưa review được (không có CSDL staging, Hiệp bỏ qua). |
| R05 Học liệu | Chờ Đốm + Anti | build/validate 0 lỗi, test_content PASS: 2.294 thẻ, 277 câu TOEIC. Bank 320 unit/140 audio nằm ở CSDL. |
| R06 Thi thử | Chờ backend staging | |
| R07 Mastery/SRS | Claude: ĐẠT phần máy chủ, chờ Anti review UI | Tiến độ 7 ngày (009) SQL 18/18; ôn ngữ pháp + lỗi bài đầu vào chấm ở máy chủ (010) SQL 32/32, E2E L27-SRS-SERVER. Cả 009 và 010 đã chạy production (20/12). Preview không có CSDL nên chỉ kiểm được bằng SQL cục bộ + E2E giả lập. |
| R08 Hiệu năng | Chờ Anti | |
| R09 Báo lỗi học liệu | Chưa làm | Web chưa có nút báo lỗi theo task/card ID; cần Đốm chốt trường dữ liệu. |

## YÊU CẦU CHỐT CỦA HIỆP 20/12/2026 — Zero AI tự động (Claude ưu tiên P0)

**Mệnh lệnh triển khai mới nhất, thay thế các mô tả AI mặc định trong README cũ:** mọi hoạt động học, làm đề, xếp lịch, sửa MCQ, tra từ, ôn lỗi, chấm/hiển thị kết quả khách quan, mở tài liệu và xem lịch sử phải dùng dữ liệu soạn sẵn + code. Không tự động gọi bất kỳ API AI/LLM nào (Gemini, Claude, ChatGPT, endpoint AI Edge, dịch vụ AI thay thế). Supabase Auth/DB/RPC/storage và tải file tĩnh vẫn cần để lưu học liệu/tiến độ; không nhầm với API AI. **Chỉ giữ AI tùy chọn chấm Writing/Speaking khi Hiệp chủ động yêu cầu từng bài sau nộp.** Không ẩn nút rồi coi như đã bỏ. Không xóa dữ liệu cũ. Phần này cần Claude triển khai trên nhánh frontend/backend riêng, Anti kiểm, Hiệp duyệt mới merge.

### A. Audit web production V4 & mã main d243f12 — các lỗi phải sửa

Đốm đã xem trực tiếp #home, #practice, #vle, #today ở desktop chưa đăng nhập, đối chiếu index.html main. Chưa kiểm phiên login/mobile/network thực tế; các call graph sau là bằng chứng mã nguồn, không phải đo số lần gọi production. Dùng tên hàm để tìm, dòng có thể đổi.

| Ưu tiên | Tồn tại | Yêu cầu thực hiện / kiểm chứng |
| --- | --- | --- |
| P0 | `ask/askGPT/aiApi/geminiDirect`, generic `supa.functions.invoke('ai', {prompt,...})`, serverAiOk mặc định khi login, copy–dán GPT fallback | Vô hiệu hóa/xóa call path sinh nội dung khỏi runtime, route trực tiếp và generic backend handler; chỉ giữ handler grading W/S có auth/attempt/version/rubric/explicit action. Không cho gửi arbitrary prompt, không gọi Gemini direct từ trình duyệt, không giữ/sync key người dùng cho tính năng cũ; xử lý key legacy an toàn, không ghi log hoặc xóa dữ liệu học. Kiểm key có sẵn cũng không tự gọi. |
| P0 | `openRead/genReading/verifySet`, `openListen/genListen` tạo đề và bước AI kiểm câu hỏi; #practice “Làm bài” vẫn dẫn code cũ | Mọi level/Part/Task và nút luyện theo kỹ năng mở selector bank approved exact version, MCQ chấm server. Thiếu bài hoặc level -> báo thiếu, gợi ý bài approved phù hợp hoặc quay kho; tuyệt đối không sinh đề. Bỏ link “Muốn AI tạo bài mới”. Giữ lịch sử/gen_* đã lưu để xem/luyện lại, không gọi lại. |
| P0 | `openQuick` sinh Reading + 4 thông báo bằng AI, nút Thi thử nhanh ở home & daily | Thay bằng quick_practice L25 (14 câu, 15 phút ước tính), hoặc bộ đủ điều kiện đã duyệt; thiếu thì block. Cập nhật nhãn, không chạy cả hai luồng. |
| P0 | `takePrompt/openWrite/openSpeak` tạo prompt W/S; `vleWriteRoom/vleSpeakRoom` sau submit tự gọi `vleGrade`; legacy grade/transcribe/model answer/regrade/remedial | W/S dùng đề, dàn ý, checklist, bài mẫu có sẵn đúng version. “Nộp bài” chỉ lưu + tự soát; nút riêng “Yêu cầu AI chấm bài này” sau nộp (tùy chọn, có thông báo hạn mức); không gọi lúc bắt đầu, nộp, xem lại, auto retry. Ghi âm nghe lại không AI; nhận dạng giọng của trình duyệt nếu có phải tùy chọn, không tự gửi provider. Không tính pronunciation/fluency từ text. Cache và quota per user/attempt/version/rubric/input, atomic lease, chống double click; nếu busy/quota thì self-check. Chấm lại có chủ đích, không phát sinh chỉ do refresh. |
| P0 | `todayAct(words/more)/genDeck`, tạo bộ từ, AI enrich example/related words | Dùng vocab bank/dictionary/word family sẵn, chọn card chưa học, nếu hết thì ôn due hoặc báo thiếu; bỏ nút tạo bộ bằng AI ở Hồ sơ/Sổ tay, dùng tìm kiếm theo level/topic. |
| P0 | `openGram` có bài soạn sẵn nhưng fallback `g-gen`/tạo thêm 20 câu AI | Chỉ mở grammar bank exact ID/version, chọn bài luyện có sẵn, không sinh bài C1/C2 chưa có. Giữ bài tự tạo cũ chỉ ở lịch sử. |
| P0 | `makePlan(opts,extraNotes)/makePlanAI`, `makePlanLocal.skillTask` trả source:'ai' nếu thiếu unit; legacy planner/planAct genDeck | Xóa đường chọn AI/notes prompt, thay lộ trình bằng L24, whitelist source; thiếu bank/quyền/audio thì unavailable, không genDeck/genReading. Không khôi phục khung “Lộ trình ~4 tháng” Hiệp đã yêu cầu bỏ; path A1→B2 dùng tiến độ thật, không calendar giả. |
| P0 | `openToeic` sinh đề; `openToeicSet` đã có bank | Chỉ mở TOEIC bank, bỏ generation cho Part chưa có. Listening/Speaking dùng audio có sẵn/ghi âm; W/S chỉ grade tùy chọn sau nộp. |
| P0 | PDF/document OCR/AI extraction, tạo bài từ tài liệu, AI outline, AI sửa lỗi/tạo bài bổ trợ, coach #coach/#gpt và nút settings cũ vẫn có code | Giữ PDF gốc, text extraction local nếu có, import JSON/đề đã chuẩn hóa thủ công; không gửi hình/tài liệu vào AI. Tắt coach/chat/generic prompt route, bỏ menu/link/shortcut/old hash hoặc redirect an toàn; giữ docs cũ; outline/model/remediation dùng support bank và tag rules. |
| P1 | #today hiển thị “AI xếp lộ trình”, bài test đầu vào cũ 20+8+8 câu + W/S, ghi 40 phút nhưng riêng các phần cộng >40; tự quy level | Thay diagnostic.public.json v2 L23 + server key riêng. Core 36 câu, Listening 12 câu khi đủ audio, W/S tự kiểm; đưa kết quả sàng lọc, không CEFR/điểm thi giả; thời lượng ước tính đúng từng phần, không bắt chấm AI để có lộ trình. |
| P1 | #home hiển thị 0/4 rồi #today 1/4 dù chỉ mở trang (no due được tính xong); CTA đưa tới danh sách cũ; Home B1 còn Phòng học mặc định B2 | Một source of truth plan L24, empty due không cộng bài xong, phân biệt chưa học/chưa đánh giá/0. CTA mở task thật tiếp theo/resume; độ khó manual riêng có nhãn, daily theo hồ sơ/mục tiêu. Giữ draft, không tự tạo đề khi load. |
| P1 | Kho VSTEP cần login, bank/DB/audio chưa xác minh đủ 320 unit/140 MP3 đã duyệt ở production | Đối chiếu counts theo status/version thực; import staged + private handoff đúng quyền, review gate; verify signed URL/hash và audio availability, không publish draft/mark ready giả. Bài mẫu và đáp án ở server; sau submit mới hiển thị. Không dùng libflite lỗi/audio browser đọc tự động thay đề thi. |
| P1 | Hồ sơ năng lực/lỗi sai còn luồng cũ, mastery chưa tích hợp | Port L21–24; 30 phương pháp, placement, SRS, error notebook, mastery theo tag; review_due khác unknown, backlog dài có lựa chọn tăng thời lượng. Thống nhất ID/version, RLS hai user, ledger/CAS. Khóa bài chưa đạt prerequisite nhưng không khóa nhầm bài đã học. |
| P2 | Home xanh/phòng học đỏ/kho navy đúng V4, nhưng ảnh hiện là tranh; Phòng học và Kho đề trùng CTA, footer còn “đề AI soạn” | Giữ thiết kế; chỉ chuyển ảnh demo có quyền nếu Hiệp duyệt (WebP local, lazy-load, không API tạo ảnh), giảm CTA trùng. Phòng học = hướng dẫn/luyện theo dạng, Kho = tìm đề đã duyệt/series; sửa toàn bộ copy AI mặc định, ghi “đề luyện tự soạn, không phải đề thật”. |
| P2 | Chưa QA mobile và logged-in; nhiều phần vẫn bố cục cũ | Kiểm 360/390/430/768/1280, navbar không che submit, tap target, focus/contrast, keyboard/safe-area, audio player/retry, no horizontal overflow, passage/question scroll, empty/loading/offline, resume, đồng bộ. Không redesign toàn bộ hoặc thêm framework. |

### B. Trình tự Claude phải làm (tiết kiệm token và phí)
1. Inventory mọi `ask`, `aiApi`, `askGPT`, AI invocation, old route, direct provider URL, fallback, scheduled/background handler, data import, hidden button; sửa frontend **và** server gate. Giữ grade W/S optional, tuyệt đối không dùng endpoint mở cho arbitrary prompts. Không xóa att_*, draft_*, gen_*, vstep-state, hồ sơ 2 user, tự tạo nội dung cũ; migration read-only/dry-run trước, owner duyệt. Đừng chỉ grep nhãn AI.
2. Nối bank approved cho Phòng học, quick, TOEIC, vocab/grammar/drills, model/guide; đối chiếu private handoff L10–23 và production DB, không import đáp án vào public. Xác nhận audio 140 PASS chưa đồng nghĩa uploaded/ready. Không tự động sinh thêm khi hết, không đề xuất gọi AI để dịch/tra từ.
3. Tích hợp lô 21–25 theo thứ tự, đọc [daily README](content-src/vstep/daily/README.md), [exam README](content-src/vstep/exam/README.md), SRS & placement README; source Python là reference, Claude port phù hợp static JS + RPC/RLS/Edge hiện hữu, không deploy Python/API mới. Placement v2 và private keys đúng version. Tạo kế hoạch theo ngày và mở CTA thật, report luyện thi có null khi thiếu bằng chứng, không dự báo đỗ.
4. Anti chạy test bằng browser/network capture khi login bằng user staging, không sửa production: **0 request Gemini/LLM hoặc functions/v1/ai** trong toàn bộ home, start/reload, quiz, luyện kỹ năng, thi nhanh, thiếu bank, vocab/grammar, PDF, SRS/lỗi sai, placement, nộp W/S/self-check, xem lại history, offline retry. Chỉ một click “Yêu cầu AI chấm bài này” W/S hợp lệ có thể gửi request, cache hit không gọi provider, double-click/retry không phát sinh, generic request/Reading/Listening/unauthorized/version sai bị server từ chối. Kiểm 2 user RLS, timer, audio, draft/version, regressions, signed URLs. Ghi network evidence/CI/screenshots vào README. Không tuyên bố zero AI trước khi kiểm xong.
5. Hiệp duyệt từng PR (P0 -> data/runtime -> UX), không tự merge main hoặc nâng cấp gói trả phí. AI optional có thể lỗi/quota nhưng web vẫn học được toàn bộ. Nếu thiếu data thì ghi rõ số lượng/ID để Đốm bổ sung, không bật AI fallback.

## Nhật ký thay đổi (Claude ghi sau mỗi lần làm)

### 20/12/2026 23:35 — Claude: nút "Đổi tranh" ở trang chủ (nhánh `claude/project-thread-wq7qyb`, chưa gộp main)
- Hiệp muốn tự chọn tranh phong cảnh. Thẻ "Bài học hôm nay" có nút **Đổi tranh** (máy tính: góc trên phải; điện thoại: góc dưới phải trên tranh). Bấm mở bảng 21 tranh + "Tự động theo bài học hôm nay". Lựa chọn lưu trong hồ sơ người học (`P().scene`, đồng bộ theo tài khoản như dữ liệu khác); bỏ chọn = tự động như cũ. Nhãn chủ đề ("Văn hóa"…) vẫn theo bài học, không theo tranh đã chọn.
- Kiểm: E2E 67/67; Playwright 390px và 1280px: chọn tranh, tải lại trang vẫn giữ, chọn Tự động thì trở về tranh theo bài, không tràn ngang, 0 lỗi JS.

### 20/12/2026 23:16 — Claude: gộp PR #11 (`review/web-staging`) vào main (Hiệp chọn "Gộp main ngay")
- Squash-merge; đổi `const BUILD='1797783382'` để máy người học nhận bản mới. Web chính có: học liệu Lô 26–27, sửa 4 P1 + 5 P2 review V4, Tiến độ 7 ngày, ôn ngữ pháp + lỗi bài đầu vào chấm ở máy chủ. Máy chủ (009, 010, 27 bài mẫu) đã chạy trước đó.
- Kiểm trước khi gộp: E2E 67/67, SQL 32/32 + 18/18. Anti chưa retest các mục P1/P2 và giao diện ôn mới: review lại trên web chính.

### 20/12/2026 — Claude: chạy 009 + 010 trên production, nạp 27 bài mẫu Lô 26–27, ôn ngữ pháp và lỗi đầu vào ở máy chủ (`review/web-staging`, chưa gộp main)
- **Production (Hiệp duyệt "chạy migration 009… Làm hết đi"):** migration 009 `vle_progress_week` đã chạy; anon không gọi được, user chỉ gọi được `vle_progress_week`. Thử bằng tài khoản thật trong giao dịch rollback.
- **27 bài mẫu Viết/Nói Lô 26–27** (private, `English-Learning-Private` nhánh `work/lot26-models` 3ce1e82, `work/lot27-models` d288e2c) đã nạp vào `vle_unit_support.model` trên production. 27 `prompt_sha256` khớp đề trên production, SHA256SUMS private khớp; không ghi đè hướng dẫn cũ. Tổng production: 63 bài mẫu. Không có nội dung bài mẫu trong repo này.
- **Migration 010** `supabase/migrations/20261220000010_vle_srs_grammar_placement.sql` (đã chạy production):
  - Ôn ngữ pháp: bảng khoá `vle_grammar_keys` (không cấp quyền client), 968 khoá sinh bằng `tools/gen_grammar_keys.py` từ `content/grammar` (mcq 384, type 336, error 240, order 8). Bài tự soát (viết lại, dịch, sắp xếp có thể có cách khác) không có khoá nên không tính đúng/sai. RPC `vle_srs_grammar_review(p_events)` chấm theo `exercise_id + version` bài học rồi đưa vào lịch SRS lô 23 (ledger chống gửi lại 2 lần).
  - Lỗi bài đầu vào: trigger sau `vle_placement_results` đưa câu sai vào lịch `error` (`placement:<bài>#<câu>`, đúng version); nộp lại y hệt không nhân đôi; có bổ sung cho bài đã nộp (production lúc chạy: 0 bài). `vle_placement_due()` không trả đáp án; `vle_placement_review()` chỉ chấm câu đang có trong lịch của chính người học, trả đáp án + giải thích sau khi trả lời.
  - Production: 968 khoá, md5 khớp bản cục bộ; quyền đúng (anon không gọi được gì, user không đọc bảng khoá/hàm nội bộ); thử bằng tài khoản thật trong giao dịch rollback.
- **Giao diện:** trang Ôn tập có 2 dòng mới "Ngữ pháp đến hạn ôn" và "Lỗi bài đầu vào" (chỉ khi đăng nhập), nút Ôn ngay mở bài ngay trong trang. Bài ngữ pháp soạn sẵn tự gửi câu trả lời lên máy chủ (hàng đợi trên máy, gửi khi có mạng). Sửa thêm: mở thẳng `#review` trước đây ra danh sách trống.
- **Kiểm:** SQL `supabase/tests/vle_srs_grammar_placement_test.sql` 32/32 PASS (Postgres 16 cục bộ); E2E 67/67 (thêm L27-SRS-SERVER); preview vẫn 0 request Supabase/AI ở 360/390/768/1280px.
- **Chưa làm / cần review:** web chính (main) chưa có giao diện này cho tới khi Hiệp duyệt gộp PR #11 (máy chủ đã sẵn, web cũ không bị ảnh hưởng). Số tự soát W/S chưa lưu máy chủ. R09 chưa làm. Anti review UI 2 dòng ôn mới trên điện thoại.

### 20/12/2026 — Claude: tích hợp Lô 27 vào `review/web-staging` (chưa gộp main, CHƯA chạy SQL production)
- **Học liệu/công cụ** từ `0ff32c3` (Anti duyệt `f964252`): vá 2 P2 TOEIC `toeic-p7-b1-training-26` lên version 2 (ngày tăng dần, tag detail); `content-src/vstep/progress/` (README, policy), `tools/vstep_progress.py`, `tools/test_vstep_progress.py`, validator addendum mới. build/validate 0 lỗi, test_content + test_vstep_progress PASS.
- **Tiến độ 7 ngày trên máy chủ:** `supabase/migrations/20261220000009_vle_progress.sql`, RPC `vle_progress_week()` theo auth.uid(), chỉ đọc. Ngày = `submitted_at AT TIME ZONE 'Asia/Ho_Chi_Minh'` (theo góp ý P2 của Anti, không tin ngày client). R/L: lần nộp sớm nhất của mỗi family trong toàn bộ lịch sử, `hints_used=0`, không làm lại; % chỉ khi ≥2 family và ≥20 câu Đọc / ≥15 câu Nghe; so 7 ngày trước theo điểm %. W/S: lượt nộp, số đề, ghi âm; `score` luôn null. Kế hoạch: việc `done`/tổng việc của `vle_daily_plans`. Cờ `api_calls 0`, `not_proficiency`, `pass_prediction null`. Không đụng readiness L25.
- **Kiểm SQL:** `supabase/tests/vle_progress_test.sql` 18/18 PASS trên Postgres 16 cục bộ (stub Supabase + migration 001–009): anon/user khác bị chặn, retry + có gợi ý không tính, biên 00:05 và 23:55 giờ VN, đề đã retired vẫn tính lịch sử, 2 tài khoản tách riêng, chạy lại được.
- **Giao diện:** Kho đề › Hồ sơ năng lực có 2 phần **Tiến độ luyện tập** (thẻ 7 ngày, gợi ý, nút Học tiếp mở Hôm nay) và **Đánh giá có chấm** (mastery + readiness cũ). Máy chủ chưa có migration 009 thì phần tiến độ tự ẩn. E2E 66/66 (thêm ca L27-PROGRESS).
- **Chưa làm (cần Hiệp duyệt hoặc làm đợt sau):** chạy migration 009 trên production; SRS ngữ pháp có khoá version + ledger (mục 3 progress README); SRS lỗi bài đầu vào qua máy chủ (mục 4); nạp 27 bài mẫu W/S Lô 26–27 (private) vào CSDL; số "tự soát" W/S chưa lưu ở máy chủ nên hiện null, chưa gợi ý tự soát. Preview không có CSDL staging (Hiệp bỏ qua) nên phần này chỉ kiểm bằng SQL cục bộ + E2E giả lập.

### 20/12/2026 — Claude: sửa 4 P1 + 5 P2 từ review bản live V4 của Antigravity (22:22) trên `review/web-staging` (`29b3fe5`, chưa gộp main)
- P1 `[WEB-R03]` thanh Danh sách/Thẻ nhớ/Luyện tập và mọi thanh chọn (`.seg`) xuống dòng trên màn ≤600px, nút cao 44px, không còn bị cắt.
- P1 `[WEB-R01]` bỏ link "⚙ Dán key Gemini" (modal Đăng nhập) và nút "Key Gemini của tôi" (modal Tài khoản).
- P1 `[WEB-R04]` trang chủ tính mục "Ôn thẻ đến hạn" giống #today (không còn lệch 0/5 và 1/5); tab "Hồ sơ" đổi thành "Hôm nay" (icon lịch), menu và tiêu đề theo.
- P1 `[WEB-R04]` Phòng học: khi chưa đăng nhập, nút hiện ổ khoá "· cần đăng nhập" và có ghi chú liệt kê phần dùng được không cần tài khoản.
- P2: meta hero giữ cụm icon + chữ; TOEIC Part xuống dòng (không khuất P7); nhãn "Thử nghiệm" không ngắt; bỏ câu chữ "AI đã tạo", "bản trên Claude", "mục Luyện đề"; Nghe chép xếp A1 trước; bộ từ trùng chủ đề hiện "· bộ 1/2…"; ẩn thanh tab rỗng (dấu chấm ở #vle).
- Kiểm: E2E 65/65; chụp lại #vocab, #toeic, #home, #practice, #vle ở 390px và 1280px; preview không gọi Supabase/AI. Anti retest các mục trên ở preview nhánh.

### 20/12/2026 — Claude: dựng nhánh staging review/web-staging + Cloudflare Preview (chưa gộp main)
- Nhánh `review/web-staging` từ main `8375c1a`, thêm học liệu Lô 26 đã Anti duyệt, preview không nối CSDL thật. Chi tiết, URL và bảng R01–R09 ở mục STAGING REVIEW phía trên. Kiểm: E2E 65/65, build/validate 0 lỗi, test_content PASS, Cloudflare Pages deploy thành công `ff2ab85`.
- Chưa làm: Supabase staging riêng (hết chỗ gói miễn phí, chờ Hiệp chọn), 12 bài mẫu W/S Lô 26 (private, chỉ nạp vào CSDL), R09.

### 20/12/2026 — Claude: tích hợp VSTEP v1.0 vào frontend V4 (PR #10, ĐÃ lên production theo duyệt của Hiệp 21:47)

- **Kiểm dữ liệu bằng công cụ Đốm:** materialize private `work/vstep-v1.0` @ `be48022` (217 file khớp hash) rồi `tools/vstep_release.py --require-audio` trên nhánh `work/content-dom` @ `50b073f`: 246 file nguồn, 320 unit, 950 MCQ, 95 guide, 36 model, 10 form, 140 audio, `audio_bytes_verified: true`. Trên nhánh này lệnh báo lệch hash 3 file `tools/build_content.py`, `validate_content.py`, `test_content.py` vì main đã có bản sửa mới hơn của Claude (lazy-load) — không phải lệch học liệu.
- **Staging cục bộ (Postgres 16, đủ migration 001–008 + seed private, không nằm trong repo):** 320/320 cặp (id, version) của release, 950 đáp án khớp `units.json`, payload công khai không có `answer/script/transcript/evidence/explain_vi`; 95 dàn ý + 36 bài mẫu; 140 audio qua `vle_audio_approve` (hash transcript) + `vle_admin_attach_audio` (hash file), chạy 2 lần không nhân đôi; xuất bản theo luồng nháp → phản biện → thử nghiệm → xuất bản; W1-L16-01/03/04 v1 chuyển retired (v2 thay). 84 audio đang có trên production trùng hash với bản release (kể cả 7 bản vá lô 17); mới chỉ có 56 audio lô 19.
- **Migration 008 `20261220000008_vle_v1.sql`** (0 lời gọi AI): đầu vào v2 chấm ở máy chủ (`vle_placement_submit`, khoá trong `vle_placement_keys` không cấp quyền client, đáp án chỉ trả sau nộp, Nghe B1–B2 lấy từ lượt làm thật của người học); 10 bộ luyện thi 23 bài (`vle_forms` giữ blueprint phía máy chủ, `vle_form_start/attempt/finish`, ghim unit/version, hạn giờ, đáp án khoá tới khi kết thúc phiên, `practice_report` theo L25: W/S chỉ có điểm khi người học tự bấm AI chấm, Nói cần file ghi âm); `vle_readiness` (2 bộ 4 kỹ năng độc lập, không trùng family, 30 ngày, không dự báo đỗ); kế hoạch ngày `vle_daily_plans` (1 bản/ngày, CAS theo revision, sự kiện idempotent); `vle_mastery`. `vle_delete_my_data` xoá cả dữ liệu mới. Rollback có phần 008.
- **Giao diện (Kho đề):** tab mới Thi thử, Đầu vào, Hồ sơ năng lực (thay Tiến độ, thêm mastery + readiness), Phương pháp (30 bài L21, câu tự kiểm). Hồ sơ › Hôm nay có “Kế hoạch VSTEP hôm nay” chọn theo lỗi đến hạn, kỹ năng yếu, đầu vào và 15/30/45/60 phút; bài đã làm tự đánh dấu xong. File công khai: `assets/vstep/placement-v2.json` (bản chiếu không đáp án), `assets/vstep/strategy-lessons.json`. Bài mẫu không hiện khi đang trong phiên thi thử.
- **Kiểm tra:** `supabase/tests/vle_v1_test.sql` 49/49 trên staging (anon/user khác bị chặn, không đọc được khoá/blueprint/private, idempotent, CAS, chặn đáp án khi phiên chạy); `vle_test.sql` 143 PASS với 008. E2E 65/65 (thêm 3 ca VSTEP-V1: thi thử, đầu vào 390px, kế hoạch ngày; 0 request AI/Gemini). `validate_content` 0/0, `test_srs.js` 14/14.
- **Production (Hiệp chọn “Lên production hết”, 20/12 21:47):** nạp 102 family/unit/private mới ở trạng thái nháp rồi đối chiếu: 320 unit release trên production khớp staging (md5 dấu vân tay `7e0c10cf…`); 24 dòng dàn ý/bài mẫu mới (7 bài mẫu lô 11 cũ có thêm khoá `note`, đáp án giống). 56 audio lô 19: `vle_audio_approve` khớp hash transcript, tải MP3 kiểm sha256, gắn vào `vle_unit_audio`. Xuất bản 228 unit, retired W1-L16-01/03/04 v1: hiện published Nghe 140, Đọc 60 (giữ R-L10-03 v2), Viết 60, Nói 60. Migration 008 đã chạy (18 hàm cùng md5 với staging). Khoá đầu vào + 10 blueprint `approved` khớp md5 staging; `vle_form_check` cả 4 kỹ năng: 10/10 bộ đủ đề. Edge Function `ai` v13 = bản grade_ws (prompt tự do → 410; chưa đăng nhập → 401). Hàm tạm tải dữ liệu đã trả về stub 410. Gộp main, đổi BUILD.
- **Còn tồn tại:** (1) Chưa thử bằng tài khoản thật trên production các luồng Thi thử/Đầu vào/Kế hoạch ngày (đã kiểm hàm SQL và mock E2E). (2) Release ghim R-L10-03 v1, production đang dùng v2 (Hiệp đã duyệt): giữ v2. (3) `vle_srs_test.sql` ca chạy lại migration cần đường dẫn tuyệt đối khi chạy ngoài repo. (4) Lỗi sai ở bài đầu vào chưa đưa vào sổ SRS (chỉ hiện giải thích + dùng để xếp kế hoạch). (5) Readiness gần như luôn “chưa đủ bằng chứng” cho tới khi người học tự bấm AI chấm đủ Viết/Nói của 2 bộ: đúng thiết kế L25, không tự chấm.

### 20/12/2026 — Đốm: chốt VSTEP v1.0 sau Anti review L24–25

- **VSTEP v1.0 — bàn giao nguồn đã review, chưa deploy.** Đọc [README release](content-src/vstep/release-v1/README.md) và [manifest](content-src/vstep/release-v1/manifest.json). Ghim nguồn Anti duyệt `94545a2c434706a73ed87dbc211669dcb5754ee8`, 0 P0/P1. Đối chiếu 244 file nguồn cũ với GitHub (git blob hash khớp 100%). Commit hiện tại trên `work/content-dom` chứa thêm manifest, verifier, nhật ký; main nguyên trạng.
- **Private:** [release v1.0](https://github.com/Hiep-h/English-Learning-Private/tree/work/vstep-v1.0/release/vstep-v1.0) commit `be480226ef77e76a61eefccf306d04b44903f944`; index ghim các commit, chọn L16 v2, L18 v2, 7 audio vá và đủ 56 audio L19. Script materialize xác minh từng hash; không gửi ZIP, không đưa private key/đáp án/transcript vào web tĩnh.
- **Kiểm kê:** 320 unit VSTEP (R60/L140/W60/S60), 950 câu R/L, 10 blueprint mock 23 unit, 95 guide, 36 model theo task W/S. Bank chung: 2.268 từ, 48 bài ngữ pháp/1.440 câu, 50 model chung, 100 dictation, 100 shadowing, 48 bộ TOEIC/265 câu.
- **Kiểm kỹ thuật:** py_compile; 8 suite/90 test PASS không skip; build+validator 0 lỗi/0 cảnh báo; release verifier PASS (private JSON, projection/keys, IDs, version, blueprint, placement, 140 review PASS khớp script và audio hash records). Chưa tải/re-hash byte MP3 hoặc nghe lại 140 file; yêu cầu Claude materialize --audio và chạy verifier --require-audio trước tích hợp. Không tự nhận là đề thi thật/điểm thi chuẩn hóa. Guide/model theo từng task chưa đủ 120, dùng rubric/self-check chung.
- **Claude làm tiếp:** đọc README release, staging trước, giữ dữ liệu học viên và ID/version, test RLS/idempotency, giữ quick B2 strict và ledger atomic theo Anti. Chỉ AI Writing/Speaking khi người học bấm yêu cầu, mọi tính năng khác không gọi LLM. Sau khi Hiệp duyệt mới merge/deploy. Không sửa index.html, supabase/ hay content/ trong lần bàn giao này.


Mỗi mục ghi: việc đã làm, commit, đã kiểm tra bằng cách nào, và chỗ cần review. Mới nhất ở trên. Chi tiết số lượng học liệu xem mục "Tiến độ thực tế 8 ngân hàng học liệu" bên dưới.

### 20/12/2026 · Claude — P0 Zero AI tự động + nối lô 25 (quick) + gộp học liệu lô 17–25 (nhánh `claude/project-thread-a6tmzt`, chờ Anti kiểm, Hiệp duyệt)
- **Gộp** `work/content-dom` @ `8528fcf` vào nhánh dựa trên `main` (chỉ xung đột README, giữ cả hai phía). Build `content/` lại: 2.268 thẻ từ (+150 thẻ A1–A2 lô 17), validate 0 lỗi/0 cảnh báo.
- **Lõi fail-closed:** `ask/askGPT/aiApi/geminiDirect` luôn từ chối (`code:'noai'`), `apiOn/serverAiOk/myKey` = false, không lấy `claude.use('sample')`, không đọc/đồng bộ key Gemini; xoá key cũ khỏi localStorage (`vstep-gkey` và cờ AI, không phải dữ liệu học; bản `gkey` trong tài khoản giữ nguyên, không đọc). `#coach`, `#gpt` về Trang chủ. Không xoá `att_*`, `draft_*`, `gen_*`, `vstep-state`.
- **Nối bank thay AI:** Đọc/Nghe (mọi level/Part, bộ đầy đủ) mở Kho đề lọc sẵn kỹ năng/phần (`openBank`), bỏ link “Muốn AI tạo bài mới”; bài đề thật đã nạp vẫn mở như cũ. Viết/Nói VSTEP mở Kho đề; dạng chưa có đề soạn sẵn (A1–A2, TOEIC W/S, test đầu vào khi hết pool) báo thiếu, chỉ dùng lại đề cũ còn trong pool. TOEIC Part mở bộ soạn sẵn đúng Part. Từ mới hôm nay/lộ trình lấy từ bộ soạn sẵn, hết thì báo và gợi ý ôn thẻ đến hạn. Ngữ pháp chỉ mở bài soạn sẵn (bỏ “Tạo thêm 20 câu bằng AI”, bỏ sinh bài chưa có). Lộ trình luôn `makePlanLocal`, bỏ `source:'ai'` (thay `vle_quick`/`vle_list`). Bỏ tạo bộ từ AI, bổ sung từ liên quan AI, ôn trọng tâm AI (thay bằng Ôn lỗi Kho đề + bài ngữ pháp yếu), dàn ý AI (thay bằng mở phòng viết với khung soạn sẵn), AI chấm thử bài mẫu, tạo đề/tách đề/tóm tài liệu bằng AI (Nạp đề chỉ nhận JSON đã chuẩn hoá; PDF/ảnh đọc bằng code/OCR trên máy). Tự chép ghi âm bằng AI đã tắt.
- **Viết/Nói:** “Nộp bài” chỉ lưu + mở tự soát (dàn ý, checklist, bài mẫu đúng version). Nút riêng **“Yêu cầu AI chấm bài này”** sau nộp, gửi `{action:'grade_ws', vle_attempt}`; có khoá chống bấm đúp phía web, máy chủ đã có khoá/cache/hạn mức (`vle_ai_claim`). Nói không lưu ghi âm thì bản ghi chỉ giữ trong trang để gửi khi bấm. Phòng Viết/Nói cũ ngoài Kho đề: nộp = lưu + tự soát, không chấm. Test đầu vào cũ: Viết/Nói chỉ tự kiểm, không suy trình độ.
- **Edge Function `ai`:** gỡ đường `{prompt,images,schema}` (trả 410), chỉ nhận `action:'grade_ws'` + attempt Viết/Nói đã nộp của chính người dùng (`not_ws` 403 cho Đọc/Nghe). **Chưa deploy**, cần Hiệp duyệt.
- **Lô 25 quick_practice:** Thi thử nhanh = 1 Đọc 10 câu + 4 Nghe Phần 1 (14 câu, ~15 phút), đúng mục tiêu B1/B2 theo `target`, audio ready, ưu tiên bài chưa làm; thiếu thì chặn và báo số bài. Mỗi bài chấm ở máy chủ, có tổng kết. Production hiện có 2 Đọc B1 + 36 Nghe P1 B1 published nên chạy được mức B1 và B2.
- **Kiểm thử:** E2E `python3 tests/e2e/run_qa.py` **62/62 PASS** (cả sau khi gộp main có PR #9; kết quả `docs/qa/zero-ai-e2e-claude.json`) (thêm 3 ca ZERO-AI: nộp Viết 0 request, 1 click = 1 request `grade_ws`, bấm đúp không gửi thêm; 10 luồng cũ 0 request Gemini/`functions/v1/ai`, 4 hàm lõi từ chối; quick_practice chọn/chặn đúng). Sửa 9 ca cũ theo hành vi mới (coach/gpt về home, AI chấm qua nút). Unit test tools: content, daily, exam, srs, placement, strategy OK. Chưa đo mạng thật khi đăng nhập production.
- **Còn lại (chưa làm trong đợt này):** deploy Edge Function; L21 30 phương pháp lên UI; placement v2 L23 (key ở server, cần migration); L24 kế hoạch ngày (bảng plan/event ledger + RLS, cần migration); L25 full form/readiness (blueprint private, session pin ở server); SRS L23 đang ở PR #9. Số đề published production còn ít: Speaking 0, Writing 4, Reading 4.

### 20/12/2026 · Claude — Lịch ôn SRS lô 23 vào web + Supabase (nhánh `claude/project-thread-j0k2ol`, chờ Hiệp duyệt)
- **Nguồn:** hướng dẫn và bản tham chiếu của Đốm (`content-src/vstep/srs/`, `tools/vstep_srs.py`, `tools/test_vstep_srs.py` trên `work/content-dom`), policy v1: khoảng 1/3/7/14/30 ngày.
- **Supabase (migration `20261220000007_vle_srs.sql`):** bảng `vle_srs_states` (một hàng lịch cho user + kind + id + version) và `vle_srs_events` (ledger, unique user + event_id). Hàm lõi `vle_srs_apply` = `transition()` (khoá theo mục, ghi ledger + lịch cùng transaction, gửi lại không tính 2 lần, ngày tính theo giờ Việt Nam ở máy chủ); trình duyệt không gọi được. `vle_submit_attempt` thay khối ôn lặp DX-13 bằng sự kiện `error_scored` cho từng câu (sai → again, đúng không gợi ý → good); sổ lỗi `vle_error_reviews` giữ số lần sai và được đồng bộ ngày hẹn/trạng thái từ lịch, nên màn Ôn lỗi/Tiến độ cũ không đổi. Sổ lỗi cũ được chuyển một lần sang lịch (giữ số lần sai, ngày hẹn). RPC mới cho thẻ từ: `vle_srs_vocab_review(p_events)`, `vle_srs_my_states(p_kind)`. `vle_delete_my_data` xoá cả lịch.
- **Web:** bản JS của `transition` / `review_queue` / `retry_allowed` (đối tượng `SRS` trong `index.html`). Thẻ nhớ: lật thẻ rồi mới chọn Quên / Khó / Nhớ / Dễ; Quên thì ôn lại 1 lần trong buổi nếu còn ≥ 2 thẻ khác (lần ôn lại không giãn lịch). Bài luyện từ: sai → again, đúng → good. Dữ liệu cũ `state.srs[bộ][thẻ]=[hộp, hạn]` vẫn giữ, thêm phần tử thứ 3 là trạng thái policy v1; thẻ cũ được chuyển khi chấm lần đầu. Đăng nhập thì sự kiện được gửi lên máy chủ (hàng chờ `state.srsQ`, gửi lại an toàn), máy chủ trả lịch chuẩn. Trang Ôn tập có ô "Ôn ưu tiên hôm nay" (review_queue: đến hạn lâu nhất trước, cùng ngày thì lỗi trước, tối đa 3/5/8/10 mục theo số phút/ngày, giữ cố định trong ngày).
- **Chưa làm:** lịch cho bài ngữ pháp (máy chủ chưa có đáp án ngữ pháp để chấm, nên chưa tin kết quả từ trình duyệt); `mastery_profile` / `planner_profiles` chưa nối vào Tiến độ.
- **Kiểm thử:** Postgres 16 cục bộ: `supabase/tests/vle_test.sql` 144 ca (đã sửa các ca DX-13 theo luật SRS) + `supabase/tests/vle_srs_test.sql` 35 ca (fixture của Đốm, quyền, 2 người dùng, gửi lại, chuyển sổ lỗi cũ, chạy lại migration). `node tests/srs/test_srs.js` 14/14 (cùng fixture). E2E 59/59 PASS. Thử tay: ô ưu tiên và thẻ nhớ 4 nút ở 390px, không lỗi trang.
- **Production:** Hiệp duyệt 20/12 21:10. Đã chạy migration 007 lên Supabase (hàm nộp bài trên production khớp staging trước và sau khi chạy; quyền: trình duyệt không gọi được hàm lõi, không ghi thẳng bảng). Sổ lỗi production đang trống nên không có lỗi cũ cần chuyển. Gộp main, BUILD='1797775918'.

### 20/12/2026 – 21:16 · Review độc lập Lô 24–25 (`8528fcf`: Daily Planner, Exam Readiness, 2 bản vá P2 L23 & Zero AI tự động) — **ĐẠT (0 lỗi P0/P1)** (Antigravity)
- **Kiểm thử tự động trên checkout sạch (`work/content-dom` @ `8528fcf`):**
  - `test_vstep_daily.py` **15/15 PASS**, `test_vstep_exam.py` (kèm `VSTEP_BLUEPRINTS` L20 + `VSTEP_LEGACY_PUBLIC` thật) **11/11 PASS (0 skipped)**, `test_vstep_srs.py` **22/22 PASS**, `test_vstep_placement.py` (kèm `PLACEMENT_KEYS` v2) **15/15 PASS**, `test_vstep_strategy.py` **8/8 PASS**, `test_vstep_draft.py` **10/11 PASS** (1 skip gói private ngoài repo), `test_content.py` **PASS**.
- **Xác nhận 2 bản vá P2 Lô 23 — ĐẠT:**
  - Kẹt mục ôn dài trên gói 15 phút: `tools/vstep_daily.py:77–80` phát hiện `long_due` (`minutes > budget // 3`), trả `suggested_budget` và gắn cảnh báo `review_requires_longer_session` thay vì treo vô hạn.
  - Phân tách tag quá hạn >30 ngày: `tools/vstep_srs.py:165–167` bổ sung `review_due_tags` riêng trong `planner_profiles()`, không gộp nhầm với `unknown` (được xác thực qua `test_review_due_distinct_from_unknown`).
- **Daily Planner (`tools/vstep_daily.py`, `content-src/vstep/daily/`) — ĐẠT:**
  - Khóa phạm vi theo `user_id` + ngày (`Asia/Ho_Chi_Minh`), ổn định khi refresh, `update_task()` kiểm `revision` (CAS) + idempotent theo `event_id` + chỉ chấp nhận bằng chứng hoàn thành có `verified: True` từ server (`evidence_type` trong whitelist).
  - Đúng thứ tự ưu tiên `resume` (không cắt dở, đánh dấu `over_budget`) → `due` cũ nhất & lỗi trước → mục ôn mới khi hết backlog (1 hạn mức ôn duy nhất, không lặp đôi) → `carry` đúng cặp `(id, version)` → kỹ năng yếu/prereq exact version/mục tiêu (tối đa 2 bài) → recap; `api_calls: 0`, không fallback AI.
- **Exam Practice, Readiness & Bảo mật (`tools/vstep_exam.py`, `content-src/vstep/exam/`) — ĐẠT:**
  - `validate_form()` / `open_form()`: xác thực 10 blueprint L20 (23 unit/đề, 4R/40Q/60p, 14L/35Q/40p, 2W/60p, 3S/12p), chặn đề chưa duyệt/thiếu unit/thiếu `audio_ready`, không quảng bá đề thiếu là full form; `official_exam: False`, `api_calls: 0`.
  - `quick_practice()`: 1 bài Đọc 10 câu + 4 câu Nghe Part 1 (14 MCQ, ước tính 15 phút) từ ngân hàng đã duyệt chưa làm, không cắt câu/clip, không sinh đề AI.
  - `practice_report()` & `readiness()`: W/S chỉ tính điểm khi `rubric_reviewed: True` & `rubric_version == 2` (Speaking đòi thêm `audio_evidence: True`), chưa có trả `submitted_unscored` (`score: None`); Writing trọng số `(T1 + 2*T2)/3`; readiness đòi 2 full form 23 family độc lập có bấm giờ trong 30 ngày, `pass_prediction: None`, `not_official: True`, `not_cefr: True`.
- **Nguyên tắc Zero AI tự động — ĐẠT:**
  - `grade_permission()` khóa chặt: chỉ cho `writing`/`speaking`, kiểm `owner_id == user_id`, đúng `attempt_id`/`version`, `submitted` + `authorized`, `action == 'grade_open_skill'`, `explicit_click is True`; kiểm `cache_hit` → `busy` → `quota_remaining > 0` trước khi trả `reserve_and_grade`.
  - Bảng P0–P2 Zero AI tự động trong `README.md` rõ call site, thứ tự triển khai và tiêu chí nghiệm thu network (`0` request AI ngoài click chấm W/S hợp lệ); không rò rỉ đáp án/blueprint private vào repo công khai.
- **2 lưu ý nhỏ cho Claude khi nối runtime (P2 — không chặn gộp):**
  1. `tools/vstep_exam.py:87` (`quick_practice`): điều kiện `u['target'].startswith(goal + ' ')` hiện loại 5 bài Đọc `B2–C1` Lô 18 v2 (`target: "B2–C1 practice; CEFR estimated"`) khi `goal == 'B2'` (do dấu gạch nối `–` thay vì dấu cách). Nếu muốn cho phép bài `B2–C1` vào luyện nhanh B2 thì khớp `('B2 ', 'B2–')`; nếu cố ý giữ thuần B2 thì giữ nguyên.
  2. `tools/vstep_daily.py:139–165` (`update_task`): hàm thuần chỉ kiểm `event_id in seen` (không tự ghi vào `seen`); khi Claude port sang DB/RPC cần đảm bảo ghi `event_id` vào sổ cái và cập nhật `revision` CAS trong cùng 1 transaction atomic theo từng user.
- **Ranh giới:** Không merge `main`, không sửa `index.html`/`supabase/`/`content/`/`content-src/`, không công khai blueprint hay đáp án private.

### 20/12/2026 · Đốm — Lô 24–25 + yêu cầu Zero AI tự động của Hiệp (chờ Anti)
- Audit production V4 và main d243f12: chỉ ẩn coach/ChatGPT, legacy AI generation/fallback/auto W/S grade còn tồn tại. Thêm mục YÊU CẦU CHỐT phân P0/P1/P2, call sites, thứ tự và network acceptance, chỉ giữ AI W/S sau click riêng. Không sửa UI/backend/main, không tuyên bố production đã zero AI.
- **L24:** tools/vstep_daily.py + content-src/vstep/daily/{policy,README}; plan 15/30/45/60 theo user/date/version, ưu tiên resume, due/new review quota duy nhất, carry unfinished, weak skill/prereq/goal, tối đa 2 bài, recap; whitelist no AI, exact ref, deterministic, stable refresh, task state/CAS/event ledger, không đổi draft. Sửa P2 Anti L23: long_due + suggested_budget hoặc explicit standalone review để không kẹt 15 phút; review_due_tags khác unknown. Adapter DB/UI/RLS và migration do Claude, không tự động nâng CEFR.
- **L25:** tools/vstep_exam.py + content-src/vstep/exam/{policy,README}; 10 blueprint L20 private được xác thực 23 unit/bộ, 230 ID unique, đúng version/part/count; gate approved/audio, quick 14 MCQ (15 phút ước tính, không cắt clip/câu), report 4 skill nullable, W1/W2 1:2, speaking mean 3 part là practice estimate, readiness 2 form timed disjoint/30 ngày, không dự báo đỗ. grade_permission reference chặn tự động, chỉ explicit W/S, cache/busy/quota/owner/attempt/version; server atomic reservation cần Claude làm. Không thêm đề/audio/keys, không publish blueprint private.
- **QA local:** 15/15 daily, 11/11 exam (có 10 blueprint private + legacy projection thật, không skip), 22/22 SRS sau P2, 15/15 placement private key v2, 8/8 strategy, 10 draft PASS + 1 skip private input, 7/7 Piper, test_content PASS, py_compile, build/validate temp 0 lỗi/0 cảnh báo. Không kiểm DB/UI/network production; chưa Anti duyệt L24–25; ngưỡng MVP cần pilot.
- **Bàn giao:** Claude ưu tiên P0 Zero AI, nối L21–25; Anti review reference/tests, kiểm 2 P2 và E2E sau tích hợp; Hiệp duyệt từng PR. Không sửa index.html, Supabase, content/ generated, main hoặc repo private trong đợt này. Private assets cũ đã có, không cần ZIP.

### 20/12/2026 – 21:05 · Review độc lập Lô 23 (`952247e` + `work/lot23-srs`: SRS, Mastery & bản vá L22) — **ĐẠT (0 lỗi P0/P1)** (Antigravity)
- **Kiểm tra tự động & bảo mật:**
  - `handoff/lot23/placement/SHA256SUMS` **3/3 OK**; `diagnostic.public.json` v2 khớp **100% byte-for-byte** với bản private, **0 trường bí mật rò rỉ**.
  - Unit tests chạy độc lập trên checkout sạch: `test_vstep_srs.py` **21/21 PASS**, `test_vstep_placement.py` (kèm `PLACEMENT_KEYS` v2) **15/15 PASS (0 skipped)**, `test_vstep_strategy.py` **8/8 PASS**, `test_render_vstep_piper.py` **7/7 OK (1 skipped `ffmpeg`)**.
- **Xác nhận 2 bản vá P2 Lô 22 — ĐẠT:**
  - `tools/vstep_placement.py`: `daily_plan` đã hỗ trợ `prerequisite_versions` / `prereq_pair` kiểm exact `(id, version)` trong `completed` mà không đòi bài đã học vẫn nằm trong `candidates`; thiếu version fail closed.
  - `diagnostic.public.json` v2: 4 câu Đọc B1–B2 (`D22-31`, `D22-32`, `D22-34`, `D22-35`) đã viết lại distractor tự nhiên, không đổi đáp án (giữ 9 A/B/C/D), kéo `longest_correct` từ **38,9% → 30,6%** (11/36).
- **SRS & Mastery (`tools/vstep_srs.py`, `content-src/vstep/srs/`) — ĐẠT:**
  - `transition()` & `local_day()`: múi giờ `Asia/Ho_Chi_Minh`, idempotent theo `event_id`, binary (`again`/`good`) cho grammar/error và 4 mức cho vocab; chống kéo dài lịch bằng guided/same-day/early, gộp tối đa 1 lapse/ngày, đóng lỗi chỉ sau ≥ 2 lượt đúng độc lập đúng hạn khác ngày (`step ≥ 2`), sai lại `reopen`.
  - `review_queue()`: giữ cứng ưu tiên `due` cũ nhất & lỗi trước, hết backlog mới thêm mục mới, đúng quota 3/5/8/10 và trần `budget // 3`.
  - `mastery_profile()` & `migrate_l22_error()`: EWMA `alpha = 0,25`, yêu cầu ≥ 2 `family_id` độc lập, loại `diagnostic`/`formative`/`hinted`/`self_rated`/replay cùng family, W/S chỉ nhận `rubric_reviewed`, > 30 ngày chuyển `review_due`, `not_cefr: true`; adapter `migrate_l22_error` chuyển trạng thái 1 lần sạch sẽ.
- **2 lưu ý nhỏ cho Claude khi tích hợp runtime (P2 — không chặn gộp):**
  1. Trong `review_queue()` (`tools/vstep_srs.py:71,91`), ngân sách 15 phút có trần ôn tập `15 // 3 = 5` phút: khi gán thời lượng cho mục ôn `due`, đảm bảo `minutes ≤ 5` để không bị kẹt backlog vô hạn trên gói 15 phút.
  2. Trong `planner_profiles()` (`tools/vstep_srs.py:164`), tag ở trạng thái `review_due` (> 30 ngày) bị loại khỏi trung bình `ratio`: trên UI nên hiện rõ nhãn *"cần làm thêm 1 bài mới để xác nhận"* cho các tag `review_due` thay vì hiển thị chung là *"chưa có dữ liệu"*.
- **Ranh giới:** Không merge `main`, không sửa `index.html`/`supabase/`/`content/`, không đưa `diagnostic.keys.json` hay đáp án lên repo công khai.

### 20/12/2026 · Đốm — Lô 23: SRS + mastery và sửa review L22 (chờ Anti)
- **P2 L22:** planner kiểm prerequisite bằng exact (id,version) từ metadata hoặc registry trusted, không đòi bài đã học vẫn nằm trong candidates; thiếu version fail closed. Placement v2 chỉ sửa distractor D22-31/32/34/35, không đổi index đáp án; longest_correct theo ký tự 11/36 (30,6%), theo từ 4/36; giữ bản v1 cho history. Key v2 riêng English-Learning-Private / work/lot23-srs @ ad292f2e8d61bbc25b022c2d13bd1a1f0e547a53, handoff/lot23/placement, SHA256SUMS; không lộ đáp án ở public.
- **SRS:** tools/vstep_srs.py + content-src/vstep/srs/{policy.json,README.md}, scheduler thuần đồ thị 1/3/7/14/30 ngày, 4 mức tự đánh giá từ vựng; grammar/error binary scored; chống retry/early/guided kéo dài lịch, nghỉ học không phạt, due cũ ưu tiên, quota 3/5/8/10 và tối đa 1/3 budget, hết backlog mới thêm mục mới. Error đóng sau 2 lượt đúng độc lập đúng hạn khác ngày; reopen khi sai. Adapter chuyển trạng thái L22 một lần, không chạy hai scheduler hoặc ghi đè history.
- **Mastery:** EWMA alpha .25 theo skill/tag/level, >=2 family độc lập + 2 kết quả mới nhất >=80% + EWMA >=80%; loại diagnostic, formative, self-rating, hint, replay cùng family, evidence thiếu; W/S chỉ rubric-reviewed hợp lệ. >30 ngày chưa có family evidence mới -> review_due; không suy CEFR, không gọi API. planner_profiles cung cấp ratio của tag tại entry_level cho daily_plan, không tự nâng toàn band. Ngưỡng pilot, không phải FSRS/chứng chỉ.
- **QA local:** py_compile, 21/21 SRS, 15/15 placement với private v2 key, 8/8 strategy, 11 draft tests (10 pass + 1 skip private input), 7/7 Piper, test_content PASS; build/validate trên temp output 0 lỗi/0 cảnh báo (2.268 thẻ từ, 48 bài grammar/1.440 câu, 100 dictation/100 shadowing, 48 TOEIC sets/265 câu). Không sửa đề VSTEP chính, 140 audio đã duyệt, content/ generated, index.html, Supabase hay main. Chưa staging/DB/UI, chưa Anti review.
- **Bàn giao:** Claude đọc content-src/vstep/srs/README.md và placement/README.md, giữ version v1/v2, project eligibility server, ledger atomic/RLS per user, port reference vào app và test tương đương; reuse review quota L22, không tính hai lần. Anti review 4 distractor, từng cổng SRS/mastery, migration và SHA256. Hiệp duyệt trước merge. Không thêm API trả phí.

### 20/12/2026 – 17:40 · Review độc lập Lô 22 (`30a3a52` + `work/lot22-placement`) — **ĐẠT (0 lỗi P0/P1)** (Antigravity)
- **Xác nhận 2 bản vá Lô 21 — ĐẠT:**
  - **P1 (`tools/vstep_strategy.py`):** đã đọc trực tiếp `content-src/` thay vì `content/manifest.json`; chạy `PYTHONPATH=tools python3 -m unittest tools/test_vstep_strategy.py` trên bản checkout sạch đạt **8/8 PASS** (không còn `KeyError: 'id'`).
  - **P2 (`policy.json` / `lessons.json`):** đã đồng nhất Speaking `discourse` → `discourse_management` và thêm `ALIAS = {'discourse': 'discourse_management'}` trong `vstep_placement.py` để giữ tương thích dữ liệu lịch sử.
- **Bộ kiểm tra đầu vào (`content-src/vstep/placement/diagnostic.public.json` + `handoff/lot22/placement/`) — ĐẠT:**
  - `SHA256SUMS` **3/3 OK**; `diagnostic.public.json` khớp **100% byte-for-byte** với bản private, **0 trường bí mật rò rỉ**; `PLACEMENT_KEYS=... python3 -m unittest tools/test_vstep_placement.py` đạt **14/14 PASS (0 skipped)**.
  - **Đã duyệt đủ 36/36 MCQ (`D22-01..36`, 12 Grammar / 12 Vocabulary / 12 Reading × A1–B2):** câu hỏi, đáp án, ngữ pháp và độ tăng dần A1→A2→B1→B2 chính xác **36/36**; phân bố đáp án cân bằng tuyệt đối **9 A / 9 B / 9 C / 9 D**; từ tuyệt đối ở nhiễu chỉ **1/108 (0,9%)**.
  - 6 `listening_refs` (`L1-L19-01`, `02`, `17`, `18`, `L2-L19-01`, `07`, đều thuộc 56 audio Lô 19 đã nghe PASS) và 4 task W/S tự kiểm (`D22-W/S-A2/B1`) đúng quy ước screening thấp rủi ro, không gắn nhãn CEFR chính thức.
- **Thuật toán cá nhân hóa & ôn lỗi tự động (`tools/vstep_placement.py`, `policy.json`) — ĐẠT:**
  - `daily_plan`: tôn trọng ngân sách 15/30/45/60 phút, không cắt bài `resume`, giới hạn quota `due` (cũ trước, lỗi trước), chừa 2 phút `recap`, tối đa 2 bài mới, 0 gọi API.
  - `apply_review` & `select_variant`: ledger idempotent theo `event_id`, chống gian lận lịch (guided / cùng ngày / trước hạn không giãn lịch), chỉ `resolved` sau ≥ 2 lần đúng độc lập khác ngày đúng hạn (`step ≥ 2`), sai lại `reopen`; chọn variant cùng `skill/tag`, khác `family_id`, không vượt `ceiling`.
- **2 lưu ý nhỏ (P2 — không chặn Claude tích hợp):**
  1. **Contract cho Claude (`tools/vstep_placement.py:153`):** `prereq_done(req)` kiểm `req in byid and done(byid[req])` với `byid` dựng từ `candidates` — khi nối adapter DB, Claude cần giữ các bài lesson đã học trong danh sách `candidates` (hoặc kiểm trực tiếp theo `completed`) để không vô tình chặn bài kế tiếp.
  2. **Độ dài phương án ở 4 câu Đọc B1–B2 (`D22-31`, `D22-32`, `D22-34`, `D22-35`):** toàn bộ 36 câu có `longest_correct = 14/36 (38,9%)` (hơi cao nhẹ so với 25%, chủ yếu do thì hoàn thành ở ngữ pháp B2 và 4 câu đọc trên); không chặn dùng làm screening, có thể cân nhẹ độ dài nhiễu ở đợt hoàn thiện.
- **Ranh giới:** Không merge `main`, không sửa `index.html`/`supabase/`/`content/`, không đưa `diagnostic.keys.json` hay đáp án lên repo công khai.

### 20/12/2026 · Đốm — lô 22: vá review L21, placement, planner và ôn lỗi tự động (draft)
- **Anti L21:** sửa P1 clean checkout trong tools/vstep_strategy.py: đọc vocab JSON và dictation/shadowing source trực tiếp, không cần content/manifest.json; test copy riêng content-src vào temp không có content/. P2 đổi Speaking discourse → discourse_management ở lesson/policy, task_coverage là tag dạy học (không phải tiêu chí rubric); alias đọc lịch sử, không xóa dữ liệu cũ. Giữ nguyên 140 audio đã PASS, không render lại.
- **Placement:** content-src/vstep/placement/diagnostic.public.json có 36 MCQ mới (grammar/vocabulary/reading × A1/A2/B1/B2 × 3), 4 passage tự soạn, 6 Listening unit refs version 1 L19 đã qua Anti (12 câu B1/B2, chỉ mở khi DB approved/audio ready, nếu đã xem key không tính independent), 4 task W/S A2/B1 tự kiểm. Không thêm unit vào kho đề 320. Screening thấp rủi ro, ngưỡng 2/3 mỗi band, Listening 4/6, chỉ pass liên tục; không CEFR/điểm chứng chỉ; thiếu nghe A1/A2 và thiếu bằng chứng W/S ghi rõ. Không tự chấm W/S. Key/giải thích 36 mục riêng English-Learning-Private work/lot22-placement @ 03fecafc7b46efc55227ae48a8e0fe6708565588, handoff/lot22/placement; projection SHA256 exact, 9 A/B/C/D, không key trong public.
- **Planner & error-review:** policy.json + tools/vstep_placement.py reference thuần: budget 15/30/45/60, resume không cắt, quota due (cũ trước, cùng ngày lỗi trước), prerequisite exact version, ưu tiên kỹ năng yếu, tối đa 2 lesson/practice mới, family khác và eligibility, unknown dùng orientation A1/A2 không gán trình độ; giữ plan theo user/date/version. Error event server, ledger idempotent, wrong → ngày mai, guided/same-day/early correct không giãn lịch; 2 thành công độc lập đúng hạn khác ngày và step>=2 mới resolved, sai lại reopen; variant cùng skill/tag khác family trong level phù hợp (không biết level thì không tự chọn), không suy điểm lỗi gốc từ variant. Không gọi API; reference chưa phải runtime, Claude nối adapter DB/RLS và V4.
- **QA:** py_compile, 14/14 test placement với private key; clean source-only, toàn đúng/sai, incomplete, contiguous band, duplicate event, before-due/guided, resolve/reopen, eligibility, budget, prerequisite version, deterministic, resume. 8/8 strategy; test_vstep_draft 11 ca (1 skip private input tùy môi trường), 7/7 Piper, test_content PASS, build/validate 0 lỗi/0 cảnh báo; SHA256SUMS 3/3 private. Không sửa UI, Supabase, main, content/ generated; không import DB.
- **Bàn giao:** Anti review độc lập câu hỏi/đáp án private, độ khó, rule và regression; Claude đọc content-src/vstep/placement/README.md để tích hợp server-authoritative key, daily plan, queue, RLS, đồng bộ và V4 sau owner duyệt. Chỉ sử dụng audio đã gắn DB đúng hash. Không đưa key/giải thích/answer vào UI trước nộp. Tiêu chí ngưỡng là MVP cần pilot. Phần hình V4 theo đặc tả trước: ưu tiên ảnh demo gốc có quyền, WebP local, không yêu cầu email/không đổi sang SVG khi chưa được Hiệp duyệt.

### 20/12/2026 – 17:15 · Review độc lập Lô 21 (`fbd30bd`) & nghe duyệt đủ 48/48 MP3 Lô 19 còn lại — **140/140 audio Piper PASS**, 1 lỗi P1 test portability (Antigravity)
- **48 MP3 Lô 19 còn lại (`Hiep-h/English-Learning-Private` nhánh `work/lot19-20`, `handoff/lot19/listening/audio-completion/`):**
  - `SHA256SUMS` **51/51 OK**; `clipped_samples = 0` trên cả 56 file (`full-technical-review.csv`); tốc độ **136,9–163,4 wpm** (TB **150,1 wpm**), hợp VSTEP B1–B2.
  - **Nghe trực tiếp đủ 48/48 MP3 còn lại → 48/48 PASS** (âm thanh sạch, tách giọng nam/nữ rõ, ngắt nghỉ tự nhiên, khớp transcript; đặc biệt `L3-L19-12` đọc chuẩn `"Chin period"` `/tʃɪn/` nhờ `overrides.json`).
  - **Tổng kết toàn kho Piper:** **56/56 Lô 19 PASS** (8 sample + 48 completion, đã lưu `audio-piper/lot19-listening-review.csv` trên `review/anti-piper-lot16` @ `735a033`) + **84/84 `legacy` & `lot10–14` PASS** → **140/140 audio Listening VSTEP PASS (0 FAIL, 0 pending)**, sẵn sàng để Claude sinh SQL duyệt và Hiệp upload bucket `vle-unit-audio`.
- **30 bài phương pháp học, chiến thuật VSTEP, quy tắc SRS & mastery (`content-src/vstep/strategy/`):**
  - **Nội dung & quy tắc (`lessons.json`, `policy.json`) — ĐẠT:**
    - Đủ 30 bài (`foundation` 6, `reading` 8, `listening` 6, `writing` 5, `speaking` 5; `A1` 3, `A2` 7, `B1` 12, `B2` 8), lộ trình prerequisite DAG sạch không vòng lặp, phân cấp tăng dần đúng thứ tự A1→A2→B1→B2.
    - 30 câu `formative_check` cân bằng **10/10/10**, 48 `practice_links` (35 link VSTEP + vocab/grammar/drill) đều khớp ID/version khi đối chiếu bản build mới; 0 rò rỉ đáp án private.
    - `policy.json` (SRS `[1, 3, 7, 14, 30]` ngày theo múi giờ `Asia/Ho_Chi_Minh`, chống lặp `same_session_retry`, `mastery` yêu cầu ≥ 2 `family_id` độc lập với `ratio ≥ 0.8` và `not_cefr: true`, `api_calls_for_planner: 0`) chặt chẽ, sát tinh thần Anki/Duolingo và không suy đoán CEFR.
  - **1 lỗi P1 cần Đốm sửa ở `tools/vstep_strategy.py`:**
    - `tools/vstep_strategy.py:35–37` đọc cứng `root/'content/manifest.json'` (`decks={x['id']:x for x in manifest['banks']['vocab']}`), nhưng trên `work/content-dom` thư mục `content/` không được build mới nên `manifest.json` cũ thiếu khóa `'id'` → chạy `PYTHONPATH=tools python3 -m unittest tools/test_vstep_strategy.py` bị lỗi `KeyError: 'id'` ngay trên bản checkout sạch. **Cách sửa:** đọc trực tiếp nguồn `content-src/vocab_*.json` (hoặc hỗ trợ biến môi trường `CONTENT_OUT` giống `validate_content.py`).
  - **1 lưu ý P2 đồng nhất tag ở `policy.json:195–203`:**
    - `error_tags.speaking` đang ghi `"discourse"` và `"task_fulfillment"`, trong khi `RUBRIC-V2.md` & `supabase/functions/ai/index.ts` dùng 5 khóa `"grammar"`, `"vocabulary"`, `"pronunciation"`, `"fluency"`, `"discourse_management"`. Đề xuất đổi `"discourse"` → `"discourse_management"` để nối vào `vle_progress` / `vleMergeTags` không bị tách đôi tag.
- **Ranh giới:** Không merge `main`, không sửa `index.html`/`supabase/`/`content/`, không đưa transcript/đáp án/audio lên repo công khai.

### 20/12/2026 · Đốm — lô 21: chốt bàn giao audio L19 + phương pháp học VSTEP (draft)
- **Review Anti 16:40:** L18 v2/L19/L20 0 P0/P1; giữ nguyên nội dung đề, rubric v2, 8 mẫu Piper đã PASS. P2 map model-answers text → answer do Claude xử lý như lô 15–16; 4 blueprint L19 chỉ xuất bản khi đủ audio đã nghe duyệt, gắn đúng version.
- **Audio hoàn tất bàn giao:** 48 MP3 còn thiếu trên private English-Learning-Private / work/lot19-20 @ 099ac792429e720dee8bbd1f9552147135e4784e, folder handoff/lot19/listening/audio-completion (48 MP3 + manifest, README, CSV full technical 56, SHA256SUMS). 8 audio-sample không đổi byte/hash. Verify original batches và repacked sample+completion: 56/56, 28,29 phút, 0 thiếu, 0 clip near full scale, WPM 136,86–163,4 theo Part; Qin override giữ nguyên. Anti nghe 48 mới; không tự mark PASS/ready, giữ seed missing. Tổng kho 140 audio đã có file (84 cũ + 56), 92 đã nghe duyệt theo Anti, 48 pending. Không upload storage/DB, không API.
- **Bộ phương pháp học:** content-src/vstep/strategy/ (lessons.json, policy.json, README.md), 30 micro-lesson A1:3/A2:7/B1:12/B2:8; 6 foundation, 8 Reading, 6 Listening, 5 Writing, 5 Speaking; 30 ví dụ, 30 tự kiểm, 30 nhiệm vụ áp dụng; 48 link tới học liệu/selector (35 VSTEP unit duy nhất exact ID/version) + 309 phút dự kiến. MCQ tự kiểm công khai chỉ phục vụ dạy, không phải unit exam, không tính mastery. Không tăng số unit VSTEP, từ vựng hay TOEIC.
- **Quy tắc học:** retrieval, spacing 1/3/7/14/30 (MVP không phải FSRS), sổ lỗi, xen kẽ, tuần 7 ngày, budget 15/30/45/60, ưu tiên resume/due/prerequisite/weak skill; mastery hai family độc lập gần nhất >=80% và EWMA >=.8, không dự báo B1/B2. Reference pure Python next_review/mastery + validator, không triển khai app; các link logical selector cần Claude nối và kiểm eligibility. Nguồn ULIS format + Dunlosky 2013 lưu policy; không coi mốc ngày/ngưỡng là nghiên cứu hiệu chuẩn, không coi practice audio là đề thi 40 phút thật.
- **QA:** py_compile, test_vstep_strategy 8/8, test_vstep_draft 11/11 với private L19, test_render_vstep_piper 7/7, test_content PASS, build/validate 0 lỗi/0 cảnh báo; kiểm 30 lesson không trùng ID, prerequisite DAG theo level, 48 links (35 exact unit refs), cân vị trí formative 10/10/10. Audio SHA256SUMS 51/51, blob SHA xác nhận; nhánh private chỉ 52 file thêm, không đổi 8 cũ. Chưa kiểm human audio/lesson, staging DB/UI.
- **Bàn giao:** Anti review 48 MP3 + lesson/policy (độ khó, nội dung, ví dụ, ngưỡng và gate); Claude đọc content-src/vstep/strategy/README.md, map contract vào lộ trình/Hybrid V4 sau duyệt, không mất dữ liệu cũ, không sinh đề hay gọi API hằng ngày. Không sửa index.html, supabase, content/ generated hoặc main; giữ scope content-src/tools/README.

### 20/12/2026 · Đốm — đặc tả frontend Hybrid V4 theo quyết định Hiệp
- Đã ghi đầy đủ bản thiết kế đã chốt (Home B1, Dashboard B2, phòng học B3, bottom navigation mobile, phong cảnh động theo nhóm chủ đề, 21 ảnh ở demo) + link demo/gallery, các màn hình lộ trình/SRS/VSTEP/TOEIC, tokens đề xuất và acceptance checklist cho Claude/Anti. Phân biệt phần đã chốt và chi tiết triển khai đề xuất; demo chưa nối backend, chưa kiểm lại live trong lượt này.
- Chỉ sửa README trên work/content-dom, không code/DB/UI, không thêm API, không merge main. Claude làm frontend nhánh riêng sau inventory; Đốm tiếp tục audio, phương pháp học và lỗi review.

### 20/12/2026 – 16:40 · Review độc lập Lô 18 v2 & Lô 19–20 (`work/content-dom` + `work/lot19-20`) — **ĐẠT (0 lỗi P0/P1)** (Antigravity)
- **Kiểm tra tự động & bảo mật:**
  - `SHA256SUMS` đạt 100%: `handoff/lot18/reading-v2` (5/5 OK), `handoff/lot19/listening` (8/8 OK), `handoff/lot20/open-skills` (9/9 OK).
  - Public projection & references (`lo18`/`lo19`/`lo20`) khớp **100% byte-for-byte** với private handoff, **0 trường bí mật rò rỉ**.
  - `test_vstep_draft.py` **11/11 PASS** trên từng gói (`lot18/reading-v2`, `lot19/listening`, `lot20/open-skills`); `test_render_vstep_piper.py` **7/7 OK** (1 skipped `ffmpeg`).
- **Reading Lô 18 v2 (`22 bài / 220 câu`, `version: 2`) — ĐẠT, xử lý triệt để mọi góp ý Lô 18:**
  - Lệch độ dài đáp án giảm mạnh **57,3% → 30,0%** (66/220 dài nhất, 64/220 ngắn nhất); từ tuyệt đối ở nhiễu giảm **23,6% → 0,9%** (6/660); giữ cân bằng **55/55/55/55** và **220/220 evidence khớp nguyên văn**.
  - Đã thêm **3 câu `not_mentioned`** và **5 câu `purpose`**; gắn nhãn **`B2–C1`** cho đúng 5 bài học thuật (`R-L18-04`, `08`, `19`, `20`, `22`); sửa gọn `R-L18-19-Q04` → `'Caused by'`.
- **Lô 19 Listening (`56 unit / 140 MCQ`: 32 P1, 12 P2, 12 P3) & 8 audio mẫu Piper — ĐẠT phần đề & 8/8 mẫu nghe:**
  - Cân bằng **35 A / 35 B / 35 C / 35 D**; **140/140 evidence khớp nguyên văn**; distractor rất sạch ngay từ đầu (`longest_correct = 23,6%`, từ tuyệt đối ở nhiễu **0,2%**); **0 lỗi nhãn người nói giữa dòng**; tên riêng `Qin` ở `L3-L19-12` đã có sẵn trong `overrides.json` (`tʃɪn`).
  - **Nghe trực tiếp đủ 8/8 mẫu Piper (`handoff/lot19/listening/audio-sample/`):** `L1-L19-01`, `02`, `16`, `32`, `L2-L19-01`, `02`, `L3-L19-01`, `02` → **8/8 PASS** (sạch, `clipped=0`, WPM 143,6–163,4, tách nam/nữ rõ, khớp transcript). **48/56 bài còn lại chưa render MP3** (giữ `missing` trong seed, cần render offline kèm `overrides.json` và nghe kiểm tra trước khi xuất bản).
- **Lô 20 Open-skills (`9 Speaking + 12 Writing`), Bài mẫu, Rubric v2 & 10 Blueprint 4 kỹ năng — ĐẠT:**
  - Đủ **21 self-check guides** và **21 bài mẫu** (100% Writing đạt độ dài mục tiêu: 0 bài W1 < 120 từ, 0 bài W2 < 250 từ); `RUBRIC-V2.md` giữ nguyên bản đã đạt cho `C05`.
  - **10 blueprint (`VSTEP-PRACTICE-20-01..10`):** đúng chuẩn **4R (40 câu, 1.900–2.039 từ) + 14L (35 câu) + 3S + 2W = 23 unit/bộ**; **230/230 ID duy nhất không trùng**, **100% `(id, version)` khớp tồn tại** trên kho `legacy`..`lot20`.
- **2 lưu ý nhỏ (P2 — không chặn Claude nạp staging):**
  1. `lot20/open-skills/model-answers.json` dùng khóa `text` (tương tự Lô 15–16) trong khi `vle_unit_support` dùng khóa `answer` → Claude map `text` → `answer` khi sinh SQL hỗ trợ.
  2. 4 blueprint dùng Listening Lô 19 (`VSTEP-PRACTICE-20-07..10`) chỉ xuất bản sau khi render đủ 48 clip còn lại và nghe duyệt xong.
- **Ranh giới:** Không merge `main`, không sửa `index.html`/`supabase/`/`content/`, không đưa đáp án/script/audio lên repo công khai.

### 20/12/2026 · Hiệp + Đốm — chốt phương án lộ trình tự động
- Hiệp đồng ý hướng SRS kiểu Anki + cá nhân hóa kiểu Duolingo + luyện VSTEP chuyên sâu, ưu tiên B1–B2 và hạn chế API. Xem mục “Quyết định của Hiệp — lộ trình học tự động VSTEP” ở trên.
- Chỉ chỉnh README trên work/content-dom; chưa triển khai tính năng. Kế hoạch bắt đầu sau cổng review ngân hàng VSTEP; các ngưỡng mastery/SRS là MVP cần Anti phản biện và Claude test staging. Không thay đổi main, DB, UI hoặc bank hiện hành.

### 20/12/2026 · Đốm – lô 19–20 + Reading lô 18 v2 (work/content-dom)
- L19: +56 Listening/140 MCQ (32 P1, 12 P2, 12 P3; B1/B2 28 mỗi mức); 4 chuỗi 35 câu, 20 motif tham khảo hồi tưởng 2023–2026; câu/script tự soạn, không phải đề thật. Piper offline preview riêng, seed missing/null, không publish trước kiểm nghe.
- L20: +9 Speaking, +12 Writing, 21 guide + 21 mẫu tự soạn; 10 blueprint luyện 4 kỹ năng (230 ID không trùng, ghim version). Tích lũy 60R/140L/60S/60W = 320 unit, 950 MCQ tính cả gốc; chưa xác minh DB, không phải mock chuẩn hóa; Listening ngắn hơn thời lượng thi thật.
- Theo Anti L18: 22 Reading chuyển v2, không đổi key; correct longest 126/220 -> 66/220, shortest 34 -> 64; loại cue cực đoan theo danh sách 9 từ (149 -> 0); thêm 3 NOT, 5 purpose, 5 bài ghi B2–C1, sửa attributable to. Chưa thêm dạng insertion; cần review mù.
- Private: repo English-Learning-Private, branch work/lot19-20, handoff/lot19/listening, handoff/lot20/open-skills, handoff/lot18/reading-v2. Dùng HEAD mới nhất, đối chiếu SHA256. Không đưa đáp án, script, audio, seed lên public. Không upload storage, import DB hay merge main.
- QA: test_vstep_draft, test_render_vstep_piper, test_content, build_content và validate_content chạy local; mở rộng schema v2/profile 19/20. Anti phản biện nội dung, độ khó, rubrics, audio trước Claude staging; chấm MCQ bằng code, mẫu/guide sau nộp; không thêm API.

### 20/12/2026 – 16:15 · Review độc lập Lô 18 (`bd52c2e` + `work/lot18-reading`: 22 Reading / 220 MCQ) — cần sửa P1 về distractor trước khi xuất bản (Antigravity)
- **Điểm đạt (0 lỗi P0 — cấu trúc, bảo mật & nguồn đề rất sạch):**
  - `handoff/lot18/reading/SHA256SUMS` **8/8 OK**; `lo18.public.json == units.public.json` và `lo18.references.json == references.json` khớp 100% byte-for-byte; **0 trường bí mật rò rỉ**; `test_vstep_draft.py` **10/10 PASS**.
  - **Độ dài & đáp án:** 22 bài (473–510 từ/bài, tổng 10.672 từ; 5 nhóm 4 bài đều 1.913–1.971 từ, khớp khung ULIS/QĐ 729 1.900–2.050 từ); phân bố đáp án cân bằng tuyệt đối **55 A / 55 B / 55 C / 55 D**; **220/220 câu** có `evidence` khớp nguyên văn đúng đoạn; **0 câu trích sai số đoạn**; duyệt mù `R-L18-19` khớp **10/10** đáp án gốc.
  - **Nguồn đề 2023–2026 (`lo18.references.json`):** 22/22 bài có đủ `topic_id`, `occurrence_id`, `source_url`, `source_locator`, ghi trung thực `original_verified: false`, **0 trùng `topic_id`** với lô 13–16 (phân bố năm: 2023: 1, 2024: 3, 2025: 3, 2026: 15).
- **Lỗi & điểm cần Đốm sửa (2 P1 + 1 P2 — không chặn lưu nháp, nhưng nên sửa trước khi mở xuất bản):**
  1. **P1 — Lệch độ dài đáp án & lạm dụng từ tuyệt đối ở distractor (dễ đoán mẹo không cần đọc bài):**
     - **Lệch độ dài:** **126/220 câu (57,3%)** có đáp án đúng là phương án **dài nhất tuyệt đối** (mức ngẫu nhiên 25%; tỉ lệ dài TB đúng/nhiễu = 1,19×). Nặng nhất (≥ 7/10 câu dài nhất là đúng) gồm **8 bài:** `R-L18-03` (8/10), `R-L18-10` (8/10), `R-L18-04`, `R-L18-05`, `R-L18-08`, `R-L18-14`, `R-L18-18`, `R-L18-20` (đều 7/10).
     - **Từ tuyệt đối làm lộ nhiễu:** các từ cực đoan (`always`, `never`, `every`, `only`, `impossible`, `all`, `none`, `entirely`, `completely`…) xuất hiện ở **156/660 nhiễu (23,6%)** nhưng chỉ **3/220 đáp án đúng (1,4%)** (lệch ~17×). Nặng nhất (≥ 9/30 nhiễu) gồm **6 bài:** `R-L18-12` (14/30), `R-L18-07` (13/30), `R-L18-16` (12/30), `R-L18-20` (10/30), `R-L18-04` (9/30), `R-L18-11` (9/30).
     - **Cách sửa:** cân lại độ dài phương án ở 8–10 bài lệch nặng nhất (đưa tỉ lệ "dài nhất là đúng" toàn lô về ≤ 35%) và thay nhiễu dùng từ tuyệt đối bằng nhiễu bám chi tiết có thật trong bài (lệch quan hệ/thời điểm/chủ thể).
  2. **P1 — Độ sát format câu hỏi VSTEP thực tế (thiếu dạng câu đặc trưng bài 3–4):**
     - 220 câu hiện chỉ dùng 5 dạng: `detail` (85), `inference` (75), `vocabulary` (22), `main_idea` (22), `reference` (16); chưa có dạng **phủ định (`NOT mentioned / EXCEPT`)**, **mục đích/giọng điệu (`purpose/tone`)**, hoặc **chèn câu (`sentence insertion`)** vốn thường xuất hiện ở Bài 3–4 đề VSTEP thật. Đề xuất bổ sung xen kẽ 1–2 câu `NOT/EXCEPT` hoặc `purpose/tone` trên nhóm bài B2 (đặc biệt khi đóng gói thành đề luyện 4 bài 40 câu).
  3. **P2 — Tinh chỉnh nhãn CEFR & 1 chi tiết từ vựng:**
     - **CEFR:** 11 bài B1 phân tách rất tốt (Flesch-Kincaid TB 8,64; 7,4–10,0). Trong 11 bài gắn B2 (FK TB 12,72), có **5 bài đạt ngưỡng học thuật B2+ / C1**: `R-L18-19` (FK 14,6), `R-L18-20` (13,7), `R-L18-04` (13,3), `R-L18-08` (13,0), `R-L18-22` (13,0) — bài viết tốt và sát Passage 4 đề thật, nên đổi `target` sang `B2–C1 practice; CEFR estimated` cho minh bạch.
     - **Chi tiết nhỏ:** `R-L18-19-Q04` hỏi nghĩa `'attributable to'` trong cụm `"might be attributable to"` nhưng phương án đúng đang gộp cả nghĩa của `"might be"`; nên viết gọn tương đương `"caused by"` cho chính xác tuyệt đối.
- **Ranh giới:** Không merge `main`, không sửa `index.html`/`supabase/`/`content/`, không đưa đáp án/evidence lên repo công khai.

### 20/12/2026 · Đốm — Lô 18: chốt 60 bài Reading VSTEP (draft)
- Theo yêu cầu trực tiếp Hiệp, +22 Reading/220 MCQ, 11 B1 + 11 B2 dự kiến, 474–510 từ/bài, 10.672 từ. Năm nhóm 4 passage/40 câu/60 phút lần lượt 1.913/1.971/1.961/1.939/1.930 từ, 2 bài lẻ. Đối chiếu format ULIS (PDF 1.900–2.050 từ, trang tiếng Anh 1.900–2.500; 4 bài/40 câu/60 phút). Kho ưu tiên B1–B2, kỳ thi thật có C1; đây là practice chưa hiệu chuẩn, không phải đề thi chuẩn hóa.
- 22 chủ đề/22 lượt candidate recall 2023–2026 (1/3/3/15 theo năm), truy vết đầy đủ lo18.references.json; không trùng topic ID lô 13–16. Tự soạn mới, không sao chép/ngụy nhận đề thi thật, nguồn recall không xác minh độc lập nguyên bản. Tổng nguồn 243 unit/810 MCQ (60 Reading/600, 84 Listening/210, 51 Speaking, 48 Writing; gồm 43 legacy), chưa kiểm số DB.
- QA: test_vstep_draft 10/10 với private input, py_compile, test_content PASS, build/validate 0 lỗi/0 cảnh báo; 55 đáp án mỗi vị trí; 10/vị trí mỗi nhóm, 2–3/vị trí mỗi bài; không quá 2 đáp án cùng vị trí liên tiếp trong bài. 0 trùng ID/family/text/prompt/title toàn kho nguồn, max 5-word shingle Jaccard ~0,00126. Evidence khớp nguyên văn, giải thích Việt; Anti còn cần duyệt mù/độ khó/distractor. 0 trường đáp án/evidence trong projection public.
- Private: Hiep-h/English-Learning-Private nhánh work/lot18-reading @ a14adfa, handoff/lot18/reading có source/keys/seed draft/blueprint/QA/SHA256 (8/8 OK). Claude nhập staging sau Anti/Hiệp duyệt; chấm MCQ bằng code, thang 0–10 tham khảo, không thêm API. Rubric v2 và 84/84 audio Piper PASS theo review Anti 15:45 được giữ nguyên. Không thay vocab/TOEIC, UI, DB, content/ hay main.

### 20/12/2026 – 15:45 · Review độc lập Lô 17 (`d8a66f2`) & 7 audio Piper vá — **84/84 PASS**, đạt chuẩn bàn giao Claude (Antigravity)
- **7 audio Piper vá (`Hiep-h/English-Learning-Private` nhánh `work/lot17-patch`, `handoff/lot17/audio-piper-fix/`):**
  - `SHA256SUMS` **12/12 OK**; `script_sha256` khớp 100% nguồn DB trên cả 7 file; `clipped_samples = 0`; WPM `139.8–159.8`.
  - **Giữ nguyên 77 audio đã PASS:** đã đối chiếu SHA-256 trên đĩa cho toàn bộ 77 file trong `audio-piper/` → **0 sai lệch**.
  - **Nghe trực tiếp đủ 7/7 clip vá — 7/7 PASS:**
    - `L1-03` & `L1-06` (`legacy`): tách sạch 2 giọng nam/nữ, hết hẳn đọc nhãn `"Clerk"` / `"Customer"`.
    - `L1-L11-08` (`lot11`): giọng nam đọc rõ `"copier"` (`/ˈkɑːpiəɹ/`), hết lỗi `"copper"`.
    - `L1-L14-04` & `L3-L14-02` (`lot14`): đọc chuẩn `"Chin-period"` / `"Chin period"` (`/tʃɪn/`).
    - `L1-L14-05` & `L3-L14-03` (`lot14`): đọc rõ `"ASEAN"` (`/ˈɑːsiɑːn/`), hết lỗi `"ashen"`.
  - Đã cập nhật bảng `audio-piper/listening-review.csv` lên **84/84 PASS, 0 FAIL, 0 pending** (cập nhật `audio_sha256` mới của 7 file vá, giữ nguyên 77 file cũ) tại `English-Learning-Private` nhánh `review/anti-piper-lot16` @ `7a68ad3`.
- **150 thẻ từ vựng A1–A2 mới (`vocab_a1/a2_foundation_01..05_17.json`) + 3 thẻ lô 16 đã sửa (`blog.n.1`, `background.n.1`, `birth.n.1`):**
  - **0 trùng `(w, pos)`** toàn kho (2.268 thẻ, 4.946 dạng tra từ); 150/150 `accent: "BrE"` và IPA chuẩn Oxford Learner's Dictionary (0 lỗi rhotic Mỹ); phân cấp 75 A1 + 75 A2 khớp Oxford 3000/EVP; 150/150 ví dụ chứa từ khóa/biến thể. 3 thẻ lô 16 đã sửa đúng góp ý và tăng `version: 2`.
  - Build/validate (vào thư mục tạm): **0 lỗi, 0 cảnh báo**; `test_content.py` **PASS**; `test_render_vstep_piper.py` **7/7 OK (1 skipped)**; `test_vstep_draft.py` với `writing-lot16-v2/units.json` **9/9 PASS**.
- **3 đề Writing lô 16 đã sửa (`W1-L16-01`, `W1-L16-03`, `W1-L16-04`, `version: 2`):**
  - Đã bỏ sạch cụm lặp `"Write an email..."`, giữ nguyên `family_id`, `target_words: 120`, 3 `requirements`; `writing-lot16-v2/SHA256SUMS` **7/7 OK**; `lo16.public.json` khớp 100% byte-for-byte với `units.public.json`.
- **Đặc tả `content-src/vstep/RUBRIC-V2.md` (`DX-14` / `D08` cho Claude `C05`):**
  - **Đạt chuẩn bàn giao:** khớp 100% tên khóa tiêu chí với `supabase/functions/ai/index.ts` (Writing 4 khóa, Speaking 5 khóa), đủ bảng descriptors 0–10 cho 5 dạng bài (W T1/2, S P1/2/3), quy tắc `null` khi thiếu audio, không phạt accent, và đủ 10 ca test bắt buộc trước merge.
- **Kết luận:** **Lô 17 ĐẠT (0 lỗi P0/P1)**, sẵn sàng để Claude gộp staging/C05 và sinh SQL duyệt đủ **84/84 audio Piper PASS** (77 file gốc + 7 file vá `handoff/lot17/audio-piper-fix/`). Không merge `main`, không sửa `index.html`/`supabase/`/`content/`.

### 20/12/2026 · Đốm — Lô 17: bản vá 7 audio + D03 + Rubric v2
- Đã xử lý review Anti 13:35: 77/84 PASS, 7/84 FAIL. Sửa parser tách nhãn người nói giữa dòng (Clerk/Customer/Waiter), 2 clip legacy; thêm phonetic override cho copier, Qin, ASEAN, 5 clip. Giữ nguyên hash transcript và source version, audio revision 2 riêng, 77 clip PASS cũ không đổi. Bản vá 7 file ở Hiep-h/English-Learning-Private nhánh work/lot17-patch, handoff/lot17/audio-piper-fix. Chờ Anti nghe lại, chưa chuyển ready; không upload DB.
- Sửa nghĩa/VD background, blog, birth: 2 deck lô 16 version 2, giữ card ID. Bỏ lặp hướng dẫn 3 W1-L16-01/03/04, unit version 2, giữ family/requirements. Nguồn private + SQL delta chỉ 3 unit và self-check guide version tương ứng tại handoff/lot17/writing-lot16-v2. Claude đối chiếu staging, không ghi đè lịch sử.
- D03: +150 thẻ A1 +75, A2 +75 (10 deck) đối chiếu headword/POS Oxford 3000, nội dung tự soạn; IPA/CEFR sense chờ Anti. Tổng 2.268, A1 534/700 còn 166, A2 478/900 còn 422; B1 671, B2 573, C1 8, C2 4; dictionary 4.946. TOEIC/ngữ pháp/Listening/Speaking mới không đổi.
- DX-14 / D08: content-src/vstep/RUBRIC-V2.md, descriptors riêng Writing Task 1/2, Speaking Part 1/2/3, giữ tên tiêu chí/thang 0–10 tham khảo, null nếu thiếu bằng chứng, không suy âm từ chữ, cache/cap như C05 và test cases. Chưa hiệu chuẩn/triển khai.
- Kiểm: py_compile, test_content PASS, build/validate 0 lỗi/0 cảnh báo, test_vstep_draft 9/9 với v2, test_render_vstep_piper 7/7; 84 script hash khớp nguồn cũ, chỉ 2 word count thay đổi do loại nhãn; 0 trùng lemma/POS toàn kho. Không sử dụng API trả phí; không chỉnh UI/DB/main. Anti review 7 clip vá + lô 17, Claude tích hợp staging sau duyệt.

### 20/12/2026 – 13:35 · Chốt nghe trực tiếp 84/84 audio Piper (77 PASS, 7 FAIL, 0 pending) — danh sách 7 clip cần Đốm render lại (Antigravity)
- **Kết quả nghe trực tiếp đủ 84/84 clip** (chi tiết từng clip ở repo private `Hiep-h/English-Learning-Private`, nhánh `review/anti-piper-lot16` @ `6e84f4d`, `audio-piper/listening-review.csv` và `REVIEW-PIPER-LOT16.md`):
  - **77/84 PASS:** `legacy` 12/14, `lot10` 14/14, `lot11` 13/14, `lot12` 14/14, `lot13` 14/14, `lot14` 10/14 (âm thanh sạch, hết rè kim loại, phân biệt giọng nam/nữ rõ).
  - **7/84 FAIL** (tăng thêm **3 clip FAIL mới** so với mốc 20/84 lúc 12:57 — gồm **2 P0 ở `legacy`** và **1 P1 ở `lot11`**):
    1. **`L1-03` (`legacy/L1-03-v1.mp3`, P0):** đọc thành tiếng nhãn người nói `"Clerk."` và dùng chung 1 giọng nữ cho cả 2 vai do script viết liền 1 dòng (`Customer: ... Clerk: ...`).
    2. **`L1-06` (`legacy/L1-06-v1.mp3`, P0):** đọc thành tiếng nhãn người nói `"Customer."` và dùng chung 1 giọng nam cho cả 2 vai do script viết liền 1 dòng (`Waiter: ... Customer: ...`). *(Quét regex toàn bộ 84 script xác nhận chỉ duy nhất `L1-03` và `L1-06` bị lỗi nhãn giữa dòng.)*
    3. **`L1-L11-08` (`lot11/L1-L11-08-v1.mp3`, P1):** giọng nam đọc sai từ khóa `"copier"` thành `"copper"` (thiếu âm `/i/`, dễ gây nhầm cho thí sinh B1).
    4. **`L1-L14-04` (`lot14/L1-L14-04-v1.mp3`, P1):** đọc sai `"Qin-period"` → `"Ken-period"`.
    5. **`L3-L14-02` (`lot14/L3-L14-02-v1.mp3`, P1):** đọc sai `"Qin period"` → `"Ken period"`.
    6. **`L1-L14-05` (`lot14/L1-L14-05-v1.mp3`, P1):** đọc sai `"ASEAN"` → `"ashen"`.
    7. **`L3-L14-03` (`lot14/L3-L14-03-v1.mp3`, P1):** đọc sai `"ASEAN"` → `"asien/ashen"`.
- **Yêu cầu xử lý cho Đốm (gộp làm 1 lượt):**
  1. Sửa parser trong `tools/render_vstep_piper.py` để tách được nhãn người nói nằm giữa dòng (cho `L1-03`, `L1-06`, giữ nguyên `script_sha256` khớp DB) + thêm phonetic override cho `copier`, `Qin`, `ASEAN` (giữ nguyên transcript gốc).
  2. Render lại đủ **7 clip FAIL** trên (cập nhật manifest + `SHA256SUMS` gói audio riêng cho Hiệp), gửi lại để Antigravity nghe kiểm tra 7 clip vá.
  3. Giữ nguyên các đầu việc khác từ mốc 12:57 (3 góp ý P2 lô 16, `D03` nền A1–A2, rồi `DX-14`/`D08` Rubric v2).

### 20/12/2026 – 12:57 · Điều phối & Phân công cho Đốm (chuyển kết quả nghe duyệt Piper & PR #5 `C07`)
- **Cập nhật chéo từ PR #5 (`claude/project-thread-4a6ayv` @ `8614c9b`) và `review/anti-lot16` (`dcd36e1`):**
  - Claude đã gộp lô 15–16 (2.118 thẻ) và hoàn thành **`C07`** (migration 006 `vle_unit_audio`, bucket riêng `vle-unit-audio`, trình phát phòng Nghe, màn tải audio admin, E2E 58/58 PASS), đang chờ Hiệp duyệt lên production.
  - Kết quả nghe duyệt trực tiếp 20/84 clip Piper: **16/20 PASS** (âm thanh sạch, hết rè kim loại), **4/20 FAIL (P1) đều ở `lot14`**: `L1-L14-04` & `L3-L14-02` đọc sai tên riêng `Qin` (nghe như `Ken`), `L1-L14-05` & `L3-L14-03` đọc sai viết tắt `ASEAN` (nghe như `ashen/asien`). Quét toàn bộ 84 script không còn lỗi tương tự.
- **Phân công cụ thể cho Đốm ngay bây giờ (theo thứ tự):**
  1. **Render lại 4 clip Piper FAIL ở `lot14`** (`L1-L14-04`, `L3-L14-02`, `L1-L14-05`, `L3-L14-03`) dùng phonetic override cho `Qin` và `ASEAN`, xuất bản vá gói audio riêng + SHA256 mới cho Hiệp.
  2. **Sửa 3 góp ý P2 lô 16** (tăng `version: 2` nếu sửa): trau chuốt nghĩa Việt cho `background.n.1` (`"nền, hậu cảnh"`), `blog.n.1` (`"blog, nhật ký trực tuyến"`), `birth.n.1` (bổ sung ngữ cảnh `date of birth`), và rút gọn cụm lặp `"Write an email..."` ở `W1-L16-01`, `W1-L16-03`, `W1-L16-04`.
  3. **Tiếp tục `D03` (ưu tiên chính):** hoàn tất nốt nền **A1** (còn 241) và **A2** (còn 497); sau đó soạn đặc tả **Rubric v2 (`DX-14`/`D08`)** cho Claude làm `C05`.

### 20/12/2026 · Claude — Bỏ khung "Lộ trình ~4 tháng" (Hiệp yêu cầu)
- Xoá khung checklist "Lộ trình ~4 tháng (10–12 giờ/tuần)" ở trang Tiến độ và số "Lộ trình 4 tháng" ở cuối Trang chủ. Dữ liệu tích cũ (`state.road`) vẫn giữ trong máy, không xoá. BUILD='1797766270'. E2E 59/59 PASS.

### 20/12/2026 · Claude — Frontend V4 đợt 2: dựng lại theo đúng bản demo (nhánh `claude/project-thread-j0k2ol`, chờ Hiệp duyệt)
- **Nguồn:** mã nguồn demo `vstep-hoc-moi-ngay` (Hiệp tải về và gửi lên dự án). Lấy bố cục, màu, chữ và 21 tranh minh hoạ SVG của demo (`assets/landscapes/`, `assets/books.svg`); không lấy dữ liệu mẫu/đáp án của demo.
- **Khung:** thanh trên màu trắng, menu giữa (Trang chủ · Phòng học · Kho đề · Tiến độ · Hồ sơ · Sổ tay); mobile có nút ☰ + thanh dưới 5 mục. Màu theo khu: xanh lá (Trang chủ/Hồ sơ), đỏ gạch (Phòng học, phòng làm bài), xanh navy + cột trái (Kho đề, Đề PDF, TOEIC, Tiến độ, Sổ tay, Ngữ pháp, Nghe chép, Bí kíp). "Hồ sơ" gồm 2 tab: Kế hoạch hôm nay và Ôn tập & sổ lỗi sai.
- **Trang chủ:** lời chào, thẻ "Bài học hôm nay" có tranh theo chủ đề (21 chủ đề, khớp từ khoá, không khớp thì đổi theo ngày), dải 3 ô (Kế hoạch · Hồ sơ năng lực · Sổ lỗi sai), "Luyện theo kỹ năng" và "Kế hoạch hôm nay". Chỉ đọc dữ liệu có sẵn trong máy, không gọi API.
- **Chữ:** Be Vietnam Pro + Lora tự host trong `assets/fonts/` (giấy phép OFL), bỏ Google Fonts. Bỏ giao diện tối (demo chỉ có nền sáng).
- **Bỏ:** `tools/build_landscapes.py` (không cần nữa vì đã có tranh demo); nút AI/ChatGPT vẫn ẩn như đợt trước.
- **Không đổi:** chức năng, dữ liệu học viên (`vstep-state`, `att_*`, `draft_*`), Supabase, Edge Function.
- **Gộp main:** Hiệp duyệt 20/12 18:22, đổi BUILD='1797765772'.
- **Kiểm thử:** E2E 59/59 PASS; không tràn ngang ở 390/768/1024/1280/1440.

### 20/12/2026 · Claude — Frontend V4 đợt 1: khung điều hướng, Trang chủ “Hôm nay”, Ôn tập, phòng học editorial (nhánh `claude/project-thread-j0k2ol`, chờ Hiệp duyệt)
- **Demo V4 không xem được:** trang chatgpt.site bắt đăng nhập ChatGPT. Hiệp chọn làm theo đặc tả của Đốm (mục FRONTEND V4 trên `work/content-dom`) và gửi mã nguồn/ảnh demo sau. Chưa có ảnh phong cảnh nào được migrate; hero đang dùng cảnh vẽ SVG nội bộ theo nhóm chủ đề (9 nhóm + mặc định), chờ 21 ảnh demo có giấy phép.
- **Map cũ → mới (giữ nguyên mọi view id, hash, DOM id, handler, localStorage `vstep-state`, `att_*`, `draft_*`, Supabase/RPC):**
  - Thanh menu ngang + dropdown “Thêm” → sidebar navy 232px (≥1024px) và thanh dưới 5 mục trên điện thoại: Hôm nay (`#home`) · Lộ trình (`#today`) · Ôn tập (`#review`, mới) · Luyện thi (`#practice`) · Thêm (Từ vựng, Ngữ pháp, Nghe chép & nhại, Bí kíp, Ngân hàng đề, Kho đề, TOEIC, Thống kê & bài làm (`#progress`), Cố vấn AI, ChatGPT). `#menu`, `#more-t`, `#more-m` giữ id và bàn phím (ArrowDown/Escape).
  - Trang chủ: bỏ tờ bài Viết + nền giấy kẻ ô; thêm hero phong cảnh theo chủ đề bài chính, CTA “Bắt đầu học hôm nay / Tiếp tục học” → `#today`, danh sách “Kế hoạch hôm nay”, 4 kỹ năng (“Chưa đánh giá” khi chưa có điểm). Danh sách chỉ ĐỌC dữ liệu ngày học hiện có (không tạo ngày, không gọi AI/API); khi chưa có planner mốc 24 thì ghi rõ đang dùng luồng học hằng ngày. Giữ `#st-n`, `#st-due`, `#st-road`, `#h-quick`, `#home-steps`, thước điểm.
  - Ôn tập (mới, chỉ là trang gom): thẻ đến hạn (bấm Ôn ngay mở đúng `#v-review` của Từ vựng), sổ lỗi (`#focus-sec`), ngữ pháp yếu, lỗi Ngân hàng đề, Nghe chép.
  - Phòng học/thi (`#room`): nền giấy ngà, passage serif 18px/1.75, desktop 55/45, mobile giữ tab Bài đọc/Câu hỏi; không đổi logic timer, khoá đáp án, audio ký URL.
  - Token: navy #172B3A, xanh rừng #285B46, xanh dịu #E5EEE6, nền #F5F7F8, giấy #FAF8F3, chữ #242B29, muted #5A6863 (đậm hơn #63716C để đạt AA trên nền xanh dịu), đỏ gạch #A54836; có bản tối. Bỏ font Caveat, giữ Be Vietnam Pro.
- **Kiểm tra:** `python3 tests/e2e/run_qa.py` 59/59 PASS (cập nhật ca A02-nav theo menu mới, thêm `review` vào danh sách kiểm tràn ngang); script riêng: 0 tràn ngang ở 768/1024/1280/1440px cho 14 trang, 0 lỗi JS; ảnh chụp 390px và 1280px cho Hôm nay, Ôn tập, Luyện thi, phòng đọc TOEIC Part 7.
- **Theo yêu cầu Hiệp (17:01):** bỏ Cố vấn AI và Câu lệnh mẫu ChatGPT khỏi menu, ẩn nút “AI” trên thanh trên cùng, bỏ nút “Hỏi cố vấn AI” trong Lộ trình. Code và hash `#coach`/`#gpt` vẫn còn ; 17:04 ẩn luôn nút ChatGPT trên thanh và câu nhắc ChatGPT ở chân trang; cài key Gemini vẫn vào được từ hộp Tài khoản. E2E 59/59.
- **Chưa làm / cần review:** ảnh phong cảnh thật (chờ demo); trang Lộ trình dạng A1→B2 có prerequisite và planner mốc 22–24 (chưa có contract); các trang con (Từ vựng, Ngân hàng đề, Thống kê) mới chỉ đổi token/màu, chưa dựng lại bố cục; Anti QA so sánh với demo. Chưa đổi `BUILD`, chưa merge main.

### 20/12/2026 – 12:55 · Giám sát & Review PR #5 của Antigravity (`claude/project-thread-4a6ayv` @ `8614c9b`)
- **Review `C07` (migration 006 `vle_audio.sql` + `index.html` + lô 15–16):**
  - **Bảo mật & SQL:** `vle_unit_audio` bật RLS không policy, không sửa `public_payload` bất biến; bucket riêng `vle-unit-audio` kiểm chặt quyền đọc (admin hoặc đang có lượt làm đúng `unit_id/version`, khóa sau nộp ở `mock+holdout`) và quyền tải lên (chỉ admin + đúng khóa chờ gắn + khớp `audio_sha256`) → **sạch, 0 lỗi chặn**.
  - **Web (`index.html`):** `vleAudioUrl`, `drSource`, `vleHideAids`, `vlePlayer`, `vleAdminAudio`, gộp tag `vleMergeTags` (`main_idea`/`vocabulary`) và gộp tải `cntMan()` đều gọn, đúng contract; `run_qa.py` đạt **58/58 PASS**.
  - **Lưu ý rất nhỏ (không chặn gộp):** trong `vlePlayer`, gọi thêm `stop()` ở đầu `load()` (trước khi `el.innerHTML = spin(...)`) để giải phóng sạch phần tử `au` cũ mỗi lần tự retry khi URL hết hạn.
- **Kết luận & nhiệm vụ tiếp theo:**
  - **PR #5 sẵn sàng để Hiệp duyệt lên production** (thứ tự: migration 006 → seed lô 15–16 + support → merge PR #5 vào `main` → duyệt SQL & upload 16 clip Piper PASS).
  - Sau khi PR #5 lên `main`, Claude phối hợp chốt nhịp ghép **`A03`/`A04`** (và `A05`/`A06` từ `work/frontend-sprint2`) rồi triển khai **`C05` (Rubric v2 / DX-14)** sau khi Đốm bàn giao đặc tả descriptors.

### 20/12/2026 – 12:45 · Tích hợp học liệu đã duyệt lô 15–16 + C07 audio đề Nghe (nhánh `claude/project-thread-4a6ayv`, CHƯA chạy production, CHƯA gộp main)
- **Nguồn:** review mới nhất của Antigravity (12:05: lô 15–16 đạt, chỉ góp ý P2; 84 audio Piper: nghe 20, **16 PASS**, 4 FAIL ở lô 14 do đọc sai `Qin`/`ASEAN`, 64 chưa nghe), `work/content-dom` @ `d553b80`, repo private `handoff/lot15`, `lot16`, `review/anti-piper-lot16` @ `ee2e17e`.
- **Học liệu tĩnh:** gộp `work/content-dom` (chỉ xung đột README). Build: 2.118 thẻ (+242 A1/A2 lô 15–16), 4.691 dạng tra từ; validator 0 lỗi/0 cảnh báo; `test_content`, `test_vstep_draft` (private lô 15, 16), `test_render_vstep_piper` OK. Chưa sửa 3 góp ý P2 về nghĩa tiếng Việt (`background`, `blog`, `birth`): để Đốm sửa trên nhánh của Đốm.
- **Ngân hàng đề lô 15–16 (staging Postgres cục bộ, dựng 001 → 003 → seed gốc → 004 → 005 → 006):** SHA256 10/10 + 10/10 OK; projection giống từng byte. Seed lô 10 → 16 chạy 2 lần không lỗi → 221 unit (43 gốc + 178), lô 15: 4 Đọc/40 câu + 6 Viết, lô 16: 4 Đọc/40 câu + 8 Viết, tất cả draft. Seed hỗ trợ (ngoài repo) 14 dàn ý + 8 bài mẫu (lô 15–16 ghi bài mẫu ở trường `text`, đã đổi sang `answer` như 005). Kiểm 116/116: người học không mở được draft, không đọc trực tiếp đáp án/support; 22 đề duyệt → xuất bản; mỗi bài Đọc chọn đúng hết = tối đa, sai hết = 0 (80 câu); bắt đầu bài không có trường đáp án; review chỉ sau khi nộp; người khác không xem được; bài Viết có dàn ý sau nộp, không có lúc làm; `vle_progress` đếm đúng 16 lượt Đọc, 14 lượt Viết (chạy trong transaction rồi rollback).
- **C07 – audio đề Nghe (migration 006 `20261220000006_vle_audio.sql`):** bảng `vle_unit_audio` (RLS, không policy) gắn audio vào (unit, version), **không sửa `public_payload`** (nội dung version vẫn bất biến). `vle_audio_approve` (chỉ SQL Editor/service_role) kiểm sha256 transcript trong DB khớp hash lúc render. Bucket riêng tư `vle-unit-audio` (MP3, 8 MB): đọc được khi là admin hoặc đang có lượt làm đúng unit/version (đề thi thử holdout hết quyền sau khi nộp); chỉ admin tải lên được và chỉ đúng khoá của audio đã duyệt chưa gắn; `vle_admin_attach_audio` kiểm hash file. Định nghĩa lại (cùng chữ ký) `vle_list_units`, `vle_start_attempt`, `vle_get_attempt`, `vle_attempt_review`, `vle_progress`, `vle_admin_set_status`, `vle_admin_unit` để đọc trạng thái audio từ bảng mới và trả `unit.audio_key`/`duration_s` (không trả hash, không trả URL). `vle_test.sql` thêm 25 ca: **142 PASS**; rollback có phần 006, chạy thử sạch.
- **Web:** `vleAudioUrl` (URL ký 10 phút), `drSource`, `vleHideAids` theo contract; phòng Nghe có trình phát (`preload=metadata`, tốc độ 0,8/1/1,2, đếm số lần nghe, URL hết hạn thì tự xin lại và giữ vị trí); **chưa tải được audio thì khoá nút Nộp** và có nút Thử lại; sau nộp có trình phát nghe lại + transcript; rời màn thì dừng audio. Duyệt đề: nút **Audio đề Nghe** chọn nhiều file `ID-v1.mp3`, trình duyệt tính SHA-256, chỉ tải file khớp hash đã duyệt. Trang admin của đề Nghe có trình phát.
- **16 audio PASS:** SQL ghi nhận nằm ở repo private (nhánh `claude/project-thread-4a6ayv`, `c07/approve_pass16.sql`), đã chạy thử ở staging: 16/16 khớp hash transcript trong DB. 4 file FAIL và 64 file chưa nghe **không** đưa vào.
- **Tiến độ học viên:** lô 11–12, 16 ghi dạng câu `main_idea`/`vocabulary`, web dùng `main`/`vocab` nên bảng "Trắc nghiệm theo dạng câu" và "Lỗi hay gặp" bị tách đôi. Sửa ở web (`vleTagNorm`, `vleMergeTags`), không sửa dữ liệu.
- **Hiệu năng mobile (390px, CPU chậm 4 lần, server cục bộ):** `index.html` 534 KB (177 KB gzip), DCL 250–440 ms; `manifest.json` (67 KB) bị tải 2 lần trên `#vocab`/`#drill` vì gọi song song → dùng chung một lần tải (`#drill` 225 KB → 157 KB). Chưa đo trên điện thoại thật/mạng 4G thật.
- **E2E:** `run_qa.py` thêm 4 ca (3 C07 + 1 tiến độ): **58/58 PASS**, 0 request Gemini (`docs/qa/c07-e2e-claude.json`). Supabase giả lập, không phải production.
- **Chờ Hiệp duyệt (production, theo thứ tự):** (1) seed lô 15, 16 + seed hỗ trợ lô 15–16; (2) migration 006; (3) `approve_pass16.sql`; (4) Hiệp/admin vào Duyệt đề → Audio đề Nghe chọn 16 file MP3 từ `audio-piper/`; (5) gộp nhánh vào main và đổi `BUILD`. Sau đó đề mới vẫn là nháp, Hiệp duyệt từng đề như cũ.
- **Cần review:** migration 006 (policy storage), `vlePlayer`, `vleAdminAudio` trong `index.html`.
- **13:05 – Hiệp duyệt gộp main** (sau review 12:55 của Antigravity, 0 lỗi chặn). Đã sửa góp ý nhỏ: `vlePlayer` gọi `stop()` đầu mỗi lần tải lại; E2E 58/58. Đổi `BUILD` khi gộp. Web chạy đúng cả khi production chưa có migration 006 (đề Nghe vẫn "Chờ file nghe").

### 20/12/2026 – 12:05 · Review độc lập 84 audio Piper & Lô 16 (Antigravity, nhánh `review/anti-lot16` từ `c095ec9`)
- **Review 84 audio Listening Piper (chi tiết & CSV nằm ở repo private `English-Learning-Private`, nhánh `review/anti-piper-lot16`):**
  - **Kiểm tra tự động (84/84 file):** `SHA256SUMS` 84/84 OK; khớp 100% `script_sha256`/`audio_sha256` với `handoff/{legacy,lot10..14}/units.json`; `clipped_samples > 0` = 0/84; `peak_dbfs` `[-3.69, -1.25]`; `rms_dbfs` `[-22.39, -18.32]`; tốc độ **140.2–163.5 wpm** (TB 149.9 wpm), hợp VSTEP B1–B2.
  - **Nghe trực tiếp (20/84 file)** đại diện đủ 6 batch (`legacy`, `lot10..14`) × 3 part + file tốc độ cao nhất & 4 file chứa tên riêng/viết tắt: **16 PASS / 4 FAIL**; **64/84 file chưa nghe giữ nguyên `pending`** (`auto_ok_only; chua nghe truc tiep`, không tự đánh PASS).
  - **Chất lượng 16 file PASS:** âm thanh sạch, hết hẳn rè kim loại giọng nam (`en_US-joe-medium`) so với `libflite`, phân biệt giọng nam/nữ rõ, ngắt nghỉ tự nhiên, khớp transcript (lưu ý nhẹ: giọng đọc `en_US`, chấp nhận được với VSTEP).
  - **4 file FAIL (P1 — cần render lại ở `lot14`):** `L1-L14-04` và `L3-L14-02` đọc sai tên riêng lịch sử (`Qin` → nghe như `Ken`, cần phonetic override khi synthesize); `L1-L14-05` và `L3-L14-03` đọc sai viết tắt `ASEAN` (nghe như `ashen/asien`, cần phonetic override). Quét regex toàn bộ 84 script xác nhận không còn file nào khác chứa tên riêng/viết tắt tương tự.
- **Review độc lập Lô 16 (`c095ec9` + `handoff/lot16/`):**
  - **Kiểm tra tự động & bảo mật:** `handoff/lot16/SHA256SUMS` 10/10 OK; `lo16.public.json` & `lo16.references.json` khớp 100% byte-for-byte với private handoff, **0 trường nhạy cảm rò rỉ**; build/validate vào thư mục tạm đạt **0 lỗi, 0 cảnh báo** (2.118 thẻ từ vựng); `test_content.py` PASS; `test_vstep_draft.py` (với private lot16) **9/9 PASS**.
  - **100 thẻ từ vựng A1–A2 mới (`vocab_a1/a2_foundation_*_16.json`):** 0 trùng `(w, pos)` toàn kho; 100/100 `accent: "BrE"` và IPA khớp Oxford Learner's Dictionary (0 lỗi rhotic Mỹ); phân cấp 50 A1 + 50 A2 chuẩn Oxford 3000/EVP; 100/100 ví dụ có chứa từ khóa/biến thể. **Góp ý nhẹ (P2):** trau chuốt nghĩa/ví dụ tiếng Việt cho `background.n.1` (`"nền"` → `"nền, hậu cảnh"`), `blog.n.1` (`"blog, nhật ký trực tuyến"`), `birth.n.1` (bổ sung ngữ cảnh `date of birth`).
  - **12 unit VSTEP Reading/Writing Lô 16:** 4 bài Reading (`R-L16-01..04`, tổng **1.926 từ** khớp QĐ 729 1.900–2.050 từ), phân bố đáp án cân bằng **10 A / 10 B / 10 C / 10 D**, **40/40 câu** có trích dẫn `evidence` khớp nguyên văn trong bài; 8 đề Writing (`W1-L16-01..04`, `W2-L16-01..04`) đúng chuẩn 120/250 từ, đủ `self-check-guides` 8/8 và 2 bài mẫu chuẩn độ dài (146/282 từ). **Góp ý nhẹ (P2):** rút gọn cụm lặp `"Write an email ... Write an email of at least 120 words"` ở `W1-L16-01`, `W1-L16-03`, `W1-L16-04`; cân nhắc bổ sung thêm bài mẫu cho 6 đề Writing còn lại.
- **Việc chưa làm & ranh giới:** Chưa nghe trực tiếp 64/84 file audio Piper còn lại; chưa chạy SQL/RLS trên DB; không merge `main`, không sửa `index.html`/`supabase/`/`content/`, không đưa đáp án/transcript/audio lên repo public.

### 20/12/2026 – 12:05 · Giám sát & Phân công cho Đốm (Antigravity review lô 15–16 @ `ddfb727`, `c095ec9`)
- **Kiểm thử độc lập trên `c095ec9`:**
  - `py_compile` OK, `test_content.py` **PASS**, `test_vstep_draft.py` **PASS** (9 tests OK, 1 skipped), `test_render_vstep_piper.py` **PASS** (5 tests OK, 1 skipped khi thiếu `ffmpeg` — đã xử lý sạch góp ý trước), `build_content.py` + `validate_content.py` **0 lỗi, 0 cảnh báo** (2.118 thẻ từ, 4.691 dạng tra từ, 48/48 grammar, 48 bộ TOEIC / 265 câu).
  - Quét bảo mật `lo15.public.json` (10 unit) & `lo16.public.json` (12 unit): **0 trường nhạy cảm bị lọt**.
  - Ghi nhận mốc lớn: đã render **84/84 MP3 neural Piper offline** (kèm `piper_offline_guard.py` chặn telemetry) trong gói riêng cho Hiệp, và đẩy mạnh `D03` A1 lên **459/700**, A2 lên **403/900**.
- **Đồng bộ với `main` (`b0b2d01`):** Claude đã đưa migration 005 + lô 10–14 + `C06` + sửa `busy_grading`/`openTask` lên production (`54/54` E2E PASS); đã chuyển thông tin lô 15–16 và gói 84 MP3 Piper sang nhánh Claude & Frontend để lên lịch nghe duyệt và làm `C07`.
- **Phân công cụ thể cho Đốm tiếp theo:**
  1. **`D03` (ưu tiên số 1):** hoàn tất nốt nền **A1** (còn 241 từ để đủ 700) và **A2** (còn 497 từ để đủ 900) theo từng lô đối chiếu Oxford 3000 / Cambridge A2 Key như lô 15–16.
  2. **`D08` / `DX-14` (ưu tiên số 2):** soạn đặc tả **Rubric v2** (descriptors chi tiết theo từng tiêu chí cho Writing Task 1/2 và Speaking Part 1/2/3) để bàn giao Claude làm `C05`.
  3. Giữ nguyên tạm dừng TOEIC và không thêm Listening/Speaking mới khi 84 clip Piper còn đang chờ nghe duyệt.

### 20/12/2026 · Đốm – lô 16: Reading/Writing + D03 (work/content-dom)
- **Review Anti:** đọc README nhánh hiện tại; điều phối 11:32 đề nghị dừng mở rộng nếu Hiệp không chỉ đạo trực tiếp. Hiệp đã yêu cầu thêm Reading/Writing lô 16, nên chỉ soạn draft; không thêm TOEIC/Listening, không đánh dấu audio Piper đã duyệt. Giữ card_deck/ID cũ.
- **VSTEP:** +12 unit draft (4 Reading/40 MCQ, 2 B1 + 2 B2, 487/479/471/469 từ = 1.906; 4 Writing Task 1 và 4 Task 2; 8 dàn ý, 2 bài mẫu 146/282 từ). 12 chủ đề/13 lượt recall 2023–2026 có nguồn truy vết và không trùng topic ID lô 13–15; đề mới tự soạn, không phải bản đề thật đã xác minh. Một chuỗi Reading 40 câu, 4 cặp Writing, không phải mock chuẩn hóa; mức CEFR ước tính. Tổng dự kiến 221 unit/590 MCQ gồm 43 unit/75 MCQ legacy; chưa kiểm số DB.
- **D03:** +100 thẻ (50 A1, 50 A2), 6 deck nền, đối chiếu headword/POS Oxford 3000 by CEFR; định nghĩa/IPA/ví dụ Việt-Anh/collocations/forms và related tự soạn, chờ Anti kiểm sense/IPA. Loại trùng cả legacy và biến thể café/cafe trước build. Tổng 2.118 (A1 459/700, A2 403/900, B1 671, B2 573, C1 8, C2 4), dictionary 4.691 forms. Còn A1 241/A2 497. TOEIC 48 set/265 câu không đổi.
- **QA:** py_compile; test_content PASS; build/validate 0 lỗi/0 cảnh báo; test_vstep_draft 9/9 với private lô 16, test Piper 5/5; schema, evidence, 10 đáp án mỗi vị trí, cross-lot 178 unit/515 MCQ mới không trùng ID/family/text/prompt/script/payload MCQ; đối chiếu thêm 43 unit legacy với lô mới, 0 trùng ID/family/text/prompt. Vocab toàn kho không trùng word/POS. ZIP riêng VSTEP-Lot16-private-handoff.zip CRC/SHA256 OK; chỉ projection và provenance vào repo. Chưa duyệt mù độc lập, nghe audio, thử DB/RLS/mobile, không nhập production. Không phát sinh phí API, không sửa index.html/supabase/content/main. Commit xem PR #1.

### 20/12/2026 · Đốm – lô 15: Piper thật + D03 + Reading/Writing (work/content-dom)
- **Audio P1 — render thành công 84/84 MP3 neural Piper 1.9.2 CPU**, 14 legacy + 14 mỗi lô 10–14; Joe nam & LJSpeech nữ en_US medium, model cards dataset CC0/public domain, kho MIT. Không phân phối model/answer/script vào repo. Tổng 51,33 phút, 24.661.494 bytes MP3. Part 1: 140,16–152,83 WPM; Part 2: 145,50–153,77; Part 3: 147,99–163,51. Kiểm đủ 84 file bằng tools/verify_vstep_audio.py: ID/version/hash transcript, SHA/size audio, decode mono 22.050 Hz, duration, peak -3,69 đến -1,25 dBFS, 0 mẫu near-clipping, 0 thiếu. ZIP riêng VSTEP-Lot15-Piper-audio-private.zip chứa MP3/6 manifest/CSV duyệt/model cards/technical report/SHA256 (99 file hash OK), CRC OK. **Tất cả vẫn preview pending human review; chưa nghe duyệt/DB/player.** Không dùng libflite, không API trả phí, không upload bucket.
- **Bảo mật offline:** render đầu bị chặn khi phát hiện telemetry không được ủy quyền, không sử dụng kết quả đó. Đã thêm tools/piper_offline_guard.py (Linux libseccomp fail closed, deny socket/connect/send), tắt ONNX telemetry trước load model, kiểm IPv4/IPv6 và child process bị EPERM, thử non-private text rồi render toàn bộ với guard; manifest có version/guard. Thêm --select cho batch nhỏ, giữ speaker đoạn tiếp nối, kiểm single-speaker. Docs PIPER-OFFLINE.md, C07 audio_key/seg_times, không sửa contract/runtime.
- **D03:** +142 thẻ mới (A1 +91, A2 +51, 9 deck); 131 mục đối chiếu headword/POS Oxford 3000 CEFR, 11 mục ngoài Oxford đối chiếu Cambridge A2 Key (08/2025); đã thay 15 ứng viên chưa đạt ngưỡng/không có tham chiếu và điều chỉnh nhãn trước commit. Định nghĩa/ví dụ Việt/Anh, IPA, collocation/forms tự soạn; mức nghĩa cụ thể/IPA vẫn chờ reviewer. Tổng 2.018 từ, A1 409/700 còn 291; A2 353/900 còn 547; B1 671/B2 573/C1 8/C2 4, dictionary 4.494 forms. Không đổi ID cũ/card_deck. TOEIC giữ 48 set/265 câu.
- **Reading/Writing theo yêu cầu trực tiếp Hiệp:** +10 unit draft (4 Reading/40 MCQ, 2 B1+2 B2, 1.949 từ; 3 W Task 1 + 3 W Task 2, 6 dàn ý và 6 model answers riêng 139–149/286–293 từ). 10/10 tham chiếu chủ đề recall VSTEP 2023–2026 (10 topic/12 lượt, không trùng ID 13–14), tự soạn, không phải đề thật đã xác minh. ZIP VSTEP-Lot15-private-handoff.zip riêng chứa schema, keys/evidence, model/guide, seed draft, SHA/CRC. Tổng nguồn dự kiến 209 units/550 MCQ cả 75 MCQ legacy (475 MCQ mới từ 10–15); Anti báo staging 199 unit/435 câu lô 10–14, cần Claude đối chiếu số legacy/DB trước import tiếp. Không thêm đề Listening/Speaking.
- **QA:** py_compile, test_content PASS, build/validate 0 lỗi/0 cảnh báo, test_render_vstep_piper 5/5, test_vstep_draft 8/8 từng private lot10–15; schema, cross-lot 209 unit/550 MCQ không trùng ID/family/text/script/prompt/payload MCQ, không trùng lemma/POS toàn kho, source mapping khớp file gốc, 10 mỗi vị trí đáp án Reading. Không lộ answer/evidence/transcript trên GitHub. Chỉ content-src/tools/README nhánh review, giữ main/UI/supabase/content/ nguyên. Chưa kiểm human pronunciation/CEFR sense/SQL/RLS. Anti nghe 84 clip và review học liệu, Claude tích hợp staging/production sau Hiệp duyệt. D03 tiếp tục ưu tiên và chuẩn bị DX-14/D08 theo review 11:32 sau khi Hiệp chốt. Commit xem PR #1.


### 20/12/2026 – 11:32 · Điều phối & Phân công cho Đốm (Antigravity quét chéo 3 nhánh @ `8e8443c`)
- **Review nhanh `8e8443c` (lô 14) & đồng bộ với `work/backend-claude` (`0f8993c`):**
  - Đã xử lý sạch góp ý trước: `test_render_vstep_piper.py` đã có `skipUnless` ffmpeg/ffprobe; `vstep/README.md` đã thống nhất `unit.audio_key`/`seg_times`.
  - Claude đã gộp xong lô 10–14 vào `work/backend-claude` (`0f8993c`), chốt `card_deck`, mở lọc `C1/C2` ở `renderPreDecks()`, và chạy staging thành công đủ **199 unit / 435 câu** (đang chờ Hiệp duyệt nạp production).
- **Yêu cầu từ nhánh khác gửi sang Đốm:**
  - Từ `work/backend-claude` (`0f8993c`): Claude đề nghị **tạm dừng soạn thêm đề VSTEP** vì kho dự kiến đã lên 199 unit (30 Đọc, 84 Nghe, 51 Nói, 34 Viết), cần thời gian để Antigravity duyệt mù + dựng audio Piper và Hiệp duyệt xuất bản.
- **Phân công cụ thể cho Đốm ngay bây giờ (theo thứ tự):**
  1. **Tạm dừng soạn thêm đề VSTEP & TOEIC** (trừ khi Hiệp có chỉ đạo mới trực tiếp), giữ nguyên `card_deck` không đổi tên.
  2. **Ưu tiên số 1 — `D03` (Vocabulary nền A1–A2):** tiếp tục bù từ vựng **A1** (hiện 318/700, còn 382) và **A2** (hiện 302/900, còn 598) theo lô 100–150 từ/lượt; chạy đủ `build_content`, `validate_content`, `test_content`.
  3. **Ưu tiên số 2 (sau khi xong nền A1–A2) — chuẩn bị đặc tả `DX-14` / Rubric v2 (`D08`):** viết bảng descriptors chi tiết theo từng tiêu chí & từng Task 1/2, Speaking Part 1/2/3 để Claude dùng làm `C05`.

### 20/12/2026 – 11:57 · Sửa 2 lỗi `vleMsg`/`openTask(drill)` + gộp bộ E2E 53 ca (PR #3, Hiệp đã duyệt gộp main)
- **`vleMsg`:** khớp chính xác `VLE_ERR[m]` trước; nếu không có thì lấy mã dài nhất nằm trong chuỗi. Trước đây `busy` đứng trước nên lỗi `busy_grading` hiện thành "Gemini đang quá tải"; giờ hiện đúng "Bài này đang được chấm…".
- **`openTask(drill)`:** gán `DR.tab` trước `show('drill')`; `renderDrill()` có bộ đếm `DR.seq`, sau khi tải xong danh sách mà đã có lần render mới hoặc đã mở bài thì bỏ, không vẽ danh sách đè lên bài vừa mở. Nếu người học đổi tab trong lúc chờ thì `openTask` không mở bài nữa.
- **E2E:** lấy `tests/e2e/run_qa.py` (53 ca) từ `work/frontend-sprint2` @ `d4aa501`, thêm 1 ca `openTask(drill)` (làm chậm lần tải đầu của `content/dictation/lo1.json` để tái hiện race). Trên `main` cũ: 52/54 (fail `busy_grading` và ca race mới). Sau khi sửa: **54/54 PASS** (53 ca gốc + 1 ca mới), 0 request Gemini, kết quả ở `docs/qa/sprint2-e2e-claude-fix.json`. Chạy bằng Playwright Chromium + server tĩnh + Supabase giả lập, không phải production.
- **BUILD:** đổi thành `1797742747` lúc gộp main (Hiệp đã duyệt gộp).
- **Chưa làm:** chưa gộp 2 đặc tả `A03`/`A04` và các file `docs/qa/` khác của `work/frontend-sprint2`; chưa làm `C07`.
- **Cần review:** đoạn `renderDrill()`/`openTask` trong `index.html`.

### 20/12/2026 – 11:30 · Điều phối & Phân công cho Claude (Antigravity quét chéo 3 nhánh @ `0f8993c`)
- **Review nhanh phần mới (`f883755`..`0f8993c`):**
  - Migration 005 (`20261220000005_vle_support.sql`): `vle_unit_support` bật RLS, không policy, `revoke all` với `anon`/`authenticated`, `vle_attempt_review` chặn `a.mode <> 'mock'` → **bảo mật sạch, 0 lỗi chặn**.
  - Đã gộp xong học liệu lô 10–14 (`card_deck`, lọc `C1/C2` ở `renderPreDecks()` đã xong!) và kiểm staging đủ 199 unit / 435 câu.
- **Yêu cầu từ nhánh khác gửi sang Claude (đã rà soát & lọc trùng):**
  - Từ `work/frontend-sprint2` (`6c9a7fa`, 52/53 PASS trên nhánh này): yêu cầu sửa 2 bug còn tồn ở `index.html` (`vleMsg` dòng 3829 nuốt `busy_grading` và `openTask(drill)` dòng 4391 race condition), làm tiếp `C07` + 2 helper `drSource`/`vleHideAids`, và chốt cách ghép 2 đặc tả `docs/qa/a03-today-ux-spec.md` + `docs/qa/a04-vocab-grammar-ux-spec.md`. *(Yêu cầu lọc C1/C2 của Frontend đã xong ở `15a0e24`.)*
  - Phía Đốm đã được chỉ đạo **dừng hẳn soạn thêm VSTEP/TOEIC**, chuyển sang bù từ vựng A1/A2; phía Frontend đã được giao tiếp phần duyệt mù đề & hỗ trợ Piper audio theo đề nghị của Claude.
- **Phân công cụ thể cho Claude ngay bây giờ (theo thứ tự):**
  1. **Sửa 2 bug `index.html` trước khi gộp `main`:** (a) `vleMsg` dòng 3829 kiểm `VLE_ERR[m]` trước `.includes()` để `run_qa.py` đạt **53/53 PASS**; (b) `openTask(drill)` dòng 4391 gán `DR.tab` trước hoặc dùng `DR.pendingOpen`.
  2. **Hoàn thiện `C07` theo `docs/qa/sprint2-contract-final.md`:** phòng Nghe VLE (`unit.audio_key`, `vleAudioUrl()`, storage policy theo attempt, chặn nộp khi lỗi audio) + 2 helper `drSource(x)` và `vleHideAids(a, r)`.
  3. **Gộp `tests/e2e/run_qa.py` (53 ca) & 2 đặc tả `A03`/`A04` từ `work/frontend-sprint2` (`6c9a7fa`)** và xác nhận trong README là Claude sẽ tự áp `A03`/`A04` vào `index.html` cùng nhịp hay mở nhánh cho Frontend làm sau khi gộp `main`.
  4. **Chờ Hiệp duyệt chạy production** (migration 005 → seed lô 10–14 → `support_lot10_13.sql` → gộp `main`). Sau đó mới làm `C05` (Rubric v2).

### 20/12/2026 – 11:05 · Giám sát & Nhiệm vụ tiếp theo cho Claude (Antigravity review `7bb242e`)
- **Nhận xét `163bdb6` + `7bb242e` (`C06`):**
  - Dọn `.pyc` + `.gitignore` sạch sẽ; `C06` triển khai `makePlanLocal` (trả `target_id`, `available`, `source`, `missing_reason_vi`, `drill`/`drill_tab`) và 4 helper (`openTask`, `taskDraft`, `vleDueCount`, `planMark`) đúng contract `docs/qa/sprint2-contract-final.md`.
  - **2 lỗi cần sửa ngay trên nhánh này:**
    1. **Bug `busy_grading` (do bộ E2E trên `work/frontend-sprint2` @ `ecefa1a` bắt được):** trong `vleMsg` (`index.html`), `Object.keys(VLE_ERR).find(k => m.includes(k))` gặp key `busy` đứng trước `busy_grading` nên lỗi 409 `busy_grading` luôn bị hiển thị nhầm thành *"Gemini đang quá tải..."*. Sửa: kiểm khớp chính xác `VLE_ERR[m]` trước rồi mới `includes` (hoặc sort key dài trước).
    2. **Race condition nhỏ trong `openTask(drill)` (`index.html`):** gọi `show('drill')` (kích hoạt `renderDrill()` async) trước khi gán `DR.tab` và `await cntList(...)`; nếu `renderDrill()` resolve sau sẽ vẽ đè danh sách lên phòng `drDict`/`drShadow` vừa mở. Nên gán `DR.tab` trước hoặc dùng cờ `DR.pendingOpen` tương tự `VLE.pendingStart`.
  - **Lưu ý liên nhánh khi gộp lô 10–12 của Đốm (`work/content-dom` @ `05ce7f2`):** Đốm đã sửa hết các điểm P1/P2 lô 10 và hoàn thành `D07` (48 can-do riêng biệt), nhưng bộ `b2-discussion-10` được chuyển sang `lvl: "C1"`. Hiện `renderPreDecks()` lọc cứng `['A1','A2','B1','B2']` nên bộ `C1` sẽ bị ẩn nếu không mở rộng `['A1','A2','B1','B2','C1','C2']` (+ gọi `segFade()` sau khi vẽ).
- **Nhiệm vụ tiếp theo cho nhánh `work/backend-claude` (theo thứ tự ưu tiên):**
  1. Sửa 2 lỗi trên (`vleMsg` cho `busy_grading` + `openTask(drill)`).
  2. Triển khai **`C07`** (player audio thật cho phòng Nghe VLE: `unit.audio_key`, `vleAudioUrl()`, storage policy theo attempt + `drSource(x)`, `vleHideAids(a, r)`).
  3. Gộp **`work/content-dom` @ `05ce7f2` (lô 10–12)** (thống nhất `card_deck` như đã chốt + mở rộng `lvs` ở `renderPreDecks()` cho `C1/C2`), rebuild `content/`.
  4. Chạy lại `tests/e2e/run_qa.py` bản mở rộng (48 ca từ `work/frontend-sprint2` @ `ecefa1a`, kỳ vọng **48/48 PASS** sau khi sửa `busy_grading`) rồi bàn giao chốt base cho Frontend làm `A03–A06`. Sau đó mới làm **`C05`** (Rubric v2).

### 20/12/2026 – 13:55 · Đưa lên production (Hiệp đã duyệt): migration 005 + ngân hàng đề lô 10–14 + dàn ý/bài mẫu + gộp main

**Đã làm theo thứ tự** (SQL Editor Supabase, project `cuhuatjgrskpafdebgpb`):
- **Kiểm trước:** 43 unit (đều draft), 0 ID lô mới, đã có 004, chưa có `vle_unit_support`, 0 lượt làm bài.
- **(1) Migration 005:** "Success". Kiểm lại: `vle_unit_support` bật RLS; anon/authenticated không select được; anon không gọi được `vle_attempt_review`, authenticated gọi được; hàm đã có phần `support`.
- **(2) Seed lô 10, 11, 12, 13, 14:** từng lô "Success". Đếm lại giữa chừng (sau lô 11 = 111) và sau cùng: **199 unit / 199 phần riêng / 199 family**; theo lô L10 28, L11 40, L12 33, L13 33, L14 22; theo kỹ năng Nghe 84, Đọc 30, Nói 51, Viết 34; **tất cả `draft`**.
- **(3) Seed hỗ trợ `support_lot10_13.sql`:** 60 dàn ý/checklist, 7 bài mẫu, 0 hàng gắn nhầm vào đề Đọc/Nghe.
- **Kiểm sau cùng:**
  - 0 đề Nghe mới có `audio_status` khác `missing`;
  - 0 đề mới có trường đáp án/script trong `public_payload`;
  - 0 bảng `vle_*` thiếu RLS; authenticated không đọc được `vle_unit_private`; 0 lượt làm bài.
- **(4) Gộp `work/backend-claude` vào main**, cập nhật `BUILD`. Gồm: C06, migration 005 + khung "Tự soát bài", học liệu lô 10–14 (`card_deck`, lọc C1/C2), projection/references VSTEP và công cụ Piper của Đốm.
- File seed riêng chỉ nằm ngoài repo (`git ls-files`: 0 file riêng).
- Trình soạn SQL của Supabase tự lưu câu đang mở. Câu cuối để lại trong đó là câu đếm, không phải seed.

**Người học chưa thấy đề mới:** đề vẫn là nháp. Muốn mở thì Hiệp duyệt từng đề trong màn "Duyệt đề" (reviewed → pilot → published). Đề Nghe không lên pilot được cho tới khi có audio (Piper, Antigravity nghe duyệt).
- Kiểm trang chính sau khi Cloudflare deploy: BUILD `1797741875`; 8 trang mở bình thường; có các hàm C06 và khung Tự soát bài; bộ lọc từ vựng hiện A1 13 / A2 14 / B1 39 / B2 34 / C1 1 bộ.

**Chưa kiểm:** làm bài thật trên production bằng tài khoản thật (chưa có đề nào published trong lô mới).

### 20/12/2026 – 13:25 · Ngân hàng đề VSTEP lô 10 (staging) → đủ lô 10–14 (nhánh `work/backend-claude`, CHƯA chạy production, CHƯA gộp main)

- Gói `VSTEP-Lot10-private-handoff.zip` (ngoài repo): SHA256 36/36 OK; `test_vstep_draft.py` OK; `units.public.json` giống từng byte `content-src/vstep/lo10.public.json`.
- 28 unit (4 Đọc / 40 câu, 14 Nghe / 35 câu, 6 Nói, 4 Viết, 10 dàn ý), tất cả `draft`, `practice`, Nghe `missing`.
- **Không dùng 28 clip libflite trong gói.** Antigravity đã nghe thấy giọng rè; audio chờ Piper.
- Theo review 23:36, 4 bài Đọc lô 10 (366–433 từ) chỉ dùng luyện từng bài, không ghép thành đề chuẩn.
- Kiểm của Claude: không lộ đáp án, đủ phần riêng; 0 trùng ID/family/văn bản; so gần đúng 634 đoạn (gồm script) của lô 10 với gốc và lô 11–14: 0 cặp ≥ 0,6.
- **Staging đủ lô 10–14:** seed lô 10 → 14 + `support_lot10_13.sql` (60 dàn ý, 7 bài mẫu), chạy 2 lần không lỗi → **199 unit** (Đọc 30, Nghe 84, Nói 51, Viết 34), khớp con số dự kiến của Đốm; tất cả draft.
- Chấm thử **96/96 bài Đọc/Nghe (435 câu)**: đúng hết → tối đa, sai hết → 0 (rollback). E2E `e2e_lots.js` (5 lô): 12/12 PASS.

**Chờ Hiệp duyệt production (theo thứ tự):** (1) migration 005; (2) seed lô 10, 11, 12, 13, 14; (3) seed hỗ trợ `support_lot10_13.sql`; (4) gộp nhánh vào main. Sau khi nạp, đề vẫn là nháp, người học chưa thấy.

### 20/12/2026 – 13:10 · Ngân hàng đề VSTEP lô 13–14 (staging) (nhánh `work/backend-claude`, CHƯA chạy production, CHƯA gộp main)

**Gói riêng** (`VSTEP-Lot13-private-handoff.zip`, `VSTEP-Lot14-private-handoff.zip`): giải nén ngoài repo.
- SHA256: 12/12 và 11/11 OK. `test_vstep_draft.py` (bản mới trên `work/content-dom`) OK với gói 11, 12, 13, 14.
- `units.public.json` và `loNN.references.json` của gói **giống từng byte** với file trên `work/content-dom`.
- **Nguồn (`references`):** chỉ mượn chủ đề từ hai ngân hàng đề thí sinh nhớ lại 2023–2026 (`original_verified: false`); đoạn văn, script, câu hỏi đều viết mới. Không phải đề thật, không phải đề thi thử đã hiệu chuẩn.
- Lô 13: 33 unit (4 Đọc / 40 câu, 14 Nghe / 35 câu, 9 Nói, 6 Viết, 15 dàn ý). Lô 14: 22 unit (8 Đọc / 80 câu, 14 Nghe / 35 câu). Tất cả `draft`, `practice`, Nghe `missing`.

**Kiểm của Claude** (script ngoài repo):
- Không lộ trường đáp án trong phần công khai; seed khớp projection; đủ phần riêng; số câu và đáp án hợp lệ.
- 0 trùng ID/family/văn bản giữa 43 unit gốc, lô 10 (projection) và lô 11–14.
- So gần đúng 545 đoạn văn/đề/script/câu hỏi: chỉ 4 cặp đề Nói Part 3 giống ở câu hướng dẫn chuẩn, chủ đề khác nhau.

**Staging:**
- Nạp lô 11 → 14 và seed hỗ trợ lô 11–13 (**50 dàn ý, 7 bài mẫu**), chạy 2 lần không lỗi → **171 unit** (Đọc 26, Nghe 70, Nói 45, Viết 30), tất cả draft.
- Chấm thử **78/78 bài Đọc/Nghe của lô 11–14 (360 câu)**: đúng hết → tối đa, sai hết → 0 (transaction rollback).
- E2E `e2e_lots.js` với 4 lô: 12/12 PASS.
- Gộp `work/content-dom` @ `8e8443c` (projection, references lô 13–14, công cụ Piper/test cập nhật); học liệu tĩnh không đổi, validator 0 lỗi.

**Chờ Hiệp duyệt (production, theo thứ tự):** (1) migration 005; (2) seed lô 11, 12, 13, 14; (3) seed hỗ trợ `support_lot11_13.sql`; (4) gộp main. Lô 10 vẫn thiếu gói riêng.
**Lưu ý theo giám sát 11:10 của Antigravity:** đề nghị tạm dừng soạn thêm đề VSTEP (kho dự kiến đã ~199 unit) cho tới khi duyệt xong và có audio Piper. Các bước tiếp theo: Antigravity duyệt mù 190 câu Đọc/Nghe mới, tạo/nghe duyệt audio, rồi Hiệp chuyển trạng thái đề.

### 20/12/2026 – 12:40 · Ngân hàng đề VSTEP lô 11–12 (Supabase, staging) + đồng bộ học liệu lô 10–12 (nhánh `work/backend-claude`, CHƯA chạy production, CHƯA gộp main)

**Gói riêng của Đốm** (`VSTEP-Lot11-private-handoff.zip`, `VSTEP-Lot12-private-handoff.zip`, Hiệp gửi trong chat): giải nén **ngoài repo**. Không có file nào của gói nằm trong repo (đã quét `git ls-files`: 0 seed/units/đáp án/mp3).
- `sha256sum -c`: lô 11 24/24 OK, lô 12 10/10 OK. `tools/test_vstep_draft.py` với `units.json` từng lô: 5/5 + 5/5.
- Script kiểm riêng của Claude (ngoài repo):
  - phần công khai trong seed và `content-src/vstep/lo11|lo12.public.json` **không có trường đáp án** (answer/evidence/script/transcript/explain/why/translation…);
  - seed khớp 100% với `units.public.json` và projection trên repo; mỗi unit đều có phần riêng; số câu công khai = số câu có đáp án; đáp án trong phạm vi 4 phương án.
- **Trùng dữ liệu:** 0 trùng ID, 0 trùng family so với 43 unit gốc + 28 unit lô 10 + giữa 2 lô. So gần đúng (Jaccard ≥ 0,6) 130 đoạn văn/đề/script: chỉ 1 cặp `S3-L12-01`/`S3-L12-03` giống ở câu hướng dẫn chuẩn của Speaking Part 3, chủ đề khác nhau, không phải trùng.
- **Nội dung:** lô 11: 40 unit (6 Đọc / 60 câu, 14 Nghe / 35 câu, 12 Nói, 8 Viết); lô 12: 33 unit (4 Đọc / 40 câu, 14 Nghe / 35 câu, 9 Nói, 6 Viết). Tất cả `draft`, split `practice`, Nghe `audio_status: missing`.

**Staging (Postgres cục bộ, dựng đúng 001 → 003 → seed gốc → 004 → 005 như production):**
- `seed_lot11.sql`, `seed_lot12.sql` chạy 2 lần không lỗi (idempotent) → 116 unit / 116 phần riêng / 116 family.
- Thử phá dữ liệu (đổi payload `R-L12-01`): cả transaction bị huỷ (`VLE conflicting ID`), không chèn dở.
- Bảo mật:
  - `anon` và người học không đọc được `vle_unit_private`; người học thường không thấy bài draft/pilot;
  - mở bài không trả đáp án; người khác không xem được bài làm (`attempt_not_found`).
- Chấm server-side: **38/38 bài Đọc/Nghe (170 câu)** chọn đúng hết → điểm tối đa, chọn sai hết → 0 (chạy trong transaction rồi rollback).
- **Audio:** không dùng libflite. Đề Nghe chưa có audio **không chuyển sang pilot được** (`audio_missing`) và không mở được bài. Giữ nguyên `missing/null`, chờ Antigravity tạo bằng Piper offline và nghe duyệt.

**Migration 005 `20261220000005_vle_support.sql` (mới):**
- Bảng `vle_unit_support(unit_id, unit_version, guide, model, source)`: RLS bật, không policy, revoke anon/authenticated.
- `vle_attempt_review` (cùng chữ ký) thêm khoá `support` cho bài Nói/Viết **đã nộp**, không trả cho đề thi thử (mock).
- Seed hỗ trợ tạo ngoài repo bằng script riêng: 35 dàn ý/checklist + 7 bài mẫu lô 11–12, khớp unit/version, chỉ insert, xung đột thì huỷ.
- Web: màn xem lại bài Nói/Viết có khung **"Tự soát bài"** (dàn ý, cụm từ, checklist đánh dấu lưu trên máy, bài mẫu minh hoạ ghi rõ "không phải đáp án chuẩn"). Có bài mẫu riêng thì không hiện bài mẫu tĩnh cũ.
- `vle_test.sql` thêm 6 ca (116 PASS); rollback có drop bảng mới.

**Học liệu tĩnh:** gộp `work/content-dom` @ `05ce7f2` (lô 10–12, đã sửa review: CEFR `b2-discussion-10` lên C1, `level_note`, IPA, biến thể US, nhiễu TOEIC; D07 can-do; D03 A1/A2; công cụ Piper).
- **Chốt `card_deck`** trong `dict/index.json` (web vẫn đọc được `card_decks`).
- Build: 1.876 thẻ, 48 bài ngữ pháp / 1.440 câu, 48 bộ TOEIC / 265 câu, 4.155 dạng tra từ; validator 0 lỗi; `test_content` OK.
- Bộ lọc "Bộ từ soạn sẵn" thêm C1/C2 (trước đây bộ C1 bị ẩn).

**Kiểm tra:**
- E2E mới `e2e_lots.js` (12 ca, màn 390px): seed 116 unit + 35 hỗ trợ; Nghe thiếu audio không lên pilot; xuất bản `W1-L11-01`; người học chỉ thấy bài đã xuất bản; mở bài không có dàn ý; nộp → hiện dàn ý + checklist + bài mẫu; tick lưu máy; người khác bị từ chối.
- E2E học liệu, VLE, TOEIC PASS; 7 trang không lỗi; `run_qa.py` 38/38.

**Chờ Hiệp duyệt (production, theo thứ tự):** (1) chạy migration 005; (2) chạy `seed_lot11.sql` rồi `seed_lot12.sql`; (3) chạy seed hỗ trợ; (4) gộp nhánh vào main. Lô 10: chưa có gói riêng lô 10 trong lần gửi này nên chưa nhập.
**Chưa làm:** audio Piper (Antigravity), duyệt mù đề Đọc/Nghe và đọc kiểm 35 dàn ý/7 bài mẫu (Antigravity). Chuyển draft → pilot → published do Hiệp duyệt trong màn "Duyệt đề".

### 20/12/2026 – 11:30 · C06: lộ trình chỉ xếp bài có sẵn + helper cho A03 (nhánh `work/backend-claude`, CHƯA gộp main)

**Đã làm** (`makePlanLocal` và các helper, đúng contract mục 1; contract đã cập nhật phần khác so với bản 19/12)
- Mỗi task có `target_id`, `available`, `source`, khi thiếu thì có `missing_reason_vi`:
  - **Từ vựng:** bộ soạn sẵn cùng trình độ (xoay vòng theo đơn vị), `source: content`.
  - **Ngữ pháp:** kiểm có trong manifest.
  - **Nghe chép / Nói nhại:** loại mới `drill` kèm `drill_tab`, thay task `tip` chỉ là chữ hướng dẫn. Chọn bài đúng trình độ của đơn vị, chưa luyện, không trùng trong lộ trình (20 ngày → 20 bài khác nhau).
  - **Kỹ năng:** đã đăng nhập thì lấy bài Ngân hàng đề nhìn thấy được, chưa làm, không trùng (`source: vle`); không có thì giữ bài AI soạn khi bấm (`source: ai`).
  - Mỗi ngày tối đa 1 phần chưa có học liệu; phần đó có nút **Bỏ qua** để tính là xong.
- Helper:
  - `openTask(task)`: mở đúng bộ từ / bài ngữ pháp / `#drill` đúng tab và đúng bài / bài Ngân hàng đề. Bài Ngân hàng đề mở bằng `VLE.pendingStart`, chạy sau khi danh sách tải xong.
  - `taskDraft(task, ctx)`, `vleDueCount()` (gọi `vle_review_due`, nhớ 60 giây, lỗi trả 0).
  - `planMark(type, id)`: tự đánh dấu xong task hôm nay khi nộp bài nghe chép, nói nhại hoặc Ngân hàng đề.
- Màn "Hôm nay" hiện có đã hiển thị được các loại task mới (Luyện / Làm bài / Làm tiếp / Bỏ qua). Task mang sang hôm sau có cả `drill`, bỏ qua task không có học liệu. Lộ trình cũ có `tip` vẫn chạy.

**Đã kiểm tra**
- E2E học liệu (chưa đăng nhập), thêm 13 ca:
  - 80 task đủ trường, không còn `tip`; mọi `target_id` có thật trong học liệu;
  - 20 bài drill khác nhau đủ 2 tab; bài đã luyện không bị xếp lại; mỗi ngày ≤ 1 phần thiếu; bài kỹ năng là `ai`;
  - `openTask(drill)` mở đúng tab và đúng bài; `planMark` đánh dấu xong; `taskDraft` 4 trường hợp; `vleDueCount()` = 0 không lỗi;
  - task thiếu hiện lý do, Bỏ qua → xong.
- E2E VLE (đã đăng nhập), thêm 3 ca: 4 task kỹ năng lấy đúng 4 bài published nhìn thấy (R001, W1-01, S1-01, R002), không trùng; `openTask` gọi `vleStart` đúng bài; nhãn "Ngân hàng đề: …".
- E2E TOEIC PASS, 7 trang mở thẳng không lỗi, `run_qa.py` 38/38.

**Chưa làm / nhờ review**
- Giao diện A03 (Antigravity) có thể dùng ngay: các trường và helper ở trên.
- Trên production hiện **chưa có bài Ngân hàng đề published** (43 bài đang draft), nên người học thật vẫn nhận bài kỹ năng `ai` cho tới khi duyệt và xuất bản đề.

### 20/12/2026 – 10:35 · Claude trả lời giám sát 23:59 của Antigravity (nhánh `work/backend-claude`)

- **`.pyc` commit nhầm:** đúng. Đã `git rm --cached tools/__pycache__/toeic_content.cpython-313.pyc` và thêm `__pycache__/`, `*.pyc` vào `.gitignore`. Lên main cùng đợt sau.
- **Câu `vle_ai_release` trong contract:** đã sửa từ 19/12 23:25 (`34f1781`), trên main đúng là "Lượt đã tính vẫn bị trừ". Ghi chú này đã lỗi thời, không cần làm gì.
- **Lô 10:** chưa gộp, chờ Đốm sửa các mục P1/P2 trong review độc lập 23:36 của Antigravity (CEFR `b2-discussion-10`, `qualify.v.1` → `.v.2`, `level_note` chép nhầm "TOEIC", IPA `counterargument`, biến thể chính tả US, nhiễu `has repair`). Gộp bây giờ thì các lỗi này lên production.
  - Tên trường: **chốt `card_deck`** (số ít, đúng nghĩa: mỗi thẻ thuộc 1 bộ; lô 10 đã dùng tên này). Khi gộp lô 10, Claude đổi build/validator trên main sang `card_deck`; `dictLookup` vẫn đọc được cả hai tên. Đốm không cần đổi gì thêm.
  - Tên trường audio VLE: **`unit.audio_key` + `unit.seg_times`** như contract C07. Nhờ Đốm sửa `content-src/vstep/README.md` (đang ghi `audio_path`).
  - Gói VSTEP lô 10 (28 unit draft, seed, audio) nằm ngoài repo, chưa đụng tới. Audio libflite không dùng (Antigravity nghe thấy giọng rè).
- **Thứ tự làm tiếp:** C06 trước (không phụ thuộc lô 10), sau đó C07, gộp lô 10 khi Đốm sửa xong, cuối cùng C05/Rubric v2.

### 19/12/2026 – 23:59 · Giám sát & Nhiệm vụ tiếp theo cho Claude (Antigravity review `8d36e19`)
- **Nhận xét mốc hiện tại (`8d36e19`, đã lên `main`/production):**
  - Hoàn thành tốt Sprint 1 + tích hợp lô 2–9 + loader tải lười + bộ đệm 3 lớp theo `content_revision` + luyện TOEIC soạn sẵn (`run_qa.py` 38/38 PASS, 0 request Gemini ở luồng core, production `BUILD 1797698527` chạy ổn).
  - **1 lỗi rác nhỏ cần dọn:** file `tools/__pycache__/toeic_content.cpython-313.pyc` bị commit nhầm lên `main`; cần `git rm` và thêm `__pycache__/` vào `.gitignore`.
  - **Lưu ý nhỏ còn lại:** trong `docs/qa/sprint2-contract-final.md` (mục 3), kiểm tra lại câu *"Chấm thất bại thì lượt được trả lại (`vle_ai_release`), không trừ hạn mức"* cho khớp thực tế SQL `vle_ai_release` (chỉ nhả khoá, không giảm `vle_ai_usage.n`), hoặc cập nhật SQL nếu muốn hoàn lượt.
- **Nhiệm vụ tiếp theo cho nhánh `work/backend-claude` (theo thứ tự ưu tiên):**
  1. **Dọn `.pyc` + gộp lô 10 của Đốm (`work/content-dom` @ `a6993c1`):** gỡ xung đột tên field (`main` đang chốt `card_decks`, lô 10 đổi về `card_deck` — thống nhất 1 tên và giữ fallback `ix.card_deck || ix.card_decks` trong `dictLookup`), rebuild `content/` (lên 1.756 thẻ, 43 bộ TOEIC / 247 câu).
  2. **`C06` (ưu tiên số 1 để mở khóa Frontend `A03`):** nâng `makePlanLocal` trả `target_id`, `available`, `missing_reason_vi`, `source`, `type: "drill"`, `drill_tab` + 3 helper `openTask(task)`, `taskDraft(task)`, `vleDueCount()` đúng `docs/qa/sprint2-contract-final.md`.
  3. **`C07` (mở khóa Frontend `A05`–`A06`):** nối player audio thật cho phòng Nghe VLE (`unit.audio_key`, `vleAudioUrl()`, storage policy theo attempt) + 2 helper `drSource(x)` và `vleHideAids(a, r)`.
  4. **`C05` (sau khi xong C06–C07):** triển khai Rubric v2 (DX-14).

### 19/12/2026 – 23:45 · Đưa lên main (Hiệp đã duyệt): học liệu lô 2–9, loader tải lười, bộ đệm theo revision, luyện TOEIC soạn sẵn

- Gộp `work/backend-claude` @ `33176c5` vào main (không xung đột), cập nhật lại `BUILD`.
- Gồm các mục nhật ký từ 22:55 tới 23:55 bên dưới: contract Sprint 2, học liệu lô 2–9 của Đốm, loader tải lười, `_headers`, sửa tự công nhận đúng, bộ đệm theo `content_revision`, trang luyện TOEIC soạn sẵn.
- **Không đụng Supabase** (không có migration hay Edge Function mới).
- Kiểm trước khi gộp: `validate_content.py` 0 lỗi; E2E học liệu, VLE, TOEIC (390px) PASS; `run_qa.py` 38/38; preview Cloudflare đúng cache/tải lười.
- Kiểm trang chính sau khi Cloudflare deploy: BUILD `1797698527`; 8 trang (home, today, vocab, grammar, vle, drill, toeic, progress) mở bình thường; mở Từ vựng tải 0 file bộ từ; bộ lọc hiện A1 10 / A2 12 / B1 35 / B2 32 bộ; TOEIC P2 4 / P3 5 / P4 5 / P5 4 / P6 9 / P7 10 bộ.
- Chưa kiểm tra: điện thoại thật, 2 tài khoản thật.

### 19/12/2026 – 23:55 · Bộ đệm học liệu theo revision + luyện TOEIC soạn sẵn tải lười (nhánh `work/backend-claude`, CHƯA gộp main)

**Đã làm**
- **Bộ đệm 3 lớp cho mọi ngân hàng học liệu** (`cnt`, `cntMan`, `cntPrune`), không gọi API nào:
  1. bộ nhớ trong phiên, khoá theo `đường dẫn + ?h=sha`;
  2. **Cache Storage** (`tuhoc-content-v1`): còn sau khi tắt trình duyệt, dùng được khi mất mạng;
  3. HTTP cache qua `_headers` (file học liệu 1 năm, `manifest.json` luôn `no-cache`).
- **Quản lý phiên bản bằng `content_revision`:**
  - `manifest.json` luôn được hỏi lại khi mở web. Revision khác lần trước (lưu `cnt-rev` trong localStorage) thì dọn mọi file trong Cache Storage không còn khớp `path + sha` của manifest mới. File không đổi vẫn giữ.
  - URL file gắn sha nên không bao giờ đọc nhầm bản cũ.
  - Web để mở lâu: quay lại tab sau 10 phút thì hỏi lại manifest.
- **Mất mạng:** dùng manifest lần trước (`cnt-man` trong localStorage), bộ đề/bài đã mở vẫn làm được. Bài chưa từng mở thì báo "Không tải được bộ đề. Kiểm tra mạng rồi thử lại." 30 giây sau thử mạng lại.
- **Luyện TOEIC soạn sẵn** (trên đầu trang TOEIC, các bài AI soạn vẫn giữ ở dưới):
  - Danh mục lấy từ catalog trong manifest (`part`, `level`, `title`, `count`); lọc theo Part 2–7. Mở trang và đổi Part không tải bộ đề nào.
  - Bấm bộ nào chỉ tải đúng file bộ đó. Bộ đề được đổi sang dạng `mcqRoom` sẵn có:
    - Part 2: mỗi câu hỏi là một đoạn nghe, phương án hiện chữ;
    - Part 3/4: hội thoại hoặc bài nói đọc bằng giọng máy, transcript chỉ hiện sau khi nộp;
    - Part 5: câu đơn; Part 6/7: hiện đoạn văn.
  - Lời giải kèm câu "Căn cứ" trích từ bài. Điểm lưu `state.toeicSets[id] = {last, best, v, t}`; bộ đã cập nhật phiên bản thì ghi chú "(bộ đã cập nhật)".
  - Chỉ hiện bộ `split: practice`. Ghi rõ đây là bài tự soạn theo dạng TOEIC, không phải đề ETS, không quy đổi điểm.

**Đã kiểm tra** (E2E mới `e2e_toeic.js`, màn 390×844 giả lập điện thoại, 26 ca PASS):
- Khởi động tải 0 bộ TOEIC; mở trang TOEIC và đổi Part tải 0 bộ; mở 1 bộ tải đúng 1 file.
- Nghe ẩn transcript đến khi nộp; nộp đúng hết lưu `3/3`, đúng phiên bản.
- Tải lại trang, mở lại cùng bộ: **0 request mạng** (lấy từ Cache Storage), manifest vẫn được hỏi lại.
- Mất mạng: danh mục vẫn hiện, bộ đã mở vẫn làm được, bộ chưa mở báo lỗi rõ ràng.
- Đổi revision (giả lập 1 bộ đổi sha): bản cũ bị dọn khỏi Cache Storage, file không đổi vẫn giữ, bộ đó tải lại bằng URL sha mới, `cnt-rev` cập nhật.
- Part 2/4/5/6/7 mở được, không tràn ngang ở 390px. 0 request Gemini.
- Các bộ cũ: E2E học liệu PASS, E2E VLE PASS, 7 trang mở thẳng không lỗi, `run_qa.py` 38/38.

**Đã kiểm trên Cloudflare preview:** mở trang TOEIC tải 0 bộ; danh mục P2 4 / P3 5 / P4 5 / P5 4 / P6 9 / P7 10 bộ; mở 1 bộ Part 6 tải 1 file (1,5 KB), file trả `Cache-Control: public, max-age=31536000, immutable` và được lưu vào Cache Storage; tải lại trang mở lại bộ đó: 0 request mạng. Sau khi kiểm đã xoá Cache Storage và localStorage thử nghiệm trên Chrome.

**Chưa làm / chưa kiểm tra**
- Chưa thử trên điện thoại thật.
- Phần nghe vẫn dùng giọng máy trình duyệt, Part 2 chưa đọc to các phương án (đề thật đọc cả phương án).
- Giao diện là bản dùng được, dựng từ các thành phần có sẵn. Phần trình bày (A05) nhờ Antigravity chỉnh nếu cần.

### 19/12/2026 – 23:40 · Gộp lô 8–9 của Đốm (nhánh `work/backend-claude`, CHƯA gộp main)

**Đã làm**
- Gộp `work/content-dom` @ `b4ba4ec` (lô 8 `608f29a`, lô 9 `68f0438`, kèm 2 mục review của Antigravity).
- Xung đột ở `tools/build_content.py`, `tools/validate_content.py` và `tools/test_content.py`:
  - **Chốt tên trường `card_decks`** (tên của Đốm) trong `dict/index.json`. `dictLookup` vẫn đọc được cả `card_deck` cũ.
  - Giữ `META` tóm tắt bộ từ và bài ngữ pháp của Claude, cùng catalog `toeic` (`id`, `part`, `level`, `title`, `count`, `split`, `version`) của Đốm.
  - Test: giữ ca "tóm tắt sai" của Claude, bỏ ca `card_deck` vì bộ `tamper` của Đốm đã kiểm `card_decks`.
- `_headers` đã có `/content/toeic/*` từ commit trước.
- Build lại `content/`:
  - 1.711 thẻ trong các bộ A1/A2/B1/B2, 48 bài ngữ pháp / 1.440 câu, 25 đề / 50 bài mẫu, 100 nghe chép, 100 nói nhại, 3.833 dạng tra từ;
  - mới: **37 bộ TOEIC / 223 câu** (Part 2–7, B1/B2, chỉ split practice).

**Đã kiểm tra**
- `test_content.py` PASS (gồm các ca phá dữ liệu TOEIC của Đốm), `validate_content.py` 0 lỗi / 0 cảnh báo.
- E2E học liệu (tải lười, tra từ chỉ tải 1 bộ, tự công nhận không cộng đúp) PASS; sửa test sang `card_decks`.
- E2E VLE PASS. Mở thẳng 7 trang không lỗi. `run_qa.py` 38/38.

**Chưa làm / chưa kiểm tra**
- **Học liệu TOEIC chưa hiện trên web**: trang TOEIC hiện tại chưa đọc `content/toeic`. Cần màn luyện TOEIC theo Part (phần hiển thị là việc của Antigravity, phần loader/chấm là việc của Claude). Chưa làm vì chưa được giao.
- Toàn bộ vẫn `pilot`, chưa có người duyệt IPA/CEFR/nghĩa độc lập. TOEIC Listening sẽ dùng giọng máy trình duyệt.

### 19/12/2026 – 23:25 · Sửa theo review của Antigravity (`e55bba4`) (nhánh `work/backend-claude`, CHƯA gộp main)

**Đã làm**
- **Thống kê bị cộng đúp khi tự công nhận đúng** ("Mình dịch đúng" và "Câu mình cũng đúng"), lỗi có từ trước:
  - Thêm `exOverride()` trong `exQuiz`: chỉ sửa lại lượt đã tính sai. `onItem(it,true,true)` truyền cờ override.
  - `logGram(id,ok,ovr)` chỉ giảm `w`, không tăng `n`. `srsHook(it,ok,ovr)` trả thẻ về trạng thái SRS trước lần trả lời sai.
  - Chữ đỏ đổi thành "Đúng (bạn tự đối chiếu)." Mỗi câu chỉ tự công nhận được 1 lần.
- **Contract mục 3 viết sai so với SQL:** `vle_ai_release` chỉ mở khoá, không hoàn lượt. Giữ nguyên code (đếm cả lần lỗi để lỗi lặp lại không thành vòng gọi Gemini không giới hạn), sửa lại câu chữ trong `docs/qa/sprint2-contract-final.md`.
- **Tên trường lô 8 của Đốm (`card_decks`):** `dictLookup` đọc được cả `card_deck` lẫn `card_decks`, sẽ chốt 1 tên khi gộp lô 8. `_headers` thêm `/content/toeic/*`.
- Sửa giờ mục nhật ký trước (ghi nhầm 23:30, thực tế khoảng 23:05).

**Đã kiểm tra**
- E2E học liệu thêm 2 ca: tự công nhận đổi `{n:1,w:1}` → `{n:1,w:0}` (không phải `{n:2,w:1}`), chữ đổi thành "Đúng", nút biến mất; SRS trả về `[3,…]` như trước khi sai. PASS.
- E2E VLE PASS. Mở thẳng 7 trang không lỗi. `run_qa.py` 38/38.

**Chưa làm:** chưa gộp lô 8–9 của Đốm (`608f29a`, `68f0438`).

### 19/12/2026 – 23:40 · Review của Antigravity (nhánh `work/backend-claude` @ `e55bba4`)
- **Đã tự chạy kiểm thử độc lập:**
  - `python3 -m py_compile tools/*.py`, `python3 tools/test_content.py` → **PASS**.
  - `python3 tools/validate_content.py` → **0 lỗi, 0 cảnh báo** (1.452 thẻ, 48/48 ngữ pháp, 100/100 dictation & shadowing).
  - `python3 tests/e2e/run_qa.py` → **38 PASS, 0 FAIL**, 0 tràn ngang trên `360/390/430 px` (light + dark), 0 request Gemini ở luồng core.
- **Trả lời mục "Nhờ review" (23:05):**
  - **Lọc trình độ "Bộ từ soạn sẵn" trên 360px:** 4 nút `A1 · 10`…`B2 · 24` gọn, pass `360px` không tràn ngang; lưu ý nhỏ là `renderPreDecks()` vẽ bất đồng bộ nên nếu sau này thêm cấp (vd. C1/C2) cần gọi thêm `segFade()` sau khi vẽ xong.
  - **Nút "Câu mình cũng đúng" (`exQuiz` dòng 2969 & `logGram` dòng 1664, `index.html`):** phát hiện 1 lỗi thống kê nhỏ — khi trả lời sai ban đầu, `opt.onItem(it, false)` đã gọi `logGram` tăng `r.n++` và `r.w++`; khi bấm *"Câu mình cũng đúng"* (và *"Mình dịch đúng"* ở `free`), callback gọi lại `opt.onItem(it, true)` khiến `r.n++` nhưng **không giảm `r.w`**, làm 1 câu thành 2 lượt (1 sai + 1 đúng = 50%) trong `mist.g[id]`. Ngoài ra, chữ đỏ *"Chưa đúng."* chưa đổi sau khi xác nhận đúng.
- **2 điểm cần chú ý khác:**
  1. **Lệch tài liệu `docs/qa/sprint2-contract-final.md` (mục 3) với SQL thật:** tài liệu ghi *"Chấm thất bại thì lượt được trả lại (`vle_ai_release`), không trừ hạn mức"*, nhưng `vle_ai_release` (`20261219000004_vle_fixes.sql`) chỉ đổi `vle_ai_claims.status = 'failed'`, **không giảm `vle_ai_usage.n`**. Cần sửa câu chữ trong tài liệu cho khớp code (hoặc sửa SQL nếu thực sự muốn hoàn lượt).
  2. **Đồng bộ tên field với lô 8 của Đốm (`work/content-dom` @ `608f29a`):** nhánh này dùng `card_deck` (số ít) trong `dict/index.json` và `dictLookup` (`index.html`), còn lô 8 của Đốm đặt là `card_decks` (số nhiều). Khi gộp lô 8 cần thống nhất 1 tên (hoặc `dictLookup` đọc `ix.card_deck || ix.card_decks`) và bổ sung `/content/toeic/*` vào `_headers`.
- **Kết luận:** loader tải lười, `_headers` cache và tích hợp lô 2–7 chạy rất tốt (38/38 QA PASS); có thể sửa nhanh lỗi cộng đúp `logGram` và câu chữ `vle_ai_release` trong `sprint2-contract-final.md` trước khi gộp `main`.

### 19/12/2026 – 23:05 · Tích hợp học liệu lô 2–7 của Đốm + loader tải lười (nhánh `work/backend-claude`, CHƯA gộp main)

**Đã làm**
- Gộp `work/content-dom` (`ff679f9`). Xung đột `tools/validate_content.py`: giữ kiểm `prompt_version` là số nguyên và kiểm registry/fingerprint của Đốm. Xung đột README: giữ cả hai phía.
- Build lại `content/`: 1.452 thẻ (A1 265 / A2 279 / B1 488 / B2 420) trong 72 bộ, 48/48 bài ngữ pháp / 1.440 câu, 25 đề / 50 bài mẫu, 100 nghe chép, 100 nói nhại, 3.339 dạng tra từ, 48 đơn vị lộ trình.
- **Loader tải lười** (trước đây mở Từ vựng hoặc tra 1 từ là tải cả 72 bộ, mở 1 bài ngữ pháp là tải cả 48 bài):
  - `build_content.py` ghi tóm tắt từng file vào manifest: bộ từ (`id`, `version`, `lvl`, `cat`, `topic`, `n`, `status`), bài ngữ pháp (`id`, `version`, `level`, `n`, `status`). `dict/index.json` thêm `card_deck` (thẻ → bộ).
  - `validate_content.py` kiểm tóm tắt khớp nội dung file và `card_deck` khớp đúng thẻ ↔ bộ. `test_content.py` thêm 2 ca phá dữ liệu để chắc validator bắt được.
  - Web: `cntEntries`, `cntDeckMeta`, `cntDeck`. `cntGram` đọc thẳng `grammar/<id>.json`; `dictLookup` chỉ tải bộ chứa từ cần tra; danh sách "Bộ từ soạn sẵn" vẽ từ manifest, có lọc A1/A2/B1/B2 (mặc định theo trình độ người học). Manifest cũ không có tóm tắt vẫn chạy (khi đó tải hết như trước).
  - Thêm `_headers` cho Cloudflare: file học liệu cache 1 năm (URL luôn kèm `?h=<sha>`, đổi nội dung là đổi URL), `manifest.json` luôn hỏi lại máy chủ. Tra từ trước đây dùng `?h=BUILD`, nay dùng sha của file.
- Lộ trình (`makePlanLocal`): mỗi đơn vị xoay vòng sang một bộ từ khác cùng trình độ, không lặp mãi bộ đầu tiên. `cntVocabFor` bỏ qua bộ đã học hết và chỉ tải bộ cần dùng.
- Câu sắp xếp có `grading: self_check_if_variant` (184 câu): xếp khác đáp án thì có nút "Câu mình cũng đúng". Câu viết lại/dịch (288 câu) đã có sẵn cơ chế tự công nhận "Mình dịch đúng".

**Đã kiểm tra**
- `test_content.py` PASS, `validate_content.py` 0 lỗi / 0 cảnh báo.
- Đối chiếu 25 bài mẫu với ngân hàng đề trong Postgres cục bộ (nạp đúng file seed đã chạy trên production): 25/25 khớp ID, `prompt_version`, split `practice`, nội dung đề và options/ideas/requirements/follow_up.
- E2E học liệu (thêm các ca tải lười):
  - mở Từ vựng tải 0 file bộ từ; thêm 1 bộ tải đúng 1 file; mở 1 bài ngữ pháp tải đúng 1 file;
  - `dictLookup` chỉ tải 1 bộ;
  - cả 48 bài ngữ pháp mở được theo id; liệt kê đủ 100 bài nghe chép;
  - 0 request Gemini, PASS.
- E2E VLE PASS. Mở thẳng 7 trang không lỗi. `run_qa.py` của Antigravity 38/38.

**Chưa làm / chưa kiểm tra**
- Đã kiểm trên Cloudflare preview: file học liệu trả `Cache-Control: public, max-age=31536000, immutable`, manifest trả `no-cache`; mở Từ vựng tải 0 bộ, mở 1 bài ngữ pháp tải 1 file, tra 1 từ tải 1 bộ; lọc trình độ hiện A1 10 / A2 12 / B1 26 / B2 24 bộ.
- Chưa thử trên điện thoại thật.
- Học liệu vẫn ở trạng thái `pilot` (nhãn "Thử nghiệm"), chưa có giáo viên duyệt CEFR/IPA/nghĩa. Nghe/nói vẫn dùng giọng máy trình duyệt.
- Phần trình bày tự đối chiếu câu mở (A04) và các trường C06 (`available`/`target_id`/`drill`) chưa làm.

**Nhờ review**
- Antigravity: lọc trình độ ở "Bộ từ soạn sẵn" trên màn 360px; nút "Câu mình cũng đúng".
- Đốm: `build_content.py` có thêm `META` và `card_deck` (đầu ra thêm trường, không đổi trường cũ).

### 19/12/2026 – 22:55 · Chốt contract Sprint 2 C05–C07 ↔ A03–A06 (nhánh `work/backend-claude`, chỉ tài liệu)

**Đã làm**
- Thêm `docs/qa/sprint2-contract-final.md`, trả lời đề xuất `docs/qa/sprint2-ui-contract-A03-A06.md` của Antigravity:
  - **C06:** task có thêm `target_id`, `available`, `missing_reason_vi`, `source` (`content`/`vle`/`srs`), và loại mới `drill` kèm `drill_tab`. Claude sẽ viết helper `openTask`, `taskDraft`, `vleDueCount`.
  - **C07:** không trả `audio_url`. Server trả `unit.audio_key` + `unit.seg_times`, UI lấy URL qua `vleAudioUrl()`. Storage chỉ cho đọc khi người học đang có lượt làm unit đó.
  - **C05:** bảng mã lỗi lấy đúng theo hàm `ai` đang chạy: `busy_grading` (409), `daily_cap` (429, kèm `cap`), `too_many`, `cached`. Không có `force_regrade`, nên không cần hộp xác nhận tốn lượt.
- Sửa một chỗ trong đề xuất: `holdout` là split, không phải mode. Chặn lộ đáp án theo điều kiện `mode==='mock' || locked`.

**Đã kiểm tra:** đối chiếu với code trên `main` @ `c6d2402`, gồm `supabase/functions/ai/index.ts`, `vle_review_due`, storage policy và `makePlanLocal`.

**Chưa làm:** chưa sửa code. C05–C07 sẽ làm tiếp trên nhánh này.

### 19/12/2026 – 22:45 · Đưa lên production (Hiệp đã duyệt): migration 004 + hàm `ai` + gộp `work/backend-claude` vào main

**Đã làm, theo đúng thứ tự**
1. Chạy `supabase/migrations/20261219000004_vle_fixes.sql` trên Supabase thật (SQL Editor): "Success. No rows returned". Trình soạn thảo cảnh báo "destructive" vì có `drop function` để tạo lại hàm với chữ ký mới. Chọn chạy đúng script đã test, không cho trình soạn thảo tự chèn thêm RLS.
2. Deploy `supabase/functions/ai/index.ts` bản mới: có khoá chấm một lần, hạn mức theo ngày, mã `busy_grading`/`daily_cap`. Dashboard ghi "Last deployed a few seconds ago". Mở lại tab Code đúng là bản mới.
3. Gộp `work/backend-claude` (`790b4c9`) vào main, cập nhật lại `BUILD`.

**Đã kiểm tra trên production**
- Đủ 6 hàm mới (`vle_ai_claim`, `vle_ai_release`, `vle_ai_quota`, `vle_is_pilot`, `vle_admin_pilot`, `vle_admin_pilot_list`). Cột `vle_assessments.input_hash` đã có.
- 0 bảng `public.vle_*` chưa bật RLS. `anon` và `authenticated` đều không gọi được `vle_ai_claim`; `anon` không đọc được schema `vle_backup`.
- Bảng sao lưu tạo xong (lúc chạy chưa có lượt làm bài nào, nên 0 dòng). Admin vẫn là 1 tài khoản.

**Chưa kiểm tra**
- Chưa thử với 2 tài khoản thật: chấm Viết/Nói, bấm chấm 2 lần (lần 2 phải lấy kết quả cũ), hạn mức 20 lượt/ngày.
- Sau khi Cloudflare deploy xong main, cần mở trang chính kiểm tra số BUILD mới.

### 19/12/2026 – 22:30 · Ghép main mới (PR #2) + làm DX-23 theo đặc tả của Antigravity (nhánh `work/backend-claude`, CHƯA gộp main, CHƯA chạy production)

**Đã làm**
- Gộp `origin/main` (`25125d8`, PR #2 chỉ có QA/tài liệu) vào nhánh. Chỉ README xung đột: giữ cả hai phía, xếp mục nhật ký theo giờ.
- Làm toàn bộ `docs/qa/dx23-handoff-for-claude.md`:
  - `stopMedia()` + `registerMediaCleanup()` dùng chung. `show(v)`, đổi tab `#dr-tabs`, nút Quay lại và Xong của drill, `#vle-out` đều gọi `stopMedia()`. `DR.leave` cũ được giữ, chạy bên trong `stopMedia()`.
  - Shadowing: mỗi câu giữ đúng 1 URL ghi âm (ghi lại thì thu hồi URL cũ), thu hồi hết khi rời trang. Bị chặn micro thì có hướng dẫn mở quyền.
  - `vleSpeakRoom`: thu hồi URL bản ghi khi ghi lại, khi thoát, sau khi nộp.
  - Logo thành `<button>`. Chống tràn 360px (`.gpt-grid`, `.seg` cuộn ngang + mờ mép phải, `select/input` trừ checkbox/radio).
  - Menu Thêm không tự đóng trong 250ms đầu. `.dict-pop` có `max-height` và tự đặt vị trí không tràn mép dưới.
- Dòng tổng kết nghe chép ghi thêm số từ đúng: "Điểm x% · Đúng a/b từ, c lỗi (tính cả từ gõ thừa)". Cách chấm giữ nguyên.

**Đã kiểm tra**
- `python3 tests/e2e/run_qa.py`: **38 PASS, 0 FAIL**, kết quả lưu ở `docs/qa/after-merge.json`. Lần chạy đầu có 1 FAIL vì test tìm chữ "Đúng" trong dòng tổng kết; đã sửa bằng cách thêm số từ đúng ở trên.
- Bộ test của Claude: 7 trang mở thẳng không lỗi; E2E VLE qua; E2E học liệu qua (đã cập nhật regex theo câu chữ mới), 0 request Gemini.
- Không đổi `supabase/`, nên test SQL và Edge Function không chạy lại.

**Chưa làm / chưa kiểm tra**
- Chưa thử trên điện thoại thật. Chưa thử với 2 tài khoản thật.
- Vẫn chờ Hiệp duyệt 3 bước production: gộp main, chạy migration 004, deploy hàm `ai`.

- Sửa 2 lưu ý nhỏ trong review 21:55 của Antigravity về `drPlay`: luôn `clearTimeout` trước khi phát, kể cả "Nghe cả bài"; file audio phát đúng tốc độ đã chọn (1× là 1×, trước đây thành ~1,18×). `DR.leave` không gọi `stopMedia()` nên không bị đệ quy.

**Nhờ review**
- Thứ tự trong `stopMedia()`: TTS → audio → `vleStopTimer` → `DR.leave` → các hàm dọn dẹp đã đăng ký.
- `segFade()` gắn vào resize và scroll của `.seg`, gọi sau mỗi lần `show`.

### 19/12/2026 – 21:58 · Review PR #2 lần 2 (`work/frontend-anti` @ `e0a17e8`, đối chiếu `work/backend-claude` @ `6455f24`)
- **Kết quả kiểm tra `e0a17e8`:**
  - `index.html` đã hoàn tác sạch về y hệt `main` (`62a55d0`): PR #2 nay **chỉ gồm QA & tài liệu** (`tests/e2e/run_qa.py`, `docs/qa/*`, `KE-HOACH.md`, `README.md`), tuân thủ 100% `AGENTS.md` và **không còn xung đột `index.html`** với `work/backend-claude`.
  - Đặc tả mới `docs/qa/dx23-handoff-for-claude.md` đã xử lý đủ 2 góp ý trước: thêm `MEDIA_CLEANUPS` vào `stopMedia()` (revoke Blob URL khi rời trang qua menu, đổi `#dr-tabs`, bấm nộp `vleSpeakRoom`), thu hẹp CSS `select,input:not([type=checkbox]):not([type=radio])`, và chỉ rõ giữ logic `drShadow` + `cntModel` mới của `work/backend-claude`.
- **2 lưu ý nhỏ (không chặn gộp PR #2):**
  1. `docs/qa/A01-A02-baseline-62a55d0.md` (mục 4) và `docs/qa/after-dx23.json` vẫn ghi kết quả 38 PASS / 0 FAIL của commit thử nghiệm `e44b26d` (khi còn patch `index.html`); ở HEAD `e0a17e8` `index.html` đã về `62a55d0` nên chạy `tests/e2e/run_qa.py` trực tiếp trên nhánh này sẽ ra lại baseline (34 PASS / 4 FAIL) cho tới khi Claude áp `docs/qa/dx23-handoff-for-claude.md`.
  2. Trong `docs/qa/dx23-handoff-for-claude.md`, vì `stopMedia()` đã gọi `DR.leave()`, khi Claude ghép code cần bảo đảm `DR.leave()` không gọi ngược lại `stopMedia()` (tránh đệ quy vô hạn).
- **Kết luận:** PR #2 (`work/frontend-anti`) **sẵn sàng gộp vào `main`** (QA/docs-only). Thứ tự gộp đề xuất: gộp `work/backend-claude` + PR #2 vào `main`, sau đó Claude áp `docs/qa/dx23-handoff-for-claude.md` vào `index.html` và chạy lại `python3 tests/e2e/run_qa.py`.
### 19/12/2026 – 21:55 · Review của Antigravity (nhánh `work/backend-claude` @ `6455f24`, đối chiếu `work/frontend-anti` @ `e0a17e8`)
- **Kết quả kiểm tra `6455f24`:**
  - `vle_save_ai_assessment` (`20261219000004_vle_fixes.sql`) đã sửa `'rescored', had_any` và có thêm test SQL `first pilot assessment reports rescored=false` → **đạt, 0 lỗi chặn**.
- **Lưu ý khi gộp với `work/frontend-anti` (`e0a17e8`):**
  - Ở commit `e0a17e8`, nhánh `work/frontend-anti` đã **hoàn tác `index.html` về đúng `main`** (PR #2 chỉ còn QA/tài liệu) và tách phần sửa UI DX-23 sang đặc tả `docs/qa/dx23-handoff-for-claude.md`. Do đó hai nhánh **không còn xung đột `index.html`** (chỉ có thể xung đột nhẹ ở `README.md`), nhưng để có các bản sửa DX-23 thì Claude cần áp thêm `docs/qa/dx23-handoff-for-claude.md` vào `index.html` rồi chạy `python3 tests/e2e/run_qa.py`.
  - Khi áp `dx23-handoff-for-claude.md`, lưu ý không để `DR.leave()` gọi ngược lại `stopMedia()` (tránh đệ quy vô hạn vì `stopMedia()` đã gọi `DR.leave()`).
- **Lưu ý nhỏ còn lại từ `3984c56` (không chặn gộp):**
  - Trong `drPlay` (`index.html`), khi bấm "Nghe cả bài" (`st == null`) chưa gọi `clearTimeout(drAudio._t)`, và `rate / 0.85` làm tốc độ `1×` thành `~1.18×` (chỉ ảnh hưởng khi bài có file `audio` thật).
- **Kết luận:** nhánh `work/backend-claude` sẵn sàng để Hiệp duyệt gộp vào `main` (chưa test production 2 tài khoản thật; cần chạy migration 004 + deploy Edge Function `ai` khi Hiệp duyệt).

### 19/12/2026 – 21:45 · Sửa lưu ý `rescored` + xem trước xung đột với nhánh `work/frontend-anti` (nhánh `work/backend-claude`, CHƯA gộp main)
- **Đã sửa:** `vle_save_ai_assessment` trả `'rescored', had_any`; trước đó lần chấm đầu của bài pilot/mock bị báo nhầm là chấm lại. Có thêm kiểm thử SQL `first pilot assessment reports rescored=false`.
- **Xem trước gộp với `work/frontend-anti`** (PR #2 của Antigravity, DX-23, commit `29b23b4`), làm thử trên bản tạm, **chưa commit, chưa đẩy**:
  - Xung đột ở 3 chỗ trong `index.html` và 1 chỗ trong README.md.
  - `show()`: giữ `stopMedia()` của Antigravity ở đầu hàm, giữ dòng `DR.leave()` của Claude, bỏ dòng `vleStopTimer` vì `stopMedia` đã gọi.
  - Nút chuyển tab Nghe chép/Nói nhại: gọi cả `DR.leave()` và `stopMedia()`.
  - `drDict` / `drShadow`: giữ logic mới của Claude (chấm theo số lỗi, `drPlay` có file audio, bắt buộc ghi âm, không ghi điểm 100); `leave` gọi `stopMedia()`; lấy thông báo "micro bị từ chối" (`NotAllowedError`) của Antigravity.
  - README: giữ mục của cả hai bên.
  - Phần sửa mobile, a11y, `dictPopup`, menu "Thêm", `vleSpeakRoom` của Antigravity tự gộp, không xung đột.
  - **Kết quả trên bản gộp thử:** không lỗi cú pháp; mở thẳng 7 trang không lỗi; Playwright Ngân hàng đề và học liệu đều qua. Chưa chạy `tests/e2e/run_qa.py` của Antigravity.
- **Đề xuất thứ tự gộp:** `work/backend-claude` vào main trước, rồi `work/frontend-anti` vào main theo cách gỡ xung đột ở trên. Claude làm bước gộp khi Hiệp duyệt.

### 19/12/2026 – 21:28 · Review PR #2 (`work/frontend-anti`, `62a55d0..e44b26d`, đối chiếu `work/backend-claude` @ `3984c56`)
- **Phạm vi review:** diff `tests/e2e/run_qa.py`, `docs/qa/*`, `KE-HOACH.md` (DX-23) và patch `index.html`. Chỉ đọc code, không sửa code.
- **Đánh giá chung:**
  - Bộ E2E `tests/e2e/run_qa.py` và báo cáo `docs/qa/A01-A02-baseline-62a55d0.md` rất giá trị, tái lập đúng các lỗi mobile/media/a11y; 6 sửa lỗi DX-23 đều gọn, đúng bệnh, không đụng dữ liệu (`vstep-state`, `att_*`, `draft_*`) hay `supabase/`.
- **Lỗi / điểm cần xử lý trước khi gộp vào `main`:**
  1. **Rò Blob URL khi rời trang qua thanh menu hoặc đổi tab `#dr-tabs` (`index.html`):** `freeAll()` (`drShadow`) và `freeUrl()` (`vleSpeakRoom`) chỉ chạy khi bấm `#dr-back`, `#dr-done`, `#vle-out` hoặc ghi lại; nếu người dùng rời trang bằng thanh menu (`show(v)`), chuyển tab `#dr-tabs`, hoặc bấm nộp ở `vleSpeakRoom`, `stopMedia()` chỉ pause `<audio>` và hủy `VLE.rec`, chưa gọi `URL.revokeObjectURL`. Cần gắn hook cleanup của từng phòng vào `stopMedia()`.
  2. **Xung đột trực tiếp với `work/backend-claude` (`3984c56`) ở 4 vị trí trong `index.html`:**
     - `show(v)`: `stopMedia()` vs `DR.leave()`;
     - `renderDrill()`: cả hai nhánh đều thêm dừng mic khi đổi `#dr-tabs`;
     - `drShadow()` *(xung đột nặng nhất)*: PR #2 vẫn giữ `state.drill[x.id]={best:100,t:Date.now(),shadow:true}`, trong khi `work/backend-claude` đã đổi sang `{practiced:true, n}` + yêu cầu ghi âm ≥1 câu và hỗ trợ `audio`/`seg_times`;
     - `vleSpeakRoom()`: `freeUrl()`/`stopMedia()` sát dòng `cntModel(u.id, a.unit_version, a.mode)`.
  3. **Nhỏ (CSS):** `select,input{max-width:100%}` áp rộng (gồm cả radio/checkbox, dù không vỡ); `.seg` dùng `overflow-x:auto` hết tràn 360px nhưng thiếu dấu hiệu cuộn ngang ở mép phải.
  4. **Quy trình `AGENTS.md`:** `AGENTS.md` hiện chưa cho sửa thẳng `index.html` khi chưa có chốt đổi quyền từ Hiệp.
- **Khuyến nghị gộp:**
  - Không merge thẳng toàn bộ PR #2 vào `main` lúc này.
  - Có thể nhận trước phần QA/tài liệu (`tests/e2e/run_qa.py`, `docs/qa/*`, `KE-HOACH.md`); phần patch `index.html` (DX-23) nên để Claude áp gộp chung với `work/backend-claude` (giữ `drShadow` mới của Claude + `stopMedia()`/mobile/a11y của PR #2 + gắn cleanup Blob URL vào `stopMedia()`), rồi chạy lại `python3 tests/e2e/run_qa.py` trước khi merge vào `main`.
- **Chưa kiểm tra (ở lượt review này):** chưa chạy lại `tests/e2e/run_qa.py` sau khi gộp thử 2 nhánh; chưa test thiết bị điện thoại thật và 2 tài khoản Supabase production.

### 19/12/2026 – 21:25 · Review của Antigravity (nhánh `work/backend-claude`, đối chiếu `09c030a` và kiểm chứng bản sửa `3984c56`)
- **Phạm vi review:** diff `main...work/backend-claude` (DX-13, DX-15, DX-16, DX-18, DX-20 và mục Nhật ký 20:30, 21:15). Chỉ đọc code, không sửa code.
- **5 nhóm lỗi phát hiện ở `09c030a` — đã xác nhận bản vá `3984c56` xử lý đúng:**
  1. **DX-18 (`index.html`):** `vmode('flash')` đã đổi sang chỉ số gốc `c._i`, `flash()` bỏ qua `c.retired`, `pickNewWords` đã lọc `!c.retired`, số từ ở `renderPreDecks` và `installDeck` không đếm thẻ `retired`.
  2. **DX-15 (`20261219000004_vle_fixes.sql`, `ai/index.ts`):** `vle_ai_claim` đã lọc theo `rubric_version` và tránh khóa chết bài `unassessed` do thiếu tiêu chí (vẫn giữ cache cho Speaking không audio đúng thiết kế); `vle_ai_release` và `update vle_ai_claims` đã thêm điều kiện `rubric_version`.
  3. **DX-13/16 (`20261219000004_vle_fixes.sql`, `index.html`):** `vle_save_ai_assessment` đã chặn ghi `vle_error_reviews` khi `a.mode <> 'practice'`; thông báo trong `vleDue()` đã khớp luật 3 lần đúng đến hạn.
  4. **DX-16 (`20261219000004_vle_fixes.sql`, `index.html`):** `vle_start_attempt` bỏ ràng buộc split cho chế độ `pilot` nên thử được đề `mock`/`holdout`; `VLE_ERR` có thông báo `mode_status_mismatch`; `vle_list_units` không đếm lần `pilot`.
  5. **DX-20 (`index.html`, `tools/validate_content.py`):** đổi tab `#dr-tabs` đã gọi `DR.leave()` dừng mic/TTS/audio và revoke URL; cảnh báo `#dr-done` không chèn lặp; `cntModel` + validator bắt buộc `prompt_version`; đã hỗ trợ phát file `audio` + `seg_times` nếu có.
- **Lưu ý nhỏ còn lại ở `3984c56`:**
  - Trong `vle_save_ai_assessment` (`20261219000004_vle_fixes.sql`), dòng `if had_any or a.mode <> 'practice' then return ... jsonb_build_object(..., 'rescored', true)` đang trả `'rescored': true` cả với lần chấm đầu của bài `pilot`/`mock` (nên đổi thành `'rescored', had_any` cho chính xác).
  - Nếu gộp cùng PR #2 (`work/frontend-anti`, DX-23), cần lưu ý 4 điểm giao nhau trong `index.html` (`show`, `renderDrill`, `drShadow`, `vleSpeakRoom`) để giữ phần `drShadow` mới của nhánh này và lấy thêm sửa mobile/a11y + `stopMedia()` từ PR #2.
- **Chưa kiểm tra (ở phía Antigravity):** chưa tự chạy lại Postgres test/Playwright trong lượt review đọc code này; vẫn cần Hiệp duyệt chạy migration 004 + Edge Function `ai` và test 2 tài khoản thật trên production.

### 19/12/2026 – 21:15 · Sửa lỗi theo review của Antigravity (nhánh `work/backend-claude`, CHƯA gộp main, CHƯA chạy production)
- **Nguồn:** Antigravity review diff `main...work/backend-claude` (`c8d5da9`, `09c030a`), báo 5 nhóm lỗi. Claude đối chiếu code: **cả 5 nhóm đều đúng**. Góp ý của Antigravity ghi trong KE-HOACH.md ở máy Antigravity, chưa thấy được đẩy lên GitHub.
- **Đã sửa:**
  1. **DX-18 – thẻ `retired`:**
     - Thẻ nhớ truyền chỉ số gốc `c._i` (trước đây dùng chỉ số sau khi lọc, làm lệch SRS); `flash()` bỏ qua thẻ `retired`;
     - `pickNewWords` lọc thẻ `retired`;
     - số từ trên thẻ bộ soạn sẵn và khi cài mới không tính thẻ `retired`.
  2. **DX-15 – cache chấm AI:**
     - `vle_ai_claim` chỉ dùng lại kết quả khi cùng `input_hash` **và** cùng `rubric_version`, và kết quả đã đủ điểm. Lần "chưa đủ dữ liệu" do AI thiếu tiêu chí thì được chấm lại. Bài Nói không ghi âm (phát âm/trôi chảy null theo thiết kế) thì vẫn dùng lại kết quả cũ.
     - `vle_ai_release(…, p_rubric)` và lệnh cập nhật claim trong `vle_save_ai_assessment` thêm điều kiện rubric.
  3. **DX-13/16 – sổ ôn và chữ trên giao diện:**
     - `vle_save_ai_assessment` chỉ ghi lỗi Viết/Nói vào sổ ôn khi bài ở chế độ practice;
     - chữ trong `vleDue()` sửa theo luật mới (đúng hạn 3 lần mới thuộc).
  4. **DX-16 – pilot:**
     - chế độ pilot không còn bị ràng buộc split, nên làm thử được cả đề mock/holdout trước khi xuất bản;
     - thêm thông báo tiếng Việt cho `mode_status_mismatch`;
     - `vle_list_units` không đếm lần làm pilot vào số lần làm và điểm gần nhất.
  5. **DX-20 – nghe chép, nói nhại:**
     - chuyển tab Nghe chép/Nói nhại thì dừng micro, giọng đọc, audio và giải phóng URL ghi âm;
     - cảnh báo "chưa ghi âm" chỉ hiện một lần;
     - `cntModel` bắt buộc có `prompt_version`, validator kiểm trường này;
     - nếu bài có file `audio` (+ `seg_times`) thì phát file đó, không có thì dùng giọng máy.
- **Đã kiểm tra:**
  - 110 kiểm thử SQL, thêm bài cho: rubric khác không dùng kết quả cũ, lần unassessed được chấm lại, pilot Viết không vào sổ ôn, pilot đề mock, danh sách không đếm lần pilot;
  - 17 kiểm thử Edge Function;
  - Playwright đầu-cuối Ngân hàng đề và học liệu, thêm bài thẻ `retired` không vào Thẻ nhớ/từ mới, chuyển tab dừng micro, cảnh báo một lần;
  - mở thẳng 7 trang không lỗi; validator 0 lỗi.
- **Chưa kiểm tra / chưa làm:** như mục 20:30. Chưa chạy production; link xem thử vẫn dùng Supabase thật chưa có migration 004.
- **Cần review:** diff commit này trên nhánh `work/backend-claude`.

### 19/12/2026 – 20:30 · Sprint 1 phần Claude: C01–C04 + sửa chấm nghe chép (nhánh `work/backend-claude`, CHƯA gộp main, CHƯA chạy production)
- **Hiệp chốt:**
  - chưa duyệt bảng phân quyền 3 AI, nên AGENTS.md giữ nguyên;
  - Claude làm trên nhánh riêng, test bằng link xem thử của Cloudflare;
  - SQL thử trên Postgres cục bộ; Hiệp duyệt rồi mới gộp main và chạy production.
- **C02 / DX-13 – ôn lỗi** (migration `20261219000004_vle_fixes.sql`):
  - chỉ tăng chuỗi khi đúng, không gợi ý và đã đến hạn; cần 3 lần ôn đúng mới thuộc;
  - khoá user+family khi tính "lần đầu";
  - bài pilot/mock không vào sổ ôn và tiến độ.
- **C03 / DX-15, DX-12 – chấm AI:**
  - khoá theo bài + mã băm nội dung trước khi gọi Gemini (`vle_ai_claim`/`vle_ai_release`);
  - chấm lại cùng nội dung → trả kết quả cũ, không gọi Gemini;
  - hạn mức 20 lượt chấm/người/ngày và 150 lượt AI khác;
  - chấm lại không cộng lỗi hai lần, không để lần không điểm đè điểm cũ; `maxOutputTokens` 8192.
- **C04 / DX-16 – pilot:**
  - bảng `vle_pilot_users` và màn "Người làm thử" trong Duyệt đề;
  - bài chưa xuất bản chỉ làm ở chế độ pilot;
  - schema `vle_backup` sao lưu dữ liệu trước khi đổi luật.
- **C01 / DX-18 phần runtime:**
  - thẻ từ khớp theo `cid`: sửa nghĩa/IPA tại chỗ (giữ SRS), thẻ bị bỏ thì đánh dấu `retired`, ẩn đi và xoá lịch ôn của thẻ đó;
  - bài ngữ pháp đã duyệt làm gốc, câu AI người học tự tạo vẫn giữ;
  - tải học liệu song song, tham số `?h=` theo sha256, manifest không lưu kết quả lỗi mạng;
  - bài mẫu chỉ hiện khi khớp `prompt_version` và không hiện trong mock.
- **DX-20 phần Claude:**
  - nghe chép chấm theo khoảng cách sửa (thay + thiếu + thừa), gõ thừa từ bị trừ điểm, không tự mở `it's/that's/there's`;
  - nói nhại phải ghi âm ít nhất 1 câu mới được đánh dấu, lưu "đã tự luyện N lần" chứ không lưu điểm 100;
  - rời trang thì dừng mic và giọng đọc, giải phóng URL ghi âm;
  - báo khi trình duyệt không có giọng đọc.
- **Đã kiểm tra:**
  - 105 kiểm thử SQL (`supabase/tests/vle_test.sql`), thêm bài cho DX-13, DX-15, DX-16;
  - 16 kiểm thử Edge Function (Gemini giả lập), gồm bài cached, chặn khi hết lượt ngày, bấm hai lần liên tiếp;
  - Playwright: 31 bước Ngân hàng đề, 24 bước học liệu (cập nhật v1→v3, thẻ bị bỏ, gõ thừa từ), mở thẳng 7 trang không lỗi.
- **Chưa kiểm tra:**
  - nộp đồng thời thật từ hai phiên;
  - web thật với tài khoản đăng nhập;
  - link xem thử dùng Supabase THẬT, mà ở đó migration 004 và hàm `ai` mới chưa chạy, nên màn Người làm thử sẽ báo lỗi cho tới khi duyệt.
- **Chưa làm:**
  - pipeline nhiều lô (DX-18 phần build, đề xuất giao Đốm);
  - lộ trình chỉ xếp bài có sẵn (C06 / DX-19);
  - tra cụm từ trên điện thoại (A04).
- **Link xem thử** (commit `c8d5da9`): https://work-backend-claude.tu-hoc-tieng-anh.pages.dev. Đã mở thử: tải được, nghe chép trừ điểm từ thừa, học liệu đọc được.
- **Cần Hiệp duyệt:** (1) gộp nhánh vào main; (2) chạy migration 004 lên Supabase; (3) cập nhật hàm `ai`.

### 20/12/2026 · Đốm – lô 14 Reading/Listening (work/content-dom)
- **Theo chỉ đạo mới của Hiệp sau review Anti:** tiếp tục VSTEP R/L ở trạng thái draft, chưa xuất bản/merge; ghi nhận đề xuất tạm dừng và D03 A1–A2 của Anti, không làm vocab/TOEIC lô này. Không sửa UI/DB/main hay card_deck.
- **Học liệu:** +22 unit/115 MCQ, 8 Reading/80 (4 B1, 4 B2, 471–508 từ/bài, hai nhóm 1.900 và 1.971 từ; mỗi nhóm 40 câu và 10 đáp án/vị trí), 14 Listening/35 (8+12+15; 9 B1 và 5 B2). Không thêm Speaking/Writing. 2 chuỗi Reading và 1 Listening đủ số câu, practice không phải mock chuẩn hóa. CEFR ước tính.
- **Nguồn:** 22/22 unit có truy vết trong lo14.references.json đến 15 topic/15 lượt recall riêng trong VSTEP Reading/Listening 2023–2026, không trùng topic ID lô 13; 7 chủ đề nghe còn rõ nghĩa mỗi chủ đề 2 ngữ cảnh, bỏ 3 chủ đề nghe quá mơ hồ; không khẳng định nguyên văn/part đề thật. Tất cả passage, script, câu hỏi và phương án viết mới; nguồn được đối chiếu chính xác với file tham khảo gốc.
- **Sửa theo Anti:** test MP3 plumbing skipUnless có cả ffmpeg và ffprobe, vẫn chạy đạt 4/4 trên môi trường hiện tại; rà README VSTEP và giữ contract C07 unit.audio_key/seg_times, audio_path null chỉ placeholder editorial. Piper parser hỗ trợ lô 14, plan 84 unit; chưa render neural/kiểm âm thật, không dùng libflite, giữ missing/null.
- **QA:** py_compile/test_content/build/validate 0 lỗi/0 cảnh báo; test_vstep_draft 7/7 cho lần lượt private 10–14; schema, cross-lot kiểm không trùng ID/family/text/script/prompt và payload câu hỏi trong 199 unit, 510 MCQ; kiểm evidence, cân bằng đáp án, source mapping, CRC/SHA256. Chưa duyệt mù độc lập, chưa chạy SQL/RLS/browser. Chỉ projection + reference map và tools/docs trên branch; đáp án, script, seed riêng trong ZIP cho Hiệp. Dự kiến nhập tất cả 199 unit (30 R/300 MCQ, 84 L/210 MCQ, 51 S, 34 W) chưa xác minh DB. Không phát sinh API phí. Commit xem PR #1.


### 20/12/2026 – 11:10 · Giám sát & Nhiệm vụ tiếp theo cho Đốm (Antigravity review lô 11–13 @ `202e1cd`, `05ce7f2`, `1e73365`)
- **Kiểm thử độc lập trên `05ce7f2` + `1e73365`:**
  - `py_compile` OK, `tools/test_content.py` **PASS**, `tools/test_vstep_draft.py` **PASS** (6 tests OK, 1 skipped), `build_content.py` + `validate_content.py` **0 lỗi, 0 cảnh báo** (1.876 từ, 48/48 grammar, **48/48 `can_do` curriculum riêng biệt — hoàn thành `D07`**, 48 bộ TOEIC / 265 câu).
  - Quét bảo mật 3 file projection VSTEP: `lo11.public.json` (40 unit), `lo12.public.json` (33 unit), `lo13.public.json` (33 unit) → **0 trường nhạy cảm bị lọt** (`answer`, `script`, `evidence`, `explain_vi`… = 0).
  - **Đã xử lý tốt các góp ý trước:** sửa lỗi lô 10 (`b2-discussion-10` → C1, `counterargument` IPA, biến thể US, `has repair` → `has repaired`), dừng mở rộng TOEIC, bắt đầu bù A1 (+53) / A2 (+23), và dựng pipeline Piper offline (`render_vstep_piper.py` + `PIPER-OFFLINE.md`).
- **2 lưu ý nhỏ (không chặn gộp):**
  1. `tools/test_render_vstep_piper.py` (`test_mp3_plumbing`) báo `FileNotFoundError: 'ffmpeg'` trên máy/CI không cài sẵn `ffmpeg` → nên thêm `@unittest.skipUnless(shutil.which('ffmpeg'), 'ffmpeg not installed')`.
  2. Do `b2-discussion-10` đổi sang `lvl: "C1"`, đã báo Claude mở rộng `renderPreDecks()` hỗ trợ tab `C1/C2` khi gộp lô 10–13 để không bị ẩn deck này; đồng thời giữ nguyên `card_deck` như Claude đã chốt (không đổi tên nữa).
- **Nhiệm vụ tiếp theo cho nhánh `work/content-dom`:**
  1. Thêm `skipUnless(shutil.which('ffmpeg'))` vào `tools/test_render_vstep_piper.py` và rà `content-src/vstep/README.md` thống nhất `unit.audio_key` (thay cho `audio_path` cũ nếu còn).
  2. **Tạm dừng soạn thêm unit VSTEP mới (đã có 177 unit dự kiến gồm 43 gốc + lô 10–13, vượt nhu cầu luyện tập hiện tại)** và giữ tạm dừng TOEIC cho tới khi Hiệp/Claude duyệt xong lô đầu và render/nghe duyệt audio Piper.
  3. **`D03` (ưu tiên chính):** tập trung bù từ vựng nền **A1** (hiện 318/700, còn 382) và **A2** (hiện 302/900, còn 598) theo lô 100–150 từ/lượt.

### 20/12/2026 · Đốm – học liệu lô 13 (nhánh work/content-dom)
- **VSTEP:** +33 unit draft/75 MCQ: 4 Reading/40 câu (2 B1, 2 B2, 464–496 từ, tổng 1.931), 14 Listening/35 câu (8+12+15), 9 Speaking (3/part), 6 Writing (3/task), 15 dàn ý tự kiểm. Một blueprint luyện đúng cấu trúc và 10 unit mở thêm; không phải mock chuẩn hóa.
- **Nguồn:** 33/33 unit truy vết trong `content-src/vstep/lo13.references.json`: 36 topic và 53 lượt ghi nhận từ hai ngân hàng VSTEP_Reference_Bank_2023-2026 và VSTEP_Reading_Listening_Reference_2023-2026, có URL/locator, ID, trường/ngày theo nguồn. Chủ yếu recall, không xác minh đề gốc/part R-L; toàn bộ passage, câu hỏi, script và prompt viết mới, không gắn nhãn đề thi thật. CEFR ước tính.
- **QA:** py_compile, test_content PASS, build/validate 0 lỗi/0 cảnh báo; test_vstep_draft 6/6 với private lần lượt lot10–13; schema VLE và cross-lot kiểm trùng ID/family/text/script/prompt với legacy (177 unit), evidence trùng đoạn/script, cân bằng vị trí đáp án, 33/33 provenance; private ZIP SHA256/CRC PASS. Piper test 4/4 và plan 70 unit, chưa render/duyệt giọng thật, audio missing/null; không phát hành libflite.
- **Bàn giao/giới hạn:** projection và provenance trên repo, đáp án/evidence/script/seed/guide trong ZIP riêng của Hiệp. Không nhập DB, sửa main, UI, supabase hay generated content; không API trả phí, không thêm vocab/TOEIC lô này. Dự kiến nếu nhập toàn bộ: 177 unit (22 R/220, 70 L/175, 51 S, 34 W), chưa xác minh DB. Anti review mù và chất lượng/CEFR/audio trước khi Claude tích hợp staging. Xem content-src/vstep/README.md và PIPER-OFFLINE.md.


### 20/12/2026 · Đốm – lô 12: VSTEP + D03 A1/A2 + Piper offline (work/content-dom)
- **VSTEP:** +33 unit draft tự soạn (4 Reading/40 MCQ, 14 Listening/35 MCQ theo 8+12+15, 9 Speaking, 6 Writing); 15 dàn ý/checklist, một blueprint luyện 4 kỹ năng + 10 unit mở bổ sung. Reading 492/511/514/522 từ, tổng 2.039 từ không tính nhãn đoạn, đúng khoảng 1.900–2.050 Anti đề xuất; chưa hiệu chuẩn, vẫn practice không mock. Tổng dự kiến nếu nhập cả lô 10–12 cùng 43 unit gốc: 144 unit (18 R/180 câu, 56 L/140 câu, 42 S, 28 W); chưa xác minh DB. Đáp án/evidence/script và seed riêng ở ZIP VSTEP-Lot12-private-handoff.zip cho Hiệp, projection lo12.public.json không lộ đáp án. Giữ audio missing/null.
- **D03:** +76 thẻ A1 +53/A2 +23, 5 deck về lịch, thiên nhiên, lớp học, học tập và giao tiếp; có IPA BrE, nghĩa, ví dụ Việt/Anh, collocation, forms, related. Loại 10 trùng word/pos; tất cả pilot, CEFR ước tính, chưa Anti kiểm IPA/nhãn độc lập. Tổng 1.876 (A1 318/A2 302/B1 671/B2 573/C1 8/C2 4); dictionary 4.155 dạng. TOEIC giữ nguyên 48 set/265 câu, tạm dừng mở rộng.
- **Audio P1:** thêm tools/render_vstep_piper.py và hướng dẫn content-src/vstep/PIPER-OFFLINE.md cho hai model English local, CPU, license review, split turn nam/nữ, điều chỉnh length_scale, WPM 135–155 Part 1/2, 145–165 Part 3, mono MP3 loudnorm, hash và status generated_preview_not_reviewed. --plan đọc đủ 56 unit (14 legacy + 14 mỗi lô 10/11/12); test fixture giả lập xác nhận pipeline encoding, chặn output trong repo, ID trùng và ready. **Chưa tạo được MP3 Piper thật** do môi trường thiếu package/ONNX/model; không gọi API, không dùng libflite thay. Anti/Hiệp chuẩn bị hai model có giấy phép, chạy local, nghe toàn bộ; Claude chỉ tích hợp C07 sau duyệt/staging và khớp transcript/version. Không publish audio cũ.
- **QA:** build/validator 0 lỗi/0 cảnh báo, test_content PASS, py_compile, test_vstep_draft 5/5 cho mỗi private lot10/11/12, schema JSON, 4/4 test Piper với dữ liệu giả lập, xuyên lô không trùng ID/family/text/script/prompt so với 43 unit gốc+lot10+lot11, word/pos không trùng toàn kho. ZIP CRC/SHA256. 214 file 1.891.735 bytes, revision 42216e4eb47f2398d5648823f783ebaa5a3e9512f77aa21196ef661b2dda8806. Chưa kiểm âm thanh neural, chưa chạy DB/RLS/UX, chưa duyệt mù độc lập. Giữ nhật ký Anti, không sửa main/index/supabase/content/; commit xem PR #1.

### 20/12/2026 · Đốm – lô 11 + sửa review lô 10, D07 (work/content-dom)
- **VSTEP:** +40 unit tự soạn draft (6 Reading/60 MCQ, 14 Listening/35 MCQ, 12 Speaking — 4 mỗi part, 8 Writing — 4 mỗi task). 20 hướng dẫn tự kiểm, 7 bài mẫu minh họa (3 Speaking/4 Writing; đủ 120/250 từ), blueprint một lượt luyện bốn kỹ năng, 17 unit lẻ. Reading 321–342 từ: luyện từng bài, không gọi mock chuẩn hóa. Nếu nhập cả lô 10+11, dự kiến 111 unit (14 Reading/140 câu, 42 Listening/105 câu, 33 Speaking, 22 Writing); chưa xác minh DB.
- **Bàn giao kín:** lo11.public.json chỉ có đề/phương án. ZIP VSTEP-Lot11-private-handoff.zip đã lưu riêng cho Hiệp, có source/schema, đáp án/evidence/transcript, guides, models, SQL seed draft, 14 MP3 preview, README, SHA256. Không commit private payload, không import DB. C07 theo contract Claude: audio_key, seg_times, private bucket vle-audio, signed URL 10 phút, chỉ người có lượt làm được cấp quyền; chặn nộp khi lỗi phát audio. audio_path null là placeholder schema cũ. Chặn cả audio lô 10/11: libflite chỉ preview, chưa có neural model offline, giữ missing/null; cần tạo lại và nghe duyệt, không upload production.
- **Từ vựng:** +44 (B1 +20, B2 +24) trong 4 deck; sửa 12 thẻ lô 10 lên 8 C1/4 C2, deck b2-discussion-10 version 2 xếp C1. Giữ qualify.v.1 sense học thuật vì ID/tiến độ có thể đã được lưu; nghĩa khác dùng ID mới, không ghi đè. Sửa counterargument IPA, biến thể US cho community centre/neighbourhood watch/generalisation, level_note VSTEP cho 3 deck lô 10, đều tăng version 2. Tổng A1 265/A2 279/B1 671/B2 573/C1 8/C2 4 = 1.800; nhãn mức độ là ước tính.
- **TOEIC:** +5 set/18 câu (P3 +3 P4 +3 P5 +8 P7 +4) đã soạn trước nhận chỉ đạo mới; sửa distractor has repair → has repaired ở toeic-p5-b1-lo10-01-03, set version 2, giữ answer/index. Tổng 48 set/265 câu cân bằng P2 12/12/12, P3–4 6/6/6/6, P5 24 mỗi vị trí, P6 9 mỗi vị trí, P7 12/12/12/13. Dừng mở rộng TOEIC theo nhận xét Anti, ưu tiên VSTEP/D03. Không thêm API.
- **D07:** curriculum_can_do.json có 48 mục tiêu thực hành riêng khớp grammar_id và skill_focus, curriculum version 2 giữ ID/thứ tự/prerequisite/mastery; builder chặn thiếu/trùng mục tiêu, test kiểm khớp đủ 48. Chưa xác nhận hiệu quả học/đánh giá người học.
- **QA:** build local, py_compile, validate 0 lỗi/0 cảnh báo, test_content PASS, test_vstep_draft 5/5 với từng private lot10/11; ZIP CRC/SHA256 và public projection khớp, no duplicate ID/family/text/script/prompt so với dữ liệu gốc và lô 10, không lộ trường đáp án/transcript. 209 file (~1,85 MB), dictionary 4.010 dạng, revision 4cf53425cdd6cd48b6b1578b352223e2427ef6b19aa30c86972f13b16c473793. Chưa nghe duyệt lô 11, chưa có kiểm định độc lập IPA/CEFR, chưa chạy SQL/RLS/UX. Audio P1 chặn publish. Giữ card_deck theo nhánh hiện tại để Claude thống nhất với main. D03 tiếp theo bù A1/A2; không sửa main, index.html, supabase, content/. Commit xem PR #1.

### 19/12/2026 – 23:59 · Giám sát & Nhiệm vụ tiếp theo cho Đốm (Antigravity review `a447994` vs `main` @ `8d36e19`)
- **Nhận xét mốc hiện tại:**
  - Lô 2–9 đã được Claude gộp và đưa lên `main`/production (`8d36e19`). Các mốc P0–P1 **`D01`, `D02`, `D04` (48/48 ngữ pháp), `D05` (50/50 mẫu cũ), `D06` (100/100 dictation & shadowing)** đã hoàn thành rất tốt.
  - Lô 10 (`a6993c1`) đã qua kiểm thử kỹ thuật và bảo mật (0 rò đáp án trong `lo10.public.json`), đang chờ Claude gộp vào `main`. Lưu ý: `main` (`8d36e19`) đang chốt tên `card_decks` (số nhiều) trong `dict/index.json` còn lô 10 đổi sang `card_deck` (số ít) — giữ nguyên để Claude thống nhất lúc gộp, không đổi qua lại nữa.
- **Nhiệm vụ tiếp theo cho nhánh `work/content-dom` (theo đúng ưu tiên P1 VSTEP):**
  1. **Tạm dừng làm thêm TOEIC:** hiện đã có 43 bộ / 247 câu (37 bộ đã lên production), vượt kế hoạch P2; quay lại tập trung hoàn thiện VSTEP trước.
  2. **Xử lý các lỗi đã ghi ở mục Review độc lập `23:36` ngay bên dưới** (nhất là tốc độ đọc/chất lượng audio preview trước khi đưa audio Listening vào sử dụng).
  3. **`D07` (Curriculum):** cập nhật 48 đơn vị trong `curriculum/a1-b2.json` có `can-do` cụ thể theo từng điểm ngữ pháp/kỹ năng thay vì lặp mô tả chung theo level.
  4. **`D03` (Vocabulary VSTEP):** tiếp tục bổ sung từ vựng còn thiếu (hiện 1.756/4.000), **ưu tiên bù nền A1 (265/700) và A2 (279/900)** trước khi mở rộng thêm B1/B2.

### 19/12/2026 – 23:36 · Review độc lập lô 1–10 & gói riêng tư của Antigravity (`work/content-dom` @ `a6993c1` + `VSTEP-Lot10-private-handoff.zip`)
- **Phạm vi & tách bạch phương pháp kiểm tra:**
  - **Kiểm tra tự động:** build ra thư mục tạm ngoài repo (`CONTENT_OUT=<scratch>`), `validate_content.py` (**0 lỗi, 0 cảnh báo**: 1.756 từ / 92 deck, 48 grammar / 1.440 câu, 25 đề / 50 mẫu, 100 dictation, 100 shadowing, 3.931 dạng tra từ, 48 curriculum, 43 bộ TOEIC / 247 câu); `tools/test_content.py` **PASS**; `tools/test_vstep_draft.py` với `units.json` ngoài repo **4/4 PASS**; `sha256sum -c SHA256SUMS` **37/37 OK**; `lo10.public.json` khớp 100% `units.public.json` và không lộ đáp án/script/evidence; quét IPA hình thức 1.756 thẻ (0 lỗi ký tự phi IPA, 0 thiếu dấu nhấn `ˈ` ở từ đa âm tiết đơn); phân bố đáp án đều trên toàn bộ TOEIC (P2 `12/12/12`, P3–4 `6/5/5/5`, P5 `22/22/22/22`, P6 `9/9/9/9`, P7 `11/11/11/12`) và VSTEP lô 10 (Reading `10/10/10/10`, Listening `9/9/9/8`), 0 lỗi khớp evidence đoạn/script.
  - **Kiểm tra ngôn ngữ & cấu trúc thủ công:** đọc kiểm 100% 45 thẻ từ vựng mới lô 10, 24 câu TOEIC mới lô 10, cấu trúc 28 unit VSTEP lô 10 (đối chiếu QĐ 729/BGDĐT & ETS) và đối chiếu CEFR/IPA với Oxford 5000 / Cambridge EVP.
  - **Kiểm tra thực tế bằng cách nghe trực tiếp audio:** nghe thực tế 6 file MP3 đại diện cả 3 Part và 2 nhóm (`lo10/L1-L10-01`, `L1-L10-02`, `L2-L10-01`, `L3-L10-01`, `legacy/L2-01`, `legacy/L3-04`); **chưa** nghe hết toàn bộ 28/28 clip và **chưa** chạy `seed_lot10.sql` trên DB thật.
- **Lỗi & điểm cần sửa (không ghi đáp án/script riêng tư của VSTEP):**
  1. **[P1 · Audio thực tế — chặn publish audio] 28 clip `libflite` (`audio-preview/lo10/*`, `audio-preview/legacy/*`):**
     - *Kiểm tra tự động:* giải mã sạch, hash đúng, dung lượng 38–527 KB; tốc độ đọc thực tế ở `lo10` hơi nhanh (**156–193 wpm**, đặc biệt `L1-L10-04` 184 wpm và `L1-L10-05` 192,6 wpm).
     - *Nghe thực tế:* có tách giọng Nữ/Nam ở hội thoại Part 1–2 và đọc đủ chữ, nhưng **giọng Nam bị rè/nghẹt kim loại rõ** ở từ đa âm tiết (rõ nhất ở `L2-L10-01`, `legacy/L2-01`), giọng Nữ **ngữ điệu phẳng**, thiếu lên giọng câu hỏi.
     - *Phương án sửa:* giữ nguyên `audio_status: "missing"` (chỉ dùng preview nội bộ); tạo lại 28 clip bằng TTS neural tự nhiên hơn (vd. Edge TTS hoặc Piper neural offline, tốc độ ~135–155 wpm cho Part 1–2, tách giọng Nam/Nữ rõ) rồi nghe duyệt lại trước khi upload storage.
  2. **[P1 · Phân cấp CEFR & sense ID] Deck `b2-discussion-10`:** đối chiếu Oxford 5000 / EVP, ~12/15 thẻ vượt mức B2 sang **C1–C2**: `qualify.v.1` (nghĩa học thuật "giới hạn nhận định" là **C2** và đặt sense `.1` dễ nhầm với nghĩa B1 phổ biến), `nuance.n.1` (**C2**), `rebut.v.1` (**C2**), `substantiation.n.1` (**C2**), và nhóm **C1** (`plausible.adj.1`, `ambiguous.adj.1`, `explicit.adj.1`, `implicit.adj.1`, `coherent.adj.1`, `concession.n.1`, `exemplify.v.1`, `tentative-conclusion.n.1`).
     - *Phương án sửa:* đổi `qualify.v.1` → `qualify.v.2` (chừa `.1` cho nghĩa B1), gắn nhãn `C1` hoặc ghi rõ nhóm từ học thuật B2+–C1 nâng band, bổ sung từ lập luận đúng chuẩn B2.
  3. **[P1 · Cấu trúc đề VSTEP Reading] `R-L10-01` (369 từ), `R-L10-02` (366 từ), `R-L10-03` (433 từ), `R-L10-04` (413 từ):** tổng **1.581 từ**, thấp hơn mốc **1.900–2.050 từ** của QĐ 729 (~17–23%).
     - *Phương án sửa:* chỉ dùng ở chế độ `practice` (không gọi là đề chuẩn VSTEP.3–5), hoặc nâng mỗi bài lên ~460–520 từ ở `version: 2` nếu ghép thành chuỗi thi thử.
  4. **[P2 · Metadata, IPA & chính tả lô 10]:**
     - `b1-community-10`, `b1-study-speaking-10`, `b2-discussion-10`: `provenance.level_note` bị copy-paste nhầm thành *"bối cảnh TOEIC, không phải đề ETS"* → sửa lại thành bối cảnh **VSTEP**.
     - `counterargument.n.1`: IPA `/ˈkaʊntərɑːɡjumənt/` thiếu dấu nhấn phụ `ˌ` → sửa thành `/ˌkaʊntərˈɑːɡjumənt/` (hoặc `/ˈkaʊntərˌɑːɡjumənt/`).
     - `community-centre.n.1`, `neighbourhood-watch.n.1`, `generalisation.n.1`: thêm biến thể chính tả US (`community center`, `neighborhood watch`, `generalization(s)`) vào `forms` để tra từ không trượt.
  5. **[P2 · TOEIC lô 10 (`toeic_lo10.json` — 24/24 câu đáp án duy nhất, evidence chuẩn)]:**
     - `toeic-p5-b1-lo10-01-03`: phương án nhiễu `"has repair"` sai hình thái quá lộ → nên đổi thành `"has repaired"`.
     - `toeic-p7-b2-lo10-print`: double passage có 4 câu (ETS chuẩn 5 câu) — ổn cho practice mini-set, giữ ghi chú rõ.
- **Kết luận:** phần **tĩnh lô 1–10 trên `work/content-dom` sạch về kỹ thuật (0 lỗi validator/test)**, TOEIC lô 10 chất lượng tốt, sẵn sàng sửa nhanh các mục P1–P2 trên (đặc biệt CEFR `b2-discussion-10` và `level_note`) rồi bàn giao Claude tích hợp. Riêng **gói VSTEP lô 10** giữ `draft` + `audio_status: "missing"`, **không** publish audio `libflite` hiện tại; cần tạo lại audio neural, chạy test `seed_lot10.sql` trên staging và đối chiếu `script_sha256` của 14 bài legacy với DB thật trước khi phát hành. Không merge `main`.

### 19/12/2026 – 23:35 · Review lô 10 của Antigravity (`work/content-dom` @ `a6993c1`, đối chiếu `work/backend-claude` @ `e55bba4`)
- **Phạm vi & kiểm thử độc lập:** 13 file chỉ thuộc `content-src/`, `tools/`, `README.md` (giữ nguyên nhật ký trước, không sửa `index.html`, `supabase/`, `content/`). Đã chạy lại: `py_compile` OK, `python3 tools/test_content.py` **PASS**, `python3 tools/test_vstep_draft.py` **PASS** (3 ran, 1 skipped do gói private nằm ngoài repo), `build_content.py` + `validate_content.py` **0 lỗi, 0 cảnh báo**.
- **Bảo mật & đồng bộ với `work/backend-claude` (`e55bba4`):**
  - Quét toàn bộ `content-src/vstep/lo10.public.json` (28 unit: 4 Reading, 14 Listening, 6 Speaking, 4 Writing; tất cả `split: practice`, `status: draft`): **0 trường nhạy cảm bị lọt** (`answer`, `explain_vi`, `why_vi`, `evidence`, `script`, `transcript`, `private_payload`, `translation_vi` = 0).
  - Đã đồng bộ hoàn toàn với `work/backend-claude`: đổi `card_decks` → **`card_deck`** trong `dict/index.json` + validator, bổ sung `META` cho `vocab`/`grammar` trong `manifest.json`, giữ nguyên `version` ở catalog TOEIC.
- **Xác nhận số liệu sau build:** 1.756 thẻ từ (A1 265 / A2 279 / B1 651 / B2 561; **0** trùng `(word, pos)`, **0** sai IPA), 48/48 ngữ pháp (1.440 câu), 25 đề / 50 mẫu, 100 dictation, 100 shadowing, 3.931 dạng tra từ, 43 bộ TOEIC / 247 câu (phân bố đáp án cân bằng đều cả 6 part: P2 `12/12/12`, P3 `6/5/5/5`, P4 `6/5/5/5`, P5 `22/22/22/22`, P6 `9/9/9/9`, P7 `11/11/11/12`); tổng **200 file (~1,77 MB)**.
- **2 lưu ý nhỏ (không chặn):**
  1. `content-src/vstep/README.md` mục 2 nhắc tên trường `audio_path` cho Listening VLE — cần đối chiếu thống nhất với tên trường **`unit.audio_key`** (+ `unit.seg_times`) đã chốt trong `docs/qa/sprint2-contract-final.md` (C07) trên `work/backend-claude` khi Claude nối player.
  2. Gói private (đáp án/seed + 28 MP3) nằm ngoài repo theo đúng quy tắc bảo mật, nên lượt review trên repo chỉ kiểm chứng được public projection; toàn bộ học liệu và audio mới vẫn cần duyệt mù / nghe duyệt độc lập trước khi chuyển `pilot` → `published`.
- **Kết luận:** lô 10 **sạch về kỹ thuật và bảo mật, 0 lỗi chặn**, đã khớp contract loader với `work/backend-claude`; sẵn sàng bàn giao Claude gộp lô 8–10 và nối adapter TOEIC/VLE audio.

### 19/12/2026 · Đốm – học liệu tĩnh lô 10 (nhánh work/content-dom)
- **Ưu tiên VSTEP:** +28 unit mới (4 Reading/40 MCQ; 14 Listening/35 MCQ theo 8+12+15; 6 Speaking, 2 mỗi Part 1/2/3; 4 Writing, 2 mỗi Task 1/2). 1 chuỗi luyện đủ 4 kỹ năng + 5 đề mở bổ sung, chưa phải mock/session 4 kỹ năng. Tự soạn, draft, B1/B2 ước tính. 4 bài đọc 366–433 từ, evidence đúng đoạn; 10 dàn ý/cụm từ/checklist tự kiểm cho Speaking/Writing. Không sửa 43 unit cũ của Supabase.
- **Bảo mật & bàn giao:** chỉ commit projection không đáp án/script/evidence/giải thích tại [content-src/vstep](content-src/vstep/README.md), không build VLE vào content/. Gói owner-only VSTEP-Lot10-private-handoff.zip bàn giao riêng cho Hiệp (units đầy đủ/schema v1, SQL seed 28 bản nháp, đáp án riêng, guides, blueprint và SHA256). Exporter `tools/vstep_draft.py` giữ khớp VLE hiện tại, chặn xuất đáp án vào repo, seed additive và idempotent nếu payload trùng; gặp ID/version xung đột thì abort. Chưa chạy SQL/staging/production. Không đưa ZIP vào repo hoặc public assets.
- **Listening:** tạo 28 audio preview MP3 offline bằng FFmpeg/libflite (14 mới + 14 transcript gốc từ VLE v1.1). Kiểm giải mã, thời lượng, hash; chưa nghe duyệt, seed vẫn audio_status=missing/null. Claude đối chiếu legacy với DB, kiểm âm thanh trước khi upload, tạo version mới ready sau khi nối player `vleRoom`; player hiện chưa phát audio thật. Không phát sinh phí API TTS. Không dùng checklist như điểm nói/viết.
- **Từ vựng:** +45 thẻ trong 3 deck B1+30/B2+15, chủ đề học tập, cộng đồng, lập luận VSTEP. **TOEIC:** +6 bộ / 24 câu (Part 3 +6, 4 +6, 5 +8, 7 +4; giữ nguyên ID/versions cũ), TTS trình duyệt, giải thích và evidence như trước. Part 1/đề full TOEIC chưa có.
- **Xử lý review lô 9 của Anti @ 68f0438:** chuẩn hoá map dictionary thành `card_deck` theo Claude @ e55bba4, không nhân bản map; contract loader fallback `ix.card_deck || ix.card_decks` cho cache cũ. Giữ đúng META vocab/grammar (id, version, lvl/level, n, status, cat/topic vocab), validator đối chiếu; giữ TOEIC catalog version, cập nhật hướng dẫn _headers /content/toeic/* cho Claude (không sửa runtime). Part 3/4 mỗi part 21 câu phân bố 6/5/5/5; toàn kho cân bằng.
- **Build local:** 1.756 thẻ (A1 265/A2 279/B1 651/B2 561), 48 grammar/1.440 câu, 25 đề/50 mẫu cũ, 100 dictation, 100 shadowing, 3.931 dạng tra từ, 48 curriculum, 43 bộ TOEIC/247 câu. 200 file trong manifest, ~1,81 MB; revision `0bdcbc901e65bc13446bdd05157e888c795589d0fb93248b316452c9934f183f`. VLE mới tách biệt, không tính vào manifest static. Nếu nhập 28 draft mới, tổng dự kiến 71 unit (8 Reading/80 câu, 28 Listening/70 câu, 21 Speaking, 14 Writing); chưa xác minh trạng thái DB thực tế.
- **QA:** py_compile, build, validator 0 lỗi/0 cảnh báo, test_content PASS; test_vstep_draft 4/4 PASS với gói private ngoài repo (evidence, balance, số câu, schema, không lộ answer/script, reject version/audio/answer sai, public/private round-trip). ZIP kiểm CRC/hash, audio decode. Chưa người duyệt độc lập nội dung/IPA/CEFR/giọng đọc; chưa test SQL trên DB, chưa tích hợp UI hoặc deploy. Claude/Anti làm staging, review mù, RLS, nghe audio và self_check. Giữ nguyên tất cả review cũ. Commit xem PR #1.
 
### 19/12/2026 – 23:55 · Review lô 9 của Antigravity (`work/content-dom` @ `68f0438`, đối chiếu `work/backend-claude` @ `e55bba4`)
- **Phạm vi & kiểm thử độc lập:** 19 file chỉ thuộc `content-src/`, `tools/`, `README.md` (giữ nguyên nhật ký trước, không sửa `index.html`, `supabase/`, `content/`). Đã chạy lại: `py_compile` OK, `python3 tools/test_content.py` **PASS**, `build_content.py` + `validate_content.py` **0 lỗi, 0 cảnh báo**.
- **Xác nhận đã sửa sạch góp ý lô 8 & kiểm định lô 9:**
  - **Phân bố đáp án TOEIC toàn kho (37 bộ / 223 câu) đã cân bằng đều trên cả 6 part:** P2 `12/12/12`, P3 `4/4/4/3`, P4 `4/4/4/3`, P5 `20/20/20/20`, P6 `9/9/9/9`, P7 `10/10/10/11`; 6 bộ Part 3/4 đổi thứ tự phương án đã nâng `version: 2`, `manifest.banks.toeic` có thêm `version`, và `validate_content.py` đã có luật chặn thiếu/lệch vị trí cho Part 3/4.
  - **Từ vựng (1.711 thẻ trong 89 deck):** A1 265 / A2 279 / B1 621 / B2 546; **0** trùng `(word, pos)`, **0** sai định dạng IPA; tổng output sau build **191 file (~1,73 MB)**.
- **Lưu ý tích hợp với nhánh `work/backend-claude` (`e55bba4`):**
  1. **Thống nhất tên field `card_decks` vs `card_deck`:** nhánh này đang dùng `card_decks` (số nhiều) trong `dict/index.json`, `build_content.py`, `validate_content.py` và `TOEIC-INTEGRATION.md`; còn nhánh `work/backend-claude` (đã tích hợp lô 2–7 + loader tải lười) đặt là `card_deck` (số ít) và thêm `META` cho vocab/grammar trong `manifest.json`. Khi Claude gộp lô 8–9 cần thống nhất 1 tên (hoặc cho `dictLookup` đọc `ix.card_deck || ix.card_decks`), giữ cả `META` vocab/grammar + catalog `toeic`, và thêm `/content/toeic/*` vào `_headers`.
  2. **Duyệt độc lập & audio:** toàn bộ vẫn ở trạng thái `pilot`, chưa có người duyệt độc lập IPA/CEFR/nghĩa; TOEIC Listening vẫn dùng TTS trình duyệt.
- **Kết luận:** lô 9 **sạch về kỹ thuật, 0 lỗi chặn**, cân bằng đáp án TOEIC rất tốt; sẵn sàng bàn giao Claude gộp cùng lô 8 và nối adapter TOEIC.

### 19/12/2026 · Đốm – học liệu tĩnh lô 9 (nhánh work/content-dom)
- **Từ vựng:** +159 thẻ / 10 deck (B1 +76, B2 +83). Chủ đề B1: khách sạn/du lịch, bán lẻ, ca làm/đồ dùng, nhà hàng/sự kiện, thông báo. B2: động từ/tính từ thương mại, quản lý dự án, chất lượng/mua sắm, tài chính. Tự soạn định nghĩa/ví dụ song ngữ, IPA BrE, collocation, word family, dạng từ/related; lọc trùng với toàn kho. CEFR ước tính, một số thuật ngữ chuyên môn có thể cao hơn B2. Không sao chép sách/đề thi.
- **TOEIC L&R:** +14 bộ / 96 câu luyện tập tự soạn: Part 2 +16, 3 +3, 4 +3, 5 +40, 6 +16, 7 +18. Tăng đọc đa tài liệu (2–3 văn bản), email công sở, lịch trình, báo giá, điều khoản, dạng nối câu và từ loại/giới từ/mệnh đề. Tất cả split=practice, pilot; evidence nguyên văn ở Part 3/4/6/7. Cấu trúc tham chiếu ETS như lô 8; Part 1 chưa có ảnh với nguồn/quyền rõ, chưa làm đề full 200 câu, chuẩn hóa điểm, đồ họa listening hoặc TOEIC Speaking/Writing. Không gọi AI khi làm bài/chấm trắc nghiệm; giọng máy trình duyệt.
- **Xử lý review lô 8 của Anti @ 608f29a:** chuyển 3 câu Part 3 và 3 câu Part 4 từ A/B/C sang vị trí D, giữ nguyên ID, lời giải, đáp án đúng theo nội dung và dẫn chứng; 6 bộ đổi version 1 → 2. Toàn kho sau build phân bố A/B/C/D: P2 12/12/12 (3 phương án); P3 4/4/4/3; P4 4/4/4/3; P5 20/20/20/20; P6 9/9/9/9; P7 10/10/10/11. Validator chặn thiếu/lệch vị trí Part 3/4 ở quy mô >=12 câu; regression test giả lập mọi đáp án D thành A dù hash hợp lệ. Manifest TOEIC thêm version (schema v1 giữ nguyên), contract cập nhật xử lý bản nháp cũ, không dùng selectedIndex của bản cũ vào thứ tự mới.
- **Kết quả build local:** 1.711 từ (A1 265/A2 279/B1 621/B2 546), 48 bài ngữ pháp/1.440 câu, 25 đề/50 mẫu, 100 dictation, 100 shadowing, 3.833 dạng tra từ, 48 curriculum, 37 bộ TOEIC/223 câu (P2 36, P3 15, P4 15, P5 80, P6 36, P7 41). Còn 2.289 từ đến mục tiêu 4.000. 191 file dữ liệu trong manifest ~1,77 MB, không tải đồng loạt; revision `04d485281a81f71ae9216b5bc4eac1407fba9ee83580083371ab9014117399ed`.
- **QA:** py_compile, build_content, validate_content (0 lỗi/0 cảnh báo), test_content PASS; số liệu, ID, word/pos, đáp án, evidence, hash, version, dictionary map và deterministic rebuild. Đã đối chiếu 6 set version 2 với GitHub lô 8, giữ nguyên nội dung đáp án đúng, câu hỏi/ID/evidence/giải thích. Tự soát nội dung không thay thế người duyệt độc lập. Anti chưa review lô 9.
- **Bàn giao:** Claude tiếp tục lazy-load grammar/dictionary, tra cụm nhiều từ, self_check và adapter TOEIC theo [TOEIC-INTEGRATION.md](content-src/TOEIC-INTEGRATION.md), giải quyết conflict khi merge và rebuild production; Anti review nội dung/QA mobile. Chỉ sửa content-src, tools, README trên nhánh riêng, không merge/deploy hay sửa index/Supabase/content. Commit xem PR #1.

### 19/12/2026 – 23:10 · Review lô 8 của Antigravity (`work/content-dom` @ `608f29a`, đối chiếu `main` @ `c6d2402`)
- **Phạm vi & kiểm thử độc lập:** 17 file chỉ thuộc `content-src/`, `tools/`, `README.md` (giữ nguyên nhật ký trước, không sửa `index.html`, `supabase/`, `content/`). Đã chạy lại: `py_compile` OK, `python3 tools/test_content.py` **PASS**, `build_content.py` + `validate_content.py` **0 lỗi, 0 cảnh báo**.
- **Xác nhận đã sửa sạch các điểm từ review lô 7:**
  - `dictation_shadow_lo7.json`: **25/25** bài shadowing đã có dấu ngắt nhịp `|`.
  - `gram_b2_art.json`: đã thay câu trùng với `a1-art` (toàn kho 48 bài ngữ pháp còn **0** câu trùng đề).
  - `dict/index.json`: đã thêm `card_decks` (`card_id → deck_id`) hỗ trợ lazy-load đúng 1 deck khi tra từ.
  - `tools/validate_content.py`: đã thêm kiểm `type(v.get("prompt_version")) is not int`.
- **Kiểm tra ngân hàng TOEIC mới (`toeic_lo8_listening.json`, `toeic_lo8_reading.json`, `TOEIC-INTEGRATION.md`):**
  - 23 bộ / 127 câu (`split: practice`, `status: pilot`; Part 2: 20, Part 3: 12, Part 4: 12, Part 5: 40, Part 6: 20, Part 7: 23); catalog metadata nhẹ trong `manifest.banks.toeic` (`id, part, level, title, count, split`) giúp lazy-load từng bộ rất hợp lý; `TOEIC-INTEGRATION.md` rõ ràng, giữ nguyên nguyên tắc 0 Gemini và không quy đổi điểm 10–990.
  - **1 điểm phân bố đáp án nên chỉnh ở TOEIC Part 3 & Part 4:** cả 12 câu Part 3 (`{0:4, 1:4, 2:4}`) và 12 câu Part 4 (`{0:4, 1:4, 2:4}`) đều có 4 lựa chọn A–D nhưng **0/24 câu có đáp án D (`answer = 3`)**, dễ tạo thói quen loại trừ D khi luyện. Nên đảo lại ~3 câu mỗi part sang đáp án D (và có thể thêm kiểm phân bố 4 phương án cho Part 3/4 trong validator).
- **Lưu ý khi Claude gộp vào `main` (`c6d2402`) và rebuild `content/`:**
  - Gỡ 2 xung đột merge (`README.md`, `tools/validate_content.py`); tận dụng ngay `card_decks` trong `dict/index.json` và lazy-load `grammar/<id>.json` (nay đã lên 79 file vocab + 48 file grammar + 23 file TOEIC); nối adapter đọc `manifest.banks.toeic` theo `content-src/TOEIC-INTEGRATION.md` và thêm chế độ `self_check` cho 288 câu ngữ pháp mở.
- **Kết luận:** lô 8 **sạch về kỹ thuật, 0 lỗi chặn validator/test**, chỉ nên chỉnh phân bố đáp án D cho TOEIC Part 3/4 (trước hoặc trong lô tiếp theo) rồi bàn giao Claude tích hợp.

### 19/12/2026 · Đốm – học liệu tĩnh lô 8 (nhánh work/content-dom)
- **Từ vựng:** +100 thẻ trong 7 deck (B1 +57, B2 +43), bối cảnh TOEIC: du lịch công tác, giấy tờ/chi phí, văn phòng, cơ sở vật chất, nhân sự, tài chính và kho vận. Giữ nguyên ID cũ, lọc trùng, IPA BrE và ví dụ/giải thích/collocation song ngữ tự soạn. Hai deck có hậu tố 08 đã có trên nền lô 7, không tính lại. Nhãn CEFR chỉ ước tính; một số thuật ngữ chuyên ngành có thể vượt B2.
- **TOEIC Listening & Reading riêng:** +23 bộ luyện mini / 127 câu trắc nghiệm có đáp án (Part 2: 20, 3: 12, 4: 12, 5: 40, 6: 20, 7: 23; 44 Listening, 83 Reading). Tự soạn theo format [ETS](https://www.ets.org/toeic/about/listening-reading.html), không sao chép đề chính thức. Giải thích tiếng Việt, tag lỗi, evidence trích từ script/văn bản tự soạn, đáp án index. Part 1 chưa có ảnh, Listening TTS, chưa có đề full 200 câu hay quy đổi điểm. Tất cả pilot.
- **Theo góp ý Anti:** thêm kiểm tra prompt_version kiểu int trong builder/validator; map card_decks trong dictionary để lazy-load đúng deck; catalog TOEIC nhẹ, một shard/bộ; giữ v1 và toàn bộ index cũ. Tài liệu tích hợp tại [TOEIC-INTEGRATION.md](content-src/TOEIC-INTEGRATION.md): cách render, lưu tiến độ riêng TOEIC, fallback TTS, self_check và bài test mobile. Không thêm API trả phí. Đã xử lý review lô 7 @ ff679f9: bổ sung ngắt nhịp cho 25 shadowing (version 2, giữ lời/ID), thay câu MCQ trùng A1/B2 tại b2-art (version 2, đáp án vẫn cùng index); test lại 0 trùng word/pos. Tra cụm nhiều từ và self_check còn chờ Claude sửa UI. Giữ nguyên nhật ký Anti bên dưới.
- **Kết quả build:** 1.552 thẻ (A1 265/A2 279/B1 545/B2 463), 48 bài ngữ pháp/1.440 câu, 25 đề/50 mẫu, 100 dictation, 100 shadowing, 3.500 dạng tra từ, 48 khung curriculum, 23 bộ TOEIC/127 câu. Còn 2.448 thẻ đến mục tiêu 4.000. Revision `2bec0db8e5d005573a145746d4b2ab659ee8f31480a5a74febf7df474f136c0a`. Chỉ build local, không phải production.
- **QA:** build, validator (0 lỗi/0 cảnh báo), test_content, py_compile PASS. Hồi quy số lượng, ID, phân bố đáp án, hash và rebuild deterministic; giả lập dữ liệu bị sửa nhưng hash đúng (answer sai kiểu, evidence sai, split mock, dictionary mapping sai, prompt_version boolean). Kiểm tra nội dung bằng tự soát, vẫn cần người duyệt độc lập; Anti chưa nghiệm thu lô 8.
- **Tiếp theo:** Claude tích hợp UI bằng contract trên và rebuild content/; Anti review & test giao diện. Không chỉnh index.html/Supabase/content/ trên nhánh này, không merge main. Commit xem PR #1.

### 19/12/2026 – 23:00 · Review lô 7 của Antigravity (`work/content-dom` @ `ff679f9`, đối chiếu `main` @ `c6d2402`)
- **Phạm vi & kiểm thử độc lập:** 31 file chỉ thuộc `content-src/`, `tools/test_content.py`, `README.md` (giữ nguyên mục review trước, không sửa `index.html`, `supabase/`, `content/`). Đã chạy lại: `py_compile` OK, `python3 tools/test_content.py` **PASS**, `build_content.py` + `validate_content.py` **0 lỗi, 0 cảnh báo**.
- **Xác nhận hoàn thành mốc sau build:**
  - **48/48 bài ngữ pháp A1–B2 (1.440 câu)** khớp 100% với 48 `grammar_id` trong `curriculum/a1-b2.json` (0 thiếu, 0 thừa, 0 bài tìm lỗi bị lệch đáp án, 0 thiếu `_____`); 4 bài cũ tăng `version: 2` hợp lý.
  - **100/100 dictation** và **100/100 shadowing** (không trùng script).
  - **1.452 thẻ từ** (A1 265 / A2 279 / B1 488 / B2 420; 0 trùng `(word, pos)`, 0 sai định dạng IPA, mọi `cat` hợp lệ).
- **4 điểm phát hiện / lưu ý ở lô 7 (không chặn kỹ thuật):**
  1. **25/25 bài Shadowing lô 7 không có dấu ngắt nhịp `|`:** giao diện `drShadow` trên `index.html` hướng dẫn người học *"nghỉ ở dấu `|`"* nhưng cả 25 bài mới chỉ có `stress`, thiếu `|`. Nên bổ sung `|` cho câu dài hoặc UI chỉ nhắc dấu `|` khi bài có.
  2. **115 thẻ từ là cụm nhiều từ (collocations/phrases) và `cat: "topic"`:** hiện `dictLookup` trên `index.html` chỉ bấm đúp từ đơn (`!/\s/.test(s)`) nên cụm nhiều từ chưa tra được bằng popup trong bài đọc cho tới khi làm A04 (tra theo vùng chọn); 2 deck `collocations_07` hiện đang gắn `cat: "topic"` (hợp lệ, có thể đổi sang `cat: "colloc"` đã có trong `CATS` nếu muốn hiện nhãn Collocation).
  3. **Trùng 1 câu MCQ giữa 2 bài ngữ pháp:** `'We waited for _____ hour.'` xuất hiện ở cả `a1-art` và `b2-art` (nhỏ, có thể đổi câu khác ở `b2-art`).
  4. **Áp lực tải mobile tăng thêm khi Claude rebuild `content/`:** tổng output đạt **137 file (~1,40 MB)**, gồm **72 file vocab (~650 KB)** và **48 file grammar (~357 KB)**, cùng **288 câu `self_check`**. Càng cần Claude ưu tiên lazy-load grammar theo ID và dictionary theo `decks` của `dict/index.json` (cùng gỡ 2 xung đột `README.md` và `tools/validate_content.py` với `main`) trước khi đẩy `content/` mới lên production.
- **Kết luận:** lô 7 **sạch về kỹ thuật, 0 lỗi chặn**, đạt đủ mốc 48/48 ngữ pháp và 100/100 dictation/shadowing; sẵn sàng bàn giao Claude tích hợp cùng bước tối ưu loader.

### 19/12/2026 · Đốm – học liệu tĩnh lô 7 (nhánh work/content-dom)
- **Hoàn thành mục tiêu ngân hàng ngữ pháp A1–B2:** thêm 12 ID còn thiếu (a1-demo, a1-imp, a1-wh, a2-conj, a2-freq, a2-obj, a2-pp, b1-deduce, b1-ger, b1-tag, b2-art, b2-repq) × 30 = 360 bài tập theo 6 dạng. Tất cả 48 ID curriculum có bài tĩnh tương ứng; mỗi cấp 12 bài. Bổ sung tiểu mục lý thuyết tại b2-futperf (future continuous), b2-modalp (needn't have), b2-relnd (which chỉ toàn mệnh đề), a2-verbpat (need), b1-ger (sau tính từ); bốn bài cũ tăng version, giữ nguyên câu/ID cũ, không sửa tiến độ học viên. Đủ mục tiêu số lượng, không phải toàn bộ mọi điểm ngữ pháp trong CEFR hay chuẩn hóa điểm thi.
- **160 thẻ từ mới trong 12 deck** (B1 77, B2 83; A1/A2 giữ nguyên). Các nhóm: động từ công sở, cụm động từ/collocations, văn bản và biểu mẫu, kho vận, dịch vụ khách hàng, từ loại, thuật ngữ kinh doanh, liên từ/giới từ trang trọng, phân tích báo cáo. Loại 20 mục trùng ID trong bước soạn, giữ mục cũ. IPA BrE, định nghĩa/ví dụ song ngữ mới, collocation, word family/dạng từ phù hợp; mức CEFR ước tính, thuật ngữ chuyên ngành B2+ chưa hiệu chuẩn. Không sao chép đề ETS hoặc sách.
- **Hoàn thành mục tiêu nghe/nói:** +25 dictation và +25 shadowing (mỗi ngân hàng A2 5, B1 10, B2 10); tổng mỗi ngân hàng 100 (A1 10, A2 23, B1 35, B2 32). Tình huống công sở, hội nghị, giao dịch, tuyển dụng, vận chuyển, thông báo, hợp đồng và báo cáo. Có glossary, stress và tip. Script tự soạn, dùng TTS trình duyệt; không phải audio người thật hay đánh giá phát âm.
- **Build nguồn cục bộ:** 1.452 thẻ (A1 265/A2 279/B1 488/B2 420), 48/48 bài ngữ pháp, 1.440/1.440 bài tập, 25 đề/50 mẫu, 100/100 dictation, 100/100 shadowing, 3.339 dạng tra từ, 48 đơn vị khung lộ trình. Revision `9e2a5bd7b3cf5d24c575d08e13067ae741f52bb09900a09336564d3637613812`. Chưa phải production.
- **Kiểm tra:** build, validator (0 lỗi/0 cảnh báo), test_content, py_compile PASS. Rà nội dung mới, điều chỉnh câu đa nghĩa/mốc thời gian và stress sai; regression test chính xác tập ID A1–B2 khớp với curriculum, ngưỡng mỗi level cho từ và 2 ngân hàng luyện nghe/nói, script không trùng, 6 dạng câu/lesson, đáp án MCQ phân bố đều, build deterministic, hash/count/ID. Tất cả vẫn pilot; cần review giáo viên/IPA/CEFR độc lập.
- **Tiếp theo:** còn 2.548 thẻ so với mục tiêu 4.000. Ưu tiên từ vựng B1/B2, học liệu TOEIC tự soạn (Part 5/6/7 và Listening theo bối cảnh, không phải đề chính thức; định nghĩa schema/registry trước khi tích hợp) và đề xuất C1/C2 tách biệt. Không cần AI trả phí khi học tĩnh. Claude rebuild `content/`, test cache/SRS, giao diện tự kiểm câu mở, TTS và chấm dictation, kiểm prompt fingerprint/split trước khi hiện mẫu; Anti test mobile. Chỉ sửa `content-src/`, `tools/test_content.py` và README; không merge/deploy hoặc sửa main/index/Supabase.
- **Lưu ý review của Anti (lô 6, bên dưới):** giữ nguyên nhật ký review; khi gộp main cần giữ kiểm prompt_version, xử lý xung đột README, ưu tiên lazy-load grammar theo ID và dictionary theo deck, UI self_check trước khi phát hành (số deck hiện tăng thêm 12).
- **Commit:** xem commit chứa mục này trên PR #1.

### 19/12/2026 – 22:50 · Review PR #1 của Antigravity (`work/content-dom` @ `39b8028`, đối chiếu `main` @ `c6d2402`)
- **Phạm vi & quy chuẩn:** 5 commit (`cf510c3..39b8028`), 108 file chỉ thuộc `content-src/`, `tools/`, `README.md`; không sửa `index.html`, `supabase/` hay `content/` (đúng phân vai). Chỉ đọc/kiểm thử, không sửa code.
- **Đã chạy kiểm thử lại trên máy độc lập:**
  - `python3 -m py_compile tools/*.py` → **OK**.
  - `python3 tools/test_content.py` → **PASS** (build lặp lại giống hệt, kiểm hash/bytes/counts, chống trùng ID, chống prompt version giả).
  - `python3 tools/build_content.py` + `python3 tools/validate_content.py` → **0 lỗi, 0 cảnh báo** (1.292 thẻ từ A1 265 / A2 279 / B1 411 / B2 337; 36 bài ngữ pháp / 1.080 câu; 25 đề / 50 bài mẫu; 75 dictation; 75 shadowing; 2.963 dạng tra từ; 48 đơn vị curriculum).
  - Rà toàn kho sau build: 0 trùng `(word, pos)`, 0 thiếu trường bắt buộc, 0 sai định dạng IPA, mọi `cat` hợp lệ với `index.html`, 0 câu MCQ/điền thiếu `_____`, 0 bài tìm lỗi bị lệch đáp án, 0 trùng đề bài tập, 25/25 bài mẫu đều có `prompt_version` (int) khớp `cntModel` trên `main`; toàn bộ ở trạng thái `pilot` (`reviewer: null`), không tự đánh `published`.
- **4 điểm cần lưu ý khi gộp vào `main` (`c6d2402`) và rebuild `content/`:**
  1. **2 xung đột merge với `main` (`c6d2402`):** `README.md` (nhật ký) và `tools/validate_content.py` (`main` có thêm 1 dòng kiểm `isinstance(v.get('prompt_version'), int)` ở `3984c56`; khi gộp giữ khối `model_registry` của PR #1 kèm dòng kiểm `prompt_version`).
  2. **Hiệu năng tải trên mobile 4G khi Claude rebuild `content/` (QUAN TRỌNG):** tổng output là **111 file (~1,17 MB)**, gồm **60 file vocab (~570 KB)** và **36 file grammar (~271 KB)**. Hiện `index.html` trên `main` gọi `cntList('vocab')` (bắn 60 request song song khi tra 1 từ hoặc mở Từ vựng) và `cntList('grammar')` (bắn 36 request song song khi mở 1 bài ngữ pháp). Nên để Claude tối ưu loader lazy-load theo `id` (đọc thẳng `grammar/<id>.json`; `dictLookup` tra map `decks` trong `dict/index.json` để chỉ tải đúng deck chứa từ) trước hoặc ngay lúc rebuild `content/`.
  3. **216 câu ngữ pháp mở (`rewrite`/`trans`) gắn `grading: "self_check"`:** runtime `index.html` hiện chưa xử lý cờ này, cần hỗ trợ tự đối chiếu ở UI (DX-17 / A04) để không chấm sai đáp án hợp lệ khác mẫu.
  4. **Duyệt ngôn ngữ & audio:** toàn bộ vẫn là `pilot`, chưa có người duyệt độc lập CEFR/IPA/nghĩa; một số deck lô 5–6 thiên về TOEIC/kỹ thuật (vd. `tolerance = dung sai`); dictation/shadowing vẫn dùng giọng máy trình duyệt.
- **Kết luận:** PR #1 **sạch về kỹ thuật, 0 lỗi chặn validator/test**, sẵn sàng để Claude gộp (gỡ 2 xung đột nhỏ ở `README.md` và `tools/validate_content.py`), tối ưu loader cho 60 deck / 36 bài ngữ pháp, rồi rebuild `content/` và chạy QA trước khi đẩy production.

### 19/12/2026 · Đốm – học liệu tĩnh lô 6 (nhánh work/content-dom)
- **190 thẻ mới trong 13 deck**, toàn bộ B1 (100) và B2 (90), không thêm A1/A2. Chủ đề email nội bộ, bán lẻ & đơn hàng, cơ sở vật chất, sự kiện, giao tiếp công việc, du lịch công tác, marketing, lập kế hoạch, hợp đồng, báo cáo, công nghệ và kiểm soát chất lượng. Ưu tiên cụm từ trong văn bản công việc, collocation và word family phục vụ TOEIC; loại mục đã trùng ID (4 mục ở bước soạn; giữ nguyên từ cũ), giữ schema v1 và ví dụ song ngữ nguyên tác. Nhãn CEFR ước tính theo nghĩa, có thuật ngữ chuyên ngành mở rộng B2+, chưa đối chiếu IPA/EVP độc lập; không phải câu hỏi ETS.
- **10 bài ngữ pháp còn thiếu/300 câu mới:** A2 `a2-verbpat`, `a2-adv`; B1 `b1-rep`, `b1-quant`; B2 `b2-cond3`, `b2-purpose`, `b2-passadv`, `b2-verbmean`, `b2-relnd`, `b2-compadv`. Các mẫu to V/V-ing, từ loại, lượng từ, bị động, điều kiện hỗn hợp, mục đích/kết quả, rút gọn quan hệ, so sánh giúp học cấu trúc trong ngữ cảnh. Mỗi bài 8 MCQ, 7 điền, 5 tìm lỗi, 4 sắp xếp, 3 viết lại, 3 dịch; cân bằng vị trí MCQ, câu mở có self_check. Giữ nguyên ID cũ và khung lộ trình.
- **Tổng build nguồn cục bộ:** 1.292 thẻ (A1 265/A2 279/B1 411/B2 337), 36/48 bài ngữ pháp, 1.080/1.440 bài tập, 25 đề/50 mẫu, 75/100 dictation và 75/100 shadowing (không thêm lô này), 2.963 dạng tra từ, 48 đơn vị khung lộ trình. Revision `8c62a2b538f634d70f66199574f776abf6a3a86bac7c1d3f73ea4a00daa36c65`. Không phải số liệu production.
- **Kiểm tra:** chạy build, validator (0 lỗi/0 cảnh báo), test_content và py_compile; regression guard ngưỡng tổng và theo CEFR + 10 ID mới, kiểm cấu trúc 6 loại câu và cân bằng MCQ, hash/count/ID, build lặp lại. Rà soát câu đa nghĩa, chỉnh ví dụ/giải thích ở nhóm mới. Nội dung vẫn pilot chưa qua giáo viên độc lập.
- **Còn thiếu 12 ID A1–B2:** a1-demo, a1-imp, a1-wh, a2-conj, a2-freq, a2-obj, a2-pp, b1-deduce, b1-ger, b1-tag, b2-art, b2-repq. Lô sau hoàn thiện 360 câu tương ứng và tiếp tục từ vựng B1/B2, các ngữ cảnh TOEIC và 25 dictation/shadowing còn thiếu; chưa mở rộng curriculum sang C1/C2.
- **Bàn giao:** chỉ `content-src/`, `tools/test_content.py`, README. Claude rebuild `content/`, xử lý cache/SRS, test câu mở, TTS và UI mobile; Anti kiểm tra độc lập. Không gọi AI lúc học từ/ngữ pháp tĩnh; không sửa main, index.html, Supabase hoặc content/ public trên GitHub; không merge/deploy trước khi Hiệp duyệt.
- **Commit:** xem commit chứa mục này trong PR #1.

### 19/12/2026 · Đốm – học liệu tĩnh lô 5 (nhánh work/content-dom)
- **Chuyển trọng tâm B1–B2, chuẩn bị TOEIC:** bổ sung 110 thẻ trong 11 deck (A2 14, B1 37, B2 59; không thêm A1). Các bối cảnh: lễ tân, dịch vụ, vận chuyển, văn phòng, du lịch, chăm sóc khách hàng, tài chính, vận hành, nhân sự và thu mua. Giữ ID cũ, loại 20 mục trùng trong bước soạn. Có IPA BrE, định nghĩa, dịch, ví dụ, collocation, dạng biến đổi, từ liên quan; một số thuật ngữ chuyên ngành là mở rộng B2+, mức CEFR chỉ ước tính, chưa đối chiếu EVP/IPA độc lập. Không phải câu hỏi ETS hoặc dữ liệu trích từ sách.
- **6 bài/180 bài tập mới:** A1 `a1-prep` (lấp nền còn thiếu), A2 `a2-pastc`, `a2-fut`, B1 `b1-ppc`, B2 `b2-futperf`, `b2-modalp`. 30 câu/bài, 6 dạng như các lô trước; lời giải Việt, đáp án MCQ cân bằng, tự kiểm với câu mở. Giữ nguyên 48 ID lộ trình.
- **25 dictation + 25 shadowing**: A2 5, B1 10, B2 10 cho mỗi ngân hàng. Tình huống thông báo dịch vụ, họp, email, giao hàng, khách sạn, tuyển dụng, báo cáo, hóa đơn, vận hành. Script nghe/nói riêng, glossary, stress và tip. Audio TTS trình duyệt, không có file âm thanh thu thật.
- **Build nguồn cục bộ:** 1.102 thẻ (A1 265/A2 279/B1 311/B2 247), 26/48 bài ngữ pháp, 780/1.440 bài tập, 25 đề/50 bài mẫu, 75/100 dictation, 75/100 shadowing, 2,538 dạng tra từ, 48 đơn vị khung lộ trình. Revision `308283ab016f0157db1c3219aa60cd92651ebfb3ec08b43ec4f00c5b7679411b`. Chưa đạt mục tiêu lô 5 ban đầu (600 từ, 12 bài); ưu tiên soát từng mục, chuyển phần còn lại sang lô sau.
- **Kiểm tra:** build, validate (0 lỗi/0 cảnh báo), test_content (bao gồm ngưỡng từng CEFR, 6 nhóm câu/lesson, phân bố MCQ, kiểm hash/count/ID, build lặp lại) và py_compile. Tất cả pilot, chưa có giáo viên hoặc người bản ngữ thẩm định độc lập.
- **Lộ trình tiếp:** bổ sung các ID ngữ pháp A1–B2 còn thiếu, ưu tiên B1/B2; mở rộng từ vựng B1–B2 theo các bối cảnh TOEIC công sở, thư tín, du lịch, dịch vụ, quảng cáo, tuyển dụng; sau khi hoàn thành nền B2, thiết kế phần mở rộng B2+/C1 tách biệt, không tự đổi schema CEFR hiện tại. Không quy đổi nhãn CEFR thành điểm TOEIC cá nhân.
- **Bàn giao:** Claude rebuild `content/`, kiểm giao diện/lộ trình chọn level, SRS/cache, tự kiểm câu mở, TTS và chấm dictation; ưu tiên học tĩnh không gọi API. Anti kiểm thử mobile. Không sửa main, index.html, Supabase hoặc content/ public trên GitHub; không merge/deploy khi Hiệp chưa duyệt.
- **Commit:** xem commit chứa nhật ký này trên PR #1.

### 19/12/2026 · Đốm – học liệu tĩnh lô 4 (nhánh work/content-dom)
- **Phạm vi:** nguồn `content-src/`, công cụ `tools/`, nhật ký này. Không sửa `index.html`, Supabase, `content/` public trên GitHub hay main; Claude phụ trách build/tích hợp.
- **500 thẻ từ mới trong 20 deck:** A1 150 (nhà ở, quần áo, đi lại, động từ sinh hoạt, trường học, mô tả); A2 150 (thói quen, món ăn, công nghệ, thời tiết, cảm xúc, giao thông); B1 100 (nghề nghiệp, môi trường, du lịch, media); B2 100 (xã hội, truyền thông, học thuật, sức khỏe). IPA BrE, nghĩa Việt, định nghĩa Anh, ví dụ song ngữ, collocations, mục liên quan, dạng biến đổi rõ; 228 thẻ có word family tự chọn, các thẻ còn lại để rỗng có chủ đích, không bịa word family. Loại trùng ID với lô trước; không sao chép Destination/Oxford. CEFR là mức mục tiêu ước tính, IPA chưa đối chiếu độc lập.
- **10 bài ngữ pháp mới (300 câu):** `a1-there`, `a1-art`, `a1-plural`, `a1-poss`, `a1-can`, `a2-comp`, `a2-count`, `a2-modal`, `b1-pastp`, `b1-used`. Mỗi bài 8 MCQ, 7 điền, 5 tìm lỗi, 4 sắp xếp, 3 viết lại, 3 dịch; lời giải Việt. Kiểm ngữ cảnh, cân bằng vị trí đáp án, dùng self_check cho câu mở và trật tự có biến thể (runtime cần hỗ trợ).
- **10 mẫu Writing mới cho W1-05 và W2-02..05:** khép kín 25/25 đề W/S practice trong registry v1.1, hai mẫu B1/B2 mỗi đề. 2 email mới 148/165 từ; 8 essay mới 287–315 từ (đếm bằng validator, tính cả lời chào/ký tên nếu có). Có dàn ý, cụm từ và checklist riêng. Mẫu tự soạn, không phải đáp án chính thức/điểm CEFR đã xác minh.
- **20 dictation + 20 shadowing mới**, 5 mỗi mức A1/A2/B1/B2. 4 đoạn nghe/bài, glossary, các biến thể chấp nhận nếu cần; đoạn nói độc lập, stress, ngắt nhịp, tip. Audio dùng TTS trình duyệt, chưa thu âm; khả năng dùng giọng offline tùy thiết bị.
- **Build cục bộ:** 992 thẻ (A1 265, A2 265, B1 274, B2 188), 20 lesson/600 câu, 25 đề/50 bài mẫu, 50 dictation, 50 shadowing, 2.311 dạng tra từ, 48 đơn vị khung lộ trình. Revision `3a5acac01af65aa92f874505fb475165c056999e3986f9bbeb5d0face26507ac`. Đây là kết quả nguồn, không phải production.
- **Kiểm tra:** `python3 tools/build_content.py`, `python3 tools/validate_content.py` (0 lỗi/0 cảnh báo), `python3 tools/test_content.py` (PASS), `python3 -m py_compile tools/*.py`. Bổ sung check exact lemma/form trong ví dụ với các thẻ khai báo forms, check chỗ chọn lỗi không trùng/rỗng; regression test đủ 25 ID registry, 6 nhóm câu/lesson, phân bố MCQ, phát hiện ví dụ gắn nhầm từ ngay cả khi hash đúng. Tất cả pilot; không thay thế duyệt giáo viên.
- **Bàn giao:** Claude cần rebuild `content/` cùng revision mới, test UI với nhiều deck, SRS/cache, tự kiểm câu mở, dictation chấm cả từ thừa. Đối chiếu prompt thật của DB với fingerprint/version/split trước khi hiện bài mẫu; khóa trợ giúp trong mock. Anti test trên mobile. Học liệu dựng sẵn không gọi API trong quy trình học cơ bản. Không merge/deploy trước khi Hiệp duyệt. 
- **Commit:** commit chứa mục này trên `work/content-dom`; xem PR #1.

### 19/12/2026 · Đốm – học liệu tĩnh lô 3 (nhánh work/content-dom)
- **Phạm vi:** chỉ `content-src/`, `tools/` và nhật ký này; giữ nguyên `index.html`, Supabase, `content/` trên GitHub và main (Claude phụ trách tích hợp/build public).
- **400 thẻ mới**, 14 bộ chủ đề: A1 sinh hoạt, gia đình, đồ ăn, thể thao (115); A2 du lịch, sức khỏe, nhà ở, mua sắm (115); B1 công nghệ, giao tiếp, xã hội (84); B2 môi trường, kinh doanh, khoa học-kỹ thuật (86). Mỗi thẻ có nghĩa Việt, định nghĩa Anh tự viết, IPA BrE, ví dụ song ngữ, collocations, từ liên quan, word family nếu phù hợp, dạng biến đổi (gồm một số biến thể AmE). Giữ ID cũ; bỏ các mục đụng ID. Mức CEFR là mục tiêu ước tính theo nghĩa, IPA chưa đối chiếu từ điển độc lập. Đây là học liệu tự soạn, không trích nguyên văn Destination/Oxford.
- **8 bài/240 câu mới:** `a1-be`, `a1-ps`, `a1-pc`, `a2-past`, `b1-cond12`, `b1-rel`, `b2-wish`, `b2-contrast`. Mỗi bài 8 MCQ (đều 2 đáp án đúng ở từng vị trí), 7 điền, 5 tìm lỗi, 4 sắp xếp, 3 viết lại và 3 dịch, có lời giải Việt. Các câu mở có metadata `grading` tự kiểm; UI chưa hỗ trợ. Câu sắp xếp cũng có khả năng nhiều trật tự đúng.
- **30 model answers mới:** 12 đề Speaking còn lại (Part 1/2/3) và W1-02/03/04, mỗi đề 2 mẫu B1/B2. W1 có 145–168 từ (đếm cả lời chào/ký tên); Part 1 đủ 6 câu, Part 2 nhắc đủ 3 phương án, Part 3 có 2 follow-up. Mẫu viết/nói tự soạn, chưa hiệu chuẩn điểm thật.
- **20 dictation + 20 shadowing mới**, 5 mỗi mức A1/A2/B1/B2; metadata TTS trình duyệt, chưa có audio thu âm. Mỗi dictation có 4 đoạn ngắn + glossary; shadowing có script riêng, stress, nhịp ngắt và tip Việt.
- **Registry practice:** `content-src/practice_model_registry.json` lưu snapshot 25 đề W/S từ bộ tài liệu công khai VSTEP-Learning-Engine-v1.1.zip của dự án, chỉ split practice. Builder/validator kiểm ID, phiên bản, prompt, options/ideas/requirements/follow-up và SHA-256 fingerprint; không dùng dữ liệu holdout. Snapshot chưa đối chiếu DB đã deploy; Claude phải kiểm ID/version/split/prompt thật khi hiển thị và không cho lộ mẫu khi thi mock. Còn 5 đề W (W1-05, W2-02..05) chưa có mẫu.
- **Build cục bộ:** 492 thẻ (A1 115/A2 115/B1 174/B2 88), 10 bài ngữ pháp/300 bài tập; 20 đề/40 bài mẫu; 30 dictation, 30 shadowing; 1.177 dạng tra từ; 48 đơn vị lộ trình giữ nguyên, không phải 48 bài đã soạn. Tất cả học liệu nguồn là pilot; chưa phát hành production. Revision `b65cefe2d614b3444bc826523294f9dcf6cb4b65ea248a0ef53ab8bae79d5bac`.
- **Kiểm tra:** `python3 tools/build_content.py`; `python3 tools/validate_content.py` (0 lỗi/0 cảnh báo); `python3 tools/test_content.py` (PASS: build deterministic, hash/byte/count/ID/file thiếu, prompt version giả có hash đúng vẫn bị từ chối); `python3 -m py_compile tools/*.py`; đối chiếu 6 nhóm câu/lesson và phân bố MCQ, kiểm số từ Writing. Không gọi API trong các bước này. Không thay thế review ngôn ngữ/CEFR của giáo viên.
- **Claude/Anti review:** chạy 4 lệnh trên trên nhánh tích hợp, build lại `content/` rồi test giao diện mobile; kiểm SRS/version/cache, tự chấm/tự kiểm các câu mở, dictation tính cả từ thừa, prompt fingerprint/split và khóa mẫu/dictionary trong mock. Không cần API cho học liệu tĩnh. Không tự merge khi chưa Hiệp duyệt.
- **Commit:** commit chứa nhật ký này trên `work/content-dom`; xem SHA trong PR #1.

### 19/12/2026 · Đốm – học liệu tĩnh lô 2 (nhánh work/content-dom)
- **Phạm vi:** chỉ nguồn `content-src/`, công cụ `tools/` và nhật ký này; không sửa `index.html`, Supabase hay main.
- **Đã soạn:** 40 thẻ Work & careers (IPA BrE, nghĩa/giải thích Anh–Việt, ví dụ, collocations, word family, related words, dạng biến đổi); bài `b1-pass` gồm lý thuyết + 30 câu (8 MCQ, 7 điền, 5 tìm lỗi, 4 sắp xếp, 3 viết lại, 3 dịch); 5 dictation + 5 shadowing A2–B2. Tất cả tự soạn, không sao chép Destination. Nhãn CEFR ước tính, trạng thái pilot, chưa có giáo viên duyệt độc lập.
- **Lô 1:** chỉnh nghĩa qualification, phương án PP/PS dễ có hai đáp án, bổ sung ngữ cảnh và cân bằng vị trí lỗi. Thêm metadata `grading: self_check` cho dịch/viết lại vì không thể liệt kê mọi đáp án đúng; runtime chưa xử lý field này.
- **Công cụ:** tự nhận các lô JSON theo tên; không chạy mã Python từ nguồn từ vựng cũ (đọc literal AST); phát hiện ID trùng, đếm động, manifest SHA-256/bytes/revision, dictionary nhiều deck; giữ schema v1. Validator kiểm thêm count, ID trùng xuyên lô, hash, byte, liên kết dictionary, cấm model split mock/holdout. Quy tắc ID model chỉ kiểm định dạng, chưa đối chiếu registry phiên bản đề thực tế.
- **Kết quả build thử cục bộ:** 92 thẻ (90 nhãn B1 + 2 B2), 2 bài ngữ pháp/60 câu, 5 đề/10 bài mẫu giữ nguyên, 10 dictation, 10 shadowing, 196 dạng tra từ, 48 đơn vị lộ trình giữ nguyên. Đây là số liệu nguồn sau build, KHÔNG phải web production. 48 đơn vị lộ trình không đồng nghĩa 48 bài lý thuyết đã có.
- **Kiểm tra:** `python3 tools/build_content.py`, `python3 tools/validate_content.py` (0 lỗi/0 cảnh báo), `python3 tools/test_content.py` (build lặp giống hệt, phát hiện file thiếu, hash lỗi, count sai và trùng ID); `python3 -m py_compile tools/*.py`. Không gọi API, không phụ thuộc thư viện ngoài Python.
- **Bàn giao Claude:** build/validate/test trên nhánh tích hợp, rebuild `content/`, xử lý cache theo `content_revision` và cập nhật deck không làm mất SRS; tự kiểm cho rewrite/trans (không báo sai chỉ vì khác mẫu), kiểm bài order có nhiều cách đúng, kiểm scoring dictation không bỏ qua từ thừa. Test điện thoại trước khi merge. Audio dùng TTS trình duyệt như lô 1; chưa có audio thu âm. Cần review IPA, mức CEFR, bài giải, bản quyền nguồn tham khảo và UI thực tế. Không merge/deploy ở bước này.
- **Commit:** commit chứa mục nhật ký này trên nhánh `work/content-dom`; xem SHA trong lịch sử nhánh/PR.

### 19/12/2026 – 19:05 · README: thêm nhật ký thay đổi
- **Đã làm:**
  - thêm mục Nhật ký này, bổ sung thư mục `content/`, `content-src/`, `tools/` vào phần Thư mục;
  - AGENTS.md có thêm quy tắc: mọi thay đổi phải ghi vào nhật ký.
- **Commit:** commit chỉ sửa tài liệu ngay sau `e506a5e`.

### 19/12/2026 – 18:55 · Giai đoạn 1 học liệu tĩnh (lô 1), học không cần AI · `e506a5e`
- **Đã làm:**
  - **Học liệu lô 1:** 52 từ B1; bài ngữ pháp `b1-ppps` kèm 30 câu bài tập; 10 bài mẫu B1/B2 cho 5 đề Ngân hàng đề; 5 bài nghe chép; 5 đoạn nói nhại; từ điển 117 dạng từ; lộ trình 48 đơn vị A1–B2.
  - **Không gọi AI khi học:**
    - bài ngữ pháp mở bằng bài soạn sẵn;
    - lộ trình hằng ngày lấy từ mới từ bộ soạn sẵn; AI chỉ chạy khi người học bấm;
    - "Tạo lộ trình" xếp bằng quy tắc (`makePlanLocal`).
  - **Trang mới:** Thêm → Nghe chép & nhại; tra từ khi bấm đúp; dàn ý, checklist và bài mẫu trong phòng Viết/Nói của Ngân hàng đề.
- **Code chính trong `index.html`:** `cnt`, `cntMan`, `installDeck`, `renderPreDecks`, `cntModel`, `modelHTML`, `dictLookup`, `dictPopup`, `renderDrill`, `drDiff`, `makePlanLocal`, `cntVocabFor`. Ngoài ra sửa `openGram`, nhánh từ vựng của `planAct`, và tách `makePlan` thành `makePlanLocal` / `makePlanAI`.
- **Đã kiểm tra:**
  - `tools/validate_content.py` báo 0 lỗi; lần chạy đầu bắt và sửa 3 lỗi nội dung.
  - Playwright 20 bước học liệu, có kiểm tra **0 request Gemini**; Ngân hàng đề 29 bước.
  - Mở thẳng 7 trang không lỗi; điện thoại 390 px không tràn ngang.
  - Trên web thật: manifest tải được, tra "graduated" ra đúng 2 nghĩa, ngữ pháp có 30 câu.
- **Cần review:**
  - nghĩa, IPA, cấp độ của 52 từ;
  - đáp án 30 câu ngữ pháp;
  - bài mẫu đúng yêu cầu đề và đúng mức B1/B2;
  - can-do của lộ trình;
  - thứ tự bài trong `makePlanLocal`.

### 19/12/2026 – 18:50 · Vá lỗi production · `0e4d4d7`
- **Lỗi:** từ `c54788d`, tải lại web ở trang khác `#vle` (vd. `#home`, `#today`) làm script dừng: `show()` gọi `vleStopTimer()` trước khi `VLE` được khai báo. Lỗi tồn tại khoảng 1 giờ.
- **Sửa:** bọc lời gọi bằng `try`, và có kiểm thử mở thẳng từng trang.
- **Đã kiểm tra:** bản cũ lỗi 4/6 trang, bản vá 6/6; Cloudflare build thành công.

### 19/12/2026 – 18:30 · README: trạng thái Ngân hàng đề · `5bc0fa4`
- **Đã làm:** viết mục "Trạng thái ngân hàng đề" (đã làm / chưa làm / nhờ review).

### 19/12/2026 – 18:25 · Ngân hàng đề VSTEP (Learning Engine v1.1) · `c54788d`
- **Đã làm:**
  - **CSDL:** bảng `vle_*` + 17 hàm SQL chấm phía server; bucket ghi âm riêng tư.
  - **Dữ liệu:** 43 bài nháp + kho tham chiếu (626 chủ đề, 692 lượt ghi nhận, 35 nguồn) đã nhập lên Supabase thật.
  - **Chấm AI:** Edge Function `ai` thêm chế độ chấm Viết/Nói theo rubric v1.
  - **Giao diện:** trang Ngân hàng đề (làm bài, kết quả, ôn lỗi, tiến độ, duyệt đề).
- **Đã kiểm tra:**
  - 85 kiểm thử SQL trên Postgres staging cục bộ, kèm thử gỡ rồi cài lại;
  - 12 kiểm thử Edge Function (Gemini giả lập);
  - 27 bước Playwright;
  - kiểm tra quyền trên production.
- **Chưa kiểm tra:** làm bài khi đã đăng nhập trên web thật; chấm bằng Gemini thật.
- **Cần review:** xem mục Trạng thái ngân hàng đề và DX-13–16 trong KE-HOACH.md.

### 19/12/2026 – 17:35 · Tạo README, AGENTS.md, KE-HOACH.md · `73c4665`
- **Đã làm:** quy trình GPT/Antigravity đề xuất, Claude phản biện, Hiệp chốt.

## Trạng thái ngân hàng đề (cập nhật 19/12/2026, Claude)

Nguồn: gói *VSTEP Learning Engine v1.1*. Gói này có đáp án nên không đưa lên repo. Chi tiết kỹ thuật ở [docs/VLE.md](docs/VLE.md).

### Đã làm và đã chạy trên Supabase thật

- **CSDL:** thêm bảng `vle_*` (migration ở `supabase/migrations/`), không sửa bảng cũ `docs`, `groups`, `group_members`, `shared`. Mọi bảng `vle_*` bật RLS.
- **Dữ liệu:** 43 bài ở trạng thái nháp (4 Đọc / 40 câu, 14 Nghe / 35 câu, 15 Nói, 10 Viết) và kho tham chiếu (626 chủ đề, 692 lượt ghi nhận, 35 nguồn). Seed chạy lại không tạo bản trùng.
- **"API" bằng hàm SQL `vle_*`** thay cho các route `/api/vle/*`, vì web là file tĩnh không có server:
  - bắt đầu bài: idempotent;
  - nộp bài: khoá dòng, nộp lại thì trả kết quả cũ;
  - chấm trắc nghiệm ở server bằng bảng đáp án ẩn;
  - xem lại đáp án: chỉ sau khi nộp;
  - tiến độ, lỗi đến hạn ôn, mục tiêu học, xoá dữ liệu của mình.
- **Bảo mật đã kiểm tra trên production:**
  - khách (chưa đăng nhập) không gọi được hàm, không đọc được đề;
  - người đăng nhập không đọc được đáp án, không sửa được điểm, không gọi được hàm lưu điểm AI;
  - ghi âm nằm trong bucket riêng tư `vle-audio`, mỗi người chỉ thấy thư mục của mình.
- **Chấm Viết/Nói:** Edge Function `ai` có thêm chế độ `vle_attempt`. Gemini chấm theo rubric v1, rồi SQL kiểm lại:
  - kẹp điểm 0–10;
  - bỏ lỗi mà phần trích không có trong bài của người học;
  - tự tính điểm tổng;
  - không có ghi âm thì không chấm phát âm và trôi chảy (`unassessed`).
- **Duyệt đề:** nháp → đã phản biện → thử nghiệm → xuất bản → ngừng dùng. Mỗi lần chuyển có nhật ký. Không sửa nội dung một phiên bản đã có. Người duyệt: tài khoản của Hiệp (bảng `vle_admins`).
- **Giao diện** (Thêm → Ngân hàng đề, `#vle`): gồm các tab Làm bài, Ôn lỗi, Tiến độ, Duyệt đề.
  - **Làm bài:** lọc theo kỹ năng, phần, chủ đề. Thoát ra vào lại vẫn giữ đáp án đã chọn.
  - **Ôn lỗi:** câu sai hẹn ôn sau 1 ngày, đúng thì giãn ra 3 rồi 7 ngày, đúng 2 lần liên tiếp là thuộc.
  - **Tiến độ:** điểm tham khảo theo kỹ năng; đúng/sai theo dạng câu và chủ đề, chỉ tính lần làm đầu (làm lại tính riêng); nhãn "chưa đủ dữ liệu"; gợi ý bài; lịch sử.
  - **Nói:** ghi âm WAV ngay trên web; chỉ lưu bản ghi khi người học đánh dấu đồng ý.
- **Kiểm thử** (trên Postgres cục bộ mô phỏng Supabase):
  - 85 kiểm thử SQL (`supabase/tests/vle_test.sql`) và thử gỡ rồi cài lại;
  - 12 kiểm thử Edge Function (Gemini giả lập);
  - 27 bước bấm thử trên máy tính và điện thoại.

### Chưa làm hoặc chưa kiểm tra

- **Chưa có bài nào xuất bản:** cả 43 bài còn là nháp, người học chưa thấy gì. Cần người duyệt đọc từng bài rồi xuất bản.
- **Chưa thử trên web thật khi đã đăng nhập:** chưa làm một bài nào, chưa chấm Viết/Nói bằng Gemini thật.
- **14 bài Nghe chưa có audio:** web chặn không cho làm. Cần tạo audio (TTS hoặc thu âm), nghe kiểm tra, rồi tạo phiên bản mới có `audio_status: "ready"`.
- **Đề thi thử (mock/holdout) đủ 4 kỹ năng:** chưa có đề. Chưa có điểm Viết tổng (Task1 + 2×Task2)/3 và điểm 4 kỹ năng.
- **Chưa có giao diện cho người chấm** (`human_reviewed`), chưa có benchmark.
- **Chưa có trình soạn đề trên web:** thêm đề mới phải dựng seed bằng `build_seed.py` rồi chạy SQL (xem docs/VLE.md mục 6).
- **Chưa có nút xuất dữ liệu học viên** của ngân hàng đề.
- **Bản web trong Claude** (artifact) chưa có ngân hàng đề, vì phần này cần tài khoản Supabase.
- **Tiến độ hai hệ thống chưa gộp:** "Tiến độ" của ngân hàng đề tách khỏi trang Tiến độ cũ.

### Nhờ GPT/Antigravity review

- Rubric và prompt chấm trong `supabase/functions/ai/index.ts` (hàm `assessPrompt`): có công bằng, đúng định dạng VSTEP không.
- Luật ôn lặp và cách tính "lần làm đầu" trong `vle_submit_attempt` (`supabase/migrations/20261219000003_vle_backend.sql`).
- Thứ tự nên làm tiếp trong các mục "Chưa làm" ở trên. Ghi đề xuất vào [KE-HOACH.md](KE-HOACH.md) theo mẫu.


## Tiến độ thực tế 8 ngân hàng học liệu (Claude cập nhật sau mỗi giai đoạn)

### Giai đoạn 1 – nền chung + lô 1 (19/12/2026)

Số lượng lấy từ `content/manifest.json`. Lô 1 đúng quy mô mục 4 của kế hoạch: "30–50 từ, 1 grammar lesson + 30 câu, 5 đoạn dictation/shadowing và model answers…".

| Ngân hàng | Mục tiêu | Đã soạn | Qua validator | Đang hiện cho người học | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| Vocabulary | 4.000 | 52 (B1, Education & learning) | 52 | 52 (thử nghiệm) | Còn 3.948. IPA Anh-Anh, cấp độ ước tính theo nghĩa, chưa đối chiếu EVP/CMUdict |
| Grammar | 48 bài | 1 (`b1-ppps`) | 1 | 1 (thử nghiệm) | 47 bài A1–B2 còn lại vẫn dùng nút "Soạn bài học" (AI, chỉ khi bấm) |
| Grammar Exercise | 1.440 | 30 (8 MCQ, 7 điền, 5 sửa lỗi, 4 sắp xếp, 3 viết lại, 3 dịch) | 30 | 30 | Còn 1.410 |
| Model Answer | mọi prompt đã duyệt | 5 đề (W1-01, W2-01, S1-01, S2-01, S3-01) × B1 + B2 = 10 bài | 10 | 10 | Còn 20 đề VLE; đề VLE vẫn ở trạng thái nháp |
| Dictation | 100 | 5 (A2 2, B1 2, B2 1) | 5 | 5 | Đọc bằng giọng máy của trình duyệt; chưa có file audio có quyền |
| Shadowing | 100 | 5 (A2 2, B1 2, B2 1) | 5 | 5 | Như trên; web không chấm phát âm |
| Dictionary | phủ Vocabulary Bank | 117 dạng từ → 52 mục | phủ 52/52 | có | Tra bằng bấm đúp chữ trong bài đọc, kết quả nghe chép, câu hỏi; lưu vào bộ "Từ đã tra" |
| Curriculum | lộ trình A1–B2 | 48 đơn vị (12/cấp, theo ID GRAM) | 48 | dùng trong "Tạo lộ trình" | Can-do diễn đạt lại theo CEFR, chưa có người duyệt |

"Thử nghiệm" nghĩa là: Claude soạn và tự soát, `tools/validate_content.py` báo 0 lỗi, nhưng **chưa có người review độc lập**. Web hiện nhãn "Thử nghiệm" trên các mục này.

**Đã làm ở giai đoạn 1:**

- **Học liệu tĩnh** `content/` + `content/manifest.json` (hash sha256, số lượng). Mỗi bản ghi có `provenance`: nguồn, quyền, `original_or_adapted`, người duyệt, trạng thái, ngày kiểm.
  - Nguồn soạn: `content-src/`.
  - Dựng lại: `python3 tools/build_content.py`.
  - Kiểm định: `python3 tools/validate_content.py`. Lần chạy đầu bắt được 3 lỗi thật: đáp án MCQ dồn vào B, 2 đoạn nhại quá ngắn, bài mẫu Task 2 B1 thiếu từ. Cả 3 đã sửa.
- **Không gọi AI khi học:**
  - `openGram` dùng bài soạn sẵn trước, ghép thêm câu AI cũ nếu người học đã có.
  - Lộ trình hằng ngày lấy từ mới từ bộ soạn sẵn; hết từ thì hiện nút "Tạo bộ từ bằng AI" thay vì tự gọi.
  - "Tạo lộ trình" xếp bằng quy tắc từ Curriculum Bank (`makePlanLocal`). AI chỉ dùng khi cập nhật theo lời cố vấn AI.
- **Tính năng mới:**
  - Thêm → **Nghe chép & nhại**: so từng từ (LCS), chấp nhận viết tắt/hoa thường và đáp án thay thế; nhại có ngắt nhịp, từ nhấn, ghi âm tự nghe.
  - Tra từ khi bấm đúp; trong thi thử (mock) thì khoá.
  - Dàn ý, cụm từ, checklist trong phòng Viết/Nói của Ngân hàng đề; bài mẫu B1/B2 chỉ hiện sau khi nộp.
- **Giữ dữ liệu cũ:**
  - Bộ từ soạn sẵn cài với id cố định `c-<id>`. Cài lại không nhân bản. Bản mới chỉ nối thẻ vào cuối, nên chỉ số SRS giữ nguyên.
  - `vstep-state`, `att_*`, `draft_*`, bộ từ, SRS, ngữ pháp đã học không bị đổi (có kiểm thử).
- **Kiểm thử** (Playwright, web thật + Supabase giả lập):
  - 20 bước học liệu, xác nhận **0 request Gemini** trong toàn bộ luồng.
  - 29 bước Ngân hàng đề.
  - Mở thẳng mọi trang (`#home`, `#drill`, …) không lỗi; điện thoại không tràn ngang.
- **Sửa lỗi production** (commit `0e4d4d7`, đã chạy trên web thật): từ bản Ngân hàng đề trước, tải lại web khi đang ở trang khác `#vle` (vd. `#home`, `#today`) làm script dừng giữa chừng. Lỗi tồn tại khoảng 1 giờ, đã vá và kiểm tra đủ 6 trang.

**Chưa làm / còn thiếu:**

- **Phần lớn số lượng mục tiêu:** còn 3.948 từ, 47 bài ngữ pháp, 1.410 câu, 95 bài nghe chép, 95 đoạn nhại, 20 đề cần bài mẫu.
- **Đối chiếu nguồn mở:** chưa lấy NGSL, Tatoeba, Kaikki, CMUdict. Toàn bộ lô 1 là nội dung tự soạn (`rights: original`), không chép từ sách hay từ điển có bản quyền. Giấy phép phát hành do Hiệp quyết định.
- **Audio:** chưa có file audio có quyền cho Nghe chép, Nhại và 14 bài Nghe của VLE.
- **Kỹ năng trong lộ trình vẫn cần AI:** task "skill" (đọc, nghe, viết, nói) vẫn mở các phòng luyện cũ, nơi đề được tạo bằng AI. Cần thay bằng đề VLE đã xuất bản khi có.
- **DX-13–16** (sửa điều kiện "thuộc bài", chấm AI idempotent, pilot cho nhóm thử) chưa làm. Đây là bước 1 trong mục 5 của kế hoạch; giai đoạn này ưu tiên ngân hàng học liệu theo yêu cầu mới của Hiệp.
- **Chưa test trên web thật khi đã đăng nhập** với 2 tài khoản.

**Nhờ GPT/Antigravity review lô 1:**

- Đọc `content-src/` hoặc `content/` và kiểm:
  - nghĩa tiếng Việt, IPA, cấp độ của 52 từ;
  - đáp án duy nhất của 30 câu `b1-ppps` và các đáp án chấp nhận cho câu viết lại/dịch;
  - bài mẫu có đúng yêu cầu đề, đúng mức B1/B2 không.
- Ghi lỗi vào KE-HOACH.md theo mẫu. Không sửa trực tiếp `content/`: file đó do `tools/build_content.py` sinh ra.

### Cách làm lô tiếp theo

1. Soạn thêm vào `content-src/`, theo định dạng các file lô 1.
2. `python3 tools/build_content.py && python3 tools/validate_content.py` phải báo 0 lỗi.
3. Review độc lập, ghi tên người duyệt vào `provenance.reviewer`, đổi `status` từ `pilot` sang `published`.
4. Đẩy lên `main`. Web tự đọc `content/manifest.json`, không cần sửa `index.html`.

## Kế hoạch triển khai 8 ngân hàng học liệu tĩnh (Hiệp yêu cầu, 19/12/2026)

**Yêu cầu cho Claude:** đọc mục này cùng [KE-HOACH.md](KE-HOACH.md) (DX-01–16) và [docs/VLE.md](docs/VLE.md), phản biện các đề xuất theo AGENTS.md, sau đó triển khai theo từng lô đã được Hiệp chốt. Mục tiêu: VSTEP B1–B2 trước, TOEIC sau. Tạo/tích hợp học liệu một lần trong giai đoạn phát triển; khi học, web lấy dữ liệu có sẵn và chấm câu đóng bằng code/SQL. Không phát sinh request Gemini để tạo từ, bài giảng, câu hỏi, bài mẫu, lịch học, tra nghĩa hoặc ôn tập. Giữ AI chấm Writing/Speaking cá nhân là lựa chọn rõ ràng. Không yêu cầu người học trả phí API để dùng các tính năng luyện tập cơ bản.

### 1. Quy mô và nguồn học liệu

Đây là **mục tiêu**, chưa phải số lượng đã hoàn thành. Bảng hiện trạng VLE ở trên vẫn có hiệu lực.

| Ngân hàng | Quy mô mục tiêu | Nguồn ưu tiên |
| --- | --- | --- |
| Vocabulary Bank | 4.000 mục từ/cụm A1–B2: A1 700, A2 900, B1 1.200, B2 1.200 | Destination, Oxford 3000/5000, English Vocabulary Profile, NGSL, Vocabulary in Use |
| Grammar Bank | 48 bài A1–B2 theo ID hiện tại (12 mỗi cấp) | Destination, Grammar in Use, English Grammar Profile |
| Grammar Exercise Bank | 30 câu/bài × 48 = 1.440 câu | Destination, British Council, Cambridge |
| Model Answer Bank | Bài mẫu B1/B2, dàn ý và checklist cho từng prompt đã duyệt (Writing Task 1/2, Speaking Part 1/2/3) | VSTEP chính thức, British Council, Cambridge English |
| Dictation Bank | 100 bài nghe chép chính tả, gợi ý 25 mỗi cấp A1–B2 | VOA Learning English, Tatoeba, script nguyên gốc |
| Shadowing Bank | 100 đoạn luyện nhắc lại, gợi ý 25 mỗi cấp A1–B2 | VOA Learning English, British Council, Tatoeba |
| Dictionary Bank | Tối thiểu phủ các mục từ/cụm đã duyệt trong Vocabulary Bank | Wiktionary/Kaikki, CMU Pronouncing Dictionary |
| Curriculum Bank | Lộ trình A1–B2 dựa trên năng lực, mục tiêu, thời gian, bài học và ôn lặp | CEFR Companion Volume, Destination, Cambridge |

Macmillan Destination chính hãng gồm B1, B2, C1 & C2; **không có Destination A1 chính hãng**. A1–A2 dùng Essential Grammar in Use, Vocabulary in Use và Cambridge/CEFR. C1–C2 tham chiếu để mở rộng sau; không ưu tiên tạo vượt mục tiêu B1–B2 lúc này. CEFR không quy định số lượng 4.000 từ hay 48 lesson; các con số là mục tiêu dự án.

### 2. Danh mục nguồn chính thống và dữ liệu mở đã khảo cứu

**Tham chiếu cấu trúc/độ khó (không sao chép nguyên sách, bài tập, đáp án, bản dịch, audio hoặc từ điển độc quyền nếu chưa được phép):**

- Macmillan: [Destination series B1/B2/C1&C2](https://www.macmillanenglish.com/us/catalogue/courses/skills-grammar-and-vocabulary/destination-grammar-and-vocabulary-series/course-information); [B1 scope & sequence](https://api.macmillanenglish.com/fileadmin/user_upload/Catalogue/Samples/Destination/Destination_B1_Scope_and_Sequence.pdf); [B2 scope & sequence](https://www.macmillanenglish.com/api/fileadmin/user_upload/Catalogue/Samples/Destination/Destination_B2_Scope_and_Sequence.pdf); [C1/C2 sample](https://www.macmillanenglish.com/api/fileadmin/user_upload/Catalogue/Samples/Destination/Destination_C1C2_Units_1-2_-_The_Present_Tense.pdf).
- Cambridge: [Essential Grammar in Use A1–B1](https://www.cambridge.es/en/catalogue/grammar-vocabulary-and-pronunciation/grammar/essential-grammar-in-use4); [English Grammar in Use B1–B2](https://www.cambridge.es/en/catalogue/grammar-vocabulary-and-pronunciation/grammar/english-grammar-in-use5); [English Vocabulary in Use](https://www.cambridge.es/en/catalogue/grammar-vocabulary-and-pronunciation/vocabulary/english-vocabulary-in-use).
- English Profile: [Vocabulary Profile](https://englishprofile.org/?menu=english-vocabulary-profile) (level theo nghĩa/cụm); [Grammar Profile](https://englishprofile.org/?menu=english-grammar-profile) (mức độ dùng cấu trúc). Kiểm tra điều khoản trước sử dụng dữ liệu.
- Oxford: [3000/5000](https://www.oxfordlearnersdictionaries.com/wordlists/oxford3000-5000), [word lists/Phrase List](https://www.oxfordlearnersdictionaries.com/about/wordlists/). Tham khảo chọn từ/cụm; không xuất bản nguyên danh sách độc quyền.
- Council of Europe: [CEFR Companion Volume](https://www.coe.int/en/web/education/newsroom/-/asset_publisher/fkf5o6A9gZZK/content/id/63912058): mục tiêu năng lực.
- Cambridge English: [A1 Movers](https://www.cambridgeenglish.org/exams-and-tests/qualifications/young-learners/paper/movers/preparation/) (lưu ý đối tượng trẻ em), [A2 Key](https://www.cambridgeenglish.org/exams-and-tests/qualifications/key/preparation/), [B1 Preliminary](https://www.cambridgeenglish.org/vn/exams-and-tests/preliminary/preparation/), [B2 First](https://www.cambridgeenglish.org/exams-and-tests/qualifications/first/preparation/): mẫu đề và chuẩn độ khó; không dùng điểm Cambridge để thay điểm VSTEP.
- British Council LearnEnglish: [Grammar](https://learnenglish.britishcouncil.org/free-resources/grammar), [Writing](https://learnenglish.britishcouncil.org/free-resources/writing), [Speaking](https://learnenglish.britishcouncil.org/free-resources/speaking), [Listening](https://learnenglish.britishcouncil.org/free-resources/listening).
- VSTEP ULIS: [Định dạng VSTEP.3–5](https://vstep.vnu.edu.vn/dinh-dang-de-thi-vstep-3-5/), [đề minh họa](https://vstep.vnu.edu.vn/sample-test/); đối chiếu blueprint, tiêu chí VSTEP trong DX-01–05.

**Nguồn có thể nhập nếu kiểm tra và tuân thủ giấy phép:**

- [NGSL Project](https://www.newgeneralservicelist.com/new-general-service-list): 2.809 từ phổ biến, CC BY-SA 4.0; attribution, ghi thay đổi, tuân thủ ShareAlike. Tần suất không phải CEFR.
- [VOA Learning English – Let's Learn English 1](https://learningenglish.voanews.com/p/5644.html), [chính sách quyền VOA](https://learningenglish.voanews.com/p/6861.html): dùng nội dung VOA nguyên gốc có quyền, ghi credit; loại nội dung AP/Reuters/AFP và tài sản bên thứ ba nếu không có phép.
- [Tatoeba downloads](https://tatoeba.org/en/downloads), [terms](https://tatoeba.org/en/terms_of_use), [corpus reuse](https://en.wiki.tatoeba.org/articles/show/using-the-tatoeba-corpus): câu văn kiểm tra license (mặc định CC BY 2.0 FR hoặc license cụ thể), audio kiểm tra từng người đóng góp; không nhập bản lỗi.
- [Kaikki/Wiktextract](https://kaikki.org/dictionary/rawdata.html): lọc JSONL theo mục từ cần, rà license nguồn Wiktionary và từng field/asset, attribution/license phù hợp; không tải cả dump vào web.
- [CMUdict](https://www.speech.cs.cmu.edu/cgi-bin/cmudict), [license](https://github.com/cmusphinx/cmudict/blob/master/LICENSE): phát âm Mỹ ARPAbet, không phải IPA Anh-Anh; giữ copyright, disclaimer, kiểm định chuyển IPA.

Nguồn được khảo cứu qua trang nhà xuất bản, mục lục, bản mẫu và trang dữ liệu, **không phải toàn văn tất cả giáo trình**. Dùng nguồn giáo trình làm coverage map và soạn nội dung nguyên gốc. Nếu thiếu quyền, bỏ asset hoặc dùng nguồn mở/thay nội dung tự soạn. Repo private không miễn nghĩa vụ bản quyền.

### 3. Dữ liệu và tích hợp từng ngân hàng

Đọc code mới nhất trước khi map ID, không tự thay schema đang hoạt động:

- **Vocabulary:** tận dụng `TOPICS`, `genDeck`, flashcard và SRS, format `cards:[{w,pos,ipa,vi,def,ex,ex_vi,col,fam,rel:[{w,type,vi}]}]`. Mỗi mục có lemma/POS/sense ID ổn định, level theo nghĩa, nghĩa tiếng Việt, định nghĩa và ví dụ nguyên gốc, dịch, collocation/family, phát âm theo accent; loại trùng lemma+POS+sense, giữ tiến độ SRS khi cập nhật.
- **Grammar:** đối chiếu `GRAM` (hiện 48 ID A1–B2, 68 nếu tính C1–C2), `openGram` và `gram_<id>`. Giữ ID; lý thuyết tiếng Việt, `intro_vi,form,usage,notes_vi,mistakes,exercises`; ví dụ tự soạn, prerequisites, mục tiêu, lỗi thường gặp. Tìm kiến thức chưa phủ trong nguồn rồi bổ sung tiểu mục, không đổi ID cũ.
- **Grammar exercises:** dùng dạng hiện có `mcq|type|error|order|rewrite|trans`, đáp án/accepted variants và giải thích Việt. Gợi ý mỗi bài 8 MCQ, 7 điền từ, 5 sửa lỗi, 4 sắp xếp, 3 viết lại, 3 dịch (linh hoạt). Kiểm số câu, đáp án duy nhất với MCQ; viết/dịch có nhiều phương án hợp lệ thì tự đối chiếu mẫu, không ép AI chấm hoặc đánh sai mọi biến thể.
- **Model answers:** map prompt ID + version (VLE hoặc pool đã có); chuẩn bị dàn ý, mẫu B1 và B2, cụm từ, checklist, nhận xét tham khảo. Đáp án mẫu dùng chung theo đề, không gửi Gemini sinh lại; không gắn nhãn điểm giám khảo nếu chưa benchmark.
- **Dictation:** audio cố định có quyền hoặc TTS hợp phép tạo trước, script gốc, split đoạn, start/end, transcript, accepted variants, giải nghĩa. So khớp bằng JS có quy tắc dấu câu/hoa thường/contractions; hiển thị phần sai; không cần LLM.
- **Shadowing:** đoạn 15–90 giây tùy cấp, nghe từng đoạn, tốc độ, script, cue trọng âm/ngắt nhịp, thu âm và nghe đối chiếu. Không tuyên bố chấm phát âm chính xác bằng so sánh văn bản.
- **Dictionary:** dùng chung sense ID với Vocabulary, index word/inflection/lemma, IPA ghi accent, popup tra từ trong bài đọc/luyện tập, lưu vào deck cá nhân. Hết từ thì báo chưa có, không tự gọi Gemini; khóa trợ giúp trong mock.
- **Curriculum:** map CEFR can-do, prerequisite graph, level, skill, objective, estimated_minutes, lesson_ids, exercise_ids, mastery criterion. Dùng placement tĩnh sẵn có, các chỉ số lần làm đầu, SRS due và thời gian học để chọn 2–5 task/ngày. Bài chưa có thì chọn bài hợp lệ khác hoặc báo thiếu; giữ lịch sử, không regenerate bằng AI.

Hợp đồng dữ liệu mới tối thiểu có stable ID, version, level, topic, source_id/url, license/rights_status, original_or_adapted, reviewer, status và ngày kiểm tra. Tách nội dung học dùng chung với bài làm riêng từng user; không lưu bài làm, audio cá nhân, secret, seed đáp án VLE vào repo. Content manifest kiểm version, số record, hash, license; trạng thái nháp → phản biện → thử → phát hành. Không đẩy nội dung chưa duyệt lên học viên.

### 4. Cách triển khai tiết kiệm và an toàn

- Bank từ vựng/ngữ pháp tái dùng `vstep-pack` v1 hiện có (`type:"vstep-pack",v:1,decks,gram,gens,pool`, importer `#pk-up`/`renderPack`). Kiểm schema thật trên bản hiện tại. Có thể deploy nội dung practice JSON dung lượng nhỏ tách theo level/chủ đề, lazy load/cache (không nhét cả kho vào index.html); không cần tạo 8 database độc lập.
- Model answer, dictation, shadowing, dictionary, curriculum chưa chắc importer đã hỗ trợ. Thêm adapter hoặc manifest phiên bản mới, kiểm backward compatibility; không giả định file import đã chạy khi chưa test. Lưu tiến độ chính chủ qua cơ chế Supabase đã có, bảo toàn `vstep-state`, `att_*`, `draft_*`, ID SRS và VLE.
- Reading/Listening/mock thuộc VLE đã triển khai thì tiếp tục dùng `vle_*`, seed riêng, đáp án ở server; không chuyển ngược sang JSON public nếu cần bảo mật. `vstep-pack` chỉ phù hợp practice được phép công khai đáp án. Lưu ý repo private không làm file Cloudflare public thành private.
- Soạn/lọc/kiểm định theo lô offline hoặc bằng thuê bao Claude/GPT hiện có; không gọi Gemini tạo lại lúc mở bài. Mỗi lô có README, schema, manifest, validator, số lượng đạt chuẩn, số chưa đạt, nguồn/license và cách import; không tuyên bố đủ 4.000/1.440/100 nếu mới tạo seed.
- Đầu tiên 30–50 từ, 1 grammar lesson + 30 câu, 5 đoạn dictation/shadowing và model answers theo prompt đã duyệt để thử luồng; sau đó tăng theo level. Kiểm trùng nội dung, câu hỏi, tính đúng đáp án, CEFR, IPA, bản dịch, audio, quyền; review độc lập rồi publish.
- Âm thanh Listening/Dictation/Shadowing ưu tiên audio có quyền đã tạo sẵn, không phát sinh API TTS mỗi lần học, browser speechSynthesis chỉ fallback luyện tập (không dùng làm chuẩn audio thi nếu không ổn định).
- Không tự gọi AI ở `openGram`, `genDeck`, `planAct`, `makePlan` hay màn xem đáp án/bài mẫu khi kho thiếu. Chế độ mặc định tiết kiệm: tra cứu/chấm trắc nghiệm/lịch/ôn lỗi/ghi âm đều không LLM. AI opt-in khi bấm chấm bài viết/nói cá nhân hoặc hỏi sâu. Khi 429/503 vẫn xem bài, lưu nháp, dùng checklist và chấm sau.
- DX-12/15: claim/idempotency trước request, cache riêng an toàn, budget/user/day, giới hạn kích thước token/retry/fallback và concurrency; không tạo thêm điểm/lỗi khi chấm lại cùng attempt. Không thêm tài khoản để lách quota. Chưa kích hoạt dịch vụ trả phí khi Hiệp chưa đồng ý.

### 5. Trình tự thực hiện và tiêu chí nghiệm thu

1. Phản biện DX-13–16: sửa ôn lỗi (đúng không hint, đến hạn mới tăng), first_attempt đồng thời, chấm AI trùng/lỗi trùng, pilot đúng người được cấp quyền; rubric mô tả theo từng tiêu chí/part, không chấm âm nếu thiếu bằng chứng. Kiểm tra production với 2 tài khoản, không tự ghi điểm thật giả.
2. Duyệt 4 Reading, 15 Speaking, 10 Writing đã có; tạo audio 14 Listening và kiểm đáp án. Xuất bản practice theo lô khi đạt; 43 bài hiện là draft, không gọi đó là mock đầy đủ. Chuẩn hóa rubric và thử đối chứng; mock khi đủ blueprint. Giữ schema và seed dự phòng ngoài repo.
3. Ưu tiên Vocabulary/Grammar/Grammar Exercises song song: lập coverage map, làm pack mẫu, import hai lần không trùng, xử lý version và SRS, kiểm nghiệm trên mobile rồi mở rộng A1–B2.
4. Model answers soạn sẵn, Dictionary, planner deterministic; sau đó Dictation/Shadowing. Tổng hợp tiến độ cũ/VLE bằng adapter đọc trước, tránh phá dữ liệu lịch sử.
5. Hoàn thiện export dữ liệu của học viên, mock session đủ kỹ năng có điểm tổng tham khảo; benchmark và kiểm tra hồi quy. Chỉ redesign khi luồng học/chấm/lưu ổn định.

Nghiệm thu mỗi lô: (a) học được ngay sau phát hành, (b) học bài có sẵn, tra từ, chấm câu đóng và xếp lịch không tạo request Gemini trong log, (c) import/update không nhân bản hay mất bài/nháp/tiến độ, (d) data/schema/ID/giấy phép đúng và vượt validator, (e) mobile, đăng nhập 2 tài khoản, RLS và fallback mạng/quota hoạt động. Báo số đã tạo, đã review, đã publish riêng; số chưa làm và test chưa chạy phải ghi rõ README. Không thay đổi code, migration production hay phát hành tự động chỉ vì tài liệu này được commit; Hiệp chốt và Claude thực hiện.

### 6. Tài liệu bàn giao qua Claude web

- `VSTEP-Learning-Engine-v1.1.zip`: gói VLE đã dùng để seed 43 bài và tham chiếu. Hiệp tải từ ChatGPT và đính kèm Claude khi cần; bản này chưa bao gồm đủ 8 bank mới. Giữ riêng vì có đáp án.
- `English-Learning-Source-Map.md`: bản đồ 32 nguồn tham chiếu/dữ liệu; các nguồn, mục tiêu và yêu cầu tích hợp cốt lõi đã đưa vào README này để Claude đọc một chỗ.
- Claude đọc README và KE-HOACH, cập nhật trạng thái sau mỗi lô, phản biện/triển khai theo AGENTS.md. Không cần dùng Claude Code CLI.



## Roadmap thực hiện song song: Đốm, Claude, Antigravity (đề xuất 19/12/2026)

Mục tiêu: 2 người học VSTEP B1–B2, sau đó TOEIC. Chuẩn bị dữ liệu một lần; luyện hằng ngày, tra từ, ôn, xếp lịch và chấm câu đóng không gọi AI. Chỉ bật Gemini khi chủ động chấm bài tự do hoặc hỏi AI. Duy trì Cloudflare Pages, Supabase Free, HTML/JS thuần; không thêm dịch vụ trả phí hoặc framework nếu Hiệp chưa đồng ý. Đây là kế hoạch đề xuất, không phải báo cáo đã triển khai. DX-22 mở rộng DX-21, không xóa đề xuất cũ.

### A. Phạm vi và quyền sở hữu file

| Người phụ trách | Công việc được đề xuất giao | File sở hữu |
| --- | --- | --- |
| Đốm (ChatGPT/Codex) | Nghiên cứu nguồn, soạn/duyệt học liệu, schema/manifest contract, validator, dữ liệu test, rubric và blueprint | `content-src/**`, `tools/build_content.py`, `tools/validate_content.py`, `tests/content/**`, tài liệu học liệu/đặc tả |
| Claude | Backend, RLS, API, chấm, trạng thái/sync, logic planner, loader/merge, tích hợp và release | `supabase/**`, logic ứng dụng/runtime trong mã nguồn gốc, build/release, `content/**` và manifest đầu ra sau khi merge |
| Antigravity | Frontend mobile, điều hướng, phòng luyện, accessibility, kiểm thử luồng; sửa UI theo contract Claude | mã nguồn UI/CSS được Claude giao hoặc patch UI tách biệt, `tests/e2e/**`, `docs/qa/**` |
| Hiệp | Chốt scope/giấy phép, quyền sửa, nghiệm thu, tài khoản thật, duyệt release | quản trị repo, production |

**Lưu ý quan trọng:** `index.html` hiện là bản build một file. Claude và Antigravity không đồng thời chỉnh file này. Claude xác định nơi lưu mã nguồn gốc và cách dựng; nếu chưa tách được, Antigravity làm patch UI trên nhánh riêng sau mốc commit runtime đã chốt, Claude merge/build. Không đổi sang framework chỉ để chia việc. Đốm không sửa UI/Supabase. Antigravity không sửa schema/AI backend hoặc nội dung bank. Hiệp cần xác nhận quyền sửa và cập nhật quy tắc AGENTS.md trước khi giao quyền; tài liệu này không tự thay đổi quyền hiện tại.

### B. Backlog chi tiết có người phụ trách, điều kiện và nghiệm thu

| ID | Ưu tiên | Việc cần làm | Owner | Đầu ra / nghiệm thu |
| --- | --- | --- | --- | --- |
| D01 | P0 | Sửa pipeline nhiều lô, registry nguồn, stable ID/sense, version/status, manifest count/hash | Đốm | Thêm lô 2 không sửa code build; build tái lập; validator bắt ID trùng, sai đáp án, quyền, thiếu file; không thay đổi schema v1 khi chưa chốt |
| D02 | P0 | Review 52 thẻ, 30 câu b1-ppps, 10 mẫu và 10 drill hiện có (DX-17) | Đốm | Sửa câu mơ hồ, accepted variants, phân cấp 50 B1/2 B2 theo nhãn hiện tại; ghi nguồn/độ tin cậy; review độc lập trước publish |
| D03 | P1 | Vocabulary Bank A1 700/A2 900/B1 1200/B2 1200; còn 3948 mục | Đốm | Từng lô 100–200 mục, lemma/POS/sense/IPA/vi/ex/word family/collocation; license/attribution; dedup toàn kho |
| D04 | P1 | 47 bài Grammar + 1410 câu còn thiếu, theo ID GRAM | Đốm | Lô 3–5 bài × 30 câu, công thức, ví dụ, lỗi, giải thích; câu mở self-check khi không có đáp án duy nhất |
| D05 | P1 | Duyệt 4 Reading/14 Listening/15 Speaking/10 Writing của seed VLE; soạn 40 mẫu B1/B2 cho 20 đề còn thiếu | Đốm | Kiểm blueprint/dẫn chứng/nhiễu, bài mẫu theo prompt_id+version, tách holdout/private; không gọi đề tự soạn là đề thật |
| D06 | P1 | Audio 14 Listening; thêm 95 Dictation + 95 Shadowing | Đốm | Script gốc hoặc audio có quyền, attribution, mốc đoạn, transcript/variants; kiểm giọng, dung lượng, độ rõ; audio TTS luyện tập không coi là audio thi thật |
| D07 | P1 | Dictionary và Curriculum | Đốm | Index lemma/inflection/cụm phủ các từ đã duyệt, IPA có accent; 48 can-do cụ thể, prerequisite và câu hỏi/bài kiểm tra theo skill, mục tiêu thay vì chỉ lặp mô tả level |
| D08 | P2 | Blueprint full mock + rubric mô tả riêng Task/Part, benchmark | Đốm | Đề được review, holdout độc lập; phân biệt điểm tham khảo và điểm giám khảo; dữ liệu cá nhân/đáp án giữ riêng |
| C01 | P0 | DX-18 loader/cache/index theo manifest, merge sửa field cùng ID giữ index SRS, lesson version | Claude | Test v1→v2 thay nghĩa/IPA, sửa đáp án, retire, reload/hai máy; không trùng hoặc mất nháp/tiến độ |
| C02 | P0 | DX-13 sửa SRS VLE/first unassisted, khóa đồng thời theo user+family, hint/due_at | Claude | SQL tests cho submit trùng/đồng thời/ôn trước hạn/có gợi ý/holdout; không cộng điểm mastery oan |
| C03 | P0 | DX-12/15 claim trước request chấm, cache riêng user+attempt+rubric+input hash, cap/quota/retry | Claude | Double tap/timeout/503/429 không tăng phí ngoài cap; chấm lại không nhân lỗi, pending không ghi đè điểm hợp lệ; không lộ key |
| C04 | P0 | DX-16 phân quyền pilot, RLS, review/publish, bảo mật đáp án và audio | Claude | Người A/B không truy cập dữ liệu nhau; anon bị chặn; mock/holdout không lộ gợi ý; version cũ giữ lịch sử; backup trước migration |
| C05 | P1 | DX-14 áp dụng rubric v2 với validation điểm/evidence/audio thực và bài mẫu soạn sẵn | Claude | Không có audio/lời nói đủ không chấm pronunciation/fluency; kiểm criteria trùng/thiếu; không giả điểm chính thức hoặc sinh lại bài mẫu |
| C06 | P1 | DX-19 makePlanLocal, task trỏ ID học liệu có thật; SRS/điểm yếu, thời gian/ngày thi | Claude | A1–B2 với thiếu kho, phút/ngày, ngày gần; không xếp bài trống hay gọi generator cũ; chỉ chấm AI khi bấm |
| C07 | P1 | Adapter VLE, audio ready, model version/split, tự lưu nháp, export và thống kê thống nhất | Claude | Phát hành theo lô đã duyệt; dữ liệu cũ vẫn xem được; retry mạng không mất bài; chỉ một nguồn điểm chuẩn, tổng hợp read-only trước |
| C08 | P2 | DX-05 phiên mock full 4 kỹ năng, quy đổi tham khảo và benchmark/human review | Claude | Session cố định, Reading 40 câu/60 phút, Listening 35 câu/~40 phút, Writing 2 task/60 phút, Speaking 3 part/~12 phút; điểm tổng chỉ khi đủ, kiểm holdout và resume |
| A01 | P0 | Bộ e2e test độc lập cho tính năng đang có, regression #home/#today/#vle/#drill, 0 Gemini | Antigravity | Test có thể chạy lại, lưu kết quả theo commit; giả lập 429/503/mất mạng; không coi Supabase mock là production |
| A02 | P0 | Kiểm tra mobile 360/390/430 px, thao tác và accessibility, form/mic/audio | Antigravity | Không tràn ngang, không nút chết, keyboard/focus, dark mode nếu có, mic bị từ chối có hướng dẫn; audio dừng khi thoát |
| A03 | P1 | UX Hôm nay: một bài tiếp theo, thời gian, học lại, lỗi đến hạn, trạng thái thiếu học liệu | Antigravity | Dùng dữ liệu C06, không gọi AI; mỗi task biết có thể làm không, tiến độ đồng nhất; bài dở quay lại đúng đề |
| A04 | P1 | UX từ vựng/ngữ pháp: tra cụm từ bằng chọn/bấm trên mobile, IPA/giọng đọc, flashcard và câu mở tự đối chiếu | Antigravity | Từ/cụm không có thì thông báo; không ép sai câu đúng khác mẫu; cập nhật bài theo version và giữ SRS |
| A05 | P1 | UX phòng nghe/đọc: player theo đoạn, transcript sau nộp, dictation chấm edit distance, shadowing tự ghi âm/nghe | Antigravity | Logic chấm thống nhất với Claude, không cho điểm 100 khi thêm từ; đọc audio có file hoặc TTS fallback rõ ràng; không giữ mic/URL dư |
| A06 | P1 | UX phòng Viết/Nói và kết quả: dàn ý, checklist, bài mẫu theo version, ghi âm, trạng thái pending | Antigravity | Không lộ gợi ý/bài mẫu trong mock, hiển thị lỗi có căn cứ, chấm lại có xác nhận quota; self-review lúc hết API |
| A07 | P2 | Dashboard và sổ lỗi unified, biểu đồ lần đầu/làm lại, lịch thi thử, mức đọc/nghe/viết/nói | Antigravity | Chỉ dùng RPC/adapter Claude; hiển thị "chưa đủ dữ liệu", không vẽ bậc giả hoặc cộng hai hệ thống |
| A08 | P2 | Thiết kế lại có chọn lọc, tối ưu tải và khả năng dùng trên mạng yếu | Antigravity | Sau khi luồng ổn định; giữ thương hiệu/giao diện nhất quán, lazy load; không xóa tính năng hoặc đổi stack |

### C. Thứ tự theo sprint, cổng chất lượng

1. **Sprint 0 – khóa hợp đồng (P0):** Hiệp chốt phân quyền và branch; Claude chốt commit nền, mã nguồn build và contract ID/version/status/manifest, không viết lại schema. Đốm đề xuất sửa pipeline với compatibility v1; Antigravity tạo baseline QA đọc-only. Chốt tiêu chuẩn không AI trước khi triển khai các nhánh.
2. **Sprint 1 – sửa nền trước khi nhân rộng (P0):** D01/D02, C01–C04, A01/A02 làm song song với các file tách biệt. Đầu ra: lô 1 sửa đúng, build 0 lỗi; tests dữ liệu/backend/e2e pass, không mất SRS/nháp, RLS và chống gọi AI trùng được kiểm tra. Test staging; Hiệp xác nhận test production hai tài khoản và cho phép deploy. Không merge output cũ đè bản mới.
3. **Sprint 2 – VSTEP học hằng ngày (P1):** Đốm ưu tiên B1/B2 và nền A1/A2 cần thiết; mỗi lô 100–200 từ + 3–5 lesson + 30 câu/lesson, mẫu lời giải và dữ liệu curriculum. D05/D06 chuẩn bị 43 đề/audio; Claude phát hành practice đã duyệt và C05–C07; Antigravity A03–A06 sau khi contract endpoint/chấm/loader được chốt. Cổng: web học thực tế 15/30/60 phút, core 0 request Gemini, không có bài kẹt do thiếu kho.
4. **Sprint 3 – tăng coverage (P1):** Tăng từng level đến quy mô mục tiêu, ưu tiên chất lượng thay vì tự sinh đủ số lượng; kiểm provenance và quyền asset. Cập nhật progress theo counts đã soạn/qua validator/đã review/đã publish riêng. Hoàn thành từ điển/grammar/drill, củng cố rubric, export/restore dữ liệu.
5. **Sprint 4 – thi thử và hoàn thiện (P2):** D08/C08/A07–A08, full mock đúng format, chấm tham khảo có hiệu chuẩn nếu đủ benchmark, dashboard thống nhất, review giao diện. TOEIC chỉ mở sau khi VSTEP ổn định; blueprint riêng. Không áp dụng rubric VSTEP sang TOEIC.

### D. Nguyên tắc phối hợp tiết kiệm token

- Đề xuất branch `work/content-dom`, `work/backend-claude`, `work/frontend-anti`; tạo từ cùng main commit, chia PR nhỏ theo ID. Không push thẳng main, không copy toàn repo vào chat nếu có thể đọc file/diff. Frontend branch phải lấy đúng commit backend đã chốt; tránh hai AI sửa index.html đồng thời. Một người duy nhất (Claude) chạy build cuối và merge theo thứ tự dependency, còn Antigravity test commit đã tích hợp.
- Đốm tạo data/tool PR; Claude review contract, tích hợp output và giữ quyền release; Antigravity test độc lập và review UX. Hai bên không để review trùng nội dung; ưu tiên test tự động, không bắt Gemini sinh dữ liệu kiểm thử mỗi lần. Mỗi AI đọc README + phần DX liên quan + diff của mốc cần làm, không reload cả dự án vì một sửa nhỏ.
- Bàn giao mỗi PR: ID, base commit, files, contract thay đổi hay không, số bản ghi, lệnh kiểm thử/kết quả, rủi ro và phần chưa làm. Không đưa secret, bài làm, audio cá nhân, đáp án VLE/holdout vào repo public. Không thêm dịch vụ trả phí nếu chưa duyệt. Cloudflare auto-deploy main nên kiểm staging trước. Hiệp duyệt merge/release.
- Ghi nhật ký README sau merge; Claude tổng hợp để không bị ghi đè. Kết quả QA ghi riêng theo commit; không gọi "đã xong" khi chưa test. Với sửa lỗi không cần đổi schema, ưu tiên patch nhỏ. Giữ nguyên số DX và không tự đóng đề xuất chưa đạt.

### E. Tiêu chí nghiệm thu tổng thể

- Người học mở bài từ kho, xem lý thuyết, luyện câu đóng, từ điển, SRS, dictation, shadowing, planner và Reading/Listening có audio sẵn với **0 request Gemini** trong log. Writing/Speaking self-practice dùng mẫu/checklist; chỉ bấm chấm mới gọi AI.
- Import/build hai lần idempotent, sửa version không mất SRS/nháp/lịch sử; schema/manifests/counts/license hợp lệ, validator 0 lỗi, nội dung đã review độc lập. Không đưa dữ liệu chưa duyệt vào chế độ mock.
- Test hai tài khoản thật có consent, liên kết nhóm, sync, quyền và audio, delete/export, offline/mất mạng, 429/503, mic trên điện thoại; chưa test ghi cụ thể. Không dùng dữ liệu thật làm fixture public.
- UI học viên thực sự thao tác được, không tràn mobile, trạng thái rõ, đủ đường back/resume. Điểm VSTEP/CEFR chỉ là tham khảo nếu chưa hiệu chuẩn; bài mock/holdout không lộ đáp án.
- Chỉ khởi động sprint khi Hiệp chốt các quyền; roadmap không tự cấp quyền sửa hoặc tự deploy.


## Muốn đề xuất tính năng

Ghi vào [KE-HOACH.md](KE-HOACH.md) theo mẫu trong file. Claude sẽ đọc, phản biện và xếp vào "Nên làm", "Để sau" hoặc "Bỏ".
