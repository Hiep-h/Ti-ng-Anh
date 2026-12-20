-- Kiểm thử migration 010 (ôn ngữ pháp + lỗi bài đầu vào chấm ở máy chủ) trên staging cục bộ.
-- Chạy bằng postgres sau supabase_stub.sql + migrations 001–010 + seed khoá ngữ pháp (tools/gen_grammar_keys.py).
-- Bài đầu vào ở đây là dữ liệu giả (PT-PL), không có đáp án thật.
\set ON_ERROR_STOP 1
\set QUIET 1
create or replace function pg_temp.ok(c boolean, name text) returns text language plpgsql as $$
begin if c is not true then raise exception 'FAIL: %', name; end if; return 'PASS ' || name; end $$;
create or replace function public.t_err(q text) returns text language plpgsql as $$
begin execute q; return 'NO_ERROR'; exception when others then return sqlerrm; end $$;
grant execute on function public.t_err(text) to anon, authenticated, service_role;
\set g1 '00000000-0000-0000-0000-0000000000a1'
\set g2 '00000000-0000-0000-0000-0000000000a2'
insert into auth.users values (:'g1','g1@test'),(:'g2','g2@test') on conflict do nothing;
delete from vle_placement_results where user_id in (:'g1',:'g2');
delete from vle_srs_events where user_id in (:'g1',:'g2');
delete from vle_srs_states where user_id in (:'g1',:'g2');
delete from vle_placement_keys where assessment_id = 'PT-PL';
insert into vle_placement_keys(assessment_id,version,public_sha256,questions,keys,active) values ('PT-PL',1,repeat('a',64),
  '[{"id":"Q1","skill":"grammar","level":"B1","tag":"tense"},{"id":"Q2","skill":"vocabulary","level":"B2","tag":"collocation"},{"id":"Q3","skill":"reading","level":"B1","tag":"main"}]',
  '[{"id":"Q1","answer_index":2,"explain_vi":"Hiện tại hoàn thành."},{"id":"Q2","answer_index":0,"explain_vi":"make a decision."},{"id":"Q3","answer_index":1,"explain_vi":"Ý chính."}]', false);

-- 1. Khoá ngữ pháp đã nạp, đúng phạm vi
select pg_temp.ok((select count(*) from vle_grammar_keys) = 968, '968 grammar keys');
select pg_temp.ok(not exists (select 1 from vle_grammar_keys where kind not in ('mcq','error','type','order')), 'no self-check kinds');

-- 2. anon / người học không đọc được khoá
set role anon;
select pg_temp.ok(t_err('select count(*) from vle_grammar_keys') ~ 'permission denied', 'anon cannot read grammar keys');
select pg_temp.ok(t_err($$select vle_srs_grammar_review('[]')$$) ~ 'permission denied', 'anon cannot review grammar');
select pg_temp.ok(t_err('select vle_placement_due()') ~ 'permission denied', 'anon cannot read placement due');
reset role;
set role authenticated; set request.jwt.claim.sub = '00000000-0000-0000-0000-0000000000a1';
select pg_temp.ok(t_err('select count(*) from vle_grammar_keys') ~ 'permission denied', 'user cannot read grammar keys');
select pg_temp.ok(t_err($$select vle_placement_enqueue(null::vle_placement_results)$$) ~ 'permission denied', 'user cannot call enqueue');

-- 3. Chấm ngữ pháp ở máy chủ: mcq/error/type/order, không có khoá cho bài tự soát
select vle_srs_grammar_review('[
 {"event_id":"evt-g1-0001","id":"a1-be-01","version":1,"response":3,"independent":true},
 {"event_id":"evt-g1-0002","id":"a1-be-02","version":1,"response":0,"independent":true},
 {"event_id":"evt-g1-0003","id":"a1-art-09","version":1,"response":"  A ","independent":true},
 {"event_id":"evt-g1-0004","id":"a1-art-16","version":1,"response":1,"independent":true},
 {"event_id":"evt-g1-0005","id":"a1-art-21","version":1,"response":"She is a good teacher","independent":true},
 {"event_id":"evt-g1-0006","id":"a1-be-01","version":99,"response":3,"independent":true}]') as gr \gset
select pg_temp.ok((:'gr'::jsonb->0->>'correct')::boolean and not (:'gr'::jsonb->1->>'correct')::boolean, 'mcq graded on server');
select pg_temp.ok((:'gr'::jsonb->2->>'correct')::boolean, 'type normalised like web');
select pg_temp.ok((:'gr'::jsonb->3->>'correct')::boolean, 'error index graded');
select pg_temp.ok(:'gr'::jsonb->4->>'reason' = 'no_server_key' and not (:'gr'::jsonb->4->>'accepted')::boolean, 'self-check order not scored');
select pg_temp.ok(:'gr'::jsonb->5->>'reason' = 'no_server_key', 'unknown version not scored');
select pg_temp.ok(:'gr'::jsonb::text !~ '"answer"', 'grammar review returns no key');
select pg_temp.ok((select count(*) from vle_srs_states where kind = 'grammar') = 4, '4 grammar states');
select pg_temp.ok((select lapses from vle_srs_states where item_id = 'a1-be-02') = 1, 'wrong answer = lapse');
-- gửi lại cùng event (mất mạng, bấm lại): không nhân đôi
select vle_srs_grammar_review('[{"event_id":"evt-g1-0002","id":"a1-be-02","version":1,"response":0,"independent":true}]') as gr2 \gset
select pg_temp.ok((select lapses from vle_srs_states where item_id = 'a1-be-02') = 1 and (select count(*) from vle_srs_events where kind = 'grammar') = 4, 'replay idempotent');
select pg_temp.ok(t_err($$select vle_srs_grammar_review('[{"event_id":"x","id":"a1-be-01","version":1,"response":3,"independent":true}]')$$) ~ 'srs_bad_event', 'bad event id rejected');
select pg_temp.ok(t_err($$select vle_srs_grammar_review('[{"event_id":"evt-g1-0009","id":"a1-be-01","version":1,"independent":true}]')$$) ~ 'srs_bad_event', 'missing response rejected');
select pg_temp.ok(jsonb_array_length(vle_srs_my_states('grammar')) = 4, 'my grammar states');

