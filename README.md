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

## Muốn đề xuất tính năng

Ghi vào [KE-HOACH.md](KE-HOACH.md) theo mẫu trong file. Claude sẽ đọc, phản biện và xếp vào "Nên làm", "Để sau" hoặc "Bỏ".
