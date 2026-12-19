# Báo cáo QA Baseline — A01 & A02 (commit `62a55d0`)

- **Ngày chạy:** 19/12/2026
- **Người thực hiện:** Antigravity
- **Nhánh:** `work/frontend-anti` · **Base commit:** `62a55d0`
- **Lệnh chạy lại:**
  ```bash
  python3 tests/e2e/run_qa.py --json docs/qa/baseline-62a55d0.json
  ```
- **Dữ liệu máy đọc:** [baseline-62a55d0.json](baseline-62a55d0.json)
- **Môi trường test:** Playwright Chromium (`159.0.8154.6`), static HTTP server cục bộ + Supabase mock. **Lưu ý:** Supabase mock chỉ dùng kiểm thử hồi quy client/UI, **không thay thế** kiểm thử production với 2 tài khoản thật và RLS thật.

## 1. Tóm tắt kết quả

| Nhóm | Pass | Fail | Ghi chú |
| --- | ---: | ---: | --- |
| A01 — Mở thẳng 13 trang (`#home`…`#gpt`) | 13 | 0 | 0 `pageerror`, 0 `console.error`, 0 request Gemini |
| A01 — Luồng học cốt lõi & 0 Gemini | 7 | 0 | Vocab cài 2 lần không trùng (52 thẻ), Grammar `b1-ppps` 30 câu, `makePlanLocal` 20 ngày, Drill dictation, `dictPopup`, VLE Reading giữ nháp + review; **0 request Gemini** |
| A01 — Giả lập lỗi `429`, `503`, `network`, mất mạng `manifest.json` | 4 | 0 | VLE Writing giữ bài đã nộp + hiện nút "Chấm lại"; mất mạng `manifest.json` không crash trang `#drill` |
| A02 — Mobile responsive (`360/390/430 px`, light + dark) | 4 | 2 | `390px` và `430px` đạt 0 tràn ngang; **`360px` tràn ngang ở `#bank` (+26px) và `#gpt` (+18px)** cả light & dark |
| A02 — Điều hướng mobile & bàn phím (`390px`) | 1 | 2 | Dropdown `Thêm` (`#more-t`) bị lỗi mở/trả focus trên `390px` ở lần bấm đầu tiên |
| A02 — Mic bị từ chối, dừng audio/TTS/mic, popup tra từ mobile | 5 | 0 | Ghi nhận 4 lỗi hành vi cần sửa (xem bảng dưới) |
| **Tổng** | **34** | **4** | **9 lỗi/ghi nhận tái lập được** |

## 2. Danh sách lỗi tái lập được

