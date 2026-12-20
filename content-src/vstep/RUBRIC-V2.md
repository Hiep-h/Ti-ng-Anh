# DX-14 / D08 — Đặc tả rubric v2 (draft cho Claude C05)

**Mục đích:** phản hồi luyện VSTEP 3–5, ưu tiên B1–B2. Đây là rubric dạy học nội bộ, chưa hiệu chuẩn bằng bài thi thật; không phải thang điểm chính thức, không suy ra CEFR hay cam kết đỗ. Bản này không quy đổi TOEIC. Không cần thêm API. Tiêu chí và tên khóa giữ tương thích `supabase/functions/ai/index.ts`; chấm AI chỉ khi người học chọn, tự soát không gọi model.

## 1. Thang điểm và quy tắc chung

Mỗi tiêu chí 0–10, chọn mốc theo bằng chứng quan sát được: 0–2 rất ít bằng chứng, 3–4 hạn chế đáng kể, 5–6 đáp ứng cơ bản, 7–8 rõ ràng tương đối ổn định, 9–10 kiểm soát tốt và phù hợp nhiệm vụ. Chọn số giữa khoảng nếu đạt phần lớn mô tả nhưng chưa ổn định: 0 chỉ khi có bài nộp hợp lệ và hầu như không có bằng chứng năng lực tiêu chí (không đồng nhất với lỗi tải/dữ liệu thiếu). Không áp một lỗi lên nhiều tiêu chí nếu không có hệ quả riêng. Không chấm dựa trên accent bản ngữ, độ khó từ hiếm hay giọng văn hoa mỹ.

### Writing Task 1 — Email/thư (ít nhất 120 từ theo prompt)
| Tiêu chí | 0–2 | 3–4 | 5–6 | 7–8 | 9–10 |
|---|---|---|---|---|---|
| task_fulfillment | Không rõ mục đích, sai đối tượng, bỏ gần hết yêu cầu | Nêu được mục đích nhưng bỏ ý quan trọng hoặc giọng không phù hợp | Đủ phần lớn yêu cầu, một ý thiếu chi tiết; giọng thường phù hợp | Đủ ba yêu cầu, chi tiết cụ thể, đúng người nhận/giọng | Đáp ứng đầy đủ, tự nhiên, chọn chi tiết và lời đề nghị hữu ích, nhất quán register |
| organization | Các mảnh câu rời, không nhận diện cấu trúc thư | Có mở/kết nhưng bố cục nhảy ý; liên kết yếu | Mở mục đích, thân và kết nhận diện được; liên kết đơn giản | Đoạn rõ theo mục đích, thông tin theo thứ tự hợp lý, chuyển ý tự nhiên | Rất rõ và gọn; trình tự giúp người nhận hành động, liên kết linh hoạt không máy móc |
| vocabulary | Vốn từ cực hạn chế, sai từ làm mất nghĩa | Lặp nhiều từ cơ bản; vài lựa chọn từ làm người đọc đoán | Đủ từ thông dụng để truyền ý; có lỗi chọn từ/word form/collocation không thường xuyên | Từ/cụm phù hợp tình huống, có cách diễn đạt thay thế, lỗi hiếm cản trở | Chính xác, linh hoạt, register thích hợp; không cần dùng từ hiếm |
| grammar | Hầu hết mảnh câu, lỗi khiến khó hiểu | Chủ yếu câu đơn, nhiều lỗi thì/hòa hợp/mạo từ làm gián đoạn | Câu đơn phần lớn đúng; thử câu ghép/phức, lỗi có nhưng ý rõ | Kết hợp câu đơn/phức hợp lý, thì và cấu trúc ổn định; lỗi ít | Kiểm soát linh hoạt cấu trúc phù hợp; lỗi nhỏ không ảnh hưởng thông điệp |

