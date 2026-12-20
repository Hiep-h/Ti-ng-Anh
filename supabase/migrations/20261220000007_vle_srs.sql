-- Lô 23 — Lịch ôn SRS (policy v1, Đốm: content-src/vstep/srs trên work/content-dom)
-- Một hàng lịch cho mỗi user + kind (vocab/grammar/error) + id + version đúng.
-- Sổ sự kiện (ledger) unique theo user + event_id: gửi lại qua mạng không tính hai lần.
-- Ngày do máy chủ tính theo giờ Asia/Ho_Chi_Minh; không tin ngày, đáp án, version từ trình duyệt.
-- Không gọi AI, không lưu đáp án/transcript/audio.

create table if not exists public.vle_srs_states (
  user_id uuid not null references auth.users(id) on delete cascade,
  kind text not null check (kind in ('vocab','grammar','error')),
  item_id text not null check (length(item_id) between 1 and 200),
  item_version integer not null check (item_version >= 1),
  policy_version integer not null default 1 check (policy_version = 1),
  step integer not null check (step between 0 and 4),
  due_date date not null,
  lapses integer not null default 0 check (lapses >= 0),
  successes integer not null default 0 check (successes >= 0),
  last_scheduled_date date,
  last_lapse_date date,
  last_date date not null,
  resolved boolean not null default false,
  last_event_id text not null,
  updated_at timestamptz not null default now(),
  primary key (user_id, kind, item_id, item_version)
);
create index if not exists vle_srs_due_idx on public.vle_srs_states(user_id, due_date) where not resolved;

create table if not exists public.vle_srs_events (
  user_id uuid not null references auth.users(id) on delete cascade,
  event_id text not null check (length(event_id) between 1 and 200),
  kind text not null check (kind in ('vocab','grammar','error')),
  item_id text not null,
  item_version integer not null,
  local_date date not null,
  rating text not null check (rating in ('again','hard','good','easy')),
  source text not null check (source in ('vocab_recall','grammar_scored','error_scored')),
  independent boolean not null,
  created_at timestamptz not null default now(),
  primary key (user_id, event_id)
);

alter table public.vle_srs_states enable row level security;
alter table public.vle_srs_events enable row level security;
revoke all on public.vle_srs_states, public.vle_srs_events from anon, authenticated;
grant select on public.vle_srs_states, public.vle_srs_events to authenticated;
grant all on public.vle_srs_states, public.vle_srs_events to service_role;
drop policy if exists vle_srs_states_owner_read on public.vle_srs_states;
create policy vle_srs_states_owner_read on public.vle_srs_states for select to authenticated using (auth.uid() = user_id);
drop policy if exists vle_srs_events_owner_read on public.vle_srs_events;
create policy vle_srs_events_owner_read on public.vle_srs_events for select to authenticated using (auth.uid() = user_id);

-- Ngày học hôm nay theo giờ Việt Nam (máy chủ quyết định)
create or replace function public.vle_srs_today() returns date
language sql stable set search_path = public as $$ select (now() at time zone 'Asia/Ho_Chi_Minh')::date $$;

-- next_review của tools/vstep_strategy.py: khoảng 1/3/7/14/30 ngày
create or replace function public.vle_srs_next_step(p_prior integer, p_rating text, p_successes integer) returns integer
language sql immutable as $$
  select case when p_prior is null or p_rating = 'again' then 0
              when p_rating = 'hard' then greatest(0, p_prior - 1)
              else least(4, p_prior + case when p_rating = 'easy' and p_successes >= 2 then 2 else 1 end) end $$;
create or replace function public.vle_srs_interval(p_step integer) returns integer
language sql immutable as $$ select (array[1,3,7,14,30])[p_step + 1] $$;

create or replace function public.vle_srs_state_json(s public.vle_srs_states) returns jsonb
language sql stable as $$
  select jsonb_build_object('kind', s.kind, 'id', s.item_id, 'version', s.item_version, 'policy_version', s.policy_version,
    'step', s.step, 'due_date', s.due_date, 'lapses', s.lapses, 'successes', s.successes,
    'last_scheduled_date', s.last_scheduled_date, 'last_lapse_date', s.last_lapse_date, 'last_date', s.last_date,
    'resolved', s.resolved, 'last_event_id', s.last_event_id) $$;

