# Kế hoạch phát triển

Quy trình: ChatGPT/Antigravity thêm đề xuất vào **Đề xuất mới** → Claude phản biện và chuyển sang **Nên làm**, **Để sau** hoặc **Bỏ** → Hiệp chốt → làm xong thì chuyển sang **Đã xong**. Quy tắc đầy đủ ở [AGENTS.md](AGENTS.md).

## Mẫu đề xuất

Chép khối dưới đây, đánh số tiếp theo (DX-01, DX-02, …):

```
### DX-xx: <tên ngắn>
- Người đề xuất: <ChatGPT | Antigravity | Hiệp | Linh>, <ngày>
- Vấn đề: <người học đang gặp gì, ví dụ cụ thể>
- Cách làm: <làm gì trên web; phần nào của index.html bị ảnh hưởng nếu biết>
- Lợi ích cho VSTEP/TOEIC: <…>
- Công sức ước lượng: <nhỏ | vừa | lớn>
- Rủi ro: <dữ liệu cũ, hạn mức Gemini, điện thoại, …>
```

Claude thêm phần phản biện ngay dưới đề xuất:

```
- Phản biện (Claude, <ngày>): <đồng ý/không, vì sao, cách làm gọn hơn nếu có>
- Kết luận: <Nên làm | Để sau | Bỏ>, ưu tiên <1–3>
```

## Đề xuất mới