| ID | Mức | Vấn đề | Vị trí trong `index.html` | Bước tái lập & ghi nhận |
| --- | --- | --- | --- | --- |
| **QA-05** | **P0** | Đang ghi âm ở Shadowing rồi chuyển tab nội bộ sang `Nghe chép` **không dừng micro** | `index.html:4165` (`renderDrill`) | Vào `#drill` → `Nói nhại` → mở bài → bấm `● Ghi âm` (`VLE.rec` đang chạy) → bấm tab `Nghe chép` trên `#dr-tabs`. `vleStopTimer()` không được gọi, micro tiếp tục chạy ngầm và `VLE.rec` bị kẹt. |
| **QA-OV-360** | **P1** | Tràn ngang trên màn hình mobile `360px` (cả light & dark) | `index.html:595` (`#gen-f` trong `#v-bank`), `#v-gpt` | Mở `#bank` trên `360×844`: thanh `.seg#gen-f` (5 nút không wrap) tràn `+26px`. Mở `#gpt` trên `360×844`: `div.panel` tràn `+18px`. |
| **QA-NAV** | **P1** | Nút `Thêm` (`#more-t`) trên mobile `390px` không giữ mở khi lần đầu bấm gây cuộn ngang `.menu` | `index.html:821–829` (`moreOpen`, `scroll` listener trên `#menu`) | Mở `#home` trên `390×844`, bấm `#more-t`: nếu trình duyệt cuộn nhẹ `#menu` để đưa nút vào khung nhìn, listener `mn.addEventListener('scroll', moreClose)` đóng menu ngay lập tức (`aria-expanded="false"`), khiến mục `Tiến độ` trong `#more-m` không bấm được ở lần đầu. |
| **QA-06** | **P1** | Audio/TTS không dừng khi bấm `Danh sách` hoặc chuyển sang trang khác từ `#drill` | `index.html:809` (`show`), `index.html:4181` (`#dr-back`) | Mở bài Nghe chép hoặc Nói nhại → bấm `▶ Câu 1` → bấm `Danh sách` hoặc chuyển sang `#home`. `speechSynthesis.cancel()` không được gọi; thẻ `<audio>` đang phát trong view bị ẩn không được `pause()`. |
| **QA-07** | **P1** | Popup tra từ (`.dict-pop`) bị cắt mất ngoài mép dưới màn hình mobile | `index.html:4133` (`dictPopup`) | Trên `390×844`, gọi tra từ gần cuối màn hình (`y=790`): `p.style.top = (y+14)+'px'` đẩy popup xuống `bottom=1243px > 844px`, che mất nghĩa và nút "Lưu vào Từ đã tra". |
| **QA-04** | **P1** | Drill Shadowing báo lỗi từ chối mic quá ngắn, thiếu hướng dẫn mở lại quyền | `index.html:4198` (`drShadow`) | Từ chối quyền micro → bấm `● Ghi âm` ở Nói nhại: chỉ hiện `Không mở được micro.`, chưa có hướng dẫn bật quyền micro trên trình duyệt điện thoại (VLE Speaking ở dòng 3943 có hướng dẫn tốt hơn). |
| **QA-01** | **P1** | `drDiff` chấm 100% dù người học chèn thêm từ thừa (xác nhận DX-20) | `index.html:4157–4161` (`drDiff`, `drBest`) | `drDiff('I have a book', 'I have a book foo bar baz extra')` trả `ok=4, total=4` → 100%. |
| **QA-02** | **P1** | `cntMan()` cache lỗi mạng thành manifest rỗng suốt phiên (xác nhận DX-18) | `index.html:4091` (`cntMan`) | Chặn `content/manifest.json` 1 lần → `CNT.man` bị gán `{banks:{},counts:{}}`; khi có mạng lại web không thử tải lại cho tới khi F5. |
| **QA-03** | **P2** | Logo trang chủ không focus được bằng bàn phím | `index.html:369` (`.logo`) | `<div class="logo" data-go="home">` không có `tabindex`/không phải `<button>` hoặc `<a href="#home">`. |

### Ghi nhận thêm từ đọc code (chưa tự động hoá ở bản baseline này)
- **Rò rỉ Blob URL:** `drShadow` (`index.html:4197`) và `vleSpeakRoom` (`index.html:3941`) tạo `URL.createObjectURL(blob)` mỗi lần ghi âm nhưng chưa gọi `URL.revokeObjectURL(...)` khi ghi lại hoặc thoát phòng.
- **Tra từ trên mobile:** `dblclick` (`index.html:4147`) chỉ nhận từ đơn (`!/\s/.test(s)`) và khó thao tác trên điện thoại (trùng cử chỉ zoom/bôi đen mặc định của iOS/Android) — trùng phạm vi DX-20 / A04.

## 3. Phạm vi chưa kiểm thử (cần chạy trước khi release production)

- Đăng nhập 2 tài khoản thật trên Supabase production (RLS giữa người A/B, nhóm, đồng bộ 2 máy).
- Chấm Writing/Speaking bằng Gemini thật qua Edge Function `ai` (quota thật, độ trễ thật).
- Thiết bị điện thoại thật (iOS Safari, Android Chrome) với micro phần cứng, Web Speech API thực tế và mạng 4G chập chờn.

## 4. Kết quả sau patch `DX-23` (trên nhánh `work/frontend-anti`)

- **Lệnh chạy lại:** `python3 tests/e2e/run_qa.py --json docs/qa/after-dx23.json` ([after-dx23.json](after-dx23.json))
- **Kết quả:** **38 PASS, 0 FAIL** (`0` request Gemini ở luồng core, `0` tràn ngang trên `360/390/430 px` cả light & dark).
- **Đã khắc phục hoàn toàn:** `QA-05` (dừng mic khi đổi `#dr-tabs`), `QA-NAV` (menu `Thêm` mở ổn định 13/13 nút + Escape trả focus trên `390px`), `QA-OV-360` (`#bank` và `#gpt` hết tràn 360px), `QA-06` (`stopMedia()` dừng TTS/audio khi thoát/chuyển trang + revoke Blob URL), `QA-07` (`.dict-pop` kẹp trong viewport `bottom=780px <= 844px`), `QA-04` (hướng dẫn mở quyền micro ở Shadowing), `QA-03` (`.logo` là `<button>` focus được).
- **Còn giữ lại đúng ranh giới cho Claude/Đốm:** `QA-01` (`drDiff` chèn từ thừa — `DX-20`) và `QA-02` (`cntMan` cache lỗi mạng — `DX-18` / `C01`).

