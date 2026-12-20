-- Kiểm thử VLE trên staging. Chạy bằng postgres; tự đổi vai anon / authenticated / service_role.
\set ON_ERROR_STOP 1
\set QUIET 1
create or replace function pg_temp.ok(c boolean, name text) returns text language plpgsql as $$
begin if c is not true then raise exception 'FAIL: %', name; end if; return 'PASS ' || name; end $$;
create or replace function public.t_err(q text) returns text language plpgsql as $$
begin execute q; return 'NO_ERROR'; exception when others then return sqlerrm; end $$;
grant execute on function public.t_err(text) to anon, authenticated, service_role;

insert into auth.users values ('00000000-0000-0000-0000-00000000000a','a@test'),('00000000-0000-0000-0000-00000000000b','b@test'),
  ('00000000-0000-0000-0000-0000000000ad','admin@test');
insert into vle_admins values ('00000000-0000-0000-0000-0000000000ad');

-- 1. Ẩn danh bị chặn
set role anon;
select pg_temp.ok(t_err('select vle_list_units()') ~ 'permission denied', 'anon cannot call list');
select pg_temp.ok(t_err('select count(*) from vle_units') ~ 'permission denied', 'anon cannot read units');
select pg_temp.ok(t_err('select count(*) from vle_unit_private') ~ 'permission denied', 'anon cannot read private');
reset role;

-- 2. Người dùng thường: không thấy đáp án, không thấy draft
set role authenticated; set request.jwt.claim.sub = '00000000-0000-0000-0000-00000000000a';
select pg_temp.ok(t_err('select count(*) from vle_unit_private') ~ 'permission denied', 'user cannot read private keys');
select pg_temp.ok(t_err('select count(*) from vle_reference_records') ~ 'permission denied', 'user cannot read reference');
select pg_temp.ok((select count(*) from vle_units) = 0, 'drafts hidden from direct select');
select pg_temp.ok(jsonb_array_length(vle_list_units()) = 0, 'drafts hidden from list');
select pg_temp.ok(vle_list_units(p_admin => true) = '[]'::jsonb, 'non-admin cannot ask for drafts');
select pg_temp.ok(t_err($$select vle_start_attempt('R001',1,'practice','idem-a-0001')$$) ~ 'unit_not_available', 'cannot start draft');
select pg_temp.ok(t_err($$select vle_admin_set_status('R001',1,'reviewed')$$) ~ 'admin_only', 'user cannot publish');
select pg_temp.ok(t_err($$select vle_admin_unit('R001',1)$$) ~ 'admin_only', 'user cannot open editor view');
select pg_temp.ok(t_err($$select vle_save_ai_assessment('00000000-0000-0000-0000-00000000000a', gen_random_uuid(), '{}', 'x')$$) ~ 'permission denied', 'user cannot write AI scores');
select pg_temp.ok(t_err($$select vle_ai_claim('00000000-0000-0000-0000-00000000000a', gen_random_uuid(), 'x','y')$$) ~ 'permission denied', 'user cannot claim AI quota');
reset role;

-- 3. Quản trị duyệt đề
set role authenticated; set request.jwt.claim.sub = '00000000-0000-0000-0000-0000000000ad';
select pg_temp.ok(jsonb_array_length(vle_list_units(p_admin => true)) = 43, 'admin sees 43 drafts');
select pg_temp.ok(vle_admin_unit('R001',1)->'private'->'questions'->0 ? 'answer', 'admin editor view has key');
select pg_temp.ok(t_err($$select vle_admin_set_status('R001',1,'published')$$) ~ 'bad_transition', 'cannot skip review steps');
select vle_admin_set_status(i,1,s,'duyệt thử') from (values ('R001'),('R002'),('W1-01'),('S1-01')) u(i), (values (1,'reviewed'),(2,'pilot'),(3,'published')) v(o,s) order by i,o;
select pg_temp.ok(t_err($$select vle_admin_set_status('L1-01',1,'reviewed')$$) = 'NO_ERROR', 'listening can be reviewed');
select pg_temp.ok(t_err($$select vle_admin_set_status('L1-01',1,'pilot')$$) ~ 'audio_missing', 'listening without audio cannot go to pilot');
select pg_temp.ok(jsonb_array_length(vle_admin_reference('speaking')) > 0, 'admin reference topics');
reset role;
select pg_temp.ok((select count(*) from vle_unit_reviews) = 13, 'review log written');

