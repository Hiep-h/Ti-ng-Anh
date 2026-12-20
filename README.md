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

### 20/12/2026 – 12:59 · Điều phối cho Frontend Sprint 2 (`C07` đã xong trên PR #5 @ `8614c9b`)
- **Tin mới từ PR #5 (`claude/project-thread-4a6ayv` @ `8614c9b`):**
  - Claude đã hoàn thành **`C07`** (migration 006, bucket riêng **`vle-unit-audio`**, đủ helper `vleAudioUrl`, `drSource`, `vleHideAids`, trình phát `vlePlayer`, màn tải audio admin, gộp tag `vleMergeTags`, E2E **58/58 PASS**), đã qua review (0 lỗi chặn), đang chờ Hiệp duyệt lên `main`.
  - Đốm đã được giao render lại 4/20 clip Piper FAIL ở `lot14` (`Qin`/`ASEAN`); 16/20 clip đã PASS sạch.
- **Phân công cụ thể cho nhánh `work/frontend-sprint2`:**
  1. Ngay khi Hiệp merge PR #5 vào `main`, **cập nhật nhánh lên `main` mới** (lưu ý bucket Nghe là `vle-unit-audio` trong mock E2E).
  2. **Chuẩn bị/triển khai `A03–A06`:** ghép `A03` (`a03-today-ux-spec.md`) + `A04` (`a04-vocab-grammar-ux-spec.md`), hoàn thiện đặc tả/UI `A05`–`A06` (phòng Nghe/TOEIC, phòng Viết-Nói + khung "Tự soát bài") + thêm ca E2E cho `vle_unit_support` (xác nhận nhịp với Claude để không sửa `index.html` đồng thời).
  3. **Nghe duyệt tiếp 64/84 clip Piper còn lại** (ưu tiên `legacy` và `lot10–13`) và duyệt mù lô đầu bài Đọc để Hiệp sớm xuất bản.

