-- Kiểm thử VSTEP v1.0 trên staging (migration 008 + seed private lô 10–20, đầu vào v2, 10 blueprint, 140 audio).
-- Chạy bằng postgres sau khi nạp dữ liệu staging. Không chứa đáp án: đáp án đọc từ bảng private trong DB staging.
\set ON_ERROR_STOP 1
\set QUIET 1
create or replace function pg_temp.ok(c boolean, name text) returns text language plpgsql as $$
begin if c is not true then raise exception 'FAIL: %', name; end if; return 'PASS ' || name; end $$;
create or replace function public.t_err(q text) returns text language plpgsql as $$
begin execute q; return 'NO_ERROR'; exception when others then return sqlerrm; end $$;
grant execute on function public.t_err(text) to anon, authenticated, service_role;
insert into auth.users values ('00000000-0000-0000-0000-0000000000e1','e1@test'),('00000000-0000-0000-0000-0000000000e2','e2@test')
on conflict do nothing;
delete from vle_daily_plans where user_id in ('00000000-0000-0000-0000-0000000000e1','00000000-0000-0000-0000-0000000000e2');
delete from vle_placement_results where user_id in ('00000000-0000-0000-0000-0000000000e1','00000000-0000-0000-0000-0000000000e2');
delete from vle_attempts where user_id in ('00000000-0000-0000-0000-0000000000e1','00000000-0000-0000-0000-0000000000e2');
delete from vle_form_sessions where user_id in ('00000000-0000-0000-0000-0000000000e1','00000000-0000-0000-0000-0000000000e2');
update vle_forms set status = 'approved';

-- 1. Dữ liệu: 320 đề release đã xuất bản, đủ audio, không lộ khoá trong payload công khai
select pg_temp.ok((select count(*) from vle_units where status = 'published') = 320, '320 published units');
select pg_temp.ok((select count(*) from vle_units u where skill = 'listening' and status = 'published' and not vle_audio_ready(u.id, u.version)) = 0, 'all listening have audio');
select pg_temp.ok((select count(*) from vle_units where public_payload::text ~ '"(answer|answer_index|script|transcript|evidence_quote|explain_vi|evidence)"') = 0, 'no private keys in public payloads');
select pg_temp.ok((select count(*) from vle_unit_support where guide is not null) = 95 and (select count(*) from vle_unit_support where model is not null) = 36, '95 guides + 36 models');
select pg_temp.ok((select count(*) from vle_forms where (vle_form_check(id, array['reading','listening','writing','speaking'])->>'available')::boolean) = 10, '10 forms available');
select pg_temp.ok((select bool_and(jsonb_array_length(vle_form_check(id, array['reading','listening','writing','speaking'])->'units') = 23) from vle_forms), 'each form 23 units');

-- 2. anon không đọc được gì
set role anon;
select pg_temp.ok(t_err('select vle_form_list()') ~ 'permission denied', 'anon cannot list forms');
select pg_temp.ok(t_err('select count(*) from vle_placement_keys') ~ 'permission denied', 'anon cannot read placement keys');
select pg_temp.ok(t_err('select count(*) from vle_forms') ~ 'permission denied', 'anon cannot read blueprints');
reset role;

-- 3. Người học: không đọc bảng khoá/blueprint/private, danh sách 320 đề không có đáp án
set role authenticated; set request.jwt.claim.sub = '00000000-0000-0000-0000-0000000000e1';
select pg_temp.ok(t_err('select count(*) from vle_placement_keys') ~ 'permission denied', 'user cannot read placement keys');
select pg_temp.ok(t_err('select count(*) from vle_forms') ~ 'permission denied', 'user cannot read blueprints');
select pg_temp.ok(t_err('select count(*) from vle_unit_private') ~ 'permission denied', 'user cannot read unit private');
select pg_temp.ok(jsonb_array_length(vle_list_units()) = 320, 'user lists 320');
select pg_temp.ok(vle_list_units()::text !~ '"(answer|script|transcript|explain_vi)"', 'list has no keys');
select pg_temp.ok(jsonb_array_length(vle_form_list()) = 10 and vle_form_list()::text !~ 'unit_ids', 'form list without blueprint');
select pg_temp.ok((vle_placement_info()->>'version')::int = 2, 'placement v2 active');

