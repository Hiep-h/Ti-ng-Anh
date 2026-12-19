# Quy tắc cho trợ lý AI

File này dành cho mọi trợ lý AI làm việc với repo (ChatGPT/Codex, Google Antigravity, Claude). Đọc [README.md](README.md) trước để hiểu web.

## Vai trò

- **ChatGPT/Codex và Antigravity:** đề xuất kế hoạch, ghi vào `KE-HOACH.md`.
- **Claude:** phản biện từng đề xuất, quyết định cái nào nên làm, rồi sửa code.
- **Hiệp (chủ repo):** chốt cuối cùng.

## Ghi nhật ký

- Ai sửa code, dữ liệu hoặc cấu hình (kể cả Claude) đều phải thêm một mục vào **"Nhật ký thay đổi"** trong README.md, mới nhất ở trên.
- Mỗi mục ghi: ngày giờ, việc đã làm, commit, đã kiểm tra bằng cách nào, việc chưa làm và chỗ cần review.
- Không ghi "đã xong" cho việc chưa kiểm tra.

## Được làm

- Thêm đề xuất mới vào mục **"Đề xuất mới"** trong `KE-HOACH.md`, đúng mẫu ở đầu file đó.
- Đọc `index.html` và `supabase/` để đề xuất cho sát với code thật (ghi tên hàm, id phần tử liên quan nếu biết).

## Không được làm

- **Không sửa `index.html` hay `supabase/`** trừ khi Hiệp bảo rõ. `index.html` là bản build; sửa tay ở đây sẽ bị bản build sau ghi đè.
- Không sửa hay xoá đề xuất của người khác, không tự chuyển đề xuất sang mục khác. Muốn góp ý thì thêm dòng `Góp ý (<tên>): …` ngay dưới đề xuất đó.
- Không đưa vào repo bất kỳ key bí mật nào: Gemini API key, Supabase secret key, service_role key, mật khẩu. Chỉ publishable key (`sb_publishable_…`) được phép nằm trong HTML.
- Không đề xuất dùng nhiều tài khoản Google để cộng dồn hạn mức Gemini miễn phí (vi phạm điều khoản).

## Ràng buộc khi đề xuất

- Web là **một file HTML tĩnh**, JS thuần, không bước build npm. Đề xuất cần framework hay server riêng phải nói rõ lý do và chi phí.
- Chạy được trên **gói miễn phí**: Cloudflare Pages, Supabase Free, Gemini API free tier (hạn mức theo phút và theo ngày, hay báo quá tải 503).
- Người dùng chủ yếu học trên **điện thoại**, tiếng Việt là ngôn ngữ giao diện.
- Giữ nguyên dữ liệu đã lưu (`vstep-state`, các doc `att_…`, `draft_…`): đổi cấu trúc thì phải có cách chuyển dữ liệu cũ.
- Mục tiêu là đỗ VSTEP B1–B2 rồi TOEIC; tính năng không giúp việc đó thì ghi rõ lợi ích khác.

## Cách viết

- Tiếng Việt, ngắn, cụ thể. Một đề xuất = một việc.
- Nêu vấn đề người học gặp trước, rồi mới đến cách làm.