### Writing Task 2 — Essay (ít nhất 250 từ theo prompt)
| Tiêu chí | 0–2 | 3–4 | 5–6 | 7–8 | 9–10 |
|---|---|---|---|---|---|
| task_fulfillment | Lạc đề hoặc không có lập luận | Đề cập chủ đề nhưng bỏ vế đề; quan điểm không rõ | Trả lời chính, một phần triển khai mỏng; có lý do/ví dụ đơn giản | Trả lời mọi vế; quan điểm rõ, lý do/ví dụ liên quan và có giải thích | Lập luận đầy đủ, cân nhắc sắc thái/đối lập nếu đề cần; ví dụ thuyết phục, nhất quán |
| organization | Không nhận diện trình tự lập luận | Có đoạn nhưng ý rời, lặp hoặc mâu thuẫn | Mở/thân/kết rõ; đoạn có ý chính; liên kết đôi lúc máy móc | Luận điểm tiến triển hợp lý, đoạn thống nhất, chuyển ý và tham chiếu tốt | Mạch lập luận chặt chẽ, mỗi đoạn có chức năng rõ, liên kết linh hoạt và hiệu quả |
| vocabulary | Không đủ từ để diễn đạt luận điểm | Vốn từ hẹp, lặp; chọn từ sai thường gây khó hiểu | Đủ từ để diễn đạt quan điểm, thử paraphrase, lỗi không thường xuyên | Từ/collocation phù hợp chủ đề và văn phong luận; paraphrase chính xác | Vốn từ đa dạng vừa đủ, sắc thái chính xác, ít lỗi; không thưởng từ hiếm vô cớ |
| grammar | Cấu trúc vỡ, hiếm câu hoàn chỉnh | Nhiều lỗi ở câu cơ bản; câu phức thường sai | Câu đơn tương đối chắc; một số câu phức thành công | Câu đơn/phức đa dạng, kiểm soát thì và quan hệ mệnh đề tốt | Kiểm soát cấu trúc linh hoạt để thể hiện quan hệ logic; lỗi rất ít |

Thiếu số từ chỉ ảnh hưởng task_fulfillment theo mức độ thiếu triển khai, không trừ cố định hai lần. Đếm từ cơ học bằng tokenizer thống nhất, ghi `word_count`, `target_words` nếu contract cho phép; không đưa ngưỡng tùy tiện thành điểm chính thức. Lỗi chính tả vào vocabulary khi ảnh hưởng chọn từ/cách viết từ; dấu câu vào grammar hoặc organization nếu ảnh hưởng cấu trúc/mạch, chỉ một nơi trừ.

### Speaking Part 1 — Social interaction
| Tiêu chí | 0–2 | 3–4 | 5–6 | 7–8 | 9–10 |
|---|---|---|---|---|---|
| grammar | Mảnh từ, lỗi làm mất nghĩa | Câu cơ bản nhiều lỗi, khó nói về thời gian | Câu đơn chủ yếu đúng, thì cơ bản đủ kể thói quen/kinh nghiệm | Dùng câu đơn/phức vừa sức, ít lỗi thì/hòa hợp | Linh hoạt và chính xác khi trả lời về lịch sử/thói quen/quan điểm |
| vocabulary | Không đủ từ để trả lời | Từ hạn chế, lặp và sai thường xuyên | Từ thông dụng phù hợp chủ đề quen thuộc; diễn đạt được ý | Vốn từ đa dạng cho hai chủ đề, diễn đạt lại khi thiếu từ | Lựa chọn từ tự nhiên, chính xác, linh hoạt trong giao tiếp |
| pronunciation | Phần lớn không hiểu dù nghe lại | Nhiều âm/trọng âm gây khó hiểu | Nhìn chung hiểu; một số âm hoặc trọng âm cần sửa | Rõ, trọng âm và ngữ điệu phù hợp đa số câu | Rõ ràng, ngữ điệu hỗ trợ ý nghĩa, không đòi accent bản ngữ |
| fluency | Chủ yếu từ rời, ngừng lâu đến mức không truyền ý | Nhiều dừng giữa cụm, phụ thuộc lặp câu | Có thể trả lời câu ngắn liên tục, một số ngập ngừng | Tốc độ phù hợp, ngập ngừng chủ yếu tại ranh giới ý | Nói tự nhiên, tự sửa hiệu quả, không yêu cầu nói nhanh |
| discourse_management | Không trả lời đúng câu hỏi | Chỉ trả lời được một số, ít phát triển | Hầu hết câu được trả lời, có ý + lý do/chi tiết cơ bản | Trả lời trực tiếp, phát triển vừa đủ, chuyển chủ đề rõ | Trả lời đầy đủ linh hoạt, ví dụ có ích, không lan man |

