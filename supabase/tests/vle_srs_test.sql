-- Kiểm thử lịch ôn SRS lô 23 (migration 007) trên staging. Chạy bằng postgres sau vle_test.sql hoặc trên DB mới.
-- Các ca bám theo tools/test_vstep_srs.py của Đốm (nhánh work/content-dom).
\set ON_ERROR_STOP 1
\set QUIET 1
create or replace function pg_temp.ok(c boolean, name text) returns text language plpgsql as $$
begin if c is not true then raise exception 'FAIL: %', name; end if; return 'PASS ' || name; end $$;
create or replace function public.t_err(q text) returns text language plpgsql as $$
begin execute q; return 'NO_ERROR'; exception when others then return sqlerrm; end $$;
grant execute on function public.t_err(text) to anon, authenticated, service_role;
insert into auth.users values ('00000000-0000-0000-0000-0000000000c1','c1@test'),('00000000-0000-0000-0000-0000000000c2','c2@test')
on conflict do nothing;

-- Gọi transition thuần với ngày tuỳ ý (D = 20/12/2026), người dùng c1
create or replace function pg_temp.ev(n text, d int, rating text default 'good', kind text default 'vocab',
  id text default 'word', indep boolean default true) returns jsonb language sql as $$
  select vle_srs_apply('00000000-0000-0000-0000-0000000000c1', kind, id, 1, 't' || n, rating, indep,
    case kind when 'vocab' then 'vocab_recall' when 'grammar' then 'grammar_scored' else 'error_scored' end, date '2026-12-20' + d) $$;
create or replace function pg_temp.st(id text default 'word', kind text default 'vocab') returns vle_srs_states language sql as $$
  select * from vle_srs_states where user_id = '00000000-0000-0000-0000-0000000000c1' and kind = $2 and item_id = $1 $$;
create or replace function pg_temp.reset() returns void language sql as $$
  delete from vle_srs_states where user_id = '00000000-0000-0000-0000-0000000000c1';
  delete from vle_srs_events where user_id = '00000000-0000-0000-0000-0000000000c1' $$;