-- 4. Đầu vào v2: chấm ở server, đáp án chỉ trả sau nộp, idempotent
reset role;
select jsonb_object_agg(k->>'id', case when o <= 24 then (k->>'answer_index')::int else ((k->>'answer_index')::int + 1) % 4 end) as presp
from vle_placement_keys p, jsonb_array_elements(p.keys) with ordinality x(k, o) where p.active \gset
set role authenticated; set request.jwt.claim.sub = '00000000-0000-0000-0000-0000000000e1';
select pg_temp.ok(t_err($$select vle_placement_submit(2, '{"D22-01":4}', 'pl-e1-bad1')$$) ~ 'bad_option', 'placement rejects option 4');
select pg_temp.ok(t_err($$select vle_placement_submit(2, '{"X-1":0}', 'pl-e1-bad2')$$) ~ 'unknown_question', 'placement rejects unknown question');
select vle_placement_submit(2, :'presp'::jsonb, 'pl-e1-0001') as pr \gset
select pg_temp.ok((:'pr'::jsonb->>'answered')::int = 36 and jsonb_array_length(:'pr'::jsonb->'errors') = 12, 'placement graded 24/36');
select pg_temp.ok((:'pr'::jsonb->'questions'->0 ? 'answer') and (:'pr'::jsonb->>'no_cefr')::boolean, 'keys only after submit, no CEFR');
select pg_temp.ok(:'pr'::jsonb->'skills'->'listening'->>'confidence' = 'incomplete', 'listening unknown without evidence');
select pg_temp.ok((vle_placement_submit(2, '{}'::jsonb, 'pl-e1-0001')->>'replayed')::boolean, 'placement replay');
select pg_temp.ok((select count(*) from vle_placement_results) = 1, 'one placement row');

-- 5. Bộ luyện thi: ghim 23 unit, chặn xem đáp án khi phiên đang chạy, user khác không truy cập
select vle_form_start('VSTEP-PRACTICE-20-07', array['reading','listening','writing','speaking'], 'form-e1-0001') as fs \gset
select pg_temp.ok(jsonb_array_length(:'fs'::jsonb->'units') = 23 and (:'fs'::jsonb->>'full_four_skills')::boolean, 'session pins 23 units');
select pg_temp.ok((vle_form_start('VSTEP-PRACTICE-20-07', array['reading','listening','writing','speaking'], 'form-e1-0001')->>'resumed')::boolean, 'form start idempotent');
select (:'fs'::jsonb->>'session_id') as sid \gset
select pg_temp.ok(t_err(format($$select vle_form_attempt(%L,'R-L10-01',1)$$, :'sid')) ~ 'unit_not_in_session', 'unit outside session rejected');
select vle_form_attempt(:'sid', 'R-L18-05', 2) as fa \gset
select (:'fa'::jsonb->>'attempt_id') as fatt \gset
select pg_temp.ok((vle_form_attempt(:'sid', 'R-L18-05', 2)->>'attempt_id') = :'fatt', 'form attempt idempotent');
select pg_temp.ok(:'fa'::text !~ '"(answer|explain_vi|evidence)"', 'form attempt payload has no keys');
reset role;
select jsonb_agg(jsonb_build_object('question_id', q->>'id', 'selected_index', (q->>'answer')::int)) as fans
from vle_unit_private p, jsonb_array_elements(p.private_payload->'questions') q where p.unit_id = 'R-L18-05' and p.unit_version = 2 \gset
set role authenticated; set request.jwt.claim.sub = '00000000-0000-0000-0000-0000000000e1';
select pg_temp.ok((vle_submit_attempt(:'fatt', :'fans'::jsonb)->>'raw_correct')::int = 10, 'form unit graded 10/10');
select pg_temp.ok(t_err(format('select vle_attempt_review(%L)', :'fatt')) ~ 'session_running', 'no review while session runs');
set request.jwt.claim.sub = '00000000-0000-0000-0000-0000000000e2';
select pg_temp.ok(t_err(format('select vle_form_get(%L)', :'sid')) ~ 'session_not_found', 'other user cannot read session');
select pg_temp.ok(t_err(format($$select vle_form_attempt(%L,'R-L18-05',2)$$, :'sid')) ~ 'session_not_found', 'other user cannot attempt in session');
select pg_temp.ok(t_err(format('select vle_form_finish(%L)', :'sid')) ~ 'session_not_found', 'other user cannot finish');
select pg_temp.ok((select count(*) from vle_form_sessions) = 0, 'other user sees no sessions');
select pg_temp.ok((vle_readiness()->>'forms')::int = 0, 'other user readiness empty');
set request.jwt.claim.sub = '00000000-0000-0000-0000-0000000000e1';
select vle_form_finish(:'sid') as ff \gset
select pg_temp.ok((:'ff'::jsonb->'report'->'skills'->'reading'->>'status') = 'incomplete' and (:'ff'::jsonb->'report'->>'practice_mean') is null, 'partial form not scored');
select pg_temp.ok(jsonb_array_length(vle_attempt_review(:'fatt')->'questions') = 10, 'review opens after finish');
select pg_temp.ok(t_err(format($$select vle_form_attempt(%L,'R-L18-06',2)$$, :'sid')) ~ 'session_finished', 'no new attempts after finish');
select pg_temp.ok(vle_readiness()->>'status' = 'insufficient_evidence' and vle_readiness()->'pass_prediction' = 'null'::jsonb, 'readiness insufficient, no pass prediction');

