# Ngân hàng đề VSTEP (VSTEP Learning Engine) trong web

Tài liệu kỹ thuật cho phần "Ngân hàng đề" (menu **Thêm → Ngân hàng đề**, đường dẫn `#vle`). Tài liệu gốc là gói *VSTEP Learning Engine v1.1*. Gói đó có đáp án, nên **không** đưa lên repo này.

## 1. Đối chiếu với web hiện có

| Yêu cầu trong tài liệu | Web này | Cách làm |
| --- | --- | --- |
| Framework, route `/api/vle/*` | Một file `index.html` tĩnh trên Cloudflare Pages, không có server Node | Các route được thay bằng **hàm SQL `security definer`** trên Supabase (gọi qua `supa.rpc`). Hàm chạy phía server, trong giao dịch, lấy người dùng từ `auth.uid()` |
| Auth | Supabase Auth (email + mật khẩu), giữ nguyên | Không đổi |
| Schema, migration | Bảng cũ `docs`, `groups`, `group_members`, `shared` | Chỉ **thêm** bảng `vle_*`, không trùng tên, không sửa bảng cũ |
| Điểm, lịch sử cũ | Lưu trong `docs` (JSON theo người dùng) | Tách riêng. Ngân hàng đề có lịch sử và tiến độ riêng (tab Tiến độ trong trang Ngân hàng đề) |
| Chấm AI | Edge Function `ai` gọi Gemini | Thêm chế độ `{ vle_attempt }`: chấm Viết/Nói theo rubric v1, lưu bằng service role |
| Service role | Chỉ có trong Edge Function (biến môi trường có sẵn của Supabase) | Không có trong HTML hay repo |

## 2. "API" = hàm SQL

| Route trong tài liệu | Hàm | Ghi chú |
| --- | --- | --- |
| GET /api/vle/units | `vle_list_units(p_skill, p_part, p_topic, p_admin)` | Người học: chỉ `published`, bản mới nhất. Quản trị (`p_admin`): thấy cả draft/reviewed/pilot |
| POST /api/vle/attempts | `vle_start_attempt(p_unit_id, p_version, p_mode, p_idem, p_retry)` | Idempotent theo `(user, p_idem)`. Kiểm tra trạng thái, split (holdout/mock chỉ chế độ `mock`), bài nghe phải có audio `ready` |
| GET /api/vle/attempts/:id | `vle_get_attempt(p_id)` | Chỉ chủ bài. Đề không có đáp án |
| POST …/submit | `vle_submit_attempt(p_id, p_responses, p_hints)` | `SELECT … FOR UPDATE`. Nộp lại thì trả kết quả cũ. Kiểm tra id câu, trùng câu, đáp án 0–3. Chấm bằng `vle_unit_private`. Bỏ trống tính sai, `raw_total` = tổng số câu. Thời gian tính ở server. Ghi lỗi để ôn |
| GET …/review | `vle_attempt_review(p_id)` | Chỉ sau khi nộp. Đề `holdout` ở chế độ `mock` chỉ trả điểm |
| GET /api/vle/progress | `vle_progress()` | Điểm theo kỹ năng, chuỗi điểm, đúng/sai theo dạng câu và chủ đề (chỉ lần làm đầu), lần làm lại tính riêng, cờ "chưa đủ dữ liệu", gợi ý bài, lịch sử |
| GET /api/vle/review/due | `vle_review_due()` | Lỗi đến hạn ôn |
| PATCH /api/vle/profile | `vle_update_profile(p_goal_level, p_goal_date, p_minutes)` | Chỉ ba trường này |
| POST …/review/:item/retry | `vle_start_attempt(…, p_retry => true)` | Tạo lần làm mới, không sửa lần cũ |
| (chấm Viết/Nói) | Edge Function `ai` → `vle_assess_context`, `vle_save_ai_assessment` | Hai hàm này chỉ `service_role` gọi được |
| (xoá dữ liệu) | `vle_delete_my_data()` | Trình duyệt xoá file ghi âm trong `vle-audio/<uid>/` trước |
| (duyệt đề) | `vle_admin_unit`, `vle_admin_set_status`, `vle_admin_reference` | Chỉ người có trong `vle_admins` |

## 3. Quy tắc bảo mật đang được thực thi