-- first_good: lần đầu đúng → bậc 0, hẹn ngày mai
select pg_temp.ev('1', 0);
select pg_temp.ok((pg_temp.st()).step = 0 and (pg_temp.st()).due_date = '2026-12-21', 'first good → 1 ngày');
-- spacing: 0,1,4,11,25,55 → bậc 0..4, hẹn +30 sau bậc trần
select pg_temp.reset();
select pg_temp.ev('s' || i, d) from (values (0,0),(1,1),(2,4),(3,11),(4,25),(5,55)) v(i,d) order by i;
select pg_temp.ok((pg_temp.st()).step = 4 and (pg_temp.st()).due_date = date '2026-12-20' + 85, 'spacing 1/3/7/14/30, trần 30 ngày');
-- hard / easy
select pg_temp.reset();
select pg_temp.ev('1', 0); select pg_temp.ev('2', 1, 'easy');
select pg_temp.ok((pg_temp.st()).step = 1, 'easy chưa đủ 2 lần đúng → chỉ +1 bậc');
select pg_temp.ev('3', 4, 'easy');
select pg_temp.ok((pg_temp.st()).step = 3, 'easy sau 2 lần đúng → +2 bậc');
select pg_temp.ev('4', 18, 'hard');
select pg_temp.ok((pg_temp.st()).step = 2, 'hard → lùi 1 bậc');
-- early / same day
select pg_temp.reset();
select pg_temp.ev('1', 0); select pg_temp.ev('2', 0, 'easy');
select pg_temp.ok((pg_temp.st()).due_date = '2026-12-21' and (pg_temp.st()).successes = 1, 'cùng ngày không kéo dài lịch');
-- guided
select pg_temp.reset();
select pg_temp.ok(pg_temp.ev('1', 0, indep => false)->'state' = 'null'::jsonb and pg_temp.st() is null, 'lần đầu có gợi ý không tạo lịch');
select pg_temp.ev('2', 0); select pg_temp.ev('3', 1, indep => false);
select pg_temp.ok((pg_temp.st()).step = 0, 'có gợi ý không lên bậc');
-- lapse duplicate / idempotent
select pg_temp.reset();
select pg_temp.ev('1', 0, 'again'); select pg_temp.ev('2', 0, 'again');
select pg_temp.ok((pg_temp.st()).lapses = 1, 'tối đa 1 lần quên mỗi ngày');
select pg_temp.ok((pg_temp.ev('2', 0, 'again')->>'accepted')::boolean = false and (pg_temp.st()).lapses = 1, 'gửi lại event_id cũ không đổi gì');
select pg_temp.ev('3', 1, 'again');
select pg_temp.ok((pg_temp.st()).lapses = 2, 'ngày khác quên → +1');
-- overdue no penalty
select pg_temp.reset();
select pg_temp.ev('1', 0); select pg_temp.ev('2', 20);
select pg_temp.ok((pg_temp.st()).due_date = date '2026-12-20' + 23, 'ôn trễ không phạt, tính từ ngày ôn thật');
-- error resolve / reopen
select pg_temp.reset();
select pg_temp.ok(pg_temp.ev('1', 0, kind => 'error')->'state' = 'null'::jsonb, 'error chưa sai thì không lập lịch');
select pg_temp.ev('2', 0, 'again', 'error'); select pg_temp.ev('3', 1, kind => 'error');
select pg_temp.ok(not (pg_temp.st('word','error')).resolved, 'error 1 lần đúng chưa thuộc');
select pg_temp.ev('4', 4, kind => 'error');
select pg_temp.ok((pg_temp.st('word','error')).resolved, 'error 2 lần đúng khác ngày → thuộc');
select pg_temp.ev('5', 5, 'again', 'error');
select pg_temp.ok(not (pg_temp.st('word','error')).resolved, 'sai lại → mở lại');
-- invalid
select pg_temp.reset(); select pg_temp.ev('1', 0);
select pg_temp.ok(t_err($$select pg_temp.ev('2', -1)$$) ~ 'srs_out_of_order', 'sự kiện lùi ngày bị từ chối');
select pg_temp.ok(t_err($$select vle_srs_apply('00000000-0000-0000-0000-0000000000c1','vocab','word',1,'x','good',true,'client',date '2026-12-21')$$) ~ 'srs_bad_provenance', 'nguồn lạ bị từ chối');
select pg_temp.ok(t_err($$select pg_temp.ev('2', 1, 'bogus')$$) ~ 'srs_bad_rating', 'rating lạ bị từ chối');
select pg_temp.ok(t_err($$select pg_temp.ev('2', 1, 'easy', 'grammar')$$) ~ 'srs_binary_only', 'grammar chỉ again/good');
select pg_temp.ok(t_err($$select pg_temp.ev('2', 1, 'hard', 'error')$$) ~ 'srs_binary_only', 'error chỉ again/good');
select pg_temp.reset();

