-- Kiểm thử migration 009 (tiến độ 7 ngày, Lô 27) trên staging cục bộ. Dữ liệu giả lập, không có đáp án thật.
-- Chạy bằng postgres sau supabase_stub.sql + migrations 001–009.
\set ON_ERROR_STOP 1
\set QUIET 1
create or replace function pg_temp.ok(c boolean, name text) returns text language plpgsql as $$
begin if c is not true then raise exception 'FAIL: %', name; end if; return 'PASS ' || name; end $$;
create or replace function public.t_err(q text) returns text language plpgsql as $$
begin execute q; return 'NO_ERROR'; exception when others then return sqlerrm; end $$;
grant execute on function public.t_err(text) to anon, authenticated, service_role;

insert into auth.users values ('00000000-0000-0000-0000-0000000000f1','p1@test'),('00000000-0000-0000-0000-0000000000f2','p2@test') on conflict do nothing;
delete from vle_attempts where user_id in ('00000000-0000-0000-0000-0000000000f1','00000000-0000-0000-0000-0000000000f2');
delete from vle_daily_plans where user_id in ('00000000-0000-0000-0000-0000000000f1','00000000-0000-0000-0000-0000000000f2');
insert into vle_families values ('PT-R1','practice'),('PT-R2','practice'),('PT-R3','practice'),('PT-R4','practice'),('PT-R5','practice'),
  ('PT-L1','practice'),('PT-W1','practice'),('PT-W2','practice'),('PT-S1','practice') on conflict do nothing;
insert into vle_units(id,version,family_id,skill,topic,status,public_payload) values
  ('PT-R1',1,'PT-R1','reading','t','published','{}'),('PT-R1',2,'PT-R1','reading','t','published','{}'),
  ('PT-R2',1,'PT-R2','reading','t','published','{}'),('PT-R3',1,'PT-R3','reading','t','published','{}'),
  ('PT-R4',1,'PT-R4','reading','t','published','{}'),('PT-R5',1,'PT-R5','reading','t','retired','{}'),
  ('PT-L1',1,'PT-L1','listening','t','published','{}'),('PT-W1',1,'PT-W1','writing','t','published','{}'),
  ('PT-W2',1,'PT-W2','writing','t','published','{}'),('PT-S1',1,'PT-S1','speaking','t','published','{}') on conflict do nothing;

-- mốc ngày Việt Nam: t = hôm nay; ts(n, hh:mm) = giờ VN của ngày t-n, đổi ra timestamptz
create or replace function pg_temp.ts(n int, hm text) returns timestamptz language sql as $$
  select ((vle_srs_today() - n)::text || ' ' || hm)::timestamp at time zone 'Asia/Ho_Chi_Minh' $$;
create or replace function pg_temp.att(u text, unit text, v int, at timestamptz, c int, t int, hints int default 0, retry boolean default false,
  st text default 'graded', md text default 'practice') returns uuid language sql as $$
  insert into vle_attempts(user_id,unit_id,unit_version,mode,status,started_at,submitted_at,hints_used,is_retry,raw_correct,raw_total,idempotency_key)
  values (u::uuid,unit,v,md,st,at - interval '10 minutes',case when st in ('submitted','graded') then at end,hints,retry,c,t,gen_random_uuid()::text) returning id $$;
\set p1 '00000000-0000-0000-0000-0000000000f1'
\set p2 '00000000-0000-0000-0000-0000000000f2'
-- tuần này: R1 lần đầu 8/10; R1 v2 làm lại 10/10 (không tính); R2 lần đầu 6/10; R3 có gợi ý (không tính); in_progress bỏ qua
select pg_temp.att(:'p1','PT-R1',1,pg_temp.ts(1,'09:00'),8,10);
select pg_temp.att(:'p1','PT-R1',2,pg_temp.ts(0,'08:00'),10,10,0,true);
select pg_temp.att(:'p1','PT-R2',1,pg_temp.ts(6,'00:05'),6,10);          -- biên đầu cửa sổ (00:05 giờ VN)
select pg_temp.att(:'p1','PT-R3',1,pg_temp.ts(2,'10:00'),10,10,2);       -- có gợi ý
select pg_temp.att(:'p1','PT-R4',1,pg_temp.ts(0,'07:00'),null,null,0,false,'in_progress');
-- tuần trước: R4 10/10 lúc 23:55 ngày t-7 (thuộc tuần trước), R5 (đã retired) 10/10
select pg_temp.att(:'p1','PT-R4',1,pg_temp.ts(7,'23:55'),10,10);
select pg_temp.att(:'p1','PT-R5',1,pg_temp.ts(9,'12:00'),10,10);
-- R1 có lần nộp sớm hơn trong lịch sử cũ? Không: lần đầu R1 là t-1. Nghe 1 family 9/12
select pg_temp.att(:'p1','PT-L1',1,pg_temp.ts(3,'20:00'),9,12);
-- Viết 2 family, Nói 1 family có ghi âm
select pg_temp.att(:'p1','PT-W1',1,pg_temp.ts(2,'21:00'),null,null,0,false,'submitted');
select pg_temp.att(:'p1','PT-W2',1,pg_temp.ts(1,'21:00'),null,null,0,false,'submitted');
insert into vle_responses(attempt_id,user_id,question_id,audio_object_key)
  select pg_temp.att(:'p1','PT-S1',1,pg_temp.ts(1,'22:00'),null,null,0,false,'submitted'), :'p1', 'S1', :'p1' || '/x.webm';
