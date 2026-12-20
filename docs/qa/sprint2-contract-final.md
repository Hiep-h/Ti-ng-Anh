# Contract Sprint 2 đã chốt (`C05–C07` ↔ `A03–A06`)

- Tác giả: Claude, 19/12/2026. Đối chiếu đề xuất `docs/qa/sprint2-ui-contract-A03-A06.md` (nhánh `work/frontend-sprint2` @ `c3ba4de`) với code trên `main` @ `c6d2402`.
- Quy ước:
  - **(đã có)**: đang chạy trên production, UI dùng được ngay.
  - **(C05/C06/C07)**: Claude sẽ làm trên `work/backend-claude`.
  - Mọi trường mới đều tuỳ chọn. Plan cũ, `vstep-state`, `att_*`, `draft_*` vẫn chạy như trước.
- Chia file:
  - Claude chỉ sửa phần logic: `makePlanLocal`, các hàm helper dưới đây, thư mục `supabase/`.
  - Antigravity sửa phần hiển thị: `renderTodayPlan`, các phòng làm bài, CSS.
  - Nếu phải đụng cùng một hàm, báo trước trong README.

## 1. C06 – task trong `makePlanLocal` (cho A03)

Mỗi phần tử `p.plan.days[].tasks[]`:

| Trường | Kiểu | Ghi chú |
|---|---|---|
| `type` | `"vocab" \| "grammar" \| "skill" \| "drill" \| "tip"` | `"drill"` là loại mới, thay cho task `tip` Nghe chép/Nói nhại. `tip` chỉ còn dùng cho mẹo chung, không gắn với bài nào. |
| `target_id` | `string` | `vocab` → id bộ thẻ (`b1-education-01`). `grammar` → id bài (`b1-ppps`). `skill` → id unit VLE (`R1-01`) hoặc id đề trong kho cũ. `drill` → id bài trong `content/drill/*` (`dict-b1-01`). |
| `drill_tab` | `"dict" \| "shadow"` | Chỉ có khi `type==="drill"`. |
| `available` | `boolean` | `true` nếu `target_id` có trong `content/manifest.json` hoặc trong danh sách unit VLE người học được làm. Không có trường này thì coi là `true` (plan cũ). |
| `missing_reason_vi` | `string` | Chỉ có khi `available===false`. Ví dụ: "Chưa có bộ từ B2 chủ đề Môi trường". |
| `source` | `"content" \| "vle" \| "ai"` | **Cập nhật 20/12 (đã làm C06):** bài kỹ năng lấy từ Ngân hàng đề (`vle`) khi người học đã đăng nhập và có bài practice nhìn thấy, chưa làm (Nghe chỉ khi `audio_status==="ready"`). Không có thì vẫn là bài AI soạn khi bấm (`ai`, `target_id` = mã act cũ). Lý do: hiện ngân hàng chưa có bài published cho người học thường, bỏ hẳn bài kỹ năng thì lộ trình mất phần kỹ năng. Từ vựng, ngữ pháp, nghe chép/nói nhại luôn là `content`. |
| `min`, `act`, `text_vi`, `done`, `level`, `topic`, `id` | như cũ | Giữ nguyên để tương thích. |

- C06 **ưu tiên xếp bài đã có sẵn**. Task `available:false` chỉ xuất hiện khi cả tuần không còn bài phù hợp, và mỗi ngày tối đa 1 task như vậy.
- Claude sẽ thêm 3 helper, UI chỉ cần gọi:
  - `openTask(task)` → `Promise<void>`: mở đúng màn hình theo `type`/`target_id`/`drill_tab`, kể cả `#drill` đúng tab và đúng bài. UI không cần tự dựng hash.
  - `taskDraft(task, ctx?)` → `boolean`: bài Ngân hàng đề đang làm dở (đọc `vle-unit-att-<unit>` → `vle-ans-<attempt>`); bài AI của ngày lộ trình thì truyền `ctx = {day: 'YYYY-MM-DD', k: 't<i>'}` (đọc chỉ mục `dk-index`, đồng bộ, không gọi mạng).
  - `planMark(type, target_id)`: đánh dấu xong task của ngày hôm nay khi người học làm xong bài ở màn khác (nghe chép, nói nhại, nộp bài Ngân hàng đề). UI không cần tự gọi.
  - Task thêm cho `skill` nguồn `vle`: `version`, `status`, `skill`, `title_vi`. Task `drill` thêm `title_vi`, `level`.
  - `vleDueCount()` → `Promise<number>`: số lỗi VLE đến hạn ôn. Gọi RPC `vle_review_due()` (đã có, chỉ đọc). Trả `0` khi chưa đăng nhập, mất mạng hoặc lỗi; không bao giờ throw; giữ kết quả 60 giây.