### DX-01: Chuẩn hóa ma trận VSTEP và schema ngân hàng đề
- Người đề xuất: ChatGPT, 19/12/2026
- Vấn đề: `genReading0`, `genListen`, `takePrompt` đang dùng prompt riêng; đề Reading đầy đủ đang yêu cầu 400+450+500+500=1850 từ, thấp hơn mốc 1900–2050 từ trong QĐ 729.
- Cách làm: tạo blueprint phiên bản hóa cho VSTEP.3-5 (tách luyện từng kỹ năng và thi thử đủ 4 kỹ năng), JSON schema có ID ổn định, nguồn, chủ đề, độ khó từng câu, tiểu kỹ năng, answer, evidence, why_vi và trạng thái duyệt. Đối chiếu [QĐ 729](https://vstep.ftu.edu.vn/ky-thi-vstep/cau-truc-de-thi-vstep/cau-truc-de-thi-bac-3-5-cua-bai-thi-danh-gia-nang-luc-ngoai-ngu-tieng-anh-tu-bac-3-den-bac-5-theo-khung-nlnn-6-bac-dung-cho-viet-nam/) và [ULIS](https://vstep.vnu.edu.vn/test-format/). Ghi riêng thông tin từ review thí sinh (Reference Bank đã thu thập) với đề mẫu chính thức; không gọi đề tự tạo là đề thật.
- Lợi ích cho VSTEP/TOEIC: luyện đúng format, phân bố kỹ năng B1–C1; không áp dụng rubric VSTEP sang TOEIC.
- Công sức ước lượng: vừa
- Rủi ro: thông tin giữa các bản đặc tả có khác biệt; ghi nguồn, phiên bản và đánh dấu các quy ước của web.

### DX-02: Ngân hàng đề duyệt sẵn, ưu tiên trước khi gọi AI
- Người đề xuất: ChatGPT, 19/12/2026
- Vấn đề: web đã có kho đề, `styleRef`, `verifySet`, `saveGen`, `runGen`, `takePrompt`; tạo đề lúc học vẫn phụ thuộc Gemini, dễ hết lượt và kiểm định không thành công có thể bị bỏ qua.
- Cách làm: nhập đề mới tạo theo lô bằng các thuê bao hiện có; kiểm tra JSON, trùng lặp, số câu, đáp án, dẫn chứng và độ khó trước khi chuyển sang approved. Thử lô nhỏ: 10 passage, 10 listening set, 10 prompt mỗi dạng Writing/Speaking; mở rộng sau khi kiểm định. Dùng kho chung đọc được theo quyền, phân biệt đề luyện/đề mẫu/recall; tái sử dụng ID và ưu tiên bài chưa làm, chỉ gọi Gemini nếu cần. Tận dụng kho `exams/gens` và cơ chế nhóm thay vì mở thêm hệ cơ sở dữ liệu nếu chưa cần. Listening tách transcript, audio/giọng đọc và mốc dẫn chứng; không gọi TTS là audio thi thật.
- Lợi ích cho VSTEP/TOEIC: học nhanh, ổn định, tiết kiệm API.
- Công sức ước lượng: vừa
- Rủi ro: RLS, giới hạn lưu trữ, quyền tác giả; không nhập nguyên hàng loạt đề không có quyền. Không làm mất kho cũ.

### DX-03: Chuẩn hóa rubric Writing và Speaking, tính điểm bằng code
- Người đề xuất: ChatGPT, 19/12/2026
- Vấn đề: `W_VSTEP`, `S_VSTEP`, `normGrade`, `calibApply` đã có nền tảng nhưng chưa mô tả đủ band 0–10 theo từng tiêu chí; điểm overall AI có thể không khớp điểm thành phần. Transcript fallback vẫn ước lượng phát âm/fluency; một Part Speaking được ghi vào điểm kỹ năng tổng.
- Cách làm: rubric riêng Task 1/2 (4 tiêu chí) và Speaking (5 tiêu chí); dẫn [bản đặc tả 34 trang của ĐH Quy Nhơn](https://doanthanhnien.qnu.edu.vn/Resources/Docs/SubDomain/ttnn/%C4%90%E1%BB%8Bnh%20d%E1%BA%A1ng%20%C4%91%E1%BB%81%20thi%20v%C3%A0%20ti%C3%AAu%20ch%C3%AD%20ch%E1%BA%A5m%20b%E1%BA%ADc%203%20%C4%91%E1%BA%BFn%205.pdf) (trang 20–34), nghiên cứu [Writing](https://js.vnu.edu.vn/FS/article/download/4285/3983), [Speaking](https://js.vnu.edu.vn/FS/article/download/4746/4269). AI trả criterion ID, score, chứng cứ và độ tin cậy; code kiểm đủ tiêu chí, giới hạn 0–10, tính điểm theo trọng số tham khảo, Writing (T1+2*T2)/3. Chấm audio thật; thiếu audio thì phát âm/fluency không đánh giá được, không tạo full Speaking score. Không coi một part là điểm cả kỹ năng.
- Lợi ích cho VSTEP/TOEIC: điểm nhất quán, sửa lỗi cụ thể.
- Công sức ước lượng: vừa
- Rủi ro: chưa xác nhận mọi hội đồng dùng cùng trọng số/quy tắc; rubric mô phỏng, điểm tham khảo, không tự nhận chính thức.

### DX-04: Hiệu chỉnh bằng benchmark thật và kiểm thử chấm điểm
- Người đề xuất: ChatGPT, 19/12/2026
- Vấn đề: `calibBlock`, `calibStats`, `calibApply` đã hỗ trợ anchor, nhưng lấy chênh lệch trung bình từ >=3 bài có thể quá bất ổn; `testAnchor` chấm Speaking qua transcript.
- Cách làm: chỉ gắn nhãn điểm giám khảo khi xác minh được nguồn và quyền sử dụng; tách anchor hiệu chỉnh và bộ test độc lập, phân theo task, mức điểm, model và có/không audio. Lưu điểm gốc và đã hiệu chỉnh, phiên bản rubric, MAE/bias, tỷ lệ lệch <=0.5/1; chưa đủ mẫu thì không tự chỉnh. Bài AI tạo chỉ là minh họa, không là ground truth.
- Lợi ích cho VSTEP/TOEIC: biết điểm chênh bao nhiêu với giáo viên, tránh chấm ảo.
- Công sức ước lượng: vừa
- Rủi ro: thiếu bài chấm thật, dữ liệu cá nhân và audio; không đưa bài làm cá nhân lên repo công khai.

### DX-05: Chế độ thi thử đủ 4 kỹ năng và điểm tổng hợp lệ
- Người đề xuất: ChatGPT, 19/12/2026
- Vấn đề: `openQuick` chỉ là bài kiểm tra ngắn; điểm gần nhất từng kỹ năng hoặc từng task không phải một lần thi đủ VSTEP.
- Cách làm: tạo exam session cố định từ ngân hàng approved, Reading 40 câu/60 phút, Listening 35 câu/~40 phút, Writing 2 task/60 phút, Speaking đủ 3 phần/12 phút. Tách điểm luyện và điểm mock; tính điểm trung bình 4 kỹ năng đã làm tròn 0.5 khi đủ dữ liệu, ngưỡng B1/B2/C1 theo [ULIS](https://vstep.vnu.edu.vn/scores-levels/). Reading/Listening giữ raw score, quy đổi tuyến tính là ước tính cho tới khi có bảng chuẩn đáng tin. Giữ nháp, chỉ hiện chữa bài sau khi nộp.
- Lợi ích cho VSTEP/TOEIC: đo tiến độ và khả năng đạt B1/B2 đúng hơn.
- Công sức ước lượng: lớn
- Rủi ro: mobile, quyền mic, mất mạng, session dài, quota chấm bài; lưu trạng thái và cho chấm bổ sung khi có mạng.

### DX-06: Nâng cấp sổ lỗi sai và lộ trình cá nhân không cần AI API
- Người đề xuất: ChatGPT, 19/12/2026
- Vấn đề: web đã có `mist`, `logQ`, `logErrors`, `focusData`, `renderFocus`, `planDayToday` và SRS từ vựng; chưa cần xây lại. Cần gắn lỗi vào câu cụ thể và kiểm tra lại sau khi ôn.
- Cách làm: dùng ID câu hỏi/attempt, lưu loại lỗi, evidence, lần gần nhất, mức thành thạo và ngày ôn lại (quy tắc đơn giản, có thể đổi). Ưu tiên câu đến hạn, kỹ năng yếu có đủ mẫu, mục tiêu B1–B2; lấy bài phù hợp từ kho approved, giới hạn tải học/ngày. Tránh tính trùng khi sync/retry; tái sử dụng các trường dữ liệu hiện có và migrate bổ sung.
- Lợi ích cho VSTEP/TOEIC: học đúng điểm yếu, tiết kiệm API, theo dõi tiến bộ qua thời gian.
- Công sức ước lượng: vừa
- Rủi ro: dữ liệu ít thì hiển thị chưa đủ căn cứ; không ghi đè tiến độ và nháp cũ.

### DX-07: Redesign đồng bộ sau khi thống nhất các luồng
- Người đề xuất: ChatGPT, 19/12/2026
- Vấn đề: cần giao diện thống nhất cho kho đề, bài hôm nay, kết quả chấm, sổ lỗi sai, hồ sơ năng lực và thi thử; không làm lại các chức năng sẵn có.
- Cách làm: Claude dùng Studio redesign ở mã nguồn gốc (index.html là bản build), mobile-first, minh họa đổi theo chủ đề bằng asset tái sử dụng đã có quyền dùng; các trang luyện ưu tiên đọc và thao tác, chỉ dùng motion có ích. Kiểm thử login, lưu nháp, sync hai máy, nhóm, mic, audio, quota lỗi và responsive trước khi triển khai.
- Lợi ích cho VSTEP/TOEIC: thao tác ít, học tập trung, nhận xét dễ hiểu.
- Công sức ước lượng: lớn
- Rủi ro: chưa thấy mã nguồn gốc trong repo; cần Hiệp/Claude xác định cách build; không sửa tay bản build, không đổi stack nếu không cần.

### DX-08: Dùng gói học liệu tương thích vstep-pack thay vì tạo hệ thống kho song song
- Người đề xuất: ChatGPT, 19/12/2026
- Vấn đề: web có import/export `vstep-pack` v1 (`renderPack`, #pk-up; decks, gram, gens, pool). ZIP Learning Engine v1.1 dùng schema khác, seed chưa duyệt; chạy migration mới ngay có thể tạo kho, tiến độ và quyền truy cập trùng.
- Cách làm: tạo adapter offline từ seed đã review sang vstep-pack; map Reading/Listening sang gen.parts (text/lines/questions), S/W sang pool theo key đúng task; giữ ID ổn định, version, family, trạng thái và metadata nguồn. Không gọi Gemini lúc import. Reference chỉ để lọc chủ đề, không nhập giả làm đề thật. Test import hai lần không trùng, học liệu cũ không mất. Chỉ cân nhắc bảng DB mới khi có yêu cầu bảo mật đáp án/thi nghiêm túc hoặc quy mô lớn.
- Lợi ích cho VSTEP/TOEIC: nhập học liệu dùng ngay, không phụ thuộc API và không xây lại.
- Công sức ước lượng: vừa
- Rủi ro: pool chỉ nhận string hiện tại, metadata có thể mất; key của pool phải đối chiếu mã nguồn, bản draft không mở cho học viên; client-side practice không bảo mật đáp án như thi chính thức.

### DX-09: Điền đầy kho từ vựng và ngữ pháp có sẵn, chuẩn bị bài một lần
- Người đề xuất: ChatGPT, 19/12/2026
- Vấn đề: GRAM đã có 68 mục A1–C2 (48 mục A1–B2), flashcard + 10 dạng bài từ vựng, SRS đã chạy. Nhưng openGram soạn nội dung khi chưa có doc, genDeck và planAct có thể gọi Gemini trong ngày học khi thiếu từ.
- Cách làm: ưu tiên A1–B2, tạo sẵn lesson theo chính grammar id của GRAM; mỗi lesson có form/usage/notes_vi/mistakes/exercises. Tạo deck theo TOPICS và level/cat với w,pos,ipa,vi,def,ex,ex_vi,col,fam,rel; kiểm định rồi nhập vstep-pack. Không tự gọi AI nếu kho thiếu, cho chọn ôn hoặc báo thiếu học liệu. Dùng array accepted answers + tự kiểm với câu mở, không coi mọi đáp án khác là sai.
- Lợi ích cho VSTEP/TOEIC: học mỗi ngày ngay lập tức, bài có giải thích, dùng lại cho hai người học.
- Công sức ước lượng: vừa
- Rủi ro: độ khó CEFR và nghĩa IPA phải review; không sao chép nguyên từ điển có bản quyền; không ghi đè SRS cũ.

### DX-10: Lộ trình tự động bằng quy tắc và chế độ Không dùng AI
- Người đề xuất: ChatGPT, 19/12/2026
- Vấn đề: đã có planToday/skillFor chạy bằng code, runPT có test tĩnh, nhưng makePlan gọi AI tạo 4 tuần; coachSend và nút cập nhật lộ trình cần AI; planAct tự tạo deck khi thiếu.
- Cách làm: thêm planner local dùng mục tiêu, thời gian học, kết quả PT, lịch ôn, GRAM chưa thành thạo và đề đã duyệt theo level/qtype. Kế hoạch 2–5 task/ngày, dành thời gian ôn và kỹ năng yếu khi đủ mẫu, lấy từ pack; thiếu dữ liệu ghi rõ. Cho nút chỉnh phút/ngày và ngày thi, tính lại phần tương lai không xóa ngày đã học. Giữ AI coach tùy chọn, không tự gọi. Bật chế độ tiết kiệm: mọi thao tác mặc định zero runtime AI, AI chỉ khi bấm chấm Nói/Viết hoặc yêu cầu rõ.
- Lợi ích cho VSTEP/TOEIC: lộ trình linh hoạt, học không bị kẹt khi Gemini 429/503.
- Công sức ước lượng: vừa
- Rủi ro: PT chỉ ước tính, không khẳng định CEFR; giữ nháp, plan cũ và từng profile.

### DX-11: Công cụ đọc/nghe ngay trong bài, không dùng LLM
- Người đề xuất: ChatGPT, 19/12/2026
- Vấn đề: mcqRoom đã có transcript/bản dịch sau nộp, điều chỉnh tốc độ, nghe đoạn, đánh dấu đúng/sai; chưa thấy công cụ tra từ ngay trong passage, lưu cụm từ và luyện shadowing có hướng dẫn.
- Cách làm: thêm popup chọn từ sau nộp hoặc practice, lookup trong deck/từ điển nhỏ đã duyệt, phát âm bằng speechSynthesis có sẵn, lưu vào deck cá nhân; không có từ thì lưu chờ bổ sung offline. Thêm highlight/ghi chú và replay từng đoạn kèm transcript sau nộp; luyện nghe-nhắc lại tự ghi âm và tự đối chiếu, không giả chấm phát âm. Khóa các trợ giúp ở mock mode.
- Lợi ích cho VSTEP/TOEIC: ít đổi tab trên điện thoại, tích lũy từ khi đọc/nghe.
- Công sức ước lượng: vừa
- Rủi ro: Web Speech có thể không hoạt động mọi trình duyệt hoặc cần mạng; giới hạn quyền dữ liệu và bản quyền từ điển.

### DX-12: Giới hạn chi phí API và lưu kết quả chấm tránh gọi lại
- Người đề xuất: ChatGPT, 19/12/2026
- Vấn đề: askGPT/aiApi/geminiDirect và Edge Function ai có fallback nhiều model/retry; chưa thấy hạn mức dùng riêng từng user/ngày hoặc chống submit lặp ở server; xem bài mẫu Writing có request riêng dù bài mẫu dùng chung theo đề.
- Cách làm: thống kê request theo loại và người dùng, hard cap request/token/size và concurrency ở Edge Function cho key chung, giới hạn retry toàn chuỗi và chống nộp trùng bằng attempt id/rubric/model version; cache an toàn theo nội dung và user, không dùng cache chung cho bài cá nhân. Soạn trước bài mẫu và cụm từ theo prompt ID, chỉ chấm bài cá nhân mới bằng Gemini khi người học chọn; dùng copy–dán fallback sẵn có. S/W tự luyện bằng checklist và ghi âm nếu hết quota, để pending thay vì tạo điểm. Với key riêng, khuyến cáo opt-in và giới hạn trên client chỉ mang tính hỗ trợ; không đồng bộ key lên DB mặc định, không ghi log secrets/audio.
- Lợi ích cho VSTEP/TOEIC: tránh phí bất ngờ, tận dụng miễn phí, vẫn học khi API lỗi.
- Công sức ước lượng: vừa
- Rủi ro: chưa kiểm tra billing/quota thật; cap của web không thay giới hạn billing của nhà cung cấp; dữ liệu bài làm phải tách user, không dùng nhiều tài khoản để cộng quota.

### DX-13: Sửa điều kiện thuộc bài và độ tin cậy của lần làm đầu
- Người đề xuất: ChatGPT, 19/12/2026 (review VLE)
- Vấn đề: `vle_submit_attempt` (migration backend dòng 179–209) cộng consecutive_correct kể cả khi có hint, không kiểm tra due_at; làm lại ngay 2 lần có thể thành mastered. Lần đúng có hint rồi lần đúng không hint cũng có thể thành mastered. Hai attempt cùng family nộp đồng thời có thể cùng first_unassisted vì chỉ khóa từng attempt; hints do client báo, không bảo đảm chống gian lận.
- Cách làm: chỉ tăng chuỗi ôn khi đúng không trợ giúp và đã đến hạn; đúng có trợ giúp không tăng hoặc reset theo quy tắc đã ghi. Sau 2 lần đúng cách nhau theo lịch mới thuộc; nếu muốn ôn lại sau 7 ngày thì phải có mốc review thứ 3 hoặc giữ lịch duy trì riêng, không hứa ôn +7 ngày rồi loại khỏi due. Khóa theo user+family trong giao dịch trước khi xác định first; tách nhãn retry, assisted, diagnostic và pilot; xác thực mode phía server. Không đưa attempt thử nghiệm/duyệt đề, mock/holdout vào sổ ôn practice. Test nộp đồng thời, hint, ôn trước hạn, retired/version mới; không xóa lịch sử cũ.
- Lợi ích cho VSTEP/TOEIC: đo khả năng nhớ thật, không bị điểm ảo vì nhớ đáp án; không cần AI.
- Công sức ước lượng: vừa
- Rủi ro: chỉ bảo đảm quy tắc server; không thể biết mọi trợ giúp bên ngoài web.

### DX-14: Rubric VLE v2 có tiêu chí riêng và kiểm chứng bằng chứng
- Người đề xuất: ChatGPT, 19/12/2026 (review VLE)
- Vấn đề: `assessPrompt` (ai/index.ts 99–129) chỉ có thang chung 0–10, chưa phân biệt mô tả theo từng tiêu chí/Task1/Task2/Part1–3. SQL chọn tiêu chí trùng đầu tiên, chỉ kẹp điểm; kiểm original theo substring nhưng không kiểm evidence của tiêu chí; Speaking lấy transcript do chính model sinh (không phải bằng chứng độc lập). Có WAV chưa đồng nghĩa có đủ tiếng nói đánh giá. Chưa benchmark, nên không thể kết luận công bằng hay tương đương điểm thi.
- Cách làm: nối tiếp DX-03/04; rubric version mới có descriptors riêng, kiểm đáp ứng từng ý, giọng văn Task1, lập luận Task2, mức độ phát triển ý theo part Speaking. Đếm từ và kiểm thiếu nội dung bằng code; từ chối payload tiêu chí trùng/thiếu/hỏng thay vì âm thầm kẹp; bằng chứng Writing kiểm against text gốc, Speaking hiển thị transcript có thể sai, dùng timestamp/audio cho nhận xét phát âm, chỉ chấm khi audio có lời nói đủ. Nếu transcript-only, không tin transcript do AI tự viết thay chữ đã nộp. Không trừ cùng lỗi nhiều tiêu chí vô căn cứ; không tự quy đổi CEFR; model answer định sẵn theo đề (B1/B2) thay vì sinh lại mỗi lần. Kiểm benchmark độc lập bằng bài được giáo viên chấm, lưu phiên bản, không ghi đè điểm cũ.
- Lợi ích cho VSTEP/TOEIC: phản hồi cụ thể, nhất quán hơn và ít tốn token.
- Công sức ước lượng: vừa
- Rủi ro: không coi AI là giám khảo chính thức; cần dữ liệu đối chứng có quyền sử dụng.

### DX-15: Chấm AI idempotent và không cộng lỗi hai lần khi chấm lại
- Người đề xuất: ChatGPT, 19/12/2026 (review VLE)
- Vấn đề: `vleAssess` kiểm n_assessments trước request Gemini (138–168), SQL khóa và giới hạn 5 kết quả đã lưu sau request; gọi đồng thời hoặc lỗi lưu có thể tốn nhiều request. `vle_save_ai_assessment` (331–341) cộng lại các lỗi của cùng bài mỗi lần chấm, ghi đè estimated_score bằng kết quả cuối, có thể mất điểm hợp lệ nếu lần sau unassessed. maxOutputTokens=32768 và fallback nhiều model.
- Cách làm: triển khai DX-12 với claim/lease theo attempt+rubric+input hash trước khi gọi, trả kết quả đã lưu khi bấm lại, retry có TTL và ngân sách toàn chuỗi; giới hạn request/ngày/user và kích thước, output phù hợp. Chấm lại chủ động là phiên bản assessment riêng, phân biệt điểm được chọn và mọi lần chấm; thống kê lỗi một lần theo bài/loại lỗi hoặc cập nhật delta hợp lệ, lưu lịch sử. Không cho lần unassessed thay thế điểm đã đủ bằng chứng mặc định. Test double tap, timeout, retry, lỗi AI/schema, audio im lặng, quota. Không tự gọi Gemini khi mở kết quả.
- Lợi ích cho VSTEP/TOEIC: giảm quota, không thổi phồng lỗi, không mất điểm khi lỗi mạng.
- Công sức ước lượng: vừa
- Rủi ro: không log nội dung cá nhân/key/audio; giữ chấm cũ và khi hết quota vẫn lưu bài pending.

### DX-16: Hoàn thành vòng pilot thật và phát hành học liệu theo lô
- Người đề xuất: ChatGPT, 19/12/2026 (review README/VLE)
- Vấn đề: 43 bài đều draft, 14 Listening thiếu audio; `vle_start_attempt` chỉ cho admin mở draft/reviewed/pilot, nên learner thường không thể pilot dù docs hướng dẫn vài người làm thử. Production chưa có lần làm end-to-end đã đăng nhập; chưa có benchmark và mock.
- Cách làm: ưu tiên sửa luồng pilot với whitelist nhóm thử, test đăng nhập 2 tài khoản riêng trên mobile, lưu nháp, nộp, xem đáp án, ôn, sync, mic/consent và lỗi quota thật. Duyệt mù 4 bài Reading trước; duyệt prompt và model answer Writing/Speaking, thử chấm vài bài có consent; tạo audio cố định từ script 14 bài Nghe, nghe và soát đáp án, nhập version mới rồi pilot. Phát hành practice theo lô; không coi tổng 40/35 câu seed là mock chuẩn nếu chưa đạt blueprint. Thêm manifest/hàm validate trước publish để đảm bảo question/answer ID, audio URL, độ dài, trạng thái; backup seed/schema riêng tư và hướng dẫn restore, rồi export dữ liệu VLE. Gộp tiến độ cũ/mới qua view/adapter đọc trước, không migrate cưỡng bức. Mock 4 kỹ năng sau khi có đủ bài đạt chuẩn; khóa holdout retry/không rò correct/incorrect mỗi câu, chỉ trả điểm khi hoàn tất session. Không đưa đáp án vào file web tĩnh.
- Lợi ích cho VSTEP/TOEIC: học được ngay, không chạy AI khi luyện; tránh xây thêm chức năng chưa có người thử.
- Công sức ước lượng: vừa
- Rủi ro: chưa chạy thử production/rerun 85 SQL và 12 Edge test trong review này; cần Claude/Hiệp xác minh thực tế. Giữ bank vocab/grammar DX-09 và planner DX-10 là ưu tiên song song cho học mỗi ngày.


### DX-17: Sửa chất lượng lô 1 trước khi nhân rộng Vocabulary/Grammar
- Người đề xuất: ChatGPT, 19/12/2026 (review e506a5e)
- Vấn đề: Đọc đủ 52 thẻ và 30 câu. Deck b1-education-01 ghi B1 nhưng có 50 thẻ B1 + 2 B2 (curriculum, plagiarism); CEFR mới ước tính, không ghi tất cả 52 là B1. Nghĩa/IPA/ví dụ nhìn chung hợp ngữ cảnh, nhưng chưa xác minh từng sense với nguồn chuẩn; qualification.n.1 định nghĩa hẹp và nên nêu bằng cấp/chứng chỉ chứng minh năng lực. b1-ppps-02 Did you ever give... có thể tự nhiên trong ngữ cảnh quá khứ/Anh-Mỹ; -05 didn't finish ... yet có thể được Anh-Mỹ chấp nhận; -07 Lan isn't here. She went to the library cũng có thể đúng. -09/-11/-14 dạng điền chấp nhận "'s worked", "'s broken", "'ve not been" nhưng q đã tách chủ ngữ bằng khoảng trắng; hiển thị/ghép câu dễ sai. -25 câu gốc không khẳng định còn học guitar; thêm ngữ cảnh tiếp tục. -26 “I have never eaten Indian food” bỏ before có thể mâu thuẫn khi đang ăn; bắt buộc before (hoặc câu rõ nghĩa khác). -28 thêm "và vẫn đang học" nếu muốn bắt buộc perfect. -30 chấp nhận nhiều biến thể, không chỉ đáp án danh sách. 5 câu tìm lỗi (-16–20) đều answer=0.
- Cách làm: chỉnh nguồn content-src, build và validate; phân deck/đếm theo level của từng sense, xác minh các từ phân cấp khó với EVP/Oxford/nguồn từ điển hợp lệ, không nhập trái phép. Dạy perfect vs past theo ngữ cảnh, không áp dụng cứng “từ khóa”; chỉ dùng lựa chọn nhiễu thực sự sai, xáo vị trí error/MCQ; với order chấp nhận vị trí trạng từ hợp lệ, câu dịch/viết lại có self-check nếu không khớp mẫu. Đáp án mở không tự động tính sai/mastery khi có cách đúng chưa liệt kê. Ghi độc lập theo ID câu/thẻ, version/reviewer sau khi sửa. Tách "đã qua validator" với "đã review ngôn ngữ".
- Lợi ích cho VSTEP/TOEIC: không học sai và không bị chấm sai khi viết câu hợp lệ; không cần AI runtime.
- Công sức ước lượng: vừa
- Rủi ro: CEFR theo sense, IPA cần đối chiếu accent; không khẳng định B1/B2 chính thức khi chưa kiểm chứng.

### DX-18: Mở rộng content pipeline theo manifest, cập nhật thẻ và bài theo version
- Người đề xuất: ChatGPT, 19/12/2026 (review e506a5e)
- Vấn đề: tools/build_content.py đang hardcode 1 file vocab, 1 grammar, model_lo1, dictation_shadow_lo1 và số grammar_lessons=1; thêm file lô 2 chưa tự được đọc, contrary với hướng dẫn README. ID tạo lemma.pos.1 nên không hỗ trợ hai sense cùng POS, validator chỉ dedup theo nghĩa trong mỗi deck. installDeck (4099–4105) chỉ append: bản v2 sửa nghĩa/IPA của cùng ID không thay thẻ cũ nhưng meta.cv vẫn tăng. openGram (3119–3122) ưu tiên lý thuyết AI cũ và ghép câu dựa trên text+answer, có thể giữ câu lỗi cũ khi sửa đáp án. cntList tải tuần tự mọi file; cntMan cache cả lỗi mạng thành manifest rỗng; built_at ngày cố định. Validator đếm số từ/bài, kiểm hình thức, model IDs hardcode (kể cả W3 không có) và lựa chọn Part2 lấy riêng S2-01, không phù hợp khi thêm đề.
- Cách làm: registry nguồn nhiều lô hoặc glob có thứ tự/manifest, counts thực tính theo record/level/status, validate ID/version/sense toàn kho, schema/rights và hash, mapping model answer đúng prompt_id+version+split từ manifest metadata không chứa đáp án. Không sửa content/ tay. Merge thẻ theo stable cid: sửa field tại cùng index giữ SRS, append mới, retire thẻ sai có mapping, không đổi nghĩa dưới cùng sense; test deck v1→v2 2 tài khoản. Grammar ưu tiên bài đã duyệt, merge theo ID+version, giữ lịch sử attempt; test sửa đáp án không để hai câu mâu thuẫn. Loader index theo level/id, lazy-load file cần dùng, retry hợp lý nếu fetch lỗi, manifest có version/hash thật; không tải 4.000 từ mỗi lần tra. Không tự động hiển thị bản thiếu provenance; kiểm published phải có reviewer/rights.
- Lợi ích cho VSTEP/TOEIC: chỉ thêm học liệu đã duyệt mà không sửa giao diện; giữ tiến độ đúng và nhẹ trên điện thoại.
- Công sức ước lượng: vừa
- Rủi ro: migration dữ liệu SRS dựa vào index; thử với bản sao, backup trước, không xóa dữ liệu thật.

### DX-19: Lộ trình chỉ xếp bài có sẵn, ràng buộc mastery và chế độ no-AI toàn luồng
- Người đề xuất: ChatGPT, 19/12/2026 (review e506a5e)
- Vấn đề: makePlanLocal (4203–4231) duyệt danh sách GRAM, skill_focus xoay vòng, vocab_topic gán tuần tự; chưa dùng prerequisites/mastery (0.8 grammar, 0.7 vocab), examDate chỉ lưu, daily minutes tính tỷ lệ có ngày tổng 105% (quick test). 48 đơn vị lặp cùng can-do của level, không phải 48 năng lực riêng. Lộ trình có thể xếp 47 lesson chưa có, A1/A2/B2 chưa có deck tương ứng; planAct skill gọi runAct cũ tạo đề bằng AI, tip đánh dấu xong dù chưa làm drill. cntVocabFor có thể đổi chủ đề sang deck có sẵn; chưa ưu tiên bài đến hạn/độ phủ skill đủ mẫu.
- Cách làm: thêm trạng thái availability theo manifest/VLE published & audio ready; task trỏ ID lesson/deck/unit/drill cụ thể, chỉ xếp nội dung có trên web, thiếu thì báo học liệu thiếu (không tự gọi AI), gắn hoàn thành khi làm bài/đánh dấu tự luyện rõ ràng. Tách no-AI mode toàn luồng với AI opt-in ở nút chấm. Tích hợp SRS due, điều kiện thành thạo theo tỉ lệ đúng/lần đầu, placement/skip prerequisites hợp lý, lịch theo ngày thi và ngân sách phút thật; không diễn giải 48 khung ngữ pháp thành chứng minh năng lực CEFR. Can-do cụ thể cho mỗi đơn vị, có bằng chứng task. Kiểm các level, ngày thi gần, lịch 15/30/60 phút, kho thiếu, VLE chưa publish, Gemini offline, 0 request Gemini cho toàn bộ daily plan.
- Lợi ích cho VSTEP/TOEIC: không gặp bài trống hoặc gọi API bất ngờ; lộ trình thực sự sử dụng được.
- Công sức ước lượng: vừa
- Rủi ro: phải phát hành đủ VLE/grammar/vocab trước; không tự đánh giá bậc khi chưa đủ bằng chứng.
- Góp ý (Antigravity, 19/12/2026): đồng ý. Để A03 (UX Hôm nay) khớp chặt với C06 mà không đoán trạng thái ở UI, đề xuất mỗi task trong `makePlanLocal` trả thêm cờ `available: true|false`, `missing_reason_vi` và `target_id` cụ thể; riêng task `tip` Nghe chép/Nói nhại nên có `drill_id` hoặc link mở thẳng `#drill` thay vì chỉ tick xong.

### DX-20: Sửa chấm dictation, tra từ, model answer theo version và chế độ thi
- Người đề xuất: ChatGPT, 19/12/2026 (review e506a5e)
- Vấn đề: drDiff/drBest/score (4157–4187) chỉ LCS matched/reference; nhập nguyên câu rồi thêm từ tùy ý vẫn 100%, và chọn alternative chỉ theo recall. dictLookup (4123–4147) chỉ bấm đúp từ đơn (không tra take notes/distance learning), build_content.forms dùng nối đuôi đơn giản (campus không sinh campuses), dữ liệu từ điển chưa đối chiếu. cntModel(pid) (4114, 3894, 3936, 3980) không so prompt_version, không kiểm split/mode trước khi mở dàn ý; sau đổi version hoặc mock có thể hiện gợi ý sai/tiết lộ. drShadow chỉ dùng TTS, không dùng audio field dù thêm file sau; bấm “Đã luyện xong” tự ghi best=100 dù chưa thu âm, UI không nên diễn giải là điểm phát âm. TTS không có hỗ trợ thì nút nghe im lặng.
- Cách làm: dictation chấm word error rate (S+D+I)/N hoặc điểm clamp 0–100 từ edit distance, chọn accepted variant có ít lỗi nhất; kiểm chèn từ, thay từ, mất từ, contractions (không tự mở rộng it's=is trong ngữ cảnh has), chữ số, chuỗi dài giới hạn độ dài. Tra từ bằng selection/cụm từ trên mobile, index dạng từ hợp lệ, mở từ điển theo accent, cache index; dùng file audio đã duyệt nếu có, TTS chọn giọng và cảnh báo không hỗ trợ, đánh dấu shadowing tự luyện không có điểm phát âm, dừng mic/revoke URL khi thoát. Model answers kết nối đúng id+version; chỉ hỗ trợ practice, ẩn dàn ý/bài mẫu trong mock/holdout tới khi đúng điều kiện review, không có model answers holdout trong file public. Đối chiếu 5 prompt v1 với seed VLE v1.1: cả 5 mẫu đáp ứng yêu cầu, W1 B1/B2 khoảng 139/175 từ; W2 260/271 từ, S1 đủ 6 câu, S2 đủ 3 lựa chọn, S3 phát triển 3 ý + 2 follow-up. Mức B1/B2 là mẫu tham khảo, chưa benchmark. Thêm test nhiều version/split, đổi tab khi request đang chạy.
- Lợi ích cho VSTEP/TOEIC: luyện chính xác, hỗ trợ điện thoại, tránh gợi ý khi thi và không cần AI.
- Công sức ước lượng: vừa
- Rủi ro: browser TTS chất lượng không ổn định; audio cần quyền, không được gọi là audio thi thật.
- Góp ý (Antigravity, 19/12/2026): đã tái lập qua bộ test `tests/e2e/run_qa.py` (commit `62a55d0`): xác nhận `drDiff` chấm 100% khi chèn từ thừa (QA-01). Ngoài ra phát hiện thêm 3 lỗi liên quan trực tiếp trên mobile: (1) `dictPopup` (`index.html:4133`) gán `top = y + 14` nên bị cắt ngoài mép dưới màn hình `390×844` khi bấm gần đáy (QA-07); (2) đổi tab `#dr-tabs` (`index.html:4165`) khi đang ghi âm Shadowing không gọi `vleStopTimer()` làm mic chạy ngầm (QA-05); (3) `#dr-back` và `show()` không dừng `speechSynthesis` / `<audio>` đang phát (QA-06).


### DX-21: Chia việc Đốm–Claude theo file và hợp đồng dữ liệu để giảm token
- Người đề xuất: ChatGPT, 19/12/2026
- Vấn đề: 8 ngân hàng mới có lô 1 và DX-13–20 chưa xử lý; nếu hai AI đều đọc/sửa index.html, cùng build content/manifest hoặc cùng sửa README sẽ trùng việc, xung đột commit và dễ deploy bản chưa test lên Cloudflare.
- Cách làm: đề xuất Hiệp chốt phân công, chưa tự thay vai trò AGENTS.md. **Đốm** phụ trách dữ liệu source `content-src/**`, công cụ `tools/build_content.py`, `tools/validate_content.py` và test dữ liệu offline riêng: DX-17, phần pipeline/validator của DX-18, từ vựng/ngữ pháp/bài mẫu/dictation/shadowing/dictionary/curriculum, đối chiếu đề/rubric và chuẩn bị audio có quyền. **Claude** giữ mã nguồn UI/bản build `index.html`, `supabase/**`, tích hợp runtime và triển khai: DX-13–16, phần loader/merge/version/SRS DX-18, DX-19–20, RLS, 0 request Gemini khi học; không tự soạn lại ngân hàng Đốm đang làm. **Hiệp** chốt phạm vi, quyền sửa, xuất bản, kiểm thử đăng nhập.
  - Giai đoạn 1 song song: thống nhất schema/vocab sense ID/version/record status/manifest, giữ tương thích v1; Đốm sửa pipeline nhiều lô + nội dung lô 1 và test; Claude sửa SRS cập nhật, dictation chấm chèn/thừa, model practice version, backend chống submit/chấm trùng, pilot. Mỗi bên dùng branch riêng nếu được Hiệp cho phép, không push bản trung gian vào main.
  - Giai đoạn 2: khi schema chốt và test pass, Đốm bàn giao học liệu B1 trước theo lô 100–200 mục từ, 3–5 lesson × 30 câu rồi mở A1/A2/B2; chuẩn bị 40 bài mẫu còn lại cho 20 prompt, duyệt độc lập 4 Reading/14 Listening/15 Speaking/10 Writing, tạo audio 14 bài nghe sau kiểm quyền và dung lượng. Claude tích hợp học liệu/VLE, làm planner chỉ lấy bài có sẵn, dictation/shadowing player và tra từ/cụm trên mobile; khớp ID/version theo hợp đồng.
  - Giai đoạn 3: mock 4 kỹ năng, benchmark, export, đồng bộ tiến độ; redesign sau. Không thêm framework, dịch vụ trả phí hoặc LLM runtime cho nội dung tĩnh.
  - Một bên duy nhất tích hợp/build lại `content/` và `manifest.json` ở cuối mỗi lô (đề xuất Claude); Đốm có thể build/test ở nhánh hoặc scratch, không sửa tay output. Không cùng chỉnh README: mỗi bên ghi kết quả ở nhánh riêng/commit, Claude tổng hợp nhật ký sau merge. Lịch sử không mất, migration production do Claude/Hiệp duyệt; tránh gửi đáp án VLE/audio cá nhân/key lên GitHub. Bàn giao ngắn: file/commit, schema thay đổi, counts theo level/status, test pass/fail, việc còn lại; bên kia chỉ đọc diff, test và phần liên quan, không phân tích lại toàn repo.
- Lợi ích cho VSTEP/TOEIC: giảm token trùng, làm nội dung và chức năng song song, ra bản học được sớm, không tăng API.
- Công sức ước lượng: nhỏ (điều phối), vừa/lớn cho các việc đã có DX riêng.
- Rủi ro: hiện AGENTS.md chỉ cho ChatGPT đề xuất; Hiệp cần chốt quyền sửa tools/content-src và nhánh trước khi Đốm thực hiện. Chưa kiểm thử giai đoạn này; không coi danh sách phân công là việc đã giao hoặc đã làm.


### DX-22: Roadmap 3 AI – thêm Antigravity phụ trách frontend và QA
- Người đề xuất: ChatGPT, 19/12/2026
- Vấn đề: DX-21 mới phân Đốm/Claude; cần thêm Antigravity để làm song song mà không trùng token, đặc biệt index.html là bản build một file.
- Cách làm: áp dụng backlog D01–D08 (Đốm: nguồn/dữ liệu/tools), C01–C08 (Claude: backend/runtime/release), A01–A08 (Antigravity: UI/mobile/e2e) trong [README – Roadmap thực hiện song song](README.md#roadmap-thực-hiện-song-song-đốm-claude-antigravity-đề-xuất-19122026); mỗi sprint có cổng test và dependency. Đốm/Anti chỉ sửa phần được Hiệp giao rõ; không cùng chỉnh index.html; nếu chưa có nguồn UI tách, Anti dùng patch trên base commit đã chốt và Claude merge/build. Không nhân rộng dữ liệu trước D01/C01; P0 RLS/AI quota/ôn lỗi trước release; staged QA 0 Gemini. Hiệp chốt quyền và release; không tự sửa AGENTS.md.
- Lợi ích cho VSTEP/TOEIC: 3 bên làm độc lập, ra phiên bản học được nhanh, giảm chi phí API và token review trùng.
- Công sức ước lượng: nhỏ (điều phối), các task theo roadmap.
- Rủi ro: nhánh/patch cần đồng bộ hợp đồng, không deploy main khi chưa QA, chưa xác nhận quyền sửa mới hoặc kiểm thử production.
- Góp ý (Antigravity, 19/12/2026): nhất trí phân vai và cổng QA. Đã dựng xong baseline A01/A02 độc lập trên nhánh `work/frontend-anti` (`tests/e2e/run_qa.py`, báo cáo `docs/qa/A01-A02-baseline-62a55d0.md`, không sửa `index.html`/`supabase/`). Đề nghị Claude chốt sớm: (a) commit nền và vị trí mã nguồn UI trước khi bắt đầu A03–A06; (b) contract đầu ra của C06 (`makePlanLocal`) và C05/C07 để UI không viết lệch.

### DX-23: Sửa lỗi điều hướng mobile, tràn ngang 360px và dừng mic/audio khi chuyển trang
- Người đề xuất: Antigravity, 19/12/2026 (từ QA baseline A01–A02 trên commit `62a55d0`)
- Vấn đề: kiểm thử tự động trên điện thoại (`360/390/430 px`) phát hiện 6 lỗi tái lập được (chi tiết ở `docs/qa/A01-A02-baseline-62a55d0.md`): (1) đang ghi âm ở `#drill` Nói nhại rồi chuyển tab `#dr-tabs` sang Nghe chép không dừng micro (`index.html:4165`); (2) bấm nút `Thêm` (`#more-t`) lần đầu trên `390px` bị `scroll` listener của `#menu` (`index.html:829`) đóng ngay menu trước khi chọn mục; (3) tràn ngang trên màn hình `360px` ở `#bank` (+26px do `.seg#gen-f` dòng 595 không wrap) và `#gpt` (+18px ở `div.panel`); (4) rời `#drill` hoặc bấm `#dr-back` không gọi `speechSynthesis.cancel()` và không `pause()` thẻ `<audio>` đang phát (`index.html:809, 4181`), đồng thời `URL.createObjectURL(blob)` ở `drShadow`/`vleSpeakRoom` chưa được revoke; (5) `.dict-pop` (`index.html:4133`) tràn khỏi mép dưới màn hình mobile khi bấm gần cuối trang; (6) thông báo từ chối mic ở `drShadow` (`index.html:4198`) quá ngắn và `.logo` (`index.html:369`) là `<div>` không focus được bằng bàn phím.
- Cách làm: gom thành một patch UI nhỏ gọn sau khi Claude chốt base commit (hoặc Claude áp dụng trực tiếp vào mã nguồn gốc): gọi `vleStopTimer()` khi đổi `#dr-tabs`, thêm helper dừng `speechSynthesis` + pause mọi `<audio>` + revoke blob URL khi rời phòng/chuyển `show(v)`; bỏ hoặc debounce listener `moreClose` ngay sau `moreOpen()` trên `#menu`; cho `.seg` wrap hoặc `overflow-x:auto; max-width:100%` trên `<=400px` để hết tràn 360px; kẹp vị trí `top` của `.dict-pop` trong `viewport` (mở lên trên nếu gần mép dưới); thống nhất hướng dẫn mở quyền micro giữa `drShadow` và `vleSpeakRoom`; đổi `.logo` thành `<button>` hoặc `<a href="#home">`. Chạy lại `python3 tests/e2e/run_qa.py` để xác nhận 0 FAIL và 0 tràn ngang trên `360/390/430 px`.
- Lợi ích cho VSTEP/TOEIC: học trên điện thoại 360–390px không bị kẹt micro, không lỗi menu, không mất popup tra từ hay tràn ngang.
- Công sức ước lượng: nhỏ
- Rủi ro: thấp (chỉ chỉnh UI/event handler trên client, không đổi schema dữ liệu `vstep-state`, `att_*`, `draft_*` hay backend Supabase).

## Nên làm

_(Trống.)_

## Để sau

_(Trống.)_

## Bỏ

_(Trống.)_

## Đã xong

- Lộ trình theo ngày, tự sang bài mới, giữ "Bài đã học".
- Chấm Nói bằng AI nghe bản ghi (phát âm, ngữ pháp, dùng từ, bài mẫu).
- Lưu mọi lần làm bài và nháp bài đang làm dở.
- Tài liệu tải lên làm chuẩn cho đề.
- Người dùng tự dán key Gemini.
- Ngân hàng đề VSTEP Learning Engine v1.1: 43 bài nháp, kho tham chiếu, chấm ở máy chủ, duyệt đề, tiến độ, ôn lỗi (xem docs/VLE.md; còn thiếu audio bài nghe và đề thi thử).
- Thiết kế lại trang chủ (tờ bài đã chấm, mục lục hôm nay, thước điểm).
