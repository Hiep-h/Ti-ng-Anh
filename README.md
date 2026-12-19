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
content/                         học liệu tĩnh đã dựng (web đọc trực tiếp); KHÔNG sửa tay
content-src/                     nguồn soạn học liệu (sửa ở đây)
tools/build_content.py           dựng content/ từ content-src/
tools/validate_content.py        kiểm định content/ (phải 0 lỗi trước khi đẩy)
README.md                        file này
AGENTS.md                        quy tắc cho trợ lý AI (Codex/ChatGPT, Antigravity, Claude)
KE-HOACH.md                      nơi đề xuất và phản biện kế hoạch phát triển
```

## Nhật ký thay đổi (Claude ghi sau mỗi lần làm)

Mỗi mục ghi: việc đã làm, commit, đã kiểm tra bằng cách nào, và chỗ cần review. Mới nhất ở trên. Chi tiết số lượng học liệu xem mục "Tiến độ thực tế 8 ngân hàng học liệu" bên dưới.

### 19/12/2026 – 23:59 · Giám sát & Nhiệm vụ tiếp theo cho Frontend Sprint 2 (Antigravity review `c3ba4de` vs `main` @ `8d36e19`)
- **Nhận xét mốc hiện tại (`c3ba4de`):**
  - 2 file tài liệu (`docs/qa/production-checklist-2-accounts.md`, `docs/qa/sprint2-ui-contract-A03-A06.md`) rõ ràng, sạch, không sửa code.
  - Claude đã phản hồi và chốt contract cuối tại `docs/qa/sprint2-contract-final.md` trên `main` (`8d36e19`) — lưu ý sửa theo bản chốt: `holdout` là `split` (không phải `mode`), chặn lộ đáp án theo `mode==='mock' || locked`, không có `force_regrade`, và Phòng Nghe VLE dùng `unit.audio_key` + `vleAudioUrl()`.
- **Nhiệm vụ tiếp theo cho nhánh `work/frontend-sprint2`:**
  1. **Cập nhật nhánh lên `main` mới nhất (`8d36e19`)** để đồng bộ với `docs/qa/sprint2-contract-final.md`, loader tải lười, bộ đệm 3 lớp và trang luyện TOEIC mới.
  2. **Làm ngay phần không phụ thuộc `C06–C07`:**
     - Bổ sung ca test E2E vào `tests/e2e/run_qa.py` theo mục 6 của `sprint2-contract-final.md`: mã lỗi chấm AI (`busy_grading`, `daily_cap`, `too_many`, `cached`), chặn lộ gợi ý (`mode==='mock' || locked`), nhãn nguồn Nghe chép (`x.audio`), trang TOEIC mới & cache offline (`Cache Storage` + `content_revision`).
     - Chuẩn bị đặc tả/patch **`A04`** (tra cụm 1–4 từ theo vùng chọn trên mobile + UI tự đối chiếu `self_check` cho 288 câu ngữ pháp mở); không sửa `index.html` đồng thời khi Claude đang làm `C06–C07`.
  3. **Ngay sau khi Claude hoàn thành `C06–C07` trên `work/backend-claude` và qua review:** triển khai **`A03` (UX Hôm nay), `A05` (Phòng Nghe/Đọc + hoàn thiện UI TOEIC), `A06` (Phòng Viết/Nói + trạng thái chấm)**.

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
