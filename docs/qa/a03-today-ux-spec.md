# Đặc tả UX `A03` — Trang Hôm nay (khớp `C06` trên `work/backend-claude`)

- **Đối chiếu:** `C06` (`work/backend-claude` @ `7bb242e` / `15a0e24`) và [sprint2-contract-final.md](sprint2-contract-final.md) (mục 1)
- **Tác giả:** Antigravity (20/12/2026) · **Trạng thái:** sẵn sàng ghép vào `index.html` sau khi Claude chốt `C07` và mốc `main` mới (không sửa `index.html` đồng thời).
- **Ràng buộc:** HTML/JS thuần, mobile-first (`360/390/430 px`), **0 request Gemini** khi mở `#today` hoặc chuyển ngày, giữ tương thích 100% với plan cũ không có các trường `C06`.

---

## 1. Dữ liệu & helper `C06` có sẵn để `A03` gọi trực tiếp

- Mỗi task `x` trong `d.tasks`: `type` (`vocab|grammar|skill|drill|tip`), `target_id`, `drill_tab` (`dict|shadow`), `available` (mặc định `true` nếu undefined), `missing_reason_vi`, `source` (`content|vle|srs`), `min`, `carry`.
- 4 helper của `C06`:
  - `openTask(x)` — mở đúng màn hình theo `type`/`target_id`/`drill_tab` (lưu ý `openTask(drill)` cần được Claude chốt chống race với `renderDrill()`).
  - `taskDraft(x, {day, k})` — trả `true` nếu bài đang làm dở (`vle-unit-att-*` + `vle-ans-*` hoặc `dk-index`).
  - `vleDueCount()` — trả số lỗi VLE đến hạn ôn (cached 60s, trả `0` khi chưa đăng nhập/lỗi mạng, không throw).
  - `planMark(type, id)` — đã gắn vào lúc nộp bài VLE/Nghe chép/Nói nhại để tự đánh dấu xong task trong ngày.

---

## 2. Thiết kế giao diện `renderTodayPlan()` (`A03`)

### 2.1. Thẻ nổi **"Bài tiếp theo nên làm ngay"** (đặt ngay trên `#td-list`)
- Chọn tự động 1 mục ưu tiên đầu tiên chưa `done` và `available !== false`:
  1. `review` (Kiểm tra bài cũ — nếu `locked === true`);
  2. Task đang làm dở (`taskDraft(x, {day, k}) === true`) → nhãn nổi `Đang làm dở`, nút chính `Làm tiếp`;
  3. Task chính tiếp theo chưa `done` (theo thứ tự trong ngày) → hiện tên bài, ước lượng `~X phút`, nguồn (`Học liệu soạn sẵn` / `Ngân hàng đề` / `AI khi bấm`), nút chính `Bắt đầu ngay`;
  4. Ôn thẻ SRS đến hạn (`due > 0`) hoặc Ôn lỗi VLE đến hạn (`vleDue > 0`).
- Trên mobile `360–430 px`: 1 nút CTA chính rõ ràng (cao ≥ 44px), giúp người học mở web lên là bấm học ngay không phải cuộn dò danh sách.

### 2.2. Dòng tổng hợp **Ôn tập đến hạn** (SRS + VLE)
- Giữ dòng `Ôn thẻ đến hạn (${due})` (từ vựng SRS) và gọi bất đồng bộ `vleDueCount()` (không chặn render ban đầu):
  - Nếu `vleDue > 0`: hiện thêm 1 dòng/chip gọn `Lỗi Ngân hàng đề đến hạn (${vleDue})` với nút `Ôn lỗi` (chuyển thẳng `#vle` tab `due`: `VLE.tab='due'; show('vle')`).
  - Nếu `vleDue === 0` (hoặc chưa đăng nhập/offline): ẩn dòng VLE để giao diện gọn, không gây nhiễu.

### 2.3. Hiển thị rõ trạng thái từng task trong `#td-list`
| Trạng thái task | Hiển thị nhãn (`.tag`) | Hành động |
| --- | --- | --- |
| Đang làm dở (`taskDraft === true`) | `Đang làm dở` (màu nhấn `--ink`) | Nút chính `Làm tiếp` (gọi `planAct` → `openTask`) |
| Sẵn học (`source === 'content' \| 'vle'`) | `~X phút` · `Không cần AI` (hoặc `Ngân hàng đề`) | Nút chính `Học từ` / `Học bài` / `Luyện` / `Làm bài` |
| Thiếu học liệu (`available === false`) | `Thiếu học liệu` (màu `--warn`) + `missing_reason_vi` | Nút `Bỏ qua` (đánh dấu `done`, 0 AI) + link phụ `Chọn bài khác` mở kho tương ứng (`#vocab`/`#grammar`/`#drill`), **không tự gọi AI** |
| Đã hoàn thành (`d.done[k] === true`) | Tick xanh trên `.bub.on` | Nút phụ `Làm lại` / `Xem lại` |

### 2.4. Thời gian học & thanh tiến độ trong ngày
- Ở `#td-prog`, hiển thị thêm tổng phút ước tính còn lại trong ngày: `Còn ~Y / Z phút` (tính từ các task chưa `done` và `available !== false`), cập nhật ngay khi hoàn thành hoặc bỏ qua task.

---

## 3. Nghiệm thu `A03`
- Chạy `python3 tests/e2e/run_qa.py` (bao gồm 5 ca `S2-c06-planner` vừa bổ sung) đạt **PASS 100%**, **0 request Gemini**.
- Kiểm tra trên `360/390/430 px` (light + dark): thẻ "Bài tiếp theo", chip lỗi VLE đến hạn và dòng `available === false` không tràn ngang, không nút chết, bài làm dở quay lại đúng đề.