### Speaking Part 2 — Solution discussion
| Tiêu chí | 0–2 | 3–4 | 5–6 | 7–8 | 9–10 |
|---|---|---|---|---|---|
| grammar | Không tạo câu để giải thích lựa chọn | Lỗi thường xuyên trong so sánh/lý do | Câu cơ bản đủ chọn và giải thích; thử so sánh | Dùng so sánh, điều kiện/quan hệ nguyên nhân hợp lý | Kiểm soát linh hoạt cấu trúc để cân nhắc lựa chọn |
| vocabulary | Không đủ từ cho tình huống | Lặp từ, ít khả năng mô tả lựa chọn | Từ đủ để nêu ưu nhược điểm đơn giản | Từ/cụm phù hợp tình huống, nói rõ trade-off | Chính xác và linh hoạt khi nêu lý do và hạn chế |
| pronunciation | Phần lớn khó hiểu | Âm/trọng âm thường xuyên làm mất nghĩa | Hiểu đa số lựa chọn và lý do | Rõ, ngữ điệu phân biệt lựa chọn và nhấn lý do | Rất dễ hiểu, phân nhóm/ngữ điệu hỗ trợ lập luận |
| fluency | Không nói được một chuỗi ý | Dừng nhiều khi chuyển lựa chọn | Nói được các cụm/câu liên tiếp; có ngập ngừng | Duy trì lượt nói, chuyển ý khá tự nhiên | Nói liền mạch, tự sửa không làm gián đoạn lập luận |
| discourse_management | Không chọn giải pháp/không đúng tình huống | Chọn nhưng lý do mơ hồ hoặc chỉ đọc lựa chọn | Nêu lựa chọn và lý do, đề cập phương án khác đơn giản | Chọn rõ, giải thích ít nhất hai lý do phù hợp và đối chiếu phương án khác | So sánh có tiêu chí thực tế, lập luận nhất quán, kết luận rõ |

### Speaking Part 3 — Topic development
| Tiêu chí | 0–2 | 3–4 | 5–6 | 7–8 | 9–10 |
|---|---|---|---|---|---|
| grammar | Câu rời, không diễn đạt quan hệ ý | Câu đơn nhiều lỗi; câu phức khó hiểu | Cấu trúc đủ phát triển ý, thử câu nguyên nhân/điều kiện | Câu đơn/phức phục vụ lập luận, lỗi ít | Kiểm soát linh hoạt quan hệ logic và sắc thái ý kiến |
| vocabulary | Không đủ từ cho chủ đề | Lặp và diễn đạt chung chung | Từ đủ để nêu ý chính; ví dụ đơn giản | Vốn từ phù hợp chủ đề, paraphrase và dẫn chứng khá rõ | Dùng từ chính xác, linh hoạt khi lý giải và phản hồi câu phụ |
| pronunciation | Lời nói khó hiểu phần lớn | Nhiều lỗi khiến nghe phải đoán | Hiểu ý chính, vài cụm khó nghe | Rõ, nhấn từ khóa và ngắt cụm hợp lý | Nhịp và ngữ điệu hỗ trợ rõ cấu trúc ý, dễ hiểu xuyên suốt |
| fluency | Không duy trì được lượt nói | Dừng dài và lặp nhiều làm mất mạch | Duy trì được đoạn ngắn; ngập ngừng khi triển khai | Nói liên tục tương đối ổn định khi chuyển luận điểm | Tự sửa và xử lý câu hỏi phản hồi tự nhiên, không cần tốc độ cao |
| discourse_management | Lạc chủ đề, không phát triển | Kể vài ý rời, ít giải thích | Có mở/ý chính, phát triển một số ý, đáp câu phụ cơ bản | Phát triển các ý liên quan bằng lý do/ví dụ; trả lời câu phụ nếu được hỏi | Mạch thảo luận nhất quán, triển khai sâu vừa đủ, đáp linh hoạt câu phụ |

## 2. Hợp đồng dữ liệu và tính điểm tham khảo

