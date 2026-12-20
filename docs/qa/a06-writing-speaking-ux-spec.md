# Đặc tả UX `A06` — Phòng Viết/Nói VLE, Trạng thái chấm AI & Khung "Tự soát bài"

- **Phạm vi:** Phòng làm bài & xem lại Viết/Nói trong `#vle` (`vleRenderRoom`, `vleReview`, `vleGrade`, `vleMsg`, `vleAssessHTML`, `vleSupportHTML`).
- **Ràng buộc:** Giữ nguyên kiến trúc 1 file `index.html`, JS thuần, migration 005 (`vle_unit_support`), contract `docs/qa/sprint2-contract-final.md` (không lộ dàn ý/bài mẫu trước khi nộp và không trả trong `mock`; không có `force_regrade`).
- **Mục tiêu người học:** Viết/nói trên điện thoại không lo mất bài khi AI quá tải hoặc hết hạn mức ngày; sau khi nộp biết rõ bài đang ở trạng thái nào và có thể tự đối chiếu ngay bằng khung "Tự soát bài" kể cả khi chưa chấm AI.

---

## 1. Phòng làm bài Viết & Nói (trước khi nộp)

1. **Bộ đếm từ & mục tiêu rõ ràng cho Writing (`W1` ≥ 120 từ, `W2` ≥ 250 từ):**
   - Hiển thị thanh đếm từ trực tiếp dạng `95 / 120 từ (thiếu 25 từ)` chuyển sang màu xanh `128 / 120 từ · Đạt độ dài tối thiểu` khi đủ `target_words`.
   - Không chặn cứng nút Nộp nếu dưới `target_words`, nhưng hiện xác nhận ngắn *"Bài mới có 95/120 từ, bạn vẫn muốn nộp?"* để tránh bấm nhầm trên điện thoại.
2. **Trạng thái ghi âm & dự phòng gõ lại cho Speaking:**
   - Khi bị từ chối micro hoặc thiết bị không hỗ trợ `MediaRecorder`, giữ rõ thông báo hướng dẫn mở quyền + ưu tiên hiện khung gõ lại lời nói để vẫn nộp và lưu bài được.
   - Đảm bảo rời tab/rời màn luôn dừng micro và hẹn giờ (`vleStopTimer()`).
3. **Ẩn hoàn toàn hỗ trợ khi đang làm (`vleHideAids`):**
   - Không hiển thị bất kỳ phần nào của `vle_unit_support` (`guide`/`model`) trước khi nộp bài; kiểm chứng cả ở tầng DB (migration 005) và tầng UI.

---

## 2. Trạng thái chấm AI sau khi nộp (`vleReview`, `vleGrade`, `vleMsg`)

1. **Tách bạch 3 trạng thái rõ ràng trong banner đầu trang xem lại:**
   - **Đang chấm (`busy_grading`):** Hiện spinner + `"Bài này đang được chấm, chờ chút rồi bấm Chấm lại"` (đã sửa lỗi `vleMsg` trên `main` @ `b0b2d01`), tạm vô hiệu hóa `#vle-regrade` trong lúc request đang bay để tránh bấm đúp.
   - **Đã lưu, chưa chấm được (`daily_cap`, `too_many`, 503/network):** Nhấn mạnh bằng khung `.note` dễ đọc: *"Bài đã nộp và lưu an toàn — chưa chấm không có nghĩa là 0 điểm."* Kèm nút `#vle-regrade` (`Chấm lại`) khi hết bận hoặc sang ngày mới.
   - **Đã chấm (`vleAssessHTML`):** Hiển thị điểm ước tính `/10` kèm nhãn `AI chấm tạm · tham khảo`, bảng tiêu chí, lỗi & cách sửa (`original → correction`), lời khuyên luyện tiếp. Khi nhận mã `cached`, hiện ghi chú nhẹ *"Hiển thị kết quả đã chấm trước đó (không tốn thêm lượt AI)."*
2. **Sẵn sàng cho `C05` (Rubric v2):**
   - Bảng tiêu chí trong `vleAssessHTML` giữ cấu trúc linh hoạt theo `as.criteria[]` và `as.rubric_version` để khi Claude nâng cấp lên Rubric v2 (`DX-14`/`D08`) không vỡ layout mobile 360px (giữ wrapper `.tw` cuộn ngang an toàn cho bảng).

---

## 3. Khung "Tự soát bài" (`vleSupportHTML` — migration 005)

### Hiện trạng (`index.html:4043, 4056–4064`)
- Đã có: hiển thị `outline_vi`, `phrases[]`, `checklist[]` (checkbox lưu `localStorage` theo khóa `vle-ck-<attempt_id>`), và `<details>` `Bài mẫu minh hoạ` (`m.answer` + `m.level_estimate`), kèm dòng cảnh báo không tính điểm / không phải đáp án chuẩn.

### Cải tiến UX ưu tiên cho `A06`
1. **Đếm tiến độ checklist tự soát:**
   - Ngay tiêu đề `Tự soát bài`, hiển thị thêm bộ đếm `Đã soát 2/4 mục` cập nhật trực tiếp khi người học tick `[data-ck]`, giúp có cảm giác hoàn thành ngay cả khi AI đang quá tải 503.
2. **Thứ tự ưu tiên khi chưa có điểm AI:**
   - Khi `gradeErr || !as` (chưa chấm được AI), khung `Tự soát bài` nằm ngay dưới thông báo lỗi chấm và nút `Chấm lại`, giúp người học tự kiểm tra bài của mình ngay lập tức trong lúc chờ chấm lại.
3. **Không trùng bài mẫu:**
   - Giữ đúng logic hiện tại ở `index.html:4049`: nếu `r.support && r.support.model` đã có từ migration 005 thì không gọi `cntModel(...)` vẽ thêm một khung bài mẫu thứ hai.
4. **Ràng buộc `mock`:**
   - Khi `r.mode === 'mock'` hoặc `r.locked === true`: server trả `support: null` và UI không render `vleSupportHTML`, không gọi `cntModel`.

---

## 4. Tiêu chí nghiệm thu (E2E & Mobile)
- Bộ E2E `tests/e2e/run_qa.py` kiểm tự động cho `vle_unit_support`:
  1. **Practice sau nộp (Viết):** hiển thị đủ khung `Tự soát bài` (`outline_vi`, `phrases`, `checklist`), tick checkbox lưu bền vào `localStorage['vle-ck-<attempt_id>']`, mở được `<details>` `Bài mẫu minh hoạ` (có `level_estimate`), và không render trùng `#vle-model`.
  2. **Mock sau nộp (Viết):** khi `mode === 'mock'` (`support: null`), không hiển thị khung `Tự soát bài` và không gọi lộ bài mẫu.
- 0 tràn ngang tại `360px` và `390px` (light & dark) khi mở bảng tiêu chí + khung `Tự soát bài`.
- 0 request Gemini thực trong toàn bộ bộ test E2E.