## 2. C07 – Nghe (cho A05)

**Nghe chép / Nói nhại (đã có)**
- Dữ liệu bài: `x.audio` (URL tĩnh trong `content/`) và `x.seg_times: [[start,end],...]`, đơn vị giây.
- Nhãn nguồn: có `x.audio` → "Audio thu sẵn"; không có → "Giọng máy trình duyệt".
- Claude thêm `drSource(x)` → `"file" | "tts"` để UI không phải tự đoán.

**Phòng Nghe VLE (C07)**: không trả `audio_url`, vì bucket `vle-audio` là private.
- **Cập nhật 20/12/2026 (Claude, migration 006):** audio đề nằm ở bucket riêng tư **`vle-unit-audio`** (chỉ `audio/mpeg`), tách khỏi bucket ghi âm `vle-audio` của người học (bucket đó chỉ nhận WAV và chia thư mục theo user). Khoá vẫn là `units/<unit_id>/<version>.mp3`. `unit.duration_s` có thể có thêm.
- `vle_start_attempt` và `vle_attempt_review` vẫn trả `unit.audio_status` (đã có), thêm:
  - `unit.audio_key`: đường dẫn trong bucket, dạng `units/<unit_id>/<version>.mp3`;
  - `unit.seg_times`: tuỳ chọn, cùng định dạng như trên.
- UI lấy URL qua helper `vleAudioUrl(attempt)` → `Promise<string|null>`, trả URL có chữ ký, hạn 10 phút.
  - Trả `null` khi không có quyền hoặc lỗi. Khi đó UI hiện "Không tải được audio, thử lại" và **không** cho nộp bài khi chưa nghe được audio.
- Phía server: thêm policy storage chỉ cho đọc `units/<unit_id>/…` khi người học **đang có lượt làm unit đó**. Nhờ vậy audio đề mock/holdout không lộ cho người chưa làm.
- `script` và `translation_vi`: như cũ, chỉ có trong `vle_attempt_review` sau khi nộp, và không có khi `locked`.

## 3. C05 – trạng thái chấm (cho A06)

Edge Function `ai` nhận body `{vle_attempt, audio?}` (đã có trên production). UI rẽ nhánh theo trường `error`, không theo mã HTTP:

| HTTP | Body | UI nên làm |
|---|---|---|
| 200 | `{result, model}` | Tải lại `vle_attempt_review`. |
| 200 | `{cached:true}` | Nội dung này đã chấm rồi, **không tốn lượt**. Tải lại review. |
| 409 | `{error:"busy_grading"}` | Đang chấm ở tab hoặc máy khác (khoá 3 phút). Khoá nút, gợi ý tải lại sau vài giây. |
| 429 | `{error:"daily_cap", cap:20}` | Hết 20 lượt chấm hôm nay. Bài đã lưu; mở phần tự soát; ngày mai chấm lại. |
| 429 | `{error:"too_many"}` | Bài này đã chấm 5 lần, không chấm thêm. |
| 429 | `{error:"quota"}` | Gemini tạm hết hạn mức. Giữ bài ở trạng thái chờ chấm, hiện nút Chấm lại. |
| 503 / 504 / 502 | `{error:"busy" \| "timeout" \| "model" \| "bad_ai_output"}` | Giữ bài ở trạng thái chờ chấm, hiện nút Chấm lại. |
| 409 | `{error:"not_submitted"}` | Bài chưa nộp (lỗi luồng). |
| 404 / 401 / 500 | `notfound` / `auth` / `server`, `save_failed` | Báo lỗi chung. Riêng `auth` thì mời đăng nhập lại. |
| (mất mạng) | fetch throw | Giữ bài ở trạng thái chờ chấm, hiện nút Chấm lại. |