-- transition() của tools/vstep_srs.py. Chỉ gọi từ hàm máy chủ (không cấp cho trình duyệt).
-- Ghi ledger + cập nhật lịch trong cùng transaction; khoá theo mục để hai lần nộp song song không chen nhau.
create or replace function public.vle_srs_apply(p_user uuid, p_kind text, p_id text, p_version integer, p_event_id text,
  p_rating text, p_independent boolean, p_source text, p_day date) returns jsonb
language plpgsql volatile security definer set search_path = public as $$
declare s vle_srs_states; found_state boolean; n int;
  v_step int; v_due date; v_lapses int; v_succ int; v_sched date; v_lapse date; v_res boolean;
  same boolean; early boolean;
begin
  if p_user is null or p_day is null then raise exception 'srs_bad_context'; end if;
  if p_kind not in ('vocab','grammar','error') or p_id is null or length(p_id) not between 1 and 200
     or p_version is null or p_version < 1 then raise exception 'srs_bad_item'; end if;
  if p_source is distinct from (case p_kind when 'vocab' then 'vocab_recall' when 'grammar' then 'grammar_scored' else 'error_scored' end)
     or p_event_id is null or length(p_event_id) not between 1 and 200 then raise exception 'srs_bad_provenance'; end if;
  if p_rating not in ('again','hard','good','easy') or p_independent is null then raise exception 'srs_bad_rating'; end if;
  if p_kind in ('error','grammar') and p_rating not in ('again','good') then raise exception 'srs_binary_only'; end if;

  perform pg_advisory_xact_lock(hashtextextended(p_user::text || '|' || p_kind || '|' || p_id || '|' || p_version, 23));
  select * into s from vle_srs_states where user_id = p_user and kind = p_kind and item_id = p_id and item_version = p_version for update;
  found_state := found;
  insert into vle_srs_events (user_id, event_id, kind, item_id, item_version, local_date, rating, source, independent)
  values (p_user, p_event_id, p_kind, p_id, p_version, p_day, p_rating, p_source, p_independent)
  on conflict (user_id, event_id) do nothing;
  get diagnostics n = row_count;
  if n = 0 then  -- gửi lại: không đổi gì
    return jsonb_build_object('accepted', false, 'state', case when found_state then vle_srs_state_json(s) end);
  end if;
  if found_state and p_day < s.last_date then raise exception 'srs_out_of_order'; end if;
  if not found_state and p_kind = 'error' and p_rating <> 'again' then
    return jsonb_build_object('accepted', true, 'state', null);
  end if;

  v_step := s.step; v_due := s.due_date; v_lapses := coalesce(s.lapses, 0); v_succ := coalesce(s.successes, 0);
  v_sched := s.last_scheduled_date; v_lapse := s.last_lapse_date; v_res := coalesce(s.resolved, false);
  same := v_sched is not distinct from p_day;
  early := v_due is not null and p_day < v_due;
  if p_rating = 'again' then
    if v_lapse is distinct from p_day then v_lapses := v_lapses + 1; v_lapse := p_day; end if;  -- tối đa 1 lần quên/ngày
    v_step := 0; v_due := p_day + 1; v_succ := 0; v_res := false; v_sched := p_day;
  elsif p_independent and not same and not early and not v_res then
    v_step := vle_srs_next_step(v_step, p_rating, v_succ);
    v_due := p_day + vle_srs_interval(v_step); v_sched := p_day;
    v_succ := case when p_rating in ('good','easy') then v_succ + 1 else 0 end;
    if p_kind = 'error' and v_succ >= 2 and v_step >= 2 then v_res := true; end if;
  end if;
  if v_step is null then  -- lần đầu có gợi ý: chưa tạo lịch
    return jsonb_build_object('accepted', true, 'state', null);
  end if;

  insert into vle_srs_states as t (user_id, kind, item_id, item_version, policy_version, step, due_date, lapses, successes,
    last_scheduled_date, last_lapse_date, last_date, resolved, last_event_id, updated_at)
  values (p_user, p_kind, p_id, p_version, 1, v_step, v_due, v_lapses, v_succ, v_sched, v_lapse, p_day, v_res, p_event_id, now())
  on conflict (user_id, kind, item_id, item_version) do update set step = excluded.step, due_date = excluded.due_date,
    lapses = excluded.lapses, successes = excluded.successes, last_scheduled_date = excluded.last_scheduled_date,
    last_lapse_date = excluded.last_lapse_date, last_date = excluded.last_date, resolved = excluded.resolved,
    last_event_id = excluded.last_event_id, updated_at = now()
  returning * into s;
  return jsonb_build_object('accepted', true, 'state', vle_srs_state_json(s));
