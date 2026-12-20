# Đặc tả UX `A05` — Phòng Nghe VLE, Luyện nghe chép & Giao diện TOEIC (mobile-first)

- **Phạm vi:** Trang `#vle` (Phòng Nghe `vlePlayer`, xem lại sau nộp), `#drill` (Nghe chép / Nhại giọng với `drSource`), `#toeic` (`renderToeicBank`, `openToeicSet`, `toeicToPart`).
- **Ràng buộc:** Giữ nguyên kiến trúc 1 file `index.html`, JS thuần, contract `docs/qa/sprint2-contract-final.md` và `C07` (migration 006, bucket `vle-unit-audio`, `vleAudioUrl`, `vlePlayer`, `drSource`, `vleHideAids`).
- **Mục tiêu người học:** Học trên điện thoại 360–390px không bị nhầm giọng máy/audio thật, không bấm nộp khi chưa nghe được audio, và dễ theo dõi tiến độ từng Part TOEIC.

---

## 1. Phòng Nghe VLE (`vlePlayer` trong `index.html`)

### Hiện trạng sau `C07` (`2e1ac29`)
- Đã có: URL ký 600 giây qua `vleAudioUrl()`, `preload="metadata"`, nút tốc độ `0.8x / 1x / 1.2x`, đếm số lần nghe, tự xin lại URL khi hết hạn & giữ vị trí phát, khóa `#vle-sub` khi chưa tải được audio, có nút `[data-aretry]`, dừng audio khi rời màn, hiện trình phát + transcript sau khi nộp.

### Cải tiến UX ưu tiên cho `A05`
1. **Thanh trạng thái gọn trên mobile 360–390px:**
   - Gộp hàng điều khiển phụ (tốc độ `0.8× / 1× / 1.2×` + đếm `Đã nghe: N lần`) vào một dòng `.row` co giãn tốt (`flex-wrap:wrap; gap:6px`), nút tối thiểu `36px` chiều cao để bấm bằng ngón cái không trượt.
   - Khi đang tải URL (`spin(...)`) hoặc lỗi (`Không tải được audio`), hiện dòng giải thích ngắn ngay dưới nút `#vle-sub` đang bị disable: *"Cần tải xong file nghe trước khi nộp bài."* (giúp người học hiểu vì sao nút Nộp bị mờ).
2. **Chống mất dấu câu khi cuộn trên mobile:**
   - Trong phòng Nghe có nhiều câu hỏi (Part 2–3), đặt khung `#vle-aud` dính nhẹ trên đầu (`position:sticky; top:56px; z-index:4; background:var(--sheet)`) khi người học cuộn xuống câu 3–5 để có thể bấm tạm dừng/tua mà không phải cuộn ngược lên đầu trang.
   - Đảm bảo không che tiêu đề hoặc tràn ngang (`max-width:100%`).
3. **Phân biệt rõ chế độ `practice` vs `mock`:**
   - Ở `mock` (`vleHideAids(a, r) === true`): ẩn hoàn toàn mọi gợi ý/transcript kể cả sau khi nộp nếu `r.locked === true`; hiển thị nhãn nhỏ `Thi thử · không hiện transcript`.

---

## 2. Luyện Nghe chép & Nhại giọng (`#drill`, `drSource`)

1. **Nhãn nguồn âm thanh nhất quán bằng `drSource(x)`:**
   - Khi `drSource(x) === 'file'`: hiện badge `Audio thu sẵn` (màu nhấn nhẹ).
   - Khi `drSource(x) === 'tts'`: hiện badge `Giọng đọc máy` + ghi chú 1 dòng ở đầu danh sách nếu trình duyệt chưa có giọng tiếng Anh (`speechSynthesis.getVoices()`).
2. **Nút micro khi bị từ chối quyền ở Shadowing:**
   - Giữ thông báo rõ cách bật quyền micro trên điện thoại (Chrome/Safari) và nút thử lại, tương đồng với phòng Nói VLE.

---

## 3. Giao diện Luyện TOEIC soạn sẵn (`renderToeicBank`, `openToeicSet`)

### Hiện trạng (`index.html:4501–4537`)
- Đã có: thanh chọn Part (`P2`..`P7`), thẻ bài theo Part hiển thị số câu, điểm lần trước `d.last`, cờ `(bộ đã cập nhật)` nếu `d.v !== e.version`, mở bằng `mcqRoom`.

### Cải tiến UX ưu tiên cho `A05`
1. **Tóm tắt tiến độ theo Part ngay trên thanh chọn Part:**
   - Trên mỗi nút Part (hoặc ngay dưới tiêu đề `TOEIC_PARTS[pt]`), hiển thị thêm số bộ đã làm, ví dụ: `Đã làm 2/8 bộ · Điểm cao nhất TB 80%`.
2. **Phân biệt rõ nguồn đọc Part 2–4 vs Part 5–7:**
   - Trong `openToeicSet` (Part 2–4): hiển thị nhãn `Giọng đọc trình duyệt` ngay đầu phòng thi để người học không nhầm với audio Piper của VSTEP.
   - Ghi chú rõ khi mở Part 2: *"Nghe câu hỏi rồi chọn câu đáp phù hợp nhất (A/B/C)"* — tránh nhầm vì đề Part 2 cố tình không in văn bản câu hỏi trước khi nộp.
3. **Nút "Làm bộ tiếp theo" sau khi nộp bài TOEIC:**
   - Trong màn kết quả `mcqRoom` (khi mở từ `openToeicSet`), thêm nút nhanh mở bộ tiếp theo chưa làm trong cùng Part để giữ mạch luyện liên tục trên điện thoại.

---

## 4. Tiêu chí nghiệm thu (E2E & Mobile)
- 0 tràn ngang tại `360px` và `390px` (cả light & dark) khi mở phòng Nghe VLE (`#vle-aud` sticky), `#drill`, và `#toeic` (P2–P7).
- Khóa `#vle-sub` khi audio lỗi, mở khóa sau `[data-aretry]`, giữ đúng `vleHideAids(a, r)` trong `mock`, dừng audio khi rời màn.
- `drSource(x)` trả đúng `'file'` / `'tts'` và hiển thị đúng nhãn trên `#drill`.
- 0 request Gemini khi mở/làm bài TOEIC soạn sẵn và Nghe VLE.
