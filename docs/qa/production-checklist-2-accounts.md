# Checklist Test Production 5 Phút — 2 Tài Khoản Thật

- **Trang kiểm thử:** https://tu-hoc-tieng-anh.pages.dev (BUILD `1797694650` trở lên, commit `c6d2402`)
- **Thiết bị:** 1 điện thoại thật (Chrome Android hoặc Safari iOS) + 1 máy tính (hoặc tab ẩn danh thứ 2)
- **Tài khoản:**
  - **Tài khoản A (Admin — Hiệp):** có trong bảng `vle_admins`
  - **Tài khoản B (Người học thường — Linh hoặc tài khoản test thứ 2):** không phải admin

---

## 1. Kiểm tra tải trang & học cốt lõi không gọi AI (1 phút)

- [ ] Mở `https://tu-hoc-tieng-anh.pages.dev` trên điện thoại: không bị kẹt màn hình trắng, không tràn ngang ở `#home`, `#bank`, `#gpt`.
- [ ] Bấm nút **Thêm** trên thanh menu lần đầu: menu mở ra giữ nguyên (không tự đóng), bấm được vào **Nghe chép & nhại** và **Ngân hàng đề**.
- [ ] Vào **Từ vựng** → bấm **Thêm và học** bộ `Education & learning` (52 từ) → mở thẻ nhớ bình thường.
- [ ] Vào **Ngữ pháp** → mở bài B1 **Hiện tại hoàn thành vs Quá khứ đơn** (`b1-ppps`): mở ngay bài soạn sẵn 30 câu, không quay vòng chờ AI.
- [ ] Vào **Nghe chép & nhại** → bấm đúp (hoặc chọn) một từ gần cuối màn hình: popup tra từ nằm gọn trong màn hình, không bị cắt mất nút **Lưu vào "Từ đã tra"**.

## 2. Phân quyền RLS & chế độ Pilot với 2 tài khoản (1,5 phút)

- [ ] **Tài khoản B** vào **Ngân hàng đề**: khi chưa có bài `published` và chưa được cấp quyền `pilot`, B **không thấy** các bài `draft` (chỉ thấy thông báo chưa có bài duyệt).
- [ ] **Tài khoản A** vào tab **Duyệt đề** → cấp quyền `pilot` cho **Tài khoản B** (hoặc chuyển 1 bài Reading/Writing sang `pilot` / `published`).
- [ ] **Tài khoản B** tải lại **Ngân hàng đề**: thấy đúng bài được phép làm; mở bài Reading, chọn 2 câu, bấm **Thoát (bài được giữ lại)** → bấm **Làm tiếp**: vẫn giữ đúng 2 đáp án đã chọn.
- [ ] **Tài khoản B** nộp bài → xem kết quả & dẫn chứng.
- [ ] **Tài khoản A** vào tab **Tiến độ** / **Lịch sử**: **không thấy** bài làm của B (RLS tách biệt hoàn toàn giữa A và B).

## 3. Chấm AI thật, chống chấm trùng & hạn mức ngày (1,5 phút)

- [ ] **Tài khoản A (hoặc B)** mở 1 bài **Writing** trong Ngân hàng đề: thấy dàn ý / cụm từ / checklist soạn sẵn (chưa hiện bài mẫu).
- [ ] Gõ ngắn (hoặc đủ từ) rồi bấm **Nộp và chấm**: chờ AI chấm xong → hiện điểm tham khảo, bảng tiêu chí, lỗi có trích dẫn đúng từ bài viết và bài mẫu B1/B2 sau khi nộp.
- [ ] **Thử chống chấm trùng (idempotent):** mở lại đúng bài vừa chấm (hoặc bấm **Chấm lại** mà không đổi nội dung, nếu có nút):
  - Kết quả trả về lấy lại bản đã lưu (`cached`), **không** cộng thêm lỗi trùng vào sổ lỗi, **không** tốn thêm lượt trong ngày.
- [ ] **Thử double-tap / đang chấm:** nếu bấm chấm liên tiếp 2 lần thật nhanh, lần 2 nhận thông báo đang chấm (`busy_grading`), không sinh 2 bản ghi assessment trùng.
- [ ] *(Tuỳ chọn — khi nào test quota thật)* Nếu vượt **20 lượt/ngày**, web báo rõ đã chạm hạn mức ngày (`daily_cap`), bài đã nộp vẫn được lưu an toàn và vẫn xem được dàn ý / checklist / bài mẫu để tự soát.

## 4. Micro thật, quyền lưu audio & dừng media trên điện thoại (1 phút)

- [ ] Vào **Nghe chép & nhại** → tab **Nói nhại** → mở 1 bài:
  - Thử khi **chặn quyền Micro**: bấm `● Ghi âm` → hiện rõ hướng dẫn bấm biểu tượng ổ khoá để cấp quyền Micro.
  - Bật quyền Micro → bấm `● Ghi âm` → đang ghi bấm chuyển sang tab **Nghe chép**: biểu tượng micro trên thanh trạng thái điện thoại **tắt ngay** (không còn ghi ngầm).
  - Bấm `▶ Nghe` rồi bấm **Danh sách** hoặc chuyển sang **Trang chủ**: giọng đọc **dừng ngay**.
- [ ] Vào **Ngân hàng đề** → mở 1 bài **Speaking**:
  - Ghi âm 10–15 giây → nghe lại trực tiếp trên trình duyệt điện thoại rõ tiếng.
  - **Không tích** ô *"Lưu bản ghi vào tài khoản"* → nộp và chấm → sau khi chấm, không hiện nút "Nghe bản ghi của bạn" (chỉ gửi chấm, không lưu).
  - Làm lại lần khác **có tích** *"Lưu bản ghi vào tài khoản"* → nộp → sau khi nộp bấm **Nghe bản ghi của bạn** nghe lại được; **Tài khoản B** không thể truy cập file audio của **Tài khoản A**.

---

## Ghi nhận kết quả test (Hiệp điền nhanh sau khi bấm)

- **Ngày test:** `...` · **Thiết bị:** `...` (iOS / Android + trình duyệt)
- **Mục 1 (Cốt lõi 0 AI):** Đạt / Lỗi (`...`)
- **Mục 2 (RLS 2 tài khoản & Pilot):** Đạt / Lỗi (`...`)
- **Mục 3 (Chấm Gemini thật & chống chấm trùng):** Đạt / Lỗi (`...`)
- **Mục 4 (Mic thật, consent audio, dừng media):** Đạt / Lỗi (`...`)
- **Lỗi phát sinh (nếu có):** `...`