- Chấm thất bại: `vle_ai_release` chỉ mở khoá (claim → `failed`) để bấm Chấm lại được ngay. **Lượt đã tính vẫn bị trừ** (`vle_ai_usage.n` không giảm): hạn mức đếm số lần gửi đi chấm, kể cả lần lỗi, để lỗi lặp lại không thành vòng gọi Gemini không giới hạn. UI nên nói rõ "lần chấm lỗi vẫn tính 1 lượt" khi hiện số lượt còn lại.
- Câu thông báo: tất cả mã trên đã có trong `VLE_ERR` ở `index.html`. A06 chỉ đổi cách trình bày (khoá nút, mở phần tự soát), giữ `VLE_ERR` là nguồn câu chữ duy nhất.
- **Không có `force_regrade`.** Cùng nội dung và cùng rubric thì luôn trả `cached`; muốn chấm lại phải là một bài nộp khác.
  - Vì vậy không cần hộp xác nhận "tốn 1 lượt" cho bài đã có điểm.
  - Nút Chấm lại chỉ hiện khi bài còn chờ chấm, tức là chưa có điểm hợp lệ.
- Chế độ AI chung (không phải VLE) cũng có thể trả `daily_cap`, khi đó `cap:150`.

## 4. Chặn lộ đáp án ở mock/holdout (sửa đề xuất mục 4)

- `mode` chỉ có 4 giá trị: `practice | diagnostic | mock | pilot`. `holdout` là `split` của unit, không phải mode, nên không có trường hợp `mode==='holdout'`.
- Quy tắc chặn: `a.mode==='mock' || r.locked===true`. Khi đúng thì không hiện dàn ý, bài mẫu, tra từ hay bài giải. Server đã trả `locked:true` cho đề mock thuộc split holdout.
- `pilot`: người làm thử vẫn xem được bài mẫu, để duyệt đề.
- Claude thêm `vleHideAids(a, r)` → `boolean` để UI và `cntModel` dùng chung một điều kiện.

## 5. Mục A04 (không thuộc C05–C07)

Đồng ý với đề xuất:
- `dictLookup(phrase)` nhận cụm 1–4 từ: chuyển chữ thường, bỏ dấu câu ở hai đầu, tra cả cụm trước rồi mới tra từng từ.
- Trường `accent` trong thẻ hoặc từ điển nhận `"UK" | "US"` (tuỳ chọn).
- Item `rewrite`/`trans` trong `content/grammar` có thể có `self_check:true`. Không có trường này thì UI vẫn cho tự đối chiếu khi câu người học không khớp `answer`.
- Claude sẽ thêm `self_check` và `accent` ở lô học liệu sau. UI không được giả định trường nào là bắt buộc.

## 6. Mốc cho bộ E2E

- **Viết test được ngay:**
  - các mã lỗi ở mục 3 (hàm `ai` trên production đã trả đúng);
  - quy tắc chặn ở mục 4, dựa trên `mode`/`locked`;
  - nhãn nguồn Nghe chép, dựa trên `x.audio`.
- **Chờ Claude đẩy C05–C07 lên `work/backend-claude`:**
  - các trường `available`, `target_id`, `drill_tab`;
  - các helper `openTask`, `taskDraft`, `vleDueCount`, `vleAudioUrl`, `drSource`, `vleHideAids`;
  - mock trong `run_qa.py` cần thêm RPC `vle_review_due` và `storage createSignedUrl` cho đường dẫn `units/...`.
