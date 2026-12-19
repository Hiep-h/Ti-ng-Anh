# Đề xuất Contract UI ↔ Backend cho Sprint 2 (`A03–A06` ↔ `C05–C07`)

- **Base commit:** `c6d2402` (`main`) · **Tác giả:** Antigravity (19/12/2026)
- **Mục đích:** Chốt trước hình dạng dữ liệu giữa Claude (`C05–C07`) và Antigravity (`A03–A06`) để UI không phải đoán trạng thái, giữ tương thích ngược 100% với dữ liệu cũ (`vstep-state`, `att_*`, `draft_*`) và không sửa đồng thời `index.html`.

---

## 1. `A03` (UX Hôm nay) ↔ `C06` (`makePlanLocal` & `renderTodayPlan`)

Hiện `makePlanLocal()` (`index.html:4256`) mới sinh `{type, level, topic, id, act, text_vi, min}` nên UI chưa biết bài nào **đã có sẵn học liệu** hay **thiếu kho**, và task `tip` Nghe chép/Nói nhại chỉ có nút "Đã làm" thay vì mở thẳng bài.

**Đề xuất mở rộng mỗi phần tử trong `p.plan.days[].tasks[]` (các trường mới đều optional để giữ tương thích plan cũ):**

```json
{
  "type": "vocab | grammar | skill | drill | tip",
  "target_id": "b1-education-01 | b1-ppps | R1-01 | dict-b1-01",
  "drill_tab": "dict | shadow",
  "available": true,
  "missing_reason_vi": "",
  "source": "content | vle | ai_optin",
  "min": 15
}
```

- **Quy ước hiển thị ở `A03`:**
  - Nếu `available === false`: hiện nhãn `Thiếu học liệu` + `missing_reason_vi`, **không tự gọi AI**; chỉ hiện nút phụ chọn ôn bài có sẵn hoặc opt-in AI rõ ràng.
  - Nếu `type === "drill"` (thay cho `tip` hướng dẫn chung): bấm mở thẳng `#drill` đúng tab `drill_tab` và đúng bài `target_id`.
  - **Thẻ "Bài tiếp theo nên làm ngay" ở đầu `#today`:** lấy task đầu tiên chưa `done` và `available !== false` (ưu tiên `review` → `due` SRS/VLE → task chính); nếu bài đang có nháp (`draft_*` hoặc `vle-ans-*`), hiện nhãn `Đang làm dở · Làm tiếp`.
  - **Lỗi VLE đến hạn:** cần 1 hàm đọc nhẹ (read-only, trả `0` nếu chưa đăng nhập hoặc offline) để hiển thị cạnh `Ôn thẻ đến hạn` mà không gọi AI.

---

## 2. `A04` (UX Từ vựng & Ngữ pháp) ↔ `C01` / `D03–D07`

- **Tra cụm từ trên mobile (`dictLookup` / `dictPopup`):**
  - Hiện chỉ bắt `dblclick` và chặn chuỗi có khoảng trắng (`/\s/.test(s)`). Trên điện thoại (iOS/Android), người học bôi đen từ/cụm từ dễ hơn bấm đúp.
  - **Contract đề xuất:**
    - `dictLookup(phrase)` nhận chuỗi 1–4 từ, chuẩn hoá chữ thường + bỏ dấu câu hai đầu (`take notes`, `distance learning`).
    - UI thêm nút nổi nhỏ `"Tra từ"` ngay khi có `window.getSelection()` hợp lệ trong `.ptext, .vle-pass, .qt, .dr-text, .essay-body` (tự ẩn khi mất selection hoặc trong `dictLocked()`).
    - Nếu card/dict có trường `accent` (`"UK"` / `"US"`), hiển thị rõ cạnh IPA (vd `UK /ˈɡrædʒ.u.eɪt/`).
- **Câu mở ngữ pháp (`rewrite` / `trans`) tự đối chiếu:**
  - Nếu item bài tập có `self_check: true` (hoặc dạng `rewrite`/`trans` khi người học gõ không khớp nguyên văn mảng `answer`): thay vì chấm sai cứng, hiển thị câu người học + các đáp án mẫu + 2 nút: **Câu mình đúng nghĩa & ngữ pháp** / **Mình làm chưa đúng (ôn lại)**. Không gọi AI.

---