-- Quyền: trình duyệt không gọi được hàm lõi, không ghi thẳng bảng
set role anon;
select pg_temp.ok(t_err($$select vle_srs_vocab_review('[]')$$) ~ 'permission denied', 'anon không gọi được');
reset role;
set role authenticated; set request.jwt.claim.sub = '00000000-0000-0000-0000-0000000000c1';
select pg_temp.ok(t_err($$select vle_srs_apply('00000000-0000-0000-0000-0000000000c1','vocab','w',1,'x','good',true,'vocab_recall',date '2030-01-01')$$) ~ 'permission denied', 'không gọi thẳng hàm lõi');
select pg_temp.ok(t_err($$insert into vle_srs_states values ('00000000-0000-0000-0000-0000000000c1','vocab','w',1,1,4,'2030-01-01',0,9,null,null,'2026-12-20',false,'x')$$) ~ 'permission denied', 'không ghi thẳng bảng lịch');
select pg_temp.ok(t_err($$select vle_srs_sync_errors('00000000-0000-0000-0000-0000000000c1','R001',1)$$) ~ 'permission denied', 'không gọi đồng bộ sổ lỗi');
-- RPC thẻ từ: ngày do máy chủ tính, gửi lại idempotent
select vle_srs_vocab_review('[{"event_id":"c1-000000001","id":"c-b1-001#w1","version":2,"rating":"good","independent":true}]') as v1 \gset
select pg_temp.ok((:'v1'::jsonb->0->>'accepted')::boolean and (:'v1'::jsonb->0->'state'->>'due_date')::date = vle_srs_today() + 1, 'RPC thẻ từ: hẹn ngày mai theo giờ VN');
select vle_srs_vocab_review('[{"event_id":"c1-000000001","id":"c-b1-001#w1","version":2,"rating":"again","independent":true}]') as v2 \gset
select pg_temp.ok(not (:'v2'::jsonb->0->>'accepted')::boolean and (:'v2'::jsonb->0->'state'->>'lapses')::int = 0, 'RPC: mất mạng gửi lại không tính 2 lần');
select pg_temp.ok(t_err($$select vle_srs_vocab_review('[{"event_id":"c1-000000002","id":"bad id!","version":1,"rating":"good","independent":true}]')$$) ~ 'srs_bad_event', 'RPC: id lạ bị từ chối');
select pg_temp.ok(t_err($$select vle_srs_vocab_review((select jsonb_agg(jsonb_build_object('event_id','c1-x'||lpad(g::text,8,'0'),'id','w','version',1,'rating','good','independent',true)) from generate_series(1,101) g))$$) ~ 'srs_bad_events', 'RPC: tối đa 100 sự kiện / lần');
select pg_temp.ok(jsonb_array_length(vle_srs_my_states('vocab')) = 1, 'đọc được lịch của mình');
-- Người khác không thấy
set request.jwt.claim.sub = '00000000-0000-0000-0000-0000000000c2';
select pg_temp.ok(jsonb_array_length(vle_srs_my_states()) = 0 and (select count(*) from vle_srs_states) = 0 and (select count(*) from vle_srs_events) = 0, 'RLS: c2 không thấy lịch của c1');
select vle_srs_vocab_review('[{"event_id":"c1-000000001","id":"c-b1-001#w1","version":2,"rating":"good","independent":true}]') as v3 \gset
select pg_temp.ok((:'v3'::jsonb->0->>'accepted')::boolean, 'event_id trùng của người khác không chặn nhau');
reset role;

-- Chuyển sổ lỗi cũ (DX-13): một lỗi đã đúng 1 lần, hẹn 2 ngày nữa; chạy lại migration không tạo trùng
insert into vle_attempts (id, user_id, unit_id, unit_version, mode, idempotency_key, status)
values ('00000000-0000-0000-0000-0000000000f1', '00000000-0000-0000-0000-0000000000c2', 'R001', 1, 'practice', 'legacy-c2-0001', 'graded');
insert into vle_error_reviews (user_id, unit_id, unit_version, question_id, error_tag, error_count, last_attempt_id, due_at, mastery, consecutive_correct)
values ('00000000-0000-0000-0000-0000000000c2', 'R001', 1, 'R001-3', 'reading:detail', 3, '00000000-0000-0000-0000-0000000000f1',
        ((vle_srs_today() + 2)::timestamp at time zone 'Asia/Ho_Chi_Minh'), 'reviewing', 1);
\ir ../migrations/20261220000007_vle_srs.sql
\ir ../migrations/20261220000007_vle_srs.sql
select pg_temp.ok((select step = 1 and successes = 1 and lapses = 3 and due_date = vle_srs_today() + 2 and last_scheduled_date = vle_srs_today() - 1
  and not resolved and last_event_id = 'legacy:dx13' from vle_srs_states where user_id = '00000000-0000-0000-0000-0000000000c2' and kind = 'error'),
  'lỗi cũ: bậc 1, giữ số lần sai và ngày hẹn');
select pg_temp.ok((select count(*) from vle_srs_states s where s.kind = 'error') = (select count(distinct (user_id, unit_id, unit_version, question_id)) from vle_error_reviews), 'mỗi lỗi cũ có đúng 1 hàng lịch');
select 'PASS SRS 007 xong';