- Bảng `vle_unit_private` (đáp án, bằng chứng, giải thích, script nghe) và `vle_reference_records`: không cấp quyền cho `anon` hay `authenticated`.
- Mọi hàm bị thu hồi quyền `EXECUTE` từ `public` và `anon`, rồi cấp lại đúng hàm cho `authenticated`. Supabase mặc định cấp quyền cho `anon`, nên bước thu hồi này là bắt buộc.
- Người dùng không ghi thẳng vào `vle_attempts`, `vle_responses`, `vle_assessments`, `vle_error_reviews`. Mọi thay đổi đi qua hàm.
- `first_unassisted`, điểm, đúng/sai, thời gian, `user_id` đều do server xác định.
- Kết quả AI được kiểm lại ở SQL: tên tiêu chí theo kỹ năng, điểm kẹp 0–10, lỗi nào mà `original` không có trong lời người học thì bị bỏ, điểm tổng chỉ tính khi đủ tiêu chí. Bài Nói không có ghi âm thì phát âm và trôi chảy là `null`, trạng thái `unassessed`. Tối đa 5 lần chấm mỗi bài.
- Ghi âm: bucket riêng tư `vle-audio`, chỉ WAV, tối đa 10 MB, mỗi người chỉ đọc/ghi/xoá được thư mục `<user_id>/` của mình. Chỉ lưu khi người học đánh dấu đồng ý. Nghe lại qua signed URL hết hạn sau 2 phút.

## 3b. Luật bổ sung ở migration 004 (DX-13, DX-15/12, DX-16)

- **Ôn lỗi (DX-13), chỉ cho bài ở chế độ practice:**
  - Câu sai → hẹn ôn sau 1 ngày, chuỗi đúng về 0.
  - Đúng, không gợi ý và **đã đến hạn** → chuỗi +1: lần 1 hẹn +3 ngày, lần 2 hẹn +7 ngày, lần 3 thì coi là thuộc.
  - Đúng trước hạn hoặc có gợi ý → không tăng chuỗi, giữ ngày hẹn.
  - "Lần đầu không trợ giúp" chỉ tính ở chế độ practice/diagnostic.
  - Khi nộp bài, server khoá theo người dùng + family (`pg_advisory_xact_lock`) để hai bài nộp cùng lúc không cùng được tính là lần đầu. Phần này chưa thử với hai phiên thật chạy song song.
- **Chấm AI một lần (DX-15) và hạn mức (DX-12):**
  - Trước khi gọi Gemini, Edge Function xin khoá qua `vle_ai_claim`, theo bài + mã băm nội dung (bài viết, ghi âm) + rubric. Kết quả: `cached` (đã chấm đúng nội dung này, không gọi lại), `busy` (đang chấm, dưới 3 phút), `quota` (hết lượt ngày), hoặc `go`. Gemini lỗi thì nhả khoá (`vle_ai_release`) để chấm lại được.
  - Hạn mức mặc định: 20 lượt chấm Viết/Nói mỗi người mỗi ngày (`VLE_ASSESS_DAILY_CAP`) và 150 lượt AI khác (`AI_GENERAL_DAILY_CAP`), tính theo giờ Việt Nam.
  - Chấm lại cùng bài không cộng lỗi lần hai; lần chấm không ra điểm không thay điểm hợp lệ đã có; mọi lần chấm vẫn lưu trong `vle_assessments`.
  - Phần chấm bài dùng `maxOutputTokens` 8192.
- **Pilot (DX-16):**
  - Bảng `vle_pilot_users`; quản trị thêm hoặc bỏ người ở Duyệt đề → Người làm thử.
  - Người thử thấy bài trạng thái Thử nghiệm và chỉ làm được ở chế độ `pilot`. Bài đã xuất bản thì không làm ở chế độ pilot.
  - Lần làm pilot không vào sổ ôn và không tính vào tiến độ.
- **Sao lưu:** migration 004 tạo bản sao dữ liệu vle_* trong schema `vle_backup` (`*_20261219`) trước khi đổi luật.

## 4. Dữ liệu đã nhập

Seed `002_vle_seed.sql` (giữ ngoài repo vì có đáp án):

- 43 unit, tất cả `draft`: 4 Reading (40 câu), 14 Listening (35 câu, chưa có audio), 15 Speaking, 10 Writing.
- Kho tham chiếu: 626 nhóm chủ đề, 692 lượt ghi nhận, 35 bản ghi nguồn, 2 metadata, 1 blueprint.
- Chạy lại seed không tạo bản trùng (`on conflict do nothing`).