- Giữ tên criterion chính xác như v1: WRITING 4 khóa, SPEAKING 5 khóa. Một khóa đúng một lần, không thiếu/không dư. `score` số hữu hạn trong 0..10; chỉ `null` khi thiếu bằng chứng hợp lệ (đặc biệt pronunciation/fluency nếu thiếu audio). Không biến null thành 0, không làm tròn ngoài UI. Đề xuất điểm tham khảo = trung bình các tiêu chí đủ bằng chứng; nếu có tiêu chí null thì chỉ hiện điểm từng tiêu chí/nhãn **chưa đủ bằng chứng**, không trình bày aggregate như điểm đủ kỹ năng. Claude kiểm contract DB hiện tại và tương thích lịch sử trước đổi aggregate.
- Writing Task 1 / Task 2 phải chọn bảng theo `ctx.part` từ server, không suy từ nội dung người học; Speaking Part 1/2/3 tương tự. Rubric key đề xuất `vle-rubric-v2-writing` / `vle-rubric-v2-speaking`; part khóa bởi unit/version/attempt đã lưu; nếu cache không cố định part thì thêm part vào hash một cách tương thích.
- `criteria[].comment_vi` phản hồi dựa trên bằng chứng cụ thể; `errors[].original` phải trích đúng chuỗi gốc, sửa đề xuất và giải thích Việt; không sửa lỗi không tồn tại. Pronunciation/fluency dùng đoạn thời gian thật nếu có audio xử lý được; không bịa timestamp, không lấy văn bản để chấm âm/nhịp. Với đoạn quá ngắn/không nghe rõ, đặt null và nêu lý do; lỗi tải audio không coi là điểm thấp. Nếu không có bản ghi, transcript vẫn cho grammar/vocabulary/discourse khi đủ bằng chứng; không suy điểm nói đầy đủ.
- `strengths_vi`, `next_steps_vi`, `limitations_vi`, `uncertainty` giữ schema hiện có; model answer lấy từ `vle_unit_support` đúng ID/version khi có, chỉ practice/pilot và sau nộp; không sinh mới tự động, không hiển thị khi mock/locked. Nếu thiếu bài mẫu trả null hoặc thông báo chưa có theo contract.
- Nguồn gốc rubric, version và bằng chứng phải lưu cùng attempt. Không cập nhật hồi tố hoặc tự động chấm lại bài v1. Cùng bài + nội dung + rubric dùng cache; không force regrade; giữ claim/release, cap 20, lỗi cũng tính lượt theo contract C05. Không gửi secret hoặc dữ liệu cá nhân vào log. Không thêm nhà cung cấp API.
- Bản v2 **draft**, chỉ tích hợp sau Anti/Hiệp duyệt. Không quy đổi trực tiếp sang B1/B2 hoặc tổng điểm chứng chỉ; không kết luận đạt/chưa đạt VSTEP chính thức.

## 3. Test bắt buộc trước merge

| Ca | Kỳ vọng |
|---|---|
| Writing T1 đủ 3 yêu cầu vs thiếu 1 yêu cầu, cùng trình độ ngữ pháp | Task fulfillment phân biệt; grammar không bị phạt vì thiếu ý |
| Writing T2 chỉ trả lời một vế đề đối chiếu bài đủ hai vế | Fulfillment phản ánh thiếu vế, evidence đúng |
| Speaking P2 có lựa chọn/lý do nhưng không đối chiếu | Discourse thấp hơn bài có so sánh; không phạt accent |
| Speaking P3 có transcript, không audio | Pronunciation + fluency null, không điểm tổng đủ kỹ năng |
| Audio trống, hỏng, quá ngắn | Không bịa score/timestamp; lỗi tải hoặc chưa đủ bằng chứng |
| JSON trả tiêu chí thiếu, trùng, sai tên, score NaN/out-of-range | Server từ chối bad_ai_output, release claim, không lưu kết quả hợp lệ |
| Trích lỗi không có trong bài, timestamp ngoài audio | Không lưu phản hồi bịa; validation/retry thủ công theo cap |
| Mock/locked | Không có guide/model/bài giải, cache vẫn hoạt động |
| Cùng nội dung v2 gọi lại, v1 đã có điểm | Cached theo rubric, không tự động chấm lại hoặc đổi điểm v1 |
| Daily cap, timeout, busy_grading, failed | E2E đúng C05/A06; không vòng lặp gọi API |

Benchmark sau này: tập holdout do reviewer đồng ý sử dụng, ẩn danh, nhiều mức năng lực, ít nhất hai người chấm độc lập, đối chiếu độ lệch từng tiêu chí và bất đồng; chưa có benchmark nên chỉ gọi là điểm luyện tập nội bộ. Claude cần báo kết quả staging và các điểm chưa hiệu chuẩn.
