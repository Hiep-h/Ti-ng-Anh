# VSTEP v1.0 — bàn giao học liệu (20/12/2026)

**Trạng thái:** nguồn đã qua review L24–25, sẵn sàng cho Claude tích hợp staging; chưa phải web production. Đây là đề luyện tự soạn theo cấu trúc VSTEP, không phải bản sao đề thi thật đã xác thực hay thang điểm hiệu chuẩn.

- Anti duyệt ở commit `94545a2c434706a73ed87dbc211669dcb5754ee8`, 0 P0/P1.
- Private release: [English-Learning-Private / work/vstep-v1.0](https://github.com/Hiep-h/English-Learning-Private/tree/work/vstep-v1.0/release/vstep-v1.0) — commit `be480226ef77e76a61eefccf306d04b44903f944`. Index và trình materialize nằm ở đó; không cần chuyển ZIP. Không copy private vào repo web.
- `manifest.json` ghim SHA256 và kích thước các file nguồn học liệu và tools của phiên bản này; không ghim frontend đang được Claude sửa.

## Kiểm kê

| Ngân hàng | Số lượng |
|---|---:|
| Reading (passage/unit) | 60 |
| Listening (unit/audio) | 140 |
| Writing (task) | 60 |
| Speaking (part/task) | 60 |
| Tổng đơn vị VSTEP | 320 |
| Trắc nghiệm R/L | 950 |
| Blueprint mock 4 kỹ năng, 23 unit mỗi đề | 10 |
| Guide riêng theo task W/S | 95 |
| Model riêng theo task W/S | 36 |
| Từ vựng A1–B2 | 2.268 |
| Ngữ pháp / bài tập | 48 / 1.440 |
| Model bank chung | 50 |
| Dictation / Shadowing | 100 / 100 |
| TOEIC bộ luyện / câu | 48 / 265 |

Model/guide riêng chưa phủ đủ 120 task W/S; task còn thiếu dùng rubric/self-check chung, không tự chấm band như điểm thật. Model bank chung là ngân hàng riêng, không cộng dồn thành độ phủ task. Từ vựng và TOEIC chưa đạt quy mô mục tiêu, sẽ nâng cấp sau VSTEP.

## Claude — tích hợp theo thứ tự
1. Đọc README private release, materialize đúng commit bằng script. Chạy `python tools/vstep_release.py --private-dir /tmp/vstep-v1-private --index /path/to/private/clone/release/vstep-v1.0/index.json --require-audio`. Không phát hành khi hash fail. Audio đã có 140 review PASS khớp script/hash; lần đóng gói này không tải/kiểm byte MP3 hoặc nghe lại 140 file.
2. Tích hợp public projection/bank qua build hiện có; không đưa file nguồn private, transcript, answer, rubric model dành riêng cho chấm, SQL hoặc private index vào assets tĩnh. Keys được truy cập qua luồng DB/server được phân quyền và chỉ trả feedback sau nộp bài. Kiểm staging RLS, test tài khoản khác, không lưu service-role key ở client.
3. Giữ ID/version và lịch sử: L16 v2 (L17 patch), L18 v2, L19, L20 và legacy; không import đè lịch sử. L17 bảy audio vá thay bản cũ, L19 tám sample + 48 completion. Review seed và migration trên staging trước khi chạy; không chạy SQL theo lô mù quáng.
4. Dùng `placement/` v2, `strategy/`, `daily/`, `srs/`, `exam/` theo policy và tools reference L21–25; cấp kế hoạch ngày theo rule (Anki SRS, mastery, sửa lỗi, VSTEP mock). Nút bắt đầu học tự chọn bài theo due/weakness/time, nhưng không gọi LLM.
5. Giữ P2 Anti: quick B2 strict không lấy nhãn B2–C1; chỉ cho mixed khi người học chọn. Event ledger phải atomic/idempotent với cập nhật progress, retry/replay không nhân đôi lượt/điểm; kiểm transaction và nhiều thiết bị.
6. Chấm R/L bằng dữ liệu/rules, không gọi API. W/S: model + rubric tự học trước; chỉ khi người dùng bấm yêu cầu chấm AI mới gọi API, có trạng thái lỗi/hủy hợp lý. Không tự tạo đề, tự chữa lỗi, tự tóm tắt/tư vấn, auto AI khi mở trang.
7. Kiểm đủ 4 kỹ năng, timer/tạm dừng/khôi phục, blueprint đúng 23 unit, audio mobile, điểm và lưu tiến độ, route daily/SRS, kiểm DevTools Network không phát sinh yêu cầu AI khi mở trang hay học bình thường; giữ lịch sử cũ. Claude mới build/deploy với frontend hiện tại sau khi Hiệp duyệt.

## Kiểm thử nguồn
`py_compile`, 8 test suites / 90 test PASS (private fixtures đã gắn), build/validate 0 lỗi/0 cảnh báo; kiểm 320 unit và ID, 950 MCQ, projection, keys, 10 blueprint không trùng, 95 guide + 36 model đúng version, placement v2, audio review 140/140. Không thay index.html, supabase, content/ hay main. Đây là kiểm kỹ thuật và đối chiếu review, không phải review CEFR/IPA độc lập mọi thẻ hay chấm chuẩn hóa VSTEP.

