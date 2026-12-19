# Tự học Tiếng Anh

Web tự ôn VSTEP (mục tiêu B1–B2) rồi TOEIC 4 kỹ năng, dùng cho 2 người học cùng nhau. Có lộ trình theo ngày, bài Viết/Nói được AI chấm và chữa lỗi, kho đề chung theo nhóm và lưu lại mọi bài đã làm.

- Web chính: https://tu-hoc-tieng-anh.pages.dev
- Bản dự phòng: https://hiep-h.github.io/Ti-ng-Anh

## Cách web chạy

Không có server riêng. Mọi thứ là trang tĩnh cộng dịch vụ miễn phí:

| Phần | Ở đâu | Làm gì |
| --- | --- | --- |
| Giao diện | `index.html` (một file: HTML + CSS + JS) | Cloudflare Pages tự build lại khoảng 1 phút sau mỗi lần push lên `main` |
| Tài khoản, dữ liệu | Supabase: Auth + bảng `docs`, `groups`, `group_members`, `shared` (bật RLS) | Đồng bộ tiến độ, bài làm, kho đề giữa các máy |
| AI chấm bài | Supabase Edge Function `supabase/functions/ai/index.ts` gọi Gemini API | Key Gemini nằm trong secret của Supabase, không nằm trong HTML. Người dùng cũng có thể dán key Gemini của chính họ |

Trong `index.html` chỉ có Project URL và publishable key (`sb_publishable_…`) của Supabase. Quyền đọc/ghi do RLS quyết định.

## Chức năng chính

- **Lộ trình theo ngày:** tự sang bài mới khi hôm trước đã làm ít nhất một bài; bài chưa xong được dời sang hôm sau; danh sách "Bài đã học" xem lại được.
- **4 kỹ năng:** Đọc, Nghe (trắc nghiệm), Viết, Nói. Bài Nói ghi âm liên tục, AI nghe bản ghi và chấm phát âm, ngữ pháp, dùng từ, kèm bài mẫu.
- **Lưu bài:** mọi lần làm (đề, bài làm, ghi âm, phần chữa) được lưu để xem lại. Bài đang làm dở có nháp, thoát ra vào lại vẫn đúng đề cũ.
- **Tài liệu chuẩn:** tài liệu người dùng tải lên được dùng làm chuẩn cho đề và bài tập của cả web.
- **Nhóm:** tạo/nhập mã nhóm để dùng chung kho đề.
- **Cập nhật:** có bản mới thì hiện thanh thông báo, không tự tải lại giữa lúc đang làm bài.
- **Ngân hàng đề** (Thêm → Ngân hàng đề): đề tự soạn qua duyệt draft → phản biện → thử nghiệm → xuất bản; chấm trắc nghiệm ở máy chủ, AI chấm Viết/Nói theo rubric, lịch sử, ôn lỗi lặp lại, tiến độ theo dạng câu. Chi tiết: [docs/VLE.md](docs/VLE.md).

## Thư mục

```
index.html                       toàn bộ web (bản đã build)
supabase/functions/ai/index.ts   Edge Function gọi Gemini (và chấm Viết/Nói của ngân hàng đề)
supabase/migrations/             SQL ngân hàng đề (bảng vle_*, hàm chấm, quyền)
supabase/tests/                  kiểm thử SQL và script gỡ (chỉ chạy ở staging)
docs/VLE.md                      tài liệu ngân hàng đề
README.md                        file này
AGENTS.md                        quy tắc cho trợ lý AI (Codex/ChatGPT, Antigravity, Claude)
KE-HOACH.md                      nơi đề xuất và phản biện kế hoạch phát triển
```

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

## Muốn đề xuất tính năng

Ghi vào [KE-HOACH.md](KE-HOACH.md) theo mẫu trong file. Claude sẽ đọc, phản biện và xếp vào "Nên làm", "Để sau" hoặc "Bỏ".