## 5. Chạy thử ở staging (Postgres cục bộ)

```sh
psql -d stage -f supabase/tests/supabase_stub.sql         # mô phỏng auth, storage, quyền mặc định của Supabase
psql -d stage -f supabase/migrations/20261219000001_vle_schema.sql
psql -d stage -f supabase/migrations/20261219000003_vle_backend.sql
psql -d stage -f 002_vle_seed.sql                          # file seed riêng, không có trong repo
psql -d stage -f supabase/tests/vle_test.sql               # 85 kiểm thử, in "ALL VLE TESTS PASSED"
psql -d stage -f supabase/tests/vle_rollback.sql           # thử gỡ (XOÁ dữ liệu vle_*)
```

Bộ kiểm thử bao gồm: ẩn danh bị chặn, người A/B không thấy dữ liệu của nhau, không đọc được đáp án, nộp lại không cộng đôi lỗi, đáp án ngoài 0–3 (cả 1.5 hay "1") bị chặn, câu của bài khác bị chặn, giữ phiên bản đề trong lịch sử, người dùng không sửa được điểm, draft bị ẩn, đề holdout không lộ đáp án, ghi âm chỉ trong thư mục của mình, xoá tài khoản thì xoá dữ liệu học tập, rollback.

## 6. Thêm đề mới (draft → reviewed → pilot → published)

1. **Soạn**: viết unit theo `units.schema.json` của gói (id mới, `family_id` mới cho bài khác nội dung, `version: 1`, `status: "draft"`, `split: "practice"`). Bài Reading theo hướng dẫn tạo đề trong README của gói: một lần một bài, kiểm tra bằng `check.py`.
2. **Dựng seed**: chạy `build_seed.py` của gói trên máy (ngoài repo) để tách payload công khai và riêng tư, rồi ra file SQL.
3. **Nhập**: chạy file SQL trong Supabase → SQL Editor. Bài mới vào ở trạng thái Bản nháp.
4. **Phản biện**: người duyệt (tài khoản trong `vle_admins`) mở **Ngân hàng đề → Duyệt đề**, đọc bài, đáp án, nhiễu, bằng chứng. Nên cho một AI khác hoặc một người làm mù bản không đáp án trước (xem phần "Gửi ChatGPT… chỉ kèm R002.blind.json" trong README của gói). Ghi chú rồi bấm → Đã phản biện.
5. **Thử nghiệm** (pilot): vài người làm thử. Xem câu nào ai cũng sai, nhiễu nào không ai chọn.
6. **Xuất bản**: bấm → Xuất bản. Người học thấy bài từ lúc này.
7. **Sửa đề đã dùng**: không sửa tại chỗ. Tạo `version` mới của cùng `id`, nhập lại, duyệt lại từ đầu. Bản cũ chuyển sang Ngừng dùng; lịch sử cũ vẫn giữ đúng phiên bản.

Thêm quản trị viên (chạy trong SQL Editor):

```sql
insert into public.vle_admins(user_id) select id from auth.users where email = 'email-cua-ban@example.com';
```

## 7. Chưa làm

- **Audio cho 14 bài nghe**: cần tạo (TTS hoặc thu âm có quyền), nghe kiểm tra, lưu ở nơi người học phát được, rồi tạo version mới có `audio_status: "ready"`. Hiện bài nghe hiện "Chờ file nghe" và không bắt đầu được, đúng như yêu cầu.
- **Đề thi thử (mock), holdout, phiên thi đủ 4 kỹ năng**: cấu trúc DB và luật split đã có, chưa có đề. Điểm Viết tổng (Task1 + 2×Task2)/3 và điểm 4 kỹ năng chỉ tính khi có phiên thi thử, nên chưa hiển thị.
- **Người chấm** (`human_reviewed`) và **benchmark**: chưa có giao diện; `benchmark.template.json` để dành cho giai đoạn 5.
- **Sửa nội dung đề ngay trên web**: chưa có trình soạn; hiện nhập bằng SQL (bước 2–3 ở trên).
- **Xuất dữ liệu của người học**: chưa có nút xuất riêng cho ngân hàng đề.