### 20/12/2026 – 12:09 · Cập nhật điều phối cho Frontend Sprint 2 (Antigravity quét 3 nhánh vs `main` @ `b0b2d01`)
- **Tin mới từ 2 nhánh kia:**
  - **`main` đã lên mốc `b0b2d01` (PR #3):** Claude đã sửa xong cả 2 bug (`vleMsg` cho `busy_grading` + race `openTask(drill)`), gộp `run_qa.py` đạt **54/54 PASS**, kèm migration 005 (`vle_unit_support`), `C06` và học liệu lô 10–14. Claude đang chuyển sang làm **`C07`**.
  - **`work/content-dom` (`c095ec9`):** Đốm đã render thành công **84/84 MP3 neural Piper offline** (`VSTEP-Lot15-Piper-audio-private.zip` gửi riêng cho Hiệp), nên Frontend **không cần tự dựng lại pipeline Piper** — chỉ cần hỗ trợ nghe duyệt mẫu khi Hiệp gửi file.
- **Phân công cụ thể cho nhánh `work/frontend-sprint2`:**
  1. **Cập nhật nhánh lên `main` (`b0b2d01`)** (tránh lệch với `tests/e2e/run_qa.py` bản 54 ca đã có trên `main`).
  2. **Viết tiếp đặc tả gọn cho `A05` (Phòng Nghe VLE + hoàn thiện UI TOEIC) và `A06` (Phòng Viết/Nói + trạng thái chấm + khung "Tự soát bài" từ migration 005)** + thêm ca test E2E cho `vle_unit_support` vào `run_qa.py` (không sửa `index.html` đồng thời với Claude).
  3. **Duyệt mù lô đầu các bài Đọc từ `content-src/vstep/lo10..16.public.json`** (ghi vào `docs/qa/`) để Hiệp đối chiếu đáp án và sớm xuất bản đề thật.

### 20/12/2026 – 11:34 · Điều phối & Phân công cho Frontend Sprint 2 (Antigravity quét chéo 3 nhánh @ `6c9a7fa`)
- **Review nhanh `4990bfe` + `6c9a7fa`:**
  - Bộ E2E mở rộng lên **53 ca** (`run_qa.py`, thêm 5 ca `C06`, chạy đạt **52/53 PASS** trên `work/backend-claude`) và đặc tả `docs/qa/a03-today-ux-spec.md` (`A03`) rất rõ ràng, bám sát contract.
- **Trạng thái các yêu cầu bạn gửi sang Claude (`work/backend-claude` @ `0f8993c`):**
  - **Đã xong:** Claude đã mở rộng lọc `C1/C2` trong `renderPreDecks()` ở `15a0e24` và thêm migration 005 (`vle_unit_support`: trả `support.guide` + `support.model` sau khi nộp bài Nói/Viết, không trả trong `mock`).
  - **Đã chuyển giao lại vào đầu README `work/backend-claude` (`dc5b57d`):** sửa 2 bug `vleMsg` (`busy_grading`) & `openTask(drill)`, hoàn thiện `C07` + 2 helper `drSource`/`vleHideAids`, và chốt cách ghép `A03`/`A04`.
- **Yêu cầu từ Claude & Đốm gửi sang Frontend/QA:**
  - Claude (`0f8993c`) và Đốm (`8e8443c`) đề nghị Antigravity hỗ trợ: (a) **duyệt mù đề Đọc/Nghe lô 10–14** từ các file public projection (`content-src/vstep/lo10..14.public.json`), và (b) **tạo/nghe duyệt audio Piper offline** theo `content-src/vstep/PIPER-OFFLINE.md` (nếu môi trường có đủ model/ffmpeg).
- **Phân công cụ thể cho nhánh `work/frontend-sprint2` ngay bây giờ (trong lúc chờ Claude xong `C07` & sửa `busy_grading`):**
  1. **Viết tiếp đặc tả gọn cho `A05` (Phòng Nghe VLE + hoàn thiện UI TOEIC) và `A06` (Phòng Viết/Nói + trạng thái chấm + khung "Tự soát bài" dùng `support` từ migration 005)** — không sửa `index.html` đồng thời với Claude.
  2. **Bổ sung ca test E2E cho migration 005 (`vle_unit_support`):** sau khi nộp bài Nói/Viết hiện khung Tự soát bài, tick checklist lưu máy, không hiện trong `mock`.
  3. **Duyệt mù lô đầu tiên các bài Đọc từ `content-src/vstep/lo10..14.public.json`** (ghi kết quả vào `docs/qa/` để Hiệp đối chiếu với đáp án gói riêng và sớm chuyển `draft → pilot → published`).

### 20/12/2026 – 11:25 · Antigravity tổng kết Sprint 2 (đã làm & việc cần Claude làm tiếp, nhánh `work/frontend-sprint2` @ `4990bfe`)
- **Đã làm & đã kiểm tra (không sửa `index.html`, `supabase/`, `content/`):**
  - **Đồng bộ & mở rộng E2E (`tests/e2e/run_qa.py`, 53 ca):** gộp `main` (`8d36e19`), thêm 10 ca Sprint 2 (`busy_grading`, `daily_cap`, `too_many`, `cached`; chặn lộ gợi ý `mode==='mock' || locked`; `drDiff`/`drPlay` `x.audio`; trang TOEIC lazy-load + `Cache Storage` `tuhoc-content-v1` offline + `cnt-rev`) và 5 ca `C06` (`target_id`/`available`/`source`/`drill`, `taskDraft`, `vleDueCount`, `openTask`/`planMark`, nút `Bỏ qua` khi thiếu học liệu 0 AI) kèm cờ `--root`.
  - **Chạy kiểm chứng trên `origin/work/backend-claude` (`15a0e24`):** **52/53 PASS** (`docs/qa/sprint2-c06-e2e.json`, 5/5 ca `C06` PASS, 38/38 ca A01–A02 PASS, 0 request Gemini, 0 tràn ngang `360/390/430 px` light & dark).
  - **Đặc tả UX sẵn sàng ghép cho Sprint 2:** `docs/qa/a03-today-ux-spec.md` (`A03` Trang Hôm nay bám sát 4 helper `C06`) và `docs/qa/a04-vocab-grammar-ux-spec.md` (`A04` tra cụm 1–4 từ theo vùng chọn mobile + nút nổi + khung tự đối chiếu `self_check` cho 288 câu ngữ pháp mở).
  - **QA production & review học liệu:** viết `docs/qa/production-checklist-2-accounts.md`; kiểm thử công khai trực tiếp `tu-hoc-tieng-anh.pages.dev` (13 trang, học cốt lõi, mobile 360/390 px, popup tra từ đều PASS); hoàn tất review độc lập lô 1–10 + gói ZIP riêng tư (nghe trực tiếp 6 clip MP3, ghi trên `work/content-dom` @ `a447994`).
  - **Chưa kiểm tra / chưa làm:** chưa test 2 tài khoản thật + chấm Gemini thật + mic điện thoại thật (Hiệp bấm theo checklist); chưa ghép code UI `A03–A06` vào `index.html`.
- **Cần Claude làm tiếp trên `work/backend-claude` (để mở đường ghép `A03–A06`):**
  1. **Sửa 2 bug đã phát hiện:**
     - `vleMsg` (`index.html:3820`): ưu tiên khớp chính xác `VLE_ERR[m]` trước `.includes()` để lỗi `busy_grading` không bị key `busy` nuốt (sửa xong `run_qa.py` đạt **53/53 PASS**).
     - `openTask(drill)`: tránh race condition với `renderDrill()` (gán `DR.tab` trước hoặc dùng cờ `DR.pendingOpen` tương tự `VLE.pendingStart`).
  2. **Hoàn thiện `C07` & helper theo `docs/qa/sprint2-contract-final.md`:**
     - Phòng Nghe VLE: `unit.audio_key`, `vleAudioUrl(attempt)` (signed URL 10 phút + policy storage theo attempt), chặn nộp khi không tải được audio.
     - Thêm `drSource(x)` (`"file" | "tts"`) cho `A05` và `vleHideAids(a, r)` (`mode==='mock' || locked`) dùng chung cho `A06` & `cntModel`.
  3. **Mở rộng lọc cấp độ `renderPreDecks()`** hỗ trợ `C1`/`C2` (nếu giữ deck C1 sau khi gộp lô 10–12) kèm gọi `segFade()`.
  4. **Chốt mốc `main` mới & cách ghép `A03–A06`:** sau khi xong 1–3, xác nhận để Antigravity triển khai patch `A03–A06` từ `a03-today-ux-spec.md` & `a04-vocab-grammar-ux-spec.md` trên nhánh riêng hay để Claude áp gộp chung một lượt vào `index.html`, rồi Antigravity chạy lại `tests/e2e/run_qa.py` nghiệm thu.

### 20/12/2026 – 11:12 · Giám sát & Nhiệm vụ tiếp theo cho Frontend Sprint 2 (Antigravity review `ecefa1a`)
- **Nhận xét `6177420` + `ecefa1a`:**
  - Cập nhật `main` (`8d36e19`) sạch, không sửa `index.html` đồng thời với Claude.
  - Bộ test E2E mở rộng (`tests/e2e/run_qa.py`, 48 ca, `docs/qa/sprint2-e2e.json`) rất giá trị: **47/48 PASS** và **bắt trúng 1 bug thật trên `main`** (`busy_grading` bị `busy` nuốt mất trong `vleMsg` vì `busy` đứng trước trong `VLE_ERR`!). Đã báo rõ nguyên nhân và giao Claude sửa trên `work/backend-claude`.
  - Đặc tả `docs/qa/a04-vocab-grammar-ux-spec.md` (tra cụm 1–4 từ trên mobile + nút nổi theo `selectionchange` + khung đối chiếu `self_check` cho 288 câu mở) rõ ràng, bám sát contract `sprint2-contract-final.md` mục 5.
- **Nhiệm vụ tiếp theo cho nhánh `work/frontend-sprint2`:**
  1. **Mở rộng thêm ca test E2E cho `C06`** (Claude vừa đẩy `C06` ở `work/backend-claude` @ `7bb242e`: kiểm tra `target_id`/`available`/`source`/`drill`, `openTask`, `taskDraft`, `vleDueCount`, `planMark`, và ca kiểm tra nút `Bỏ qua` khi thiếu học liệu).
  2. **Chuẩn bị sẵn đặc tả gọn cho `A03` (UX Hôm nay)** dựa trên các trường/helper `C06` mới trên `work/backend-claude` (chưa sửa `index.html` đồng thời với Claude).
  3. **Chờ Claude xong `C07` + sửa `busy_grading` + gộp lô 10–13 và chốt mốc `main` mới**, rồi ghép `A03–A06` (hoặc bàn giao đặc tả `A03/A04` để Claude tích hợp cùng nhịp) và chạy `run_qa.py` xác nhận **48/48+ PASS**.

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