-- 6. Kế hoạch ngày: CAS theo revision, sự kiện idempotent
select pg_temp.ok((vle_daily_save(0, 30, '{"tasks":[{"slot":1,"kind":"review","state":"pending"},{"slot":2,"kind":"practice","state":"pending"}]}')->>'revision')::int = 1, 'daily plan created');
select pg_temp.ok((vle_daily_save(0, 30, '{"tasks":[]}')->>'stale')::boolean, 'second device stale on create');
select pg_temp.ok((vle_daily_step(1, 'done', 'ev-e1-00001')->>'revision')::int = 2, 'step done bumps revision');
select pg_temp.ok((vle_daily_step(1, 'done', 'ev-e1-00001')->>'replayed')::boolean and (vle_daily_get()->>'revision')::int = 2, 'step replay does not double');
select pg_temp.ok((vle_daily_save(1, 30, '{"tasks":[]}')->>'stale')::boolean, 'stale revision rejected');
select pg_temp.ok(t_err($$select vle_daily_save(2, 30, '{"x":1}')$$) ~ 'bad_plan', 'bad plan rejected');
set request.jwt.claim.sub = '00000000-0000-0000-0000-0000000000e2';
select pg_temp.ok(vle_daily_get() = 'null'::jsonb and t_err($$select vle_daily_step(1,'done','ev-e2-00001')$$) ~ 'no_plan', 'other user has no plan');
select pg_temp.ok((select count(*) from vle_daily_plans) = 0 and (select count(*) from vle_placement_results) = 0, 'RLS hides other user rows');

-- 7. Hồ sơ năng lực
set request.jwt.claim.sub = '00000000-0000-0000-0000-0000000000e1';
select pg_temp.ok((vle_mastery()->'placement'->'skills') is not null and (vle_mastery()->>'not_cefr')::boolean, 'mastery includes placement');
set request.jwt.claim.sub = '00000000-0000-0000-0000-0000000000e2';
select pg_temp.ok(vle_mastery()->'skills' = '{}'::jsonb and vle_mastery()->'placement' = 'null'::jsonb, 'mastery isolated per user');
reset role;
select 'ALL VLE v1.0 TESTS PASSED' as result;