-- 4. Làm bài Reading: bắt đầu, idempotent, không lộ đáp án
set role authenticated; set request.jwt.claim.sub = '00000000-0000-0000-0000-00000000000a';
select pg_temp.ok(jsonb_array_length(vle_list_units()) = 4, 'user sees 4 published');
select vle_start_attempt('R001',1,'practice','idem-a-0001') as s1 \gset
select pg_temp.ok((:'s1'::jsonb->>'resumed')::boolean = false, 'start new attempt');
select pg_temp.ok(position('"answer"' in :'s1') = 0 and position('evidence' in :'s1') = 0 and position('explain_vi' in :'s1') = 0, 'start payload has no keys');
select (:'s1'::jsonb->>'attempt_id') as att1 \gset
select pg_temp.ok((vle_start_attempt('R001',1,'practice','idem-a-0001')->>'attempt_id') = :'att1', 'same idempotency key returns same attempt');
select pg_temp.ok(t_err($$select vle_start_attempt('R001',1,'mock','idem-a-0002')$$) ~ 'mode_split_mismatch', 'practice unit not as mock');
select pg_temp.ok(t_err(format('select vle_attempt_review(%L)', :'att1')) ~ 'not_submitted', 'no review before submit');
select pg_temp.ok(t_err(format($$select vle_submit_attempt(%L, '[{"question_id":"R001-1","selected_index":4}]')$$, :'att1')) ~ 'bad_option', 'option 4 rejected');
select pg_temp.ok(t_err(format($$select vle_submit_attempt(%L, '[{"question_id":"R001-1","selected_index":1.5}]')$$, :'att1')) ~ 'bad_option', 'option 1.5 rejected');
select pg_temp.ok(t_err(format($$select vle_submit_attempt(%L, '[{"question_id":"R001-1","selected_index":"1"}]')$$, :'att1')) ~ 'bad_option', 'string option rejected');
select pg_temp.ok(t_err(format($$select vle_submit_attempt(%L, '[{"question_id":"R002-1","selected_index":1}]')$$, :'att1')) ~ 'unknown_question', 'question of other unit rejected');
select pg_temp.ok(t_err(format($$select vle_submit_attempt(%L, '[{"question_id":"R001-1","selected_index":1},{"question_id":"R001-1","selected_index":2}]')$$, :'att1')) ~ 'duplicate', 'duplicate question rejected');
select pg_temp.ok(t_err(format($$select vle_submit_attempt(%L, '[{"question_id":"R001-1","selected_index":1,"elapsed_ms":-5}]')$$, :'att1')) ~ 'bad_elapsed', 'negative time rejected');
reset role;
-- đáp án thật để tạo bài nộp: câu 1-5 đúng, 6 sai, 7-10 bỏ trống
select jsonb_agg(jsonb_build_object('question_id', q->>'id', 'selected_index',
         case when o <= 5 then (q->>'answer')::int when o = 6 then ((q->>'answer')::int + 1) % 4 end, 'elapsed_ms', 30000)) as ans1
from vle_unit_private p, jsonb_array_elements(p.private_payload->'questions') with ordinality x(q, o)
where p.unit_id = 'R001' and o <= 6 \gset
set role authenticated; set request.jwt.claim.sub = '00000000-0000-0000-0000-00000000000a';
select vle_submit_attempt(:'att1', :'ans1'::jsonb) as r1 \gset
select pg_temp.ok((:'r1'::jsonb->>'raw_correct')::int = 5 and (:'r1'::jsonb->>'raw_total')::int = 10, 'graded 5/10, blanks count in total');
select pg_temp.ok((:'r1'::jsonb->>'estimated_score')::numeric = 5.00, 'estimate 10*c/t');
select pg_temp.ok((:'r1'::jsonb->>'first_unassisted')::boolean, 'first attempt is unassisted');
select pg_temp.ok((select count(*) from vle_error_reviews) = 5, '5 errors queued (1 wrong + 4 blank)');
select vle_submit_attempt(:'att1', '[]'::jsonb) as r1b \gset
select pg_temp.ok((:'r1b'::jsonb->>'replayed')::boolean and (:'r1b'::jsonb->>'raw_correct')::int = 5, 'replay returns stored result');
select pg_temp.ok((select sum(error_count) from vle_error_reviews) = 5, 'replay does not double errors');
select pg_temp.ok((select count(*) from vle_responses where attempt_id = :'att1') = 10, 'one row per question');
select pg_temp.ok(t_err(format($$update vle_attempts set estimated_score = 10 where id = %L$$, :'att1')) ~ 'permission denied', 'user cannot edit score');
select pg_temp.ok(t_err($$insert into vle_responses(attempt_id,user_id,question_id) values (gen_random_uuid(), auth.uid(), 'x')$$) ~ 'permission denied', 'user cannot insert responses');
select vle_attempt_review(:'att1') as rv1 \gset
select pg_temp.ok(jsonb_array_length(:'rv1'::jsonb->'questions') = 10 and (:'rv1'::jsonb->'questions'->0 ? 'answer'), 'review after submit shows keys');
select pg_temp.ok((:'rv1'::jsonb->'questions'->0->>'is_correct')::boolean, 'review marks correct');
-- 5. Người B không đụng được bài của A
set request.jwt.claim.sub = '00000000-0000-0000-0000-00000000000b';
select pg_temp.ok(t_err(format('select vle_get_attempt(%L)', :'att1')) ~ 'attempt_not_found', 'B cannot get A attempt');
select pg_temp.ok(t_err(format('select vle_attempt_review(%L)', :'att1')) ~ 'attempt_not_found', 'B cannot review A attempt');
select pg_temp.ok(t_err(format($$select vle_submit_attempt(%L,'[]')$$, :'att1')) ~ 'attempt_not_found', 'B cannot submit A attempt');
select pg_temp.ok((select count(*) from vle_attempts) = 0 and (select count(*) from vle_responses) = 0 and (select count(*) from vle_error_reviews) = 0, 'B sees none of A rows');
select pg_temp.ok((vle_progress()->'history') = '[]'::jsonb, 'B progress empty');
-- 6. A làm lại và ôn lỗi
set request.jwt.claim.sub = '00000000-0000-0000-0000-00000000000a';
select pg_temp.ok(jsonb_array_length(vle_review_due()) = 0, 'errors due tomorrow, not now');
reset role;
-- Du hành thời gian cho lịch SRS (lô 23): lùi mọi ngày của lịch + ledger n ngày rồi đồng bộ sổ lỗi
create or replace function pg_temp.travel(n int) returns void language plpgsql as $t$
declare x record;
begin
  update vle_srs_states set due_date = due_date - n, last_scheduled_date = last_scheduled_date - n,
    last_lapse_date = last_lapse_date - n, last_date = last_date - n;
  update vle_srs_events set local_date = local_date - n;
  for x in select distinct user_id, unit_id, unit_version from vle_error_reviews loop
    perform vle_srs_sync_errors(x.user_id, x.unit_id, x.unit_version);
  end loop;