end $$;

-- Sổ lỗi cũ (vle_error_reviews) là phép chiếu của lịch error: giữ nguyên các màn Ôn lỗi, Tiến độ đang dùng.
create or replace function public.vle_srs_sync_errors(p_user uuid, p_unit text, p_version integer) returns void
language sql volatile security definer set search_path = public as $$
  update vle_error_reviews er set
    due_at = (st.due_date::timestamp at time zone 'Asia/Ho_Chi_Minh'),
    mastery = case when st.resolved then 'mastered' when st.successes > 0 or st.lapses > 1 then 'reviewing' else 'new' end,
    consecutive_correct = st.successes, updated_at = now()
  from vle_srs_states st
  where er.user_id = p_user and er.unit_id = p_unit and er.unit_version = p_version
    and st.user_id = p_user and st.kind = 'error' and st.item_id = er.unit_id || '#' || er.question_id
    and st.item_version = er.unit_version $$;

-- Chuyển một lần sổ lỗi DX-13 sang lịch SRS (migrate_l22_error). Chạy lại không tạo trùng.
insert into public.vle_srs_states (user_id, kind, item_id, item_version, policy_version, step, due_date, lapses, successes,
  last_scheduled_date, last_lapse_date, last_date, resolved, last_event_id)
select x.user_id, 'error', x.unit_id || '#' || x.question_id, x.unit_version, 1, x.step, x.due, x.error_count, x.succ,
       x.due - (array[1,3,7,14,30])[x.step + 1],
       case when x.step = 0 and x.succ = 0 then x.due - 1 end,
       greatest(x.due - (array[1,3,7,14,30])[x.step + 1], (x.updated_at at time zone 'Asia/Ho_Chi_Minh')::date),
       x.mastery = 'mastered', 'legacy:dx13'
from (select distinct on (er.user_id, er.unit_id, er.unit_version, er.question_id) er.*,
        (er.due_at at time zone 'Asia/Ho_Chi_Minh')::date as due,
        case when er.mastery = 'mastered' then 2 else least(er.consecutive_correct, 2) end as step,
        er.consecutive_correct as succ
      from public.vle_error_reviews er order by er.user_id, er.unit_id, er.unit_version, er.question_id, er.updated_at desc) x
on conflict do nothing;

-- Thẻ từ: trình duyệt gửi đánh giá tự nhớ (vocab_recall) sau khi đã lật thẻ; ngày do máy chủ tính.
-- p_events: [{event_id, id, version, rating, independent}], tối đa 100 / lần, xử lý theo thứ tự gửi.
create or replace function public.vle_srs_vocab_review(p_events jsonb) returns jsonb
language plpgsql volatile security definer set search_path = public as $$
declare u uuid := vle_uid(); e jsonb; out jsonb := '[]'; r jsonb; d date := vle_srs_today();
begin
  if p_events is null or jsonb_typeof(p_events) <> 'array' or jsonb_array_length(p_events) > 100 then raise exception 'srs_bad_events'; end if;
  for e in select * from jsonb_array_elements(p_events) loop
    if jsonb_typeof(e) <> 'object' or jsonb_typeof(e->'version') <> 'number' or jsonb_typeof(e->'independent') <> 'boolean'
       or coalesce(e->>'id', '') !~ '^[A-Za-z0-9:_.#-]{1,200}$' or coalesce(e->>'event_id', '') !~ '^[A-Za-z0-9:_.-]{8,200}$' then
      raise exception 'srs_bad_event';
    end if;
    r := vle_srs_apply(u, 'vocab', e->>'id', (e->>'version')::int, 'v:' || (e->>'event_id'), e->>'rating',
                       (e->>'independent')::boolean, 'vocab_recall', d);
    out := out || jsonb_build_array(jsonb_build_object('event_id', e->>'event_id') || r);
  end loop;
  return out;
end $$;

-- Lịch của chính mình (để máy khác đồng bộ)
create or replace function public.vle_srs_my_states(p_kind text default null) returns jsonb
language sql stable security definer set search_path = public as $$
  select coalesce(jsonb_agg(vle_srs_state_json(s) order by s.due_date, s.item_id), '[]')
  from vle_srs_states s where s.user_id = vle_uid() and (p_kind is null or s.kind = p_kind) $$;

