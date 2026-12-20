# Piper TTS offline — quy trình chủ repo/Anti

Không gọi dịch vụ TTS online; không phát hành libflite. Công cụ tools/render_vstep_piper.py chỉ nhận JSON private từ ngoài repo, không kết nối DB, không xuất vào repo. Lô gốc/10/11/12/13/14 có 84 unit Listening cần xử lý nếu DB vẫn đúng version/transcript. Chỉ chạy với bản source đã đối chiếu với DB.

## Chuẩn bị một lần trên Ubuntu CPU
- Cài FFmpeg và Piper vào virtual environment riêng. Cần internet/tệp cài đặt từ nguồn tin cậy **một lần**, không cần internet khi suy luận.
- Tài liệu upstream: https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/API_PYTHON.md (Python API, CPU).
- Chọn hai giọng tiếng Anh đơn speaker, nghe mẫu trước. Ứng viên giọng nam: en_US-joe-medium (model card https://huggingface.co/rhasspy/piper-voices/blob/main/en/en_US/joe/medium/MODEL_CARD, dataset CC0). Ứng viên nữ: en_US-ljspeech-medium (model card https://huggingface.co/rhasspy/piper-voices/blob/v1.0.0/en/en_US/ljspeech/medium/MODEL_CARD, dataset public domain ở revision đó). Kiểm card và license **của đúng revision tải xuống**; không mặc định mọi Piper voice đều cho phép sử dụng thương mại. Lưu model .onnx, config .onnx.json, MODEL_CARD riêng từng giọng ngoài repo; lưu hash, nguồn và version của package. Không tải từ script tự động.
- Trên máy có mạng, `python3 -m venv ~/vstep-tts`, `source ~/vstep-tts/bin/activate`, `pip install piper-tts`. Chuẩn bị hai model local theo hướng dẫn upstream; bản mới dùng module piper_tts, cũ dùng piper. Bản model hiện hành có thể yêu cầu Piper >=1.5. Không dùng GPU. Không đưa models hoặc dependencies lên website.

## Kế hoạch và chạy
Giải nén các ZIP vào thư mục private ngoài repo (legacy là units.json từ Learning Engine, nếu khớp bản DB). Kiểm SHA256SUMS trước. Chạy từ repo trên local:

```sh
python tools/render_vstep_piper.py \
  ~/private-vstep/legacy/units.json ~/private-vstep/lot10/units.json \
  ~/private-vstep/lot11/units.json ~/private-vstep/lot12/units.json ~/private-vstep/lot13/units.json ~/private-vstep/lot14/units.json --plan

python tools/render_vstep_piper.py \
  ~/private-vstep/legacy/units.json ~/private-vstep/lot10/units.json \
  ~/private-vstep/lot11/units.json ~/private-vstep/lot12/units.json ~/private-vstep/lot13/units.json ~/private-vstep/lot14/units.json \
  --female-model ~/voices/female/en_US-ljspeech-medium.onnx \
  --female-card ~/voices/female/MODEL_CARD \
  --male-model ~/voices/male/en_US-joe-medium.onnx \
  --male-card ~/voices/male/MODEL_CARD \
  --licenses-reviewed --output ~/private-vstep/piper-preview-v1
```

Lệnh mẫu chỉ là hướng dẫn; flag licenses-reviewed chỉ dùng khi chủ repo đã xác nhận quyền sử dụng của model cụ thể. Công cụ tách turn theo speaker, hai giọng distinct/hash khác; thử điều chỉnh length_scale; gộp mono PCM 22,050 Hz có khoảng nghỉ 0,25 giây, loudnorm -19 LUFS và MP3 64 kbps. Kiểm decode, thời lượng và tốc độ trung bình tính trên số từ (135–155 WPM Part 1/2, 145–165 Part 3, gồm khoảng nghỉ). Nếu không đạt dừng, không xuất thư mục thành phẩm. Manifest chứa source version, hash transcript/model/config/card, hash audio, WPM; vẫn generated_preview_not_reviewed. Chạy lại với thư mục output mới sau khi sửa. Không có transcript text trong manifest.

## Anti nghiệm thu
1. Nghe **từng clip** với transcript ngoài repo; so từ, tên, số, ngày, âm cuối, ngắt câu, sự phân biệt hai giọng, ngữ điệu và âm lượng. Đo WPM không chứng minh phát âm hay nghe tự nhiên. Cần thử offline model thật trước khi đánh giá.
2. Đối chiếu ID/version/script hash với DB staging. Chỉ sau khi đạt nghe duyệt mới tạo version mới, lưu file vào private bucket vle-audio theo C07, audio_key units/<unit_id>/<version>.mp3, signed URL 10 phút, không lộ transcript; test RLS, player di động. Không gán audio ready bằng script này.
3. Với câu trả lời chung, không dùng preview cũ libflite. Lô 12 chỉ bàn giao transcript và công cụ; chưa có MP3 neural mới, thiếu Piper/ONNX/model trong môi trường Đốm. Đã kiểm --plan 56 unit và test render pipeline bằng fixture tổng hợp không lời; không phải kiểm âm giọng Piper.

**Lô 13:** mở rộng ID parser tới L13, kiểm kế hoạch 70 unit với 14 transcript mới (không có file audio mới); mọi audio vẫn missing/null tới khi Anti nghe duyệt.

**Lô 14:** parser nhận ID L14, plan 84 unit gồm 14 transcript mới; chưa có neural MP3, vẫn missing/null. Kiểm thử plumbing bỏ qua có ghi lý do nếu ffmpeg hoặc ffprobe chưa cài (không coi skip là kiểm encode thành công).

## Lô 15 — render thật trên CPU, chặn mạng
- Cài Piper 1.9.2 và tải đúng hai model en_US-joe-medium, en_US-ljspeech-medium từ kho Piper voices trước khi xử lý dữ liệu riêng. Đã đọc model card của bản tải: Joe ghi dataset CC0, LJSpeech ghi public domain; kho model ghi MIT. Gói preview kèm bản model card và hash model/config/card; không phân phối file ONNX. Tài liệu Python API: https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/API_PYTHON.md.
- Render đầu bị môi trường chặn do telemetry ngoài phạm vi, bỏ kết quả chưa hoàn chỉnh. Công cụ mới gọi `onnxruntime.disable_telemetry_events()` (https://onnxruntime.ai/docs/api/python/api_summary.html) trước khi load model, và **khóa mạng bằng Linux/libseccomp trước khi import ONNX/Piper**. Kiểm tra socket IPv4/IPv6 đều bị EPERM, child process cũng bị chặn; nếu guard không hoạt động thì dừng, không có chế độ bỏ qua. Cần `libseccomp2` trên Ubuntu cùng FFmpeg/ffprobe. Tải model/package chỉ làm trước khi render; quá trình suy luận không truy cập mạng.
- Có thể chia theo lô bằng các lệnh cũ hoặc chọn ID cụ thể với `--select L1-L14-01 L2-L14-01`; mỗi batch phải dùng output mới ngoài repo. Manifest bổ sung phiên bản Piper, guard và trạng thái telemetry. Tất cả là preview chờ nghe, không phải audio production.
- Kiểm nghiệm kỹ thuật (không đánh giá phát âm): `python tools/verify_vstep_audio.py --units <các units.json private> --batches <thư mục batch...> --report ~/private-vstep/listening-review.csv`. Kiểm SHA/size, hash transcript, version, MP3 mono 22.05 kHz, giải mã PCM, WPM, duration và near-clipping. CSV chỉ chứa ID/hash/metric/ô duyệt, không chứa transcript. Nếu thiếu batch, `--allow-partial` phải ghi rõ danh sách thiếu. Không gán ready bằng tool.
- Anti nghe đủ từng file, sửa phát âm/ngắt nhịp/giọng VA khi cần; nếu khớp transcript/version của staging thì Claude map C07 `audio_key`, signed URL private và chỉ tạo version mới ready sau thử player/RLS. Không đưa preview, model, script, seed hoặc report private lên GitHub/Pages.

### Kết quả lô 15
84/84 MP3 Piper thật (14 legacy + 14 mỗi lô 10–14), 51,33 phút, tổng 24.661.494 bytes audio; Part 1: 140,16–152,83 WPM, Part 2: 145,50–153,77 WPM, Part 3: 147,99–163,51 WPM. Kiểm 84/84 khớp script/version/hash và decode PCM, mono 22.050 Hz, peak -3,69 đến -1,25 dBFS, 0 mẫu near-clipping, 0 file thiếu. Gói riêng `VSTEP-Lot15-Piper-audio-private.zip` có 6 manifest, report kỹ thuật, CSV review hàng theo ID/version, model cards và SHA256SUMS; không commit audio. Chưa có người nghe duyệt độc lập; all pending, chưa RLS/player/DB.


## Lô 17: sửa phát âm đúng phạm vi, không sửa transcript
Dùng `--select <ID...> --phonetic-overrides /private/overrides.json` với JSON map ID -> từ nguyên văn -> IPA raw của Piper; mỗi từ phải khớp chính xác một lần, chỉ dùng phoneme có trong model. Ví dụ map một unit có từ Qin sang tʃɪn. Renderer giữ script_sha256/words/version ban đầu và ghi phonetic_overrides, synthesis_turns_sha256 trong manifest. Kiểm lại WPM/hash/decode/peak/clipping; nghe lại thủ công trước khi duyệt. Audio revision là lịch sử riêng, không tăng source_version nếu transcript không đổi. Không tự nhập DB.

Review Anti 13:35: 77 PASS, 7 FAIL. Parser tách nhãn vai nói đã biết ngay cả giữa dòng, thêm Clerk (nam), Customer (nữ), Waiter (nam); lời thoại gốc không đổi, số từ phát âm loại nhãn. Quét tất cả 84 script: chỉ 2 clip legacy đổi số từ. 5 clip còn lại override copier/Qin/ASEAN. Bàn giao 7 MP3 revision 2 tách riêng, không sửa 77 clip PASS.