end $t$;
select pg_temp.ok((select count(*) from vle_srs_states where kind = 'error') = 5 and (select bool_and(step = 0 and due_date = vle_srs_today() + 1 and lapses = 1) from vle_srs_states), 'SRS: 5 lỗi bậc 0, hẹn ngày mai');
select pg_temp.travel(1);
set role authenticated;
select pg_temp.ok(jsonb_array_length(vle_review_due()) = 5, '5 errors due');
reset role;
select jsonb_agg(jsonb_build_object('question_id', q->>'id', 'selected_index', (q->>'answer')::int)) as ansall
from vle_unit_private p, jsonb_array_elements(p.private_payload->'questions') q where p.unit_id = 'R001' \gset
set role authenticated;
select (vle_start_attempt('R001',1,'practice','idem-a-0003', true)->>'attempt_id') as att2 \gset
select vle_submit_attempt(:'att2', :'ansall'::jsonb, 1) as r2 \gset
select pg_temp.ok(not (:'r2'::jsonb->>'first_unassisted')::boolean and (:'r2'::jsonb->>'is_retry')::boolean, 'retry not first_unassisted');
select pg_temp.ok((select bool_and(consecutive_correct = 0) from vle_error_reviews), 'SRS: đúng nhưng có gợi ý không giãn lịch');
select (vle_start_attempt('R001',1,'practice','idem-a-0003b', true)->>'attempt_id') as att2b \gset
select vle_submit_attempt(:'att2b', :'ansall'::jsonb) as r2b \gset
select pg_temp.ok((select bool_and(consecutive_correct = 1 and mastery = 'reviewing' and due_at > now() + interval '2 days') from vle_error_reviews), 'on-time correct review → +3 days');
select (vle_start_attempt('R001',1,'practice','idem-a-0004', true)->>'attempt_id') as att3 \gset
select vle_submit_attempt(:'att3', :'ansall'::jsonb) as r3 \gset
select pg_temp.ok((select bool_and(consecutive_correct = 1 and mastery = 'reviewing') from vle_error_reviews), 'SRS: đúng cùng ngày / trước hạn không giãn lịch');
reset role; select pg_temp.travel(3); set role authenticated;
select (vle_start_attempt('R001',1,'practice','idem-a-0004b', true)->>'attempt_id') as att4 \gset
select vle_submit_attempt(:'att4', :'ansall'::jsonb) as r4 \gset
select pg_temp.ok((select bool_and(consecutive_correct = 2 and mastery = 'mastered') from vle_error_reviews), 'SRS: 2 lần đúng độc lập khác ngày, bậc ≥ 2 → đã thuộc');
select pg_temp.ok(jsonb_array_length(vle_review_due()) = 0, 'mastered not due');
select (vle_start_attempt('R001',1,'practice','idem-a-0004c', true)->>'attempt_id') as att5 \gset
select vle_submit_attempt(:'att5', '[]'::jsonb) as r5 \gset
select pg_temp.ok((select bool_and(mastery <> 'mastered' and consecutive_correct = 0 and due_at > now()) from vle_error_reviews)
  and (select count(*) filter (where lapses = 2) = 5 and count(*) = 10 and bool_and(step = 0 and not resolved) from vle_srs_states where kind = 'error'), 'SRS: sai lại → mở lại, hẹn ngày mai');