-- p2: một bài Đọc
select pg_temp.att(:'p2','PT-R1',1,pg_temp.ts(0,'09:00'),1,10);
-- kế hoạch: 4 việc, 2 done, 1 skipped
insert into vle_daily_plans(user_id,local_date,budget,plan) values (:'p1', vle_srs_today()-1, 30,
  '{"tasks":[{"slot":1,"state":"done"},{"slot":2,"state":"done"},{"slot":3,"state":"skipped"},{"slot":4,"state":"pending"}]}');

set role anon;
select pg_temp.ok(t_err('select vle_progress_week()') ~ '(permission denied|auth_required)', 'anon cannot read progress');
select pg_temp.ok(t_err('select vle_progress_window(''00000000-0000-0000-0000-0000000000f1''::uuid, current_date-6, current_date)') ~ 'permission denied', 'anon cannot call window');
reset role;

set role authenticated;
select set_config('request.jwt.claim.sub', :'p1', false);
select pg_temp.ok(t_err('select vle_progress_window(''00000000-0000-0000-0000-0000000000f2''::uuid, current_date-6, current_date)') ~ 'permission denied', 'user cannot read another user window');
create temp table r as select vle_progress_week() j;
select pg_temp.ok((select (j->'current'->'skills'->'reading'->>'independent_families')::int = 2 from r), 'reading: retry + hinted excluded, 2 first families');
select pg_temp.ok((select (j->'current'->'skills'->'reading'->>'questions')::int = 20 and (j->'current'->'skills'->'reading'->>'correct')::int = 14 from r), 'reading 14/20 from first unassisted');
select pg_temp.ok((select (j->'current'->'skills'->'reading'->>'accuracy_pct')::numeric = 70.0 from r), 'reading accuracy 70.0');
select pg_temp.ok((select (j->'current'->'skills'->'reading'->>'submitted')::int = 4 from r), 'reading activity counts retry + hinted, not in_progress');
select pg_temp.ok((select (j->'previous'->'skills'->'reading'->>'accuracy_pct')::numeric = 100.0 from r), 'previous week includes 23:55 VN boundary + retired unit');
select pg_temp.ok((select (j->'current'->'skills'->'reading'->>'delta_pp')::numeric = -30.0 from r), 'delta -30 pp');
select pg_temp.ok((select j->'current'->'skills'->'listening'->'accuracy_pct' = 'null' and j->'current'->'skills'->'listening'->>'evidence' = 'insufficient_evidence' from r), 'listening 1 family -> no %');
select pg_temp.ok((select (j->'current'->'skills'->'writing'->>'distinct_families')::int = 2 and j->'current'->'skills'->'writing'->'score' = 'null' from r), 'writing activity only, score null');
select pg_temp.ok((select (j->'current'->'skills'->'speaking'->>'recordings')::int = 1 from r), 'speaking recording counted');
select pg_temp.ok((select (j->'current'->'plan'->>'assigned')::int = 4 and (j->'current'->'plan'->>'done')::int = 2 and (j->'current'->'plan'->>'completion_pct')::numeric = 50.0 from r), 'plan 2/4');
select pg_temp.ok((select (j->'current'->>'active_days')::int = 5 from r), 'active days by VN date');
select pg_temp.ok((select j->'recommendations' @> '[{"skill":"listening","action":"collect_fresh_practice"},{"skill":"speaking","action":"complete_two_distinct_tasks"}]'
  and not j->'recommendations' @> '[{"skill":"writing"}]' and not j->'recommendations' @> '[{"skill":"reading"}]' from r), 'recommendations');
select pg_temp.ok((select (j->>'api_calls')::int = 0 and (j->>'not_proficiency')::boolean and j->'pass_prediction' = 'null' from r), 'flags: no AI, not proficiency, no pass prediction');
select set_config('request.jwt.claim.sub', :'p2', false);
select pg_temp.ok((select (vle_progress_week()->'current'->>'submissions')::int = 1), 'p2 sees only own attempt');
select pg_temp.ok((select vle_progress_week()->'current'->'skills'->'reading'->>'evidence' = 'insufficient_evidence'), 'p2 reading insufficient');
reset role;
select 'vle_progress_test: ALL PASS';
