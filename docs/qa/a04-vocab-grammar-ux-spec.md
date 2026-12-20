# Đặc tả UX & Patch `A04` — Tra cụm từ mobile & Tự đối chiếu ngữ pháp mở (`self_check`)

- **Base commit:** `8d36e19` (`main`) · **Đối chiếu contract:** [sprint2-contract-final.md](sprint2-contract-final.md) (mục 5)
- **Tác giả:** Antigravity (20/12/2026) · **Trạng thái:** sẵn sàng ghép vào `index.html` sau khi Claude chốt mốc `C06–C07` (không sửa `index.html` đồng thời).
- **Ràng buộc:** HTML/JS thuần, **0 request Gemini**, giữ nguyên `vstep-state`, `state.srs`, `gram_*`, không giả định trường `accent` hay `self_check` là bắt buộc.

---

## 1. Tra cụm 1–4 từ trên mobile (`dictLookup`, `dictPopup`, selection bar)

### Vấn đề hiện tại (`index.html:4212–4243`)
- `dictLookup(word)` chỉ chuẩn hoá 1 từ đơn; `dblclick` (`index.html:4241`) chặn mọi chuỗi có khoảng trắng (`/\s/.test(s)`).
- Trên điện thoại (iOS Safari / Chrome Android), người học khó `dblclick` và không thể tra 115+ cụm từ nhiều từ (`take notes`, `distance learning`, `pay attention`, `affordable housing`…).

### Thiết kế kỹ thuật
1. **Nâng `dictLookup(phrase)` (`index.html:4212`):**
   - Chuẩn hoá: `const norm = s => String(s||'').toLowerCase().replace(/[’‘]/g,"'").replace(/^[^a-z]+|[^a-z']+$/g,'').replace(/\s+/g,' ');`
   - Giới hạn an toàn: chỉ nhận 1–4 từ, tổng độ dài ≤ 48 ký tự.
   - Thứ tự tra cứu (0 AI, giữ nguyên lazy-load 1 deck qua `ix.card_deck || ix.card_decks`):
     1. Tra nguyên cụm `k` (và `k.replace(/'s$/,'')`) trong `ix.entries`.
     2. Nếu không thấy và `k` có ≥ 2 từ: tách các từ dài ≥ 2 ký tự (bỏ stopword đơn giản như `a, an, the, to, of, in, on, at`) và tra từng từ, gộp kết quả không trùng `c.id`, kèm nhãn nhỏ *"Không thấy cả cụm, gợi ý từ thành phần"*.
2. **Nút nổi tra từ theo vùng chọn trên mobile (`.dict-sel-btn`):**
   - Bắt `selectionchange` (debounce 180ms) + `mouseup`/`touchend`:
     - Nếu `dictLocked()` (`mode === 'mock'` hoặc đang khoá đề thi) → ẩn ngay.
     - Kiểm tra `anchorNode`/`focusNode` nằm trong `.ptext, .vle-pass, .qt, .dr-text, .essay-body`, text đã chọn có 1–4 từ và ≤ 48 ký tự.
     - Đo `range.getBoundingClientRect()` và hiện 1 nút nổi gọn `🔍 Tra “<cụm>”` (cỡ chạm ≥ 40px, kẹp trong viewport `left`/`top`, `z-index: 115`).
     - Bấm nút (dùng `pointerdown` `preventDefault()` để không làm mất selection trên iOS) → gọi `dictPopup(selText, rect.left, rect.bottom)` rồi ẩn nút.
   - Giữ `dblclick` cho desktop nhưng bỏ điều kiện chặn `/\s/` (dùng chung kiểm tra 1–4 từ).
3. **Hiển thị accent IPA (tuỳ chọn):**
   - Trong `dictPopup` (`index.html:4230`) và thẻ từ vựng (`openDeck`, `flash`): nếu `c.accent` có giá trị (`"BrE"`, `"UK"`, `"US"`), hiển thị nhãn gọn `${esc(c.accent)} ${esc(c.ipa)}`; nếu không có thì giữ nguyên `${esc(c.ipa)}`.

---

## 2. UI tự đối chiếu `self_check` cho 288 câu ngữ pháp mở (`gramItem`, `exQuiz`)

### Hiện trạng (`index.html:2927–2978, 3127–3135`)
- `exOverride()` (`index.html:2930`) đã sửa chuẩn **không cộng đúp** `logGram`/SRS khi người học tự công nhận đúng.
- Tuy nhiên:
  - `gramItem()` mới chỉ gán `selfCheck` cho `order` (`index.html:3130`), chưa truyền cờ `self_check` cho `rewrite` / `trans`.
  - Giao diện hiện tại của `free` (`index.html:2954–2955`) vẫn tô viền đỏ + chữ *"Chưa sát câu mẫu"* kèm 1 nút nhỏ `"Mình dịch đúng"` (dễ làm người học hiểu nhầm ở câu viết lại `rewrite` và thiếu đối sánh rõ trên màn hình hẹp 360px).

### Thiết kế kỹ thuật
1. **Trong `gramItem(e)` (`index.html:3130–3132`):**
   - Gán `selfCheck: Boolean(e.self_check || /self_check/.test(e.grading || '') || e.type === 'rewrite' || e.type === 'trans')`.
   - Với `rewrite`/`trans`, giữ nguyên `alts: ans` (mảng tất cả phương án chấp nhận).
2. **Trong `exQuiz` nhánh `free` (`index.html:2950–2956`):**
   - Khi người học gõ khác `alts` trên câu `selfCheck`:
     - Không tô viền đỏ gay gắt ngay mà dùng viền màu trung tính/cảnh báo (`var(--warn)`), hiện khung đối chiếu gọn 2 dòng trên mobile:
       - **Câu bạn viết:** `<câu người học>`
       - **Đáp án mẫu:** `<alts[0]>` *(+ các cách khác nếu `alts.length > 1`)* + giải thích `explain_vi`.
     - Hiện rõ 2 nút cạnh nhau (dễ bấm trên 360px):
       - **Đúng nghĩa & ngữ pháp (tính đúng)** → gọi `exOverride(it, ex, ...)` (không cộng đúp lượt).
       - **Chưa đúng, đưa vào ôn lại** → ẩn cụm nút đối chiếu, giữ nguyên trong `wrong[]` và focus nút `Câu tiếp`.
   - Giữ nguyên nguyên tắc: **0 gọi AI** để chấm câu mở.

---

## 3. Tiêu chí nghiệm thu E2E sau khi áp patch `A04`
1. Mobile `390×844`: bôi chọn cụm 2 từ (vd. `study group` / `distance learning`) trong `.ptext` → hiện nút nổi `"Tra từ"` → bấm mở `.dict-pop` nằm gọn trong viewport (`bottom <= innerHeight`), chỉ tải đúng 1 deck từ vựng, **0 request Gemini**.
2. Trong phòng thi `mode === 'mock'`: bôi chọn chữ **không** hiện nút nổi `"Tra từ"`.
3. Ngữ pháp `rewrite`/`trans`: gõ 1 biến thể hợp lệ khác câu mẫu → hiện khung đối chiếu 2 nút → bấm **Đúng nghĩa & ngữ pháp** cập nhật điểm đúng và không cộng đúp `logGram`.
4. Kiểm tra trên `360/390/430 px` (light + dark): 0 tràn ngang, 0 lỗi console.