## 3. `A05` (UX Phòng Nghe/Đọc, Dictation & Shadowing) ↔ `C07`

- **Dictation & Shadowing (`drPlay`, `drDict`, `drShadow`):**
  - `drPlay` (`index.html:4194`) đã hỗ trợ `x.audio` + `x.seg_times` và `drDiff` đã chấm edit distance (trừ từ thừa).
  - **Bổ sung UX đề xuất:**
    - Hiển thị rõ 1 nhãn nhỏ trên đầu bài: `Audio thu sẵn` (khi có `x.audio`) hoặc `Giọng máy trình duyệt (chỉ dùng luyện tập)` (khi dùng TTS fallback).
    - Nút phát từng câu đổi trạng thái `▶ Câu i` ↔ `■ Dừng` để người học dừng giữa câu dễ dàng trên điện thoại.
- **Phòng Nghe VLE (`vleRoom` khi `audio_status === 'ready'`):**
  - Contract kỳ vọng từ `vle_start_attempt`: `unit.audio_url` (signed URL hoặc URL tĩnh có quyền) + tuỳ chọn `unit.seg_times` (`[[startSec, endSec], ...]`).
  - UI gắn player theo đoạn (nếu có `seg_times`) hoặc player chuẩn + nút tua `−5s / +5s`; giữ nguyên nguyên tắc chỉ hiện `script` và `translation_vi` trong `vleReview` sau khi nộp (và ẩn khi `r.locked === true`).

---

## 4. `A06` (UX Phòng Viết/Nói & Kết quả) ↔ `C05`

- **Trạng thái chấm rõ ràng sau khi nộp (`vleReview` / `vleGrade`):**
  - `busy_grading`: hiện thông báo *"Bài đang được chấm, chờ vài giây rồi tải lại kết quả"* + vô hiệu hoá nút bấm lại trong lúc đang chấm.
  - `daily_cap`: hiện rõ *"Bạn đã dùng hết hạn mức chấm AI hôm nay (20 lượt/ngày). Bài đã được lưu an toàn — bạn có thể tự soát bằng checklist & bài mẫu bên dưới và bấm Chấm lại vào ngày mai."*
  - `quota` / `busy` / `network` / `timeout`: giữ trạng thái `pending` + nút **Chấm lại** + mở sẵn phần tự soát (checklist & bài mẫu B1/B2 nếu không phải `mock`).
- **Xác nhận quota khi chủ động chấm lại bài đã có điểm:**
  - Nếu bài **chưa có** assessment (pending): bấm **Chấm lại** chạy ngay.
  - Nếu bài **đã có** assessment và người học muốn chấm lại phiên bản mới (`force_regrade` nếu C05 hỗ trợ): hiện hộp xác nhận `confirmBox` báo rõ sẽ tốn 1 lượt AI trong ngày.
- **Bảo vệ chế độ `mock` / `holdout`:**
  - `cntModel(pid, ver, mode)` đã chặn `mode === 'mock'`; đề xuất mở rộng chặn thêm `mode === 'holdout'` hoặc `r.locked === true` ở cả phòng làm bài lẫn màn xem kết quả.

---

## 5. Bộ test E2E dự kiến mở rộng (`tests/e2e/run_qa.py`)

Ngay khi Claude chốt contract trên và triển khai `C05–C07`, Antigravity sẽ bổ sung thêm các test case tự động vào `tests/e2e/run_qa.py`:
1. `A03`: Task `available: false` hiển thị rõ thiếu học liệu và **0 request Gemini**; task `drill` mở thẳng đúng bài; bài đang làm dở hiện `Làm tiếp`.
2. `A04`: Bôi chọn cụm 2 từ (`distance learning`) trên mobile `390px` hiện nút `"Tra từ"` và mở `.dict-pop` trong viewport; câu mở `rewrite`/`trans` không ép sai cứng mà cho tự đối chiếu.
3. `A05`: Hiển thị đúng nhãn `Audio thu sẵn` vs `Giọng máy trình duyệt`; `drDiff` trừ điểm khi thêm từ thừa (chuyển `QA-01` thành assert PASS).
4. `A06`: Giả lập `busy_grading` và `daily_cap` từ Edge Function `ai` → giữ bài đã nộp, hiện đúng thông báo + chế độ tự soát; `mode='mock'` không lộ dàn ý/bài mẫu/tra từ.
