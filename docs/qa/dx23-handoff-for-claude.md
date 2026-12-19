# Đặc tả ghép patch `DX-23` vào `work/backend-claude`

Tài liệu này gom phần sửa UI/mobile/a11y/media của `DX-23` (đã tách khỏi PR #2 theo review `29b23b4` để tránh xung đột `index.html` với `work/backend-claude`), đồng thời **bổ sung đủ 2 điểm góp ý trong lượt review**:

1. Đăng ký hook cleanup Blob URL vào `stopMedia()` để không rò bộ nhớ khi rời trang qua thanh menu (`show(v)`), đổi tab `#dr-tabs`, hoặc bấm nộp ở `vleSpeakRoom`.
2. Thu hẹp CSS chống tràn 360px thành `select,input:not([type=checkbox]):not([type=radio]){max-width:100%}` và thêm mờ nhẹ mép phải khi `.seg` cuộn ngang.

## 1. CSS & HTML (`index.html`)

- **`.logo` focus được bằng bàn phím (`QA-03`):**
  - CSS: thêm `border:0;background:none;padding:0;font:inherit;` vào `.logo`.
  - HTML (dòng ~369): đổi `<div class="logo" data-go="home">` thành `<button type="button" class="logo" data-go="home">`.
- **Hết tràn ngang `360px` (`QA-OV-360`):**
  - `.gpt-grid>*{min-width:0}` và `@media (max-width:860px){.gpt-grid{grid-template-columns:minmax(0,1fr)}}`.
  - `.seg{display:inline-flex;max-width:100%;overflow-x:auto;scrollbar-width:none;border:1px solid var(--rule);border-radius:8px}` và `.seg button{flex:none;...}` (tuỳ chọn: thêm class/gradient mask ở mép phải nếu `scrollWidth > clientWidth` giống `menuFade()`).
  - `select,input:not([type=checkbox]):not([type=radio]){max-width:100%}`.
- **`.dict-pop` (`QA-07`):** thêm `max-height:calc(100vh - 16px);overflow:auto;`.

## 2. Dừng media & thu hồi Blob URL (`QA-05`, `QA-06`, fix review #1)

Thêm helper dùng chung (có thể ghép cùng `DR.leave()` trên `work/backend-claude`):

```js
const MEDIA_CLEANUPS = new Set();
function registerMediaCleanup(fn){ MEDIA_CLEANUPS.add(fn); return () => MEDIA_CLEANUPS.delete(fn); }
function stopMedia(){
  try{ if(window.speechSynthesis) speechSynthesis.cancel(); }catch(e){}
  try{ document.querySelectorAll('audio').forEach(a=>{ try{ a.pause(); }catch(e){} }); }catch(e){}
  try{ vleStopTimer(); }catch(e){}
  try{ if(typeof DR!=='undefined' && DR.leave) DR.leave(); }catch(e){}
  MEDIA_CLEANUPS.forEach(fn=>{ try{ fn(); }catch(e){} });
  MEDIA_CLEANUPS.clear();
}
```

- Trong `show(v)`: gọi `stopMedia()` ở đầu hàm.
- Trong `renderDrill()` (chuyển `#dr-tabs`): gọi `stopMedia()` trước khi `renderDrill()`.
- Trong `drDict()` (`#dr-back`): gọi `stopMedia()` trước `renderDrill()`.
- Trong `drShadow()` *(giữ nguyên logic `{practiced:true, n}` + `audio`/`seg_times` mới của `work/backend-claude`)*:
  - Tạo `freeAll()` revoke mọi URL trong `recs` và gọi `registerMediaCleanup(freeAll)`.
  - Khi ghi lại cùng câu `i`, revoke `recs[i]` cũ trước khi gán `URL.createObjectURL(blob)`.
  - Khi bị từ chối quyền mic (`NotAllowedError` / `PermissionDeniedError`), hiện hướng dẫn mở quyền micro trên trình duyệt điện thoại (`QA-04`).
- Trong `vleSpeakRoom()` *(giữ nguyên `cntModel(u.id, a.unit_version, a.mode)` của `work/backend-claude`)*:
  - Tạo `freeUrl()` revoke `playUrl`, gọi `registerMediaCleanup(freeUrl)`.
  - Gọi `freeUrl()` trước khi ghi lại, khi bấm `#vle-out`, và sau khi bấm nộp (`sub.onclick`).

## 3. Dropdown `Thêm` trên mobile 390px (`QA-NAV`)

- Lưu `let moreOpenedAt = 0;` và gán `moreOpenedAt = Date.now();` trong `moreOpen()`.
- Trong 2 listener `scroll` trên `window` và `#menu`, chỉ gọi `moreClose()` khi `Date.now() - moreOpenedAt > 250`.

## 4. Vị trí `.dict-pop` không tràn mép dưới (`QA-07`)

```js
const place = () => {
  const w = p.offsetWidth || 300, h = p.offsetHeight || 120;
  p.style.left = Math.max(8, Math.min(x, innerWidth - w - 8)) + 'px';
  let top = y + 14;
  if (top + h > innerHeight - 8) top = Math.max(8, y - h - 10);
  if (top + h > innerHeight - 8) top = Math.max(8, innerHeight - h - 8);
  p.style.top = top + 'px';
};
```
Gọi `place()` ngay sau `document.body.appendChild(p)` và gọi lại lần nữa sau khi đổ nội dung kết quả tra từ.

## 5. Nghiệm thu sau khi ghép

Chạy lại bộ E2E trong repo:
```bash
python3 tests/e2e/run_qa.py --json docs/qa/after-merge.json
```
Kỳ vọng: **38 PASS, 0 FAIL**, 0 request Gemini ở luồng core, 0 tràn ngang trên `360/390/430 px` (light + dark).