-- 4. Đầu vào: câu sai vào lịch lỗi qua trigger, nộp lại y hệt không nhân đôi
reset role;
insert into vle_placement_results(user_id,assessment_id,version,idempotency_key,responses,result) values
 (:'g1','PT-PL',1,'pl-g1-0001','{"Q1":0,"Q2":0,"Q3":3}','{"errors":[{"item_id":"Q1"},{"item_id":"Q3"}]}'),
 (:'g1','PT-PL',1,'pl-g1-0002','{"Q1":0,"Q2":0,"Q3":3}','{"errors":[{"item_id":"Q1"},{"item_id":"Q3"}]}');
select pg_temp.ok((select count(*) from vle_srs_states where user_id = :'g1' and kind = 'error') = 2, 'placement errors enqueued');
select pg_temp.ok((select sum(lapses) from vle_srs_states where user_id = :'g1' and kind = 'error') = 2, 'identical resubmit not doubled');
-- chạy lại backfill: không đổi gì
do $$ declare r vle_placement_results; begin for r in select * from vle_placement_results where assessment_id='PT-PL' order by created_at loop perform vle_placement_enqueue(r); end loop; end $$;
select pg_temp.ok((select sum(lapses) from vle_srs_states where user_id = :'g1' and kind = 'error') = 2, 'backfill rerun safe');

set role authenticated; set request.jwt.claim.sub = '00000000-0000-0000-0000-0000000000a1';
select vle_placement_due() as pd \gset
select pg_temp.ok(jsonb_array_length(:'pd'::jsonb) = 2 and :'pd'::jsonb->0->>'assessment_id' = 'PT-PL' and :'pd'::jsonb->0->>'id' = 'Q1', 'due list');
select pg_temp.ok(:'pd'::jsonb->0->>'skill' = 'grammar' and :'pd'::jsonb::text !~ '"(answer|answer_index|explain_vi)"', 'due list has no key');
select pg_temp.ok(t_err($$select vle_placement_review('[{"event_id":"plr-g1-0001","assessment_id":"PT-PL","version":1,"id":"Q2","selected_index":0}]')$$) ~ 'not_in_review', 'only own queued items');
select pg_temp.ok(t_err($$select vle_placement_review('[{"event_id":"plr-g1-0001","assessment_id":"PT-PL","version":1,"id":"Q1","selected_index":4}]')$$) ~ 'srs_bad_event', 'option range checked');
select vle_placement_review('[{"event_id":"plr-g1-0001","assessment_id":"PT-PL","version":1,"id":"Q1","selected_index":2},
  {"event_id":"plr-g1-0002","assessment_id":"PT-PL","version":1,"id":"Q3","selected_index":0}]') as rv \gset
select pg_temp.ok((:'rv'::jsonb->0->>'correct')::boolean and (:'rv'::jsonb->0->>'answer')::int = 2 and :'rv'::jsonb->0->>'explain_vi' <> '', 'review graded with explanation after answer');
select pg_temp.ok(not (:'rv'::jsonb->1->>'correct')::boolean, 'wrong review stays in queue');
-- cùng ngày vừa sai: trả lời đúng chưa đẩy lịch (chính sách SRS lô 23, ôn sớm không tính)
select pg_temp.ok((select step = 0 and due_date = vle_srs_today() + 1 from vle_srs_states where item_id = 'placement:PT-PL#Q1'), 'same-day review keeps schedule');
select vle_placement_review('[{"event_id":"plr-g1-0001","assessment_id":"PT-PL","version":1,"id":"Q1","selected_index":2}]') as rv2 \gset
select pg_temp.ok(not (:'rv2'::jsonb->0->>'accepted')::boolean and (select count(*) from vle_srs_events where user_id = :'g1' and event_id like 'plr:%') = 2, 'review replay idempotent');

-- 5. Người khác không thấy lịch của g1
set request.jwt.claim.sub = '00000000-0000-0000-0000-0000000000a2';
select pg_temp.ok(vle_placement_due() = '[]'::jsonb and vle_srs_my_states('grammar') = '[]'::jsonb, 'isolated per user');
select pg_temp.ok(t_err($$select vle_placement_review('[{"event_id":"plr-g2-0001","assessment_id":"PT-PL","version":1,"id":"Q1","selected_index":2}]')$$) ~ 'not_in_review', 'other user cannot review g1 item');
reset role;
select 'ALL PASS' as result;