-- Nộp bài: như migration 004, thay khối ôn lặp DX-13 bằng lịch SRS
create or replace function public.vle_submit_attempt(p_id uuid, p_responses jsonb, p_hints integer default 0) returns jsonb
language plpgsql volatile security definer set search_path = public as $$
declare
  u uuid := vle_uid(); a vle_attempts; un vle_units; priv jsonb; r jsonb; qid text; seen text[] := '{}';
  qids text[]; c int; t int; first boolean; hints int := least(greatest(coalesce(p_hints, 0), 0), 100);
  txt text; akey text; rr record;
begin
  select * into a from vle_attempts where id = p_id and user_id = u for update;
  if not found then raise exception 'attempt_not_found'; end if;
  if a.status <> 'in_progress' then
    return vle_attempt_json(a.id) || jsonb_build_object('replayed', true);  -- gửi lại: trả kết quả cũ, không chấm lại
  end if;
  select * into un from vle_units where id = a.unit_id and version = a.unit_version;
  select private_payload into priv from vle_unit_private where unit_id = a.unit_id and unit_version = a.unit_version;
  if p_responses is null or jsonb_typeof(p_responses) <> 'array' or jsonb_array_length(p_responses) > 200 then
    raise exception 'bad_responses';
  end if;
  select coalesce(array_agg(q->>'id'), '{}') into qids from jsonb_array_elements(coalesce(priv->'questions', '[]')) q;

  for r in select * from jsonb_array_elements(p_responses) loop
    if jsonb_typeof(r) <> 'object' then raise exception 'bad_response'; end if;
    qid := r->>'question_id';
    if qid is null then raise exception 'bad_question'; end if;
    if qid = any(seen) then raise exception 'duplicate_question'; end if;
    seen := seen || qid;
    if r ? 'elapsed_ms' and r->'elapsed_ms' <> 'null'::jsonb and (jsonb_typeof(r->'elapsed_ms') <> 'number'
       or (r->>'elapsed_ms')::numeric < 0 or (r->>'elapsed_ms')::numeric > 86400000) then
      raise exception 'bad_elapsed';
    end if;
    if un.skill in ('reading','listening') then
      if not qid = any(qids) then raise exception 'unknown_question'; end if;
      if r ? 'selected_index' and r->'selected_index' <> 'null'::jsonb then
        if jsonb_typeof(r->'selected_index') <> 'number' or (r->>'selected_index')::numeric not in (0,1,2,3) then
          raise exception 'bad_option';
        end if;
      end if;
    else
      if qid <> un.id then raise exception 'unknown_question'; end if;
      if r ? 'response_text' and r->'response_text' <> 'null'::jsonb and jsonb_typeof(r->'response_text') <> 'string' then
        raise exception 'bad_text';
      end if;
      txt := r->>'response_text';
      if txt is not null and length(txt) > 20000 then raise exception 'text_too_long'; end if;
      akey := nullif(r->>'audio_object_key', '');
      if akey is not null and (un.skill <> 'speaking' or akey !~ ('^' || u::text || '/[A-Za-z0-9_-]{8,80}\.wav$')) then
        raise exception 'bad_audio_key';
      end if;
    end if;
  end loop;

  -- Khoá theo người dùng + family để hai bài cùng family nộp đồng thời không cùng được tính "lần đầu"
  perform pg_advisory_xact_lock(hashtextextended(u::text || '|' || un.family_id, 0));
  -- Lần đầu không trợ giúp: chưa từng nộp bài nào cùng family, không làm lại, không gợi ý, chế độ practice/diagnostic (xác định ở server)
  first := not a.is_retry and hints = 0 and a.mode in ('practice','diagnostic') and not exists (
    select 1 from vle_attempts b join vle_units ub on ub.id = b.unit_id and ub.version = b.unit_version
    where b.user_id = u and b.id <> a.id and b.status in ('submitted','graded') and ub.family_id = un.family_id);

  if un.skill in ('reading','listening') then
    insert into vle_responses (attempt_id, user_id, question_id, selected_index, elapsed_ms, is_correct, tags)
    select a.id, u, q->>'id', x.sel, x.el,
           coalesce(x.sel = (q->>'answer')::int, false), array[un.skill || ':' || (q->>'qtype')]
    from jsonb_array_elements(priv->'questions') q
    left join (select e->>'question_id' as qid, (e->>'selected_index')::int as sel,
                      round((e->>'elapsed_ms')::numeric)::bigint as el
               from jsonb_array_elements(p_responses) e) x on x.qid = q->>'id';
    select count(*) filter (where is_correct), count(*) into c, t from vle_responses where attempt_id = a.id;

    -- Ôn lặp theo SRS lô 23 (policy v1, thay DX-13), chỉ cho bài practice.
    -- Mỗi câu là một sự kiện error_scored có event_id ổn định (gửi lại không tính 2 lần).
    -- Sai → again (hẹn 1 ngày). Đúng, không gợi ý → good: chỉ giãn lịch khi đã đến hạn và khác ngày lần trước.
    -- 2 lần đúng độc lập khác ngày và đã lên bậc ≥ 2 → đã thuộc; sai lại thì mở lại.
    if a.mode = 'practice' then
      -- Sổ lỗi giữ số lần sai như cũ; ngày hẹn và trạng thái lấy từ lịch SRS bên dưới.
      insert into vle_error_reviews (user_id, unit_id, unit_version, question_id, error_tag, error_count,
                                     last_attempt_id, due_at, mastery, consecutive_correct)
      select u, a.unit_id, a.unit_version, rs.question_id, rs.tags[1], 1, a.id, now() + interval '1 day', 'new', 0
      from vle_responses rs where rs.attempt_id = a.id and not rs.is_correct
      on conflict (user_id, unit_id, unit_version, question_id, error_tag) do update
        set error_count = vle_error_reviews.error_count + 1, last_attempt_id = excluded.last_attempt_id,
            updated_at = now();
      for rr in select rs.question_id, rs.is_correct from vle_responses rs where rs.attempt_id = a.id order by rs.question_id loop
        perform vle_srs_apply(u, 'error', a.unit_id || '#' || rr.question_id, a.unit_version,
          'att:' || a.id::text || ':' || rr.question_id, case when rr.is_correct then 'good' else 'again' end,
          hints = 0, 'error_scored', vle_srs_today());
      end loop;
      perform vle_srs_sync_errors(u, a.unit_id, a.unit_version);
    end if;

    update vle_attempts set status = 'graded', submitted_at = now(),
      duration_ms = greatest(0, round(extract(epoch from now() - started_at) * 1000))::bigint,
      hints_used = hints, first_unassisted = first, raw_correct = c, raw_total = t,
      estimated_score = round(10.0 * c / t, 2), scoring_version = 'mcq-v1', grading_status = 'auto'
    where id = a.id;
  else
    select e->>'response_text', nullif(e->>'audio_object_key', '') into txt, akey
      from jsonb_array_elements(p_responses) e where e->>'question_id' = un.id;
    if coalesce(length(trim(txt)), 0) = 0 and akey is null and un.skill = 'writing' then raise exception 'empty_response'; end if;
    insert into vle_responses (attempt_id, user_id, question_id, response_text, audio_object_key, tags)
    values (a.id, u, un.id, txt, akey, array[un.skill || ':task' || coalesce(un.part::text, '')]);
    update vle_attempts set status = 'submitted', submitted_at = now(),
      duration_ms = greatest(0, round(extract(epoch from now() - started_at) * 1000))::bigint,
      hints_used = hints, first_unassisted = first, grading_status = 'pending'
    where id = a.id;
  end if;
  return vle_attempt_json(a.id) || jsonb_build_object('replayed', false);