select pg_temp.ok((select count(*) from vle_srs_events where kind = 'error') = 60, 'ledger: 6 lần nộp × 10 câu');
select vle_progress() as pg1 \gset
select pg_temp.ok(jsonb_array_length(:'pg1'::jsonb->'history') = 6, 'history 6 attempts');
select pg_temp.ok((:'pg1'::jsonb->'skills'->'reading'->>'n_first')::int = 1, 'one first-unassisted reading');
select pg_temp.ok((:'pg1'::jsonb->'retry'->>'total')::int = 50, 'retry stats separate');
select pg_temp.ok((select bool_and((x->>'enough')::boolean = ((x->>'total')::int >= 5)) from jsonb_array_elements(:'pg1'::jsonb->'by_qtype') x), 'enough flag respects sample size');
select pg_temp.ok((select bool_and((x->>'unit_version')::int = 1) from jsonb_array_elements(:'pg1'::jsonb->'history') x), 'history keeps unit version');
select pg_temp.ok(jsonb_array_length(:'pg1'::jsonb->'recommend') between 1 and 5, 'recommends unseen units');
select pg_temp.ok(not exists (select 1 from jsonb_array_elements(:'pg1'::jsonb->'recommend') x where x->>'id' = 'R001'), 'does not recommend done family');
select pg_temp.ok((vle_update_profile('B2', '2027-06-01', 45)->>'goal_level') = 'B2', 'profile update');
select pg_temp.ok(t_err($$select vle_update_profile('Z9', null, 45)$$) ~ 'check', 'bad goal level rejected');
select pg_temp.ok(t_err($$select vle_update_profile('B1', null, 9999)$$) ~ 'check', 'bad minutes rejected');

-- 7. Viết: nộp → chờ chấm → AI (service_role) chấm, server lọc lỗi bịa và tự tính điểm
select (vle_start_attempt('W1-01',1,'practice','idem-a-0005')->>'attempt_id') as w1 \gset
select pg_temp.ok(t_err(format($$select vle_submit_attempt(%L,'[{"question_id":"W1-01","response_text":"  "}]')$$, :'w1')) ~ 'empty_response', 'empty essay rejected');
select pg_temp.ok(t_err(format($$select vle_submit_attempt(%L,'[{"question_id":"W1-01","response_text":"x","audio_object_key":"00000000-0000-0000-0000-00000000000a/abcdefgh.wav"}]')$$, :'w1')) ~ 'bad_audio_key', 'audio not allowed for writing');
select vle_submit_attempt(:'w1', '[{"question_id":"W1-01","response_text":"Dear Tom, I very happy you join our course. The schedule are busy."}]') as wr \gset
select pg_temp.ok(:'wr'::jsonb->>'grading_status' = 'pending' and :'wr'::jsonb->>'status' = 'submitted', 'essay pending, not 0');
reset role; set role service_role;
select vle_save_ai_assessment('00000000-0000-0000-0000-00000000000a', :'w1', '{
  "criteria":[{"name":"task_fulfillment","score":11,"evidence":"x","comment_vi":"y"},{"name":"organization","score":6},
              {"name":"vocabulary","score":5},{"name":"grammar","score":4}],
  "errors":[{"original":"I very happy","correction":"I am very happy","explain_vi":"thiếu am","cat":"grammar"},
            {"original":"câu bịa không có trong bài","correction":"x","cat":"grammar"},
            {"original":"The schedule are","correction":"The schedule is","cat":"weird"}],
  "strengths_vi":"Đủ ý"}', 'gemini-test') as as1 \gset
