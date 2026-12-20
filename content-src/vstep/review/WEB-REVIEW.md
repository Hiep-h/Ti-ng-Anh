# Quy trình nghiệm thu web chung — Hiệp / Đốm / Claude / Antigravity

## Một repo, hai môi trường, một danh sách lỗi
- Repo web: https://github.com/Hiep-h/Ti-ng-Anh; production `main` → https://tu-hoc-tieng-anh.pages.dev. Không thay production trực tiếp.
- Private: https://github.com/Hiep-h/English-Learning-Private; chỉ dữ liệu học liệu/đáp án/audio được cấp quyền. Không đưa secret hay dữ liệu học viên vào GitHub.
- Claude tạo nhánh integration/staging từ main mới nhất (đề xuất `review/web-staging`), merge/cherry-pick nguồn đã Anti duyệt theo phiên bản, không merge mù toàn bộ nhánh. Cloudflare Pages Preview Deployments tự tạo link preview từ PR nội bộ repo khi preview được bật. Hiệp/Claude kiểm Cloudflare Workers & Pages → project → Settings → Build → Branch control → Preview branch, chỉ cho nhánh cần review. Copy URL preview thực tế từ Deployments/PR vào mô tả PR, cùng commit SHA và ngày build.
- Tài liệu chính thức: https://developers.cloudflare.com/pages/configuration/preview-deployments/ và https://developers.cloudflare.com/pages/configuration/git-integration/github-integration/.
- **Quan trọng:** preview không mặc nhiên có backend/DB riêng. Dùng môi trường Supabase staging riêng và dữ liệu giả lập, không dùng tài khoản người học thật, không cấp service_role ra client. Nếu chưa có backend staging thì chỉ review giao diện không ghi dữ liệu thật; chặn luồng ghi/AI bằng fixture/mock trước test. Preview có thể lộ qua URL; bật Access nếu chứa dữ liệu không công khai, cấp quyền phù hợp cho reviewer. Không phát hành private JSON/transcript/đáp án cùng static assets.
- Dùng PR + Issues/README làm chung: mỗi lỗi có ID, SHA, URL, browser/viewport, thao tác tái hiện, expected/actual, bằng chứng, mức P0/P1/P2, người xử lý, retest. Không paste token/password, email học viên, câu trả lời cá nhân hay audio cá nhân.
- Hiệp duyệt cuối. Claude chịu trách nhiệm tích hợp/UI/SQL, Đốm chịu nguồn học liệu/policy và review UX, Anti review độc lập chất lượng nội dung + chức năng + bảo mật. Không cùng sửa một file; mọi thay đổi trên nhánh riêng; không merge main khi còn P0/P1; ghi nhật ký.

## Checklist (theo thứ tự)
| ID | Kiểm thử | Tiêu chí | Người chính |
|---|---|---|---|
| R01 | Zero AI | Network log mở home/đăng nhập/học/ôn/chấm R-L/daily/thi thử: 0 yêu cầu AI; chỉ W/S sau nút chấm rõ ràng, cache/retry idempotent, không tự gọi khi refresh | Anti + Claude |
| R02 | Tách staging, RLS | Hai người dùng giả lập không đọc/ghi lẫn; không lộ keys, scripts, URL audio ngoài quyền; không ghi production từ preview; auth và cache an toàn | Anti |
| R03 | Mobile V4 | 360/390/768px không tràn ngang, nút chạm dễ, contrast/keyboard, tab đọc/câu hỏi giữ vị trí, audio controls | Đốm + Anti |
| R04 | Học hôm nay | 15/30/45 phút, mục đến hạn > budget, bài dở, backlog, yếu skill; refresh và đổi thiết bị không đổi agenda hoặc nhân đôi | Đốm + Claude |
| R05 | Học liệu | Đúng ID/version: v1.0 320 unit, 950 MCQ, 10 mock; sample và guide đúng đề, 140 audio đúng hash, không phát âm thanh nhầm; từ vựng/IPA/tags review theo lô | Đốm + Anti |
| R06 | Thi thử | 4R/40Q, 14L/35Q, 2W, 3S; timer, pause/resume theo chế độ, chấm đúng khóa; chưa chấm W/S thì không giả band; ledger không lặp | Anti |
| R07 | Mastery/SRS | Due queue, lỗi lặp, ngày Việt Nam, atomic ledger+CAS, hai thiết bị, dữ liệu cũ không mất; grammar chưa nối đánh dấu rõ | Claude + Anti |
| R08 | Hiệu năng | đo Lighthouse/mobile hoặc DevTools cold load 3 lần, JS errors, request count, transfer size; lazy load deck/grammar/audio, không tải toàn bộ ngân hàng khi vào home | Anti |
| R09 | Học liệu sau học | Báo lỗi theo task/card ID + version + loại lỗi, lưu local hoặc bảng riêng có RLS; Đốm nhận báo cáo ẩn danh, phân biệt offline/no-data; không gửi tự động cho AI | Đốm + Claude |

## Mẫu issue
```text
[WEB-Rxx] Tên lỗi ngắn
Build / commit:
Preview URL (không kèm token):
Thiết bị/browser/viewport:
Tái hiện:
Kỳ vọng:
Thực tế:
Bằng chứng đã ẩn thông tin cá nhân:
Mức độ: P0 (rò dữ liệu/chi phí/mất dữ liệu), P1 (hỏng luồng học), P2 (UX/nội dung nhỏ)
Owner:
Fix commit / Retest:
```

## Theo dõi học thực tế, không API
Chỉ dùng dữ liệu người học đồng ý chia sẻ hoặc báo cáo tổng hợp: ngày học, thời lượng, mục dự kiến/hoàn thành, số thẻ due/answered, accuracy theo skill/tag đủ mẫu, thời gian làm đề, lỗi lặp theo ID/version và yêu cầu chấm AI chủ động. Đầu kỳ không có dữ liệu thì không suy ra band. Không chuyển ghi âm, bài viết, danh tính hay bài làm thô vào GitHub. So sánh tuần, ưu tiên backlog, phân tích điểm yếu theo tag và sửa học liệu; quy tắc điều chỉnh cần đủ dữ kiện, tránh thay lộ trình quá nhanh.