end $$;
create or replace function public.vle_delete_my_data() returns jsonb
language plpgsql volatile security definer set search_path = public as $$
declare u uuid := vle_uid(); n int;
begin
  delete from vle_srs_events where user_id = u;
  delete from vle_srs_states where user_id = u;
  delete from vle_error_reviews where user_id = u;
  delete from vle_assessments where user_id = u;
  delete from vle_attempts where user_id = u;            -- responses xoá theo cascade
  get diagnostics n = row_count;
  delete from vle_learner_profiles where user_id = u;
  return jsonb_build_object('deleted_attempts', n);
end $$;

revoke execute on function public.vle_srs_apply(uuid,text,text,integer,text,text,boolean,text,date),
  public.vle_srs_sync_errors(uuid,text,integer), public.vle_srs_vocab_review(jsonb), public.vle_srs_my_states(text),
  public.vle_srs_today(), public.vle_srs_next_step(integer,text,integer), public.vle_srs_interval(integer),
  public.vle_srs_state_json(public.vle_srs_states), public.vle_submit_attempt(uuid,jsonb,integer), public.vle_delete_my_data()
  from public, anon, authenticated;
grant execute on function public.vle_srs_vocab_review(jsonb), public.vle_srs_my_states(text), public.vle_srs_today(),
  public.vle_submit_attempt(uuid,jsonb,integer), public.vle_delete_my_data() to authenticated;