select pg_temp.ok((:'as1'::jsonb->'criteria'->0->>'score')::numeric = 10, 'score clamped to 10');
select pg_temp.ok((:'as1'::jsonb->>'estimated_score')::numeric = 6.25, 'server computes mean (10+6+5+4)/4');
select pg_temp.ok(jsonb_array_length(:'as1'::jsonb->'feedback'->'errors') = 2, 'fabricated error dropped');
select pg_temp.ok(:'as1'::jsonb->'feedback'->'errors'->1->>'cat' = 'other', 'unknown category normalised');
select pg_temp.ok(t_err(format($$select vle_save_ai_assessment('00000000-0000-0000-0000-00000000000b', %L, '{"criteria":[]}', 'x')$$, :'w1')) ~ 'attempt_not_found', 'service checks owner');
reset role;
-- 7b. Migration 005: dàn ý/checklist/bài mẫu chỉ trả sau khi nộp, qua vle_attempt_review; không đọc thẳng bảng
reset role;
insert into vle_unit_support(unit_id,unit_version,guide,model,source) values ('W1-01',1,'{"outline_vi":"Mở thư, trả lời 3 ý, kết thư","phrases":["I am writing to"],"checklist":["Đủ 3 ý"]}','{"level_estimate":"B1","answer":"Dear Tom, ..."}','test');
select pg_temp.ok(t_err($$insert into vle_unit_support(unit_id,unit_version,guide) values ('W1-01',9,'{}')$$) ~ 'foreign key', 'support must reference an existing unit version');
set role authenticated; set request.jwt.claim.sub = '00000000-0000-0000-0000-00000000000a';
select pg_temp.ok(t_err('select count(*) from vle_unit_support') ~ 'permission denied', 'learner cannot read support table directly');
select pg_temp.ok(vle_attempt_review(:'w1')->'support'->'guide'->>'outline_vi' = 'Mở thư, trả lời 3 ý, kết thư' and vle_attempt_review(:'w1')->'support'->'model'->>'answer' = 'Dear Tom, ...', 'submitted writing review includes guide + model');
select pg_temp.ok(not (vle_get_attempt(:'w1')::text ~ 'outline_vi|level_estimate'), 'attempt payload never carries support');
set role anon;
select pg_temp.ok(t_err('select count(*) from vle_unit_support') ~ 'permission denied', 'anon cannot read support table');
set role authenticated; set request.jwt.claim.sub = '00000000-0000-0000-0000-00000000000b';
select pg_temp.ok(t_err(format('select vle_attempt_review(%L)', :'w1')) ~ 'attempt_not_found', 'other user cannot get support via review');
set request.jwt.claim.sub = '00000000-0000-0000-0000-00000000000a';
-- 8. Nói không có ghi âm: không chấm phát âm → không có điểm tổng
set role authenticated; set request.jwt.claim.sub = '00000000-0000-0000-0000-00000000000a';
select (vle_start_attempt('S1-01',1,'practice','idem-a-0006')->>'attempt_id') as s1a \gset
select pg_temp.ok(t_err(format($$select vle_submit_attempt(%L,'[{"question_id":"S1-01","audio_object_key":"00000000-0000-0000-0000-00000000000b/abcdefgh.wav"}]')$$, :'s1a')) ~ 'bad_audio_key', 'cannot point at another user audio');
select vle_submit_attempt(:'s1a', '[{"question_id":"S1-01","response_text":"I usually drink coffee"}]') as sr \gset
reset role; set role service_role;
select vle_save_ai_assessment('00000000-0000-0000-0000-00000000000a', :'s1a', '{"criteria":[{"name":"grammar","score":6},{"name":"vocabulary","score":6},
  {"name":"pronunciation","score":8},{"name":"fluency","score":7},{"name":"discourse_management","score":6}],"transcript":"I usually drink coffee"}', 'gemini-test', false) as as2 \gset
select pg_temp.ok((:'as2'::jsonb->'criteria'->2->>'score') is null and (:'as2'::jsonb->>'estimated_score') is null and :'as2'::jsonb->>'grading_status' = 'unassessed', 'no audio → pronunciation null, unassessed');
reset role;
-- 8b. DX-15: chấm lại không cộng lỗi lần 2; lần không điểm không đè điểm cũ; khoá trước khi gọi Gemini
select (select sum(error_count) from vle_error_reviews where error_tag like 'writing:%') as werr \gset
reset role; set role service_role;
select vle_save_ai_assessment('00000000-0000-0000-0000-00000000000a', :'w1', '{"criteria":[{"name":"task_fulfillment","score":6},{"name":"organization","score":6},{"name":"vocabulary","score":6}],
  "errors":[{"original":"I very happy","correction":"I am very happy","cat":"grammar"}]}', 'gemini-test', false, 'hash-second-0000001') as as3 \gset
