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
- Thiết kế lại trang chủ (tờ bài đã chấm, mục lục hôm nay, thước điểm).