select pg_temp.ok(:'as3'::jsonb->>'estimated_score' = '6.25' and (:'as3'::jsonb->>'rescored')::boolean, 'unassessed re-score keeps previous valid score');
select pg_temp.ok((select sum(error_count) from vle_error_reviews where error_tag like 'writing:%') = :werr, 're-score does not add errors again');
select pg_temp.ok((select count(*) from vle_assessments where attempt_id = :'w1') = 2, 'every assessment kept as history');
select pg_temp.ok(vle_ai_claim('00000000-0000-0000-0000-00000000000a', :'w1', 'hash-second-0000001', 'vle-rubric-v1-writing')->>'action' = 'go', 'review fix: unassessed (AI thiếu tiêu chí) → được chấm lại, không kẹt cached');
select vle_save_ai_assessment('00000000-0000-0000-0000-00000000000a', :'w1', '{"criteria":[{"name":"task_fulfillment","score":7},{"name":"organization","score":7},{"name":"vocabulary","score":7},{"name":"grammar","score":7}]}', 'gemini-test', false, 'hash-second-0000001') as as4 \gset
select pg_temp.ok(vle_ai_claim('00000000-0000-0000-0000-00000000000a', :'w1', 'hash-second-0000001', 'vle-rubric-v1-writing')->>'action' = 'cached', 'same input + same rubric, đủ điểm → cached, no Gemini call');
select pg_temp.ok(vle_ai_claim('00000000-0000-0000-0000-00000000000a', :'w1', 'hash-second-0000001', 'vle-rubric-v2-writing')->>'action' = 'go', 'review fix: rubric khác → không dùng kết quả cũ');
select vle_ai_release('00000000-0000-0000-0000-00000000000a', :'w1', 'hash-second-0000001', 'vle-rubric-v2-writing');
select pg_temp.ok(vle_ai_claim('00000000-0000-0000-0000-00000000000a', :'w1', 'hash-third-00000001', 'r1')->>'action' = 'go', 'new input → go');
select pg_temp.ok(vle_ai_claim('00000000-0000-0000-0000-00000000000a', :'w1', 'hash-third-00000001', 'r1')->>'action' = 'busy', 'double tap while grading → busy');
select vle_ai_release('00000000-0000-0000-0000-00000000000a', :'w1', 'hash-third-00000001', 'r1');
select pg_temp.ok(vle_ai_claim('00000000-0000-0000-0000-00000000000a', :'w1', 'hash-third-00000001', 'r1')->>'action' = 'go', 'after failure can retry');
select pg_temp.ok(vle_ai_claim('00000000-0000-0000-0000-00000000000a', :'w1', 'hash-fourth-0000001', 'r1', 3)->>'action' = 'quota', 'daily cap → quota');
select pg_temp.ok(vle_ai_claim('00000000-0000-0000-0000-00000000000b', :'w1', 'hash-fourth-0000001', 'r1')->>'action' = 'notfound', 'claim checks owner');
select pg_temp.ok((vle_ai_quota('00000000-0000-0000-0000-00000000000a','general',1)->>'ok')::boolean and not (vle_ai_quota('00000000-0000-0000-0000-00000000000a','general',1)->>'ok')::boolean, 'general AI cap');
reset role;
-- 8c. DX-16: người thử (pilot) thấy và làm bài pilot, không vào sổ ôn / tiến độ
set role authenticated; set request.jwt.claim.sub = '00000000-0000-0000-0000-0000000000ad';
select vle_admin_set_status('R003',1,'reviewed'); select vle_admin_set_status('R003',1,'pilot');
select pg_temp.ok(t_err($$select vle_start_attempt('R003',1,'practice','idem-ad-0001')$$) ~ 'mode_status_mismatch', 'unpublished unit only in pilot mode');
select pg_temp.ok(vle_admin_pilot('b@test', true)->>'pilot' = 'true', 'admin adds pilot user');
set request.jwt.claim.sub = '00000000-0000-0000-0000-00000000000a';
select pg_temp.ok(t_err($$select vle_admin_pilot('a@test', true)$$) ~ 'admin_only', 'learner cannot add pilot users');
select pg_temp.ok(not exists (select 1 from jsonb_array_elements(vle_list_units()) x where x->>'id' = 'R003'), 'non-pilot user does not see pilot unit');
set request.jwt.claim.sub = '00000000-0000-0000-0000-00000000000b';
select pg_temp.ok(exists (select 1 from jsonb_array_elements(vle_list_units()) x where x->>'id' = 'R003'), 'pilot user sees pilot unit');
select pg_temp.ok(t_err($$select vle_start_attempt('R001',1,'pilot','idem-b-0010')$$) ~ 'mode_status_mismatch', 'published unit not in pilot mode');
select (vle_start_attempt('R003',1,'pilot','idem-b-0011')->>'attempt_id') as pb \gset
select vle_submit_attempt(:'pb', '[]') as pbr \gset
select pg_temp.ok((select count(*) from vle_error_reviews) = 0 and jsonb_array_length(vle_progress()->'history') = 0 and not (:'pbr'::jsonb->>'first_unassisted')::boolean, 'pilot attempt not in review queue or progress');
reset role; set role authenticated; set request.jwt.claim.sub = '00000000-0000-0000-0000-0000000000ad';
select vle_admin_set_status('W1-02',1,'reviewed'); select vle_admin_set_status('W1-02',1,'pilot');
reset role; insert into vle_families values ('test-mock','mock') on conflict do nothing;
insert into vle_units select 'TM1',1,'test-mock',skill,part,topic,'pilot',public_payload from vle_units where id='R004';
insert into vle_unit_private select 'TM1',1,private_payload from vle_unit_private where unit_id='R004';
set role authenticated; set request.jwt.claim.sub = '00000000-0000-0000-0000-00000000000b';
select pg_temp.ok(t_err($$select vle_start_attempt('TM1',1,'pilot','idem-b-0012')$$) = 'NO_ERROR', 'review fix: pilot user can trial a mock-split unit before publish');
select (vle_start_attempt('W1-02',1,'pilot','idem-b-0013')->>'attempt_id') as pw \gset
select vle_submit_attempt(:'pw', '[{"question_id":"W1-02","response_text":"I very happy to write"}]') as pwr \gset
reset role; set role service_role;
select vle_save_ai_assessment('00000000-0000-0000-0000-00000000000b', :'pw', '{"criteria":[{"name":"task_fulfillment","score":5},{"name":"organization","score":5},{"name":"vocabulary","score":5},{"name":"grammar","score":5}],"errors":[{"original":"I very happy","correction":"I am very happy","cat":"grammar"}]}', 'gemini-test', false, 'hash-pilot-0000001') as pws \gset
reset role;
select pg_temp.ok((select count(*) from vle_error_reviews where user_id='00000000-0000-0000-0000-00000000000b') = 0, 'review fix: pilot writing errors not added to review queue');
select pg_temp.ok(:'pws'::jsonb->>'rescored' = 'false', 'review fix: first pilot assessment reports rescored=false');
reset role; insert into vle_units select 'R003',2,family_id,skill,part,topic,'published',public_payload from vle_units where id='R003' and version=1;
insert into vle_unit_private select 'R003',2,private_payload from vle_unit_private where unit_id='R003' and unit_version=1;
set role authenticated; set request.jwt.claim.sub = '00000000-0000-0000-0000-00000000000b';
select pg_temp.ok((select (x->>'attempts')::int = 0 and x->'last_score' = 'null'::jsonb from jsonb_array_elements(vle_list_units()) x where x->>'id' = 'R003'), 'review fix: pilot attempts not counted in list after publish');
reset role;
select pg_temp.ok((select count(*) from vle_backup.attempts_20261219) >= 0, 'backup tables exist');
-- 9. Đề thi thử giữ kín (holdout) không lộ đáp án
insert into vle_families values ('test-holdout','holdout');
insert into vle_units select 'TH1',1,'test-holdout',skill,part,topic,'published',public_payload from vle_units where id='R002';
insert into vle_unit_private select 'TH1',1,private_payload from vle_unit_private where unit_id='R002';
set role authenticated; set request.jwt.claim.sub = '00000000-0000-0000-0000-00000000000b';
select pg_temp.ok(t_err($$select vle_start_attempt('TH1',1,'practice','idem-b-0001')$$) ~ 'mode_split_mismatch', 'holdout only as mock');
select (vle_start_attempt('TH1',1,'mock','idem-b-0002')->>'attempt_id') as hb \gset
select vle_submit_attempt(:'hb', '[]') as hr \gset
select pg_temp.ok((vle_attempt_review(:'hb')->>'locked')::boolean and not (vle_attempt_review(:'hb') ? 'questions'), 'holdout review locked');
-- 10. Lưu trữ ghi âm: chỉ thư mục của mình
reset role; insert into storage.objects(bucket_id,name,owner) values ('vle-audio','00000000-0000-0000-0000-00000000000a/aaaaaaaa.wav','00000000-0000-0000-0000-00000000000a');
set role authenticated; set request.jwt.claim.sub = '00000000-0000-0000-0000-00000000000b';
select pg_temp.ok((select count(*) from storage.objects) = 0, 'B cannot list A audio');
select pg_temp.ok(t_err($$insert into storage.objects(bucket_id,name) values ('vle-audio','00000000-0000-0000-0000-00000000000a/bbbbbbbb.wav')$$) ~ 'row-level security', 'B cannot upload into A folder');
select pg_temp.ok(t_err($$insert into storage.objects(bucket_id,name) values ('vle-audio','00000000-0000-0000-0000-00000000000b/bbbbbbbb.wav')$$) = 'NO_ERROR', 'B can upload own folder');
-- 11. Xoá dữ liệu học tập: chỉ của mình
set request.jwt.claim.sub = '00000000-0000-0000-0000-00000000000a';
select pg_temp.ok((vle_delete_my_data()->>'deleted_attempts')::int = 8, 'A deletes own 8 attempts');
reset role;
select pg_temp.ok((select count(*) from vle_attempts where user_id='00000000-0000-0000-0000-00000000000a') = 0
  and (select count(*) from vle_responses where user_id='00000000-0000-0000-0000-00000000000a') = 0
  and (select count(*) from vle_assessments where user_id='00000000-0000-0000-0000-00000000000a') = 0
  and (select count(*) from vle_error_reviews where user_id='00000000-0000-0000-0000-00000000000a') = 0, 'A data gone');
select pg_temp.ok((select count(*) from vle_attempts where user_id='00000000-0000-0000-0000-00000000000b') = 4, 'B data kept');
delete from auth.users where id='00000000-0000-0000-0000-00000000000b';
select pg_temp.ok((select count(*) from vle_attempts) = 0, 'deleting account cascades learning data');
-- 12. C07 audio đề Nghe (migration 006)
insert into auth.users values ('00000000-0000-0000-0000-00000000000c','c@test');
select encode(sha256(convert_to(private_payload->>'script','UTF8')),'hex') as l1sha from vle_unit_private where unit_id='L1-01' \gset
select pg_temp.ok(not vle_audio_ready('L1-01',1), 'no audio before approval');
select pg_temp.ok(t_err($$select vle_audio_approve('L1-01',1,repeat('0',64),repeat('a',64))$$) ~ 'script_hash_mismatch', 'approve rejects wrong transcript hash');
select pg_temp.ok(t_err($$select vle_audio_approve('R001',1,repeat('0',64),repeat('a',64))$$) ~ 'not_listening', 'approve only listening');
set role authenticated; set request.jwt.claim.sub = '00000000-0000-0000-0000-0000000000ad';
select pg_temp.ok(t_err(format($$select vle_audio_approve('L1-01',1,%L,%L)$$, :'l1sha', repeat('a',64))) ~ 'permission denied', 'admin role cannot approve via API');
reset role;
select vle_audio_approve('L1-01',1,:'l1sha',repeat('a',64),9.5,'piper','test PASS');
select pg_temp.ok((vle_audio_approve('L1-01',1,:'l1sha',repeat('a',64))->>'replayed')::boolean, 'approve idempotent');
select pg_temp.ok(t_err(format($$select vle_audio_approve('L1-01',1,%L,%L)$$, :'l1sha', repeat('b',64))) ~ 'audio_already_approved', 'cannot swap approved audio');
select pg_temp.ok(not vle_audio_ready('L1-01',1), 'approved but not uploaded is not ready');
set role authenticated; set request.jwt.claim.sub = '00000000-0000-0000-0000-00000000000a';
select pg_temp.ok(t_err('select count(*) from vle_unit_audio') ~ 'permission denied', 'user cannot read audio table');
select pg_temp.ok(t_err($$insert into storage.objects(bucket_id,name) values ('vle-unit-audio','units/L1-01/1.mp3')$$) ~ 'row-level security', 'user cannot upload unit audio');
select pg_temp.ok(t_err($$select vle_admin_attach_audio('L1-01',1,repeat('a',64))$$) ~ 'admin_only', 'user cannot attach');
set request.jwt.claim.sub = '00000000-0000-0000-0000-0000000000ad';
select pg_temp.ok(t_err($$insert into storage.objects(bucket_id,name) values ('vle-unit-audio','units/L1-02/1.mp3')$$) ~ 'row-level security', 'admin cannot upload unapproved key');
select pg_temp.ok(t_err($$select vle_admin_attach_audio('L1-01',1,repeat('a',64))$$) ~ 'audio_not_uploaded', 'attach needs uploaded file');
select pg_temp.ok(t_err($$insert into storage.objects(bucket_id,name) values ('vle-unit-audio','units/L1-01/1.mp3')$$) = 'NO_ERROR', 'admin uploads approved key');
select pg_temp.ok(t_err($$select vle_admin_attach_audio('L1-01',1,repeat('b',64))$$) ~ 'audio_hash_mismatch', 'attach rejects other file hash');
select pg_temp.ok(vle_admin_attach_audio('L1-01',1,repeat('a',64))->>'audio_key' = 'units/L1-01/1.mp3', 'attach ok');
select pg_temp.ok(t_err($$insert into storage.objects(bucket_id,name) values ('vle-unit-audio','units/L1-01/1.mp3')$$) ~ 'row-level security', 'no re-upload after attach');
select pg_temp.ok(vle_admin_unit('L1-01',1)->'public'->>'audio_key' = 'units/L1-01/1.mp3' and (vle_admin_unit('L1-01',1)->'audio'->>'attached_at') is not null, 'admin view shows audio');
select pg_temp.ok(jsonb_array_length(vle_admin_audio_list()) = 1, 'admin audio list');
select vle_admin_set_status('L1-01',1,'pilot','audio ok');
select vle_admin_set_status('L1-01',1,'published','audio ok');
reset role;
select pg_temp.ok((select public_payload->>'audio_status' from vle_units where id='L1-01') is distinct from 'ready', 'public_payload not modified');
set role authenticated; set request.jwt.claim.sub = '00000000-0000-0000-0000-00000000000a';
select pg_temp.ok((select count(*) from storage.objects where bucket_id='vle-unit-audio') = 0, 'no attempt: cannot read audio');
select pg_temp.ok((select x->>'audio_status' from jsonb_array_elements(vle_list_units('listening')) x where x->>'id'='L1-01') = 'ready', 'list shows ready');
select vle_start_attempt('L1-01',1,'practice','idem-a-aud-01') as la \gset
select pg_temp.ok(:'la'::jsonb->'unit'->>'audio_key' = 'units/L1-01/1.mp3' and position('sha256' in :'la') = 0 and position('"script"' in :'la') = 0, 'start returns audio_key, no hash/script');
select pg_temp.ok((select count(*) from storage.objects where bucket_id='vle-unit-audio') = 1, 'with attempt: can read audio');
select pg_temp.ok(vle_get_attempt((:'la'::jsonb->>'attempt_id')::uuid)->'unit'->>'audio_key' = 'units/L1-01/1.mp3', 'resume returns audio_key');
set request.jwt.claim.sub = '00000000-0000-0000-0000-00000000000c';
select pg_temp.ok((select count(*) from storage.objects where bucket_id='vle-unit-audio') = 0, 'other user cannot read audio');
reset role;
select 'ALL VLE TESTS PASSED' as result;
