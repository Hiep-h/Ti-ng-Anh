-- VSTEP Learning Engine — migration 004 (Claude, 19/12/2026): DX-13 ôn lỗi/lần đầu, DX-15/12 chấm AI một lần + hạn mức, DX-16 pilot.
-- Chạy SAU 003. Additive: thêm bảng/cột/hàm, thay thân 5 hàm cũ (cùng chữ ký). Có bản sao lưu dữ liệu vle_* trước khi đổi.
begin;

-- ---------- Sao lưu nhanh dữ liệu học viên trước khi đổi luật (bảng nhỏ) ----------
create schema if not exists vle_backup;
revoke all on schema vle_backup from public, anon, authenticated;
create table if not exists vle_backup.attempts_20261219 as table public.vle_attempts;
create table if not exists vle_backup.responses_20261219 as table public.vle_responses;
create table if not exists vle_backup.error_reviews_20261219 as table public.vle_error_reviews;
create table if not exists vle_backup.assessments_20261219 as table public.vle_assessments;

-- ---------- DX-16: người được làm thử (pilot) ----------
create table if not exists public.vle_pilot_users (
  user_id uuid primary key references auth.users(id) on delete cascade,
  added_by uuid references auth.users(id) on delete set null,
  created_at timestamptz not null default now()
);
-- ---------- DX-12/15: khoá chấm AI theo bài + nội dung, hạn mức theo ngày ----------
create table if not exists public.vle_ai_claims (
  attempt_id uuid not null,
  user_id uuid not null references auth.users(id) on delete cascade,
  input_hash text not null check (length(input_hash) between 16 and 128),
  rubric_version text not null,
  status text not null default 'pending' check (status in ('pending','done','failed')),
  updated_at timestamptz not null default now(),
  primary key (attempt_id, input_hash, rubric_version),
  foreign key (attempt_id, user_id) references public.vle_attempts(id, user_id) on delete cascade
);
create table if not exists public.vle_ai_usage (
  user_id uuid not null references auth.users(id) on delete cascade,
  day date not null,
  kind text not null check (kind in ('assess','general')),
  n integer not null default 0 check (n >= 0),
  primary key (user_id, day, kind)
);
alter table public.vle_assessments add column if not exists input_hash text;
alter table public.vle_pilot_users enable row level security;
alter table public.vle_ai_claims enable row level security;
alter table public.vle_ai_usage enable row level security;
revoke all on public.vle_pilot_users, public.vle_ai_claims, public.vle_ai_usage from public, anon, authenticated;
grant all on public.vle_pilot_users, public.vle_ai_claims, public.vle_ai_usage to service_role;

create or replace function public.vle_is_pilot() returns boolean
language sql stable security definer set search_path = public as $$
  select exists (select 1 from public.vle_pilot_users where user_id = auth.uid())
$$;

create or replace function public.vle_list_units(p_skill text default null, p_part integer default null,
  p_topic text default null, p_admin boolean default false) returns jsonb
language plpgsql stable security definer set search_path = public as $$
declare u uuid := vle_uid(); adm boolean := coalesce(p_admin, false) and vle_is_admin(); pil boolean := vle_is_pilot(); r jsonb;
begin
  select coalesce(jsonb_agg(x order by x->>'skill', (x->>'part')::int nulls first, x->>'id'), '[]'::jsonb) into r from (
    select jsonb_build_object(
      'id', un.id, 'version', un.version, 'skill', un.skill, 'part', un.part, 'topic', un.topic,
      'status', un.status, 'split', f.split, 'target', un.public_payload->>'target',
      'title', coalesce(un.public_payload->>'title', left(un.public_payload->>'prompt', 90)),
      'n_questions', coalesce(jsonb_array_length(un.public_payload->'questions'), 0),
      'audio_status', un.public_payload->>'audio_status',
      'attempts', (select count(*) from vle_attempts a where a.user_id = u and a.unit_id = un.id and a.status in ('submitted','graded') and a.mode <> 'pilot'),
      'last_score', (select a.estimated_score from vle_attempts a where a.user_id = u and a.unit_id = un.id
                     and a.status in ('submitted','graded') and a.mode <> 'pilot' order by a.submitted_at desc limit 1),
      'in_progress', (select a.id from vle_attempts a where a.user_id = u and a.unit_id = un.id and a.unit_version = un.version
                      and a.status = 'in_progress' order by a.started_at desc limit 1)) x
    from vle_units un join vle_families f on f.family_id = un.family_id
    where (un.status = 'published' or (adm and un.status <> 'retired') or (pil and un.status = 'pilot'))
      and (p_skill is null or un.skill = p_skill) and (p_part is null or un.part = p_part)
      and (p_topic is null or un.topic = p_topic)
      and un.version = (select max(v.version) from vle_units v where v.id = un.id
                        and (v.status = 'published' or (adm and v.status <> 'retired') or (pil and v.status = 'pilot')))
  ) s;
  return r;
end $$;

create or replace function public.vle_start_attempt(p_unit_id text, p_version integer, p_mode text,
  p_idem text, p_retry boolean default false) returns jsonb
language plpgsql volatile security definer set search_path = public as $$
declare u uuid := vle_uid(); a vle_attempts; un vle_units; sp text; adm boolean := vle_is_admin(); pl jsonb;
begin
  if p_idem is null or length(p_idem) not between 8 and 100 then raise exception 'bad_idempotency_key'; end if;
  select * into a from vle_attempts where user_id = u and idempotency_key = p_idem;
  if found then
    select public_payload into pl from vle_units where id = a.unit_id and version = a.unit_version;
    return vle_attempt_json(a.id) || jsonb_build_object('unit', pl, 'resumed', true);
  end if;
  select * into un from vle_units where id = p_unit_id and version = p_version;
  if not found then raise exception 'unit_not_found'; end if;
  select split into sp from vle_families where family_id = un.family_id;
  if not (un.status = 'published' or (adm and un.status in ('draft','reviewed','pilot'))
          or (un.status = 'pilot' and vle_is_pilot())) then
    raise exception 'unit_not_available';
  end if;
  if p_mode is null or p_mode not in ('practice','mock','diagnostic','pilot') then raise exception 'bad_mode'; end if;
  -- bài chưa xuất bản chỉ làm ở chế độ pilot (không vào sổ ôn, không tính tiến độ); bài đã xuất bản không làm ở chế độ pilot
  if un.status <> 'published' and p_mode <> 'pilot' then raise exception 'mode_status_mismatch'; end if;
  if un.status = 'published' and p_mode = 'pilot' then raise exception 'mode_status_mismatch'; end if;
  -- pilot không bị ràng buộc split (để làm thử được cả đề mock/holdout trước khi xuất bản); bài đã xuất bản thì theo split
  if p_mode <> 'pilot' and sp in ('mock','holdout') and p_mode <> 'mock' then raise exception 'mode_split_mismatch'; end if;
  if p_mode <> 'pilot' and sp = 'practice' and p_mode = 'mock' then raise exception 'mode_split_mismatch'; end if;
  if un.skill = 'listening' and coalesce(un.public_payload->>'audio_status', 'missing') <> 'ready' then
    raise exception 'audio_missing';
  end if;
  insert into vle_attempts (user_id, unit_id, unit_version, mode, idempotency_key, is_retry)
  values (u, un.id, un.version, p_mode, p_idem, coalesce(p_retry, false)) returning * into a;
  return vle_attempt_json(a.id) || jsonb_build_object('unit', un.public_payload, 'resumed', false);
end $$;

create or replace function public.vle_submit_attempt(p_id uuid, p_responses jsonb, p_hints integer default 0) returns jsonb
language plpgsql volatile security definer set search_path = public as $$
declare
  u uuid := vle_uid(); a vle_attempts; un vle_units; priv jsonb; r jsonb; qid text; seen text[] := '{}';
  qids text[]; c int; t int; first boolean; hints int := least(greatest(coalesce(p_hints, 0), 0), 100);
  txt text; akey text;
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

    -- Ôn lặp (DX-13), chỉ cho bài practice: sai → ôn lại sau 1 ngày, chuỗi về 0.
    -- Đúng, không gợi ý, ĐÃ đến hạn → chuỗi +1: lần 1 hẹn +3 ngày, lần 2 hẹn +7 ngày, lần 3 → thuộc.
    -- Đúng trước hạn hoặc có gợi ý → không tăng chuỗi, giữ nguyên ngày hẹn.
    if a.mode = 'practice' then
    insert into vle_error_reviews (user_id, unit_id, unit_version, question_id, error_tag, error_count,
                                   last_attempt_id, due_at, mastery, consecutive_correct)
    select u, a.unit_id, a.unit_version, rs.question_id, rs.tags[1], 1, a.id, now() + interval '1 day', 'new', 0
    from vle_responses rs where rs.attempt_id = a.id and not rs.is_correct
    on conflict (user_id, unit_id, unit_version, question_id, error_tag) do update
      set error_count = vle_error_reviews.error_count + 1, last_attempt_id = excluded.last_attempt_id,
          due_at = excluded.due_at, mastery = 'reviewing', consecutive_correct = 0, updated_at = now();
    update vle_error_reviews er set
        consecutive_correct = er.consecutive_correct + 1,
        due_at = now() + case when er.consecutive_correct = 0 then interval '3 days' else interval '7 days' end,
        mastery = case when er.consecutive_correct + 1 >= 3 then 'mastered' else 'reviewing' end,
        last_attempt_id = a.id, updated_at = now()
      from vle_responses rs
      where rs.attempt_id = a.id and rs.is_correct and hints = 0 and er.due_at <= now()
        and er.user_id = u and er.unit_id = a.unit_id
        and er.unit_version = a.unit_version and er.question_id = rs.question_id and er.mastery <> 'mastered';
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

drop function if exists public.vle_save_ai_assessment(uuid,uuid,jsonb,text,boolean);
create or replace function public.vle_save_ai_assessment(p_user uuid, p_attempt uuid, p_result jsonb, p_model text,
  p_has_audio boolean default false, p_input_hash text default null) returns jsonb
language plpgsql volatile security definer set search_path = public as $$
declare
  a vle_attempts; un vle_units; names text[]; nm text; el jsonb; sc numeric; crit jsonb := '[]'; errs jsonb := '[]';
  all_ok boolean := true; total numeric := 0; est numeric; resp text; src text; e jsonb; orig text; cat text;
  cats text[] := array['grammar','vocabulary','word_form','tense','article','preposition','spelling','punctuation',
                       'coherence','task','pronunciation','fluency','other'];
  norm text; fb jsonb; gs text; had_any boolean; had_score boolean;
begin
  select * into a from vle_attempts where id = p_attempt and user_id = p_user for update;
  if not found then raise exception 'attempt_not_found'; end if;
  if a.status not in ('submitted','graded') then raise exception 'not_submitted'; end if;
  if (select count(*) from vle_assessments where attempt_id = a.id) >= 5 then raise exception 'too_many_assessments'; end if;
  had_any := exists (select 1 from vle_assessments where attempt_id = a.id);
  had_score := a.estimated_score is not null;
  select * into un from vle_units where id = a.unit_id and version = a.unit_version;
  if un.skill = 'writing' then names := array['task_fulfillment','organization','vocabulary','grammar'];
  elsif un.skill = 'speaking' then names := array['grammar','vocabulary','pronunciation','fluency','discourse_management'];
  else raise exception 'not_rubric_skill'; end if;
  if p_result is null or jsonb_typeof(p_result) <> 'object' or jsonb_typeof(p_result->'criteria') <> 'array' then
    raise exception 'bad_ai_output';
  end if;
  foreach nm in array names loop
    select x into el from jsonb_array_elements(p_result->'criteria') x where x->>'name' = nm limit 1;
    sc := null;
    if el is not null and jsonb_typeof(el->'score') = 'number' then sc := round(least(greatest((el->>'score')::numeric, 0), 10), 1); end if;
    -- Không có ghi âm thì không chấm phát âm và độ trôi chảy (không suy từ chữ viết)
    if un.skill = 'speaking' and nm in ('pronunciation','fluency') and not coalesce(p_has_audio, false) then sc := null; end if;
    if sc is null then all_ok := false; else total := total + sc; end if;
    crit := crit || jsonb_build_object('name', nm, 'score', sc,
      'evidence', left(coalesce(el->>'evidence', ''), 600), 'comment_vi', left(coalesce(el->>'comment_vi', ''), 600));
  end loop;
  est := case when all_ok then round(total / array_length(names, 1), 2) end;

  -- Lỗi chỉ giữ khi "original" đúng là lời người học (có trong bài viết / bản ghi lời nói)
  select response_text into resp from vle_responses where attempt_id = a.id;
  src := case when un.skill = 'writing' then resp else coalesce(p_result->>'transcript', resp) end;
  norm := lower(regexp_replace(coalesce(src, ''), '\s+', ' ', 'g'));
  for e in select * from jsonb_array_elements(case when jsonb_typeof(p_result->'errors') = 'array' then p_result->'errors' else '[]' end) loop
    exit when jsonb_array_length(errs) >= 30;
    orig := left(trim(coalesce(e->>'original', '')), 400);
    continue when orig = '' or position(lower(regexp_replace(orig, '\s+', ' ', 'g')) in norm) = 0;
    cat := lower(coalesce(e->>'cat', 'other')); if not cat = any(cats) then cat := 'other'; end if;
    errs := errs || jsonb_build_object('original', orig, 'correction', left(coalesce(e->>'correction', ''), 400),
      'explain_vi', left(coalesce(e->>'explain_vi', ''), 600), 'cat', cat);
  end loop;

  fb := jsonb_build_object(
    'strengths_vi', left(coalesce(p_result->>'strengths_vi', ''), 1500), 'errors', errs,
    'next_steps_vi', left(coalesce(p_result->>'next_steps_vi', ''), 1500),
    'limitations_vi', left(coalesce(p_result->>'limitations_vi', ''), 1000),
    'transcript', case when un.skill = 'speaking' then left(coalesce(p_result->>'transcript', ''), 8000) end,
    'model_answer', left(coalesce(p_result->>'model_answer', ''), 6000),
    'uncertainty', left(coalesce(p_result->>'uncertainty', ''), 500), 'has_audio', coalesce(p_has_audio, false));
  gs := case when est is null then 'unassessed' else 'ai_provisional' end;
  insert into vle_assessments (attempt_id, user_id, rubric_version, assessor_kind, model_version, criteria, estimated_score, feedback, input_hash)
  values (a.id, p_user, 'vle-rubric-v1-' || un.skill, 'ai', left(coalesce(p_model, 'unknown'), 100), crit, est, fb, p_input_hash);
  -- Lần chấm lại không có điểm (unassessed) không thay điểm hợp lệ đã có; lịch sử mọi lần chấm vẫn giữ trong vle_assessments
  if est is not null or not had_score then
    update vle_attempts set status = 'graded', grading_status = gs, estimated_score = est, scoring_version = 'rubric-v1' where id = a.id;
  end if;
  if p_input_hash is not null then
    update vle_ai_claims set status = 'done', updated_at = now() where attempt_id = a.id and input_hash = p_input_hash and rubric_version = 'vle-rubric-v1-' || un.skill;
  end if;
  -- Chấm lại cùng bài không cộng lỗi lần nữa; chỉ bài practice mới vào sổ ôn (pilot/mock/diagnostic thì không)
  if had_any or a.mode <> 'practice' then return vle_attempt_json(a.id) || jsonb_build_object('criteria', crit, 'feedback', fb, 'rescored', had_any); end if;
  -- Gom lỗi tự luận theo nhóm để ôn
  insert into vle_error_reviews (user_id, unit_id, unit_version, question_id, error_tag, error_count, last_attempt_id, due_at, mastery)
  select p_user, a.unit_id, a.unit_version, un.id, un.skill || ':' || c2, count(*), a.id, now() + interval '1 day', 'new'
  from (select x->>'cat' as c2 from jsonb_array_elements(errs) x) z group by c2
  on conflict (user_id, unit_id, unit_version, question_id, error_tag) do update
    set error_count = vle_error_reviews.error_count + excluded.error_count, last_attempt_id = excluded.last_attempt_id,
        due_at = excluded.due_at, mastery = 'reviewing', consecutive_correct = 0, updated_at = now();
  return vle_attempt_json(a.id) || jsonb_build_object('criteria', crit, 'feedback', fb, 'rescored', false);
end $$;

create or replace function public.vle_progress() returns jsonb
language plpgsql stable security definer set search_path = public as $$
declare u uuid := vle_uid(); res jsonb;
begin
  with att as (
    select a.*, un.skill, un.topic, un.part, un.family_id,
           coalesce(un.public_payload->>'title', left(un.public_payload->>'prompt', 90)) as title
    from vle_attempts a join vle_units un on un.id = a.unit_id and un.version = a.unit_version
    where a.user_id = u and a.status in ('submitted','graded') and a.mode in ('practice','diagnostic')),
  mcq as (
    select att.skill, att.topic, rs.tags[1] as tag, rs.is_correct, att.first_unassisted
    from vle_responses rs join att on att.id = rs.attempt_id where att.skill in ('reading','listening'))
  select jsonb_build_object(
    'profile', (select to_jsonb(p) - 'user_id' from vle_learner_profiles p where p.user_id = u),
    'skills', (select coalesce(jsonb_object_agg(s.skill, s.j), '{}') from (
        select skill, jsonb_build_object(
          'n', count(*), 'n_first', count(*) filter (where first_unassisted),
          'last_score', (array_agg(estimated_score order by submitted_at desc) filter (where estimated_score is not null))[1],
          'series', (select coalesce(jsonb_agg(jsonb_build_object('at', z.submitted_at, 'score', z.estimated_score,
                       'first', z.first_unassisted) order by z.submitted_at), '[]')
                     from (select * from att a2 where a2.skill = att.skill and a2.estimated_score is not null
                           order by a2.submitted_at desc limit 12) z),
          'enough', case when skill in ('reading','listening')
                         then (select count(*) from mcq where mcq.skill = att.skill and mcq.first_unassisted) >= 5
                         else count(*) filter (where first_unassisted and estimated_score is not null) >= 2 end) j
        from att group by skill) s),
    'by_qtype', (select coalesce(jsonb_agg(jsonb_build_object('tag', tag, 'correct', c, 'total', t, 'enough', t >= 5) order by c::numeric / t), '[]')
                 from (select tag, count(*) filter (where is_correct) c, count(*) t from mcq where first_unassisted group by tag) q),
    'by_topic', (select coalesce(jsonb_agg(jsonb_build_object('skill', skill, 'topic', topic, 'correct', c, 'total', t, 'enough', t >= 5) order by c::numeric / t), '[]')
                 from (select skill, topic, count(*) filter (where is_correct) c, count(*) t from mcq where first_unassisted group by skill, topic) q),
    'retry', (select jsonb_build_object('correct', count(*) filter (where is_correct), 'total', count(*)) from mcq where not first_unassisted),
    'error_tags', (select coalesce(jsonb_agg(jsonb_build_object('tag', error_tag, 'count', n, 'due', d) order by n desc), '[]')
                   from (select error_tag, sum(error_count) n, count(*) filter (where due_at <= now() and mastery <> 'mastered') d
                         from vle_error_reviews where user_id = u group by error_tag) e),
    'due_count', (select count(*) from vle_error_reviews where user_id = u and due_at <= now() and mastery <> 'mastered'),
    'history', (select coalesce(jsonb_agg(jsonb_build_object('attempt_id', id, 'unit_id', unit_id, 'unit_version', unit_version,
                  'title', title, 'skill', skill, 'mode', mode, 'status', status, 'grading_status', grading_status,
                  'raw_correct', raw_correct, 'raw_total', raw_total, 'estimated_score', estimated_score,
                  'submitted_at', submitted_at, 'first_unassisted', first_unassisted, 'is_retry', is_retry) order by submitted_at desc), '[]')
                from (select * from att order by submitted_at desc limit 40) h),
    'recommend', (select coalesce(jsonb_agg(jsonb_build_object('id', id, 'version', version, 'skill', skill, 'topic', topic,
                    'title', title, 'reason', reason) order by rk), '[]') from (
        select un.id, un.version, un.skill, un.topic,
               coalesce(un.public_payload->>'title', left(un.public_payload->>'prompt', 90)) title,
               case when w.topic is not null then 'Chủ đề bạn còn yếu' else 'Bài khác chủ đề để tránh nhớ đáp án' end reason,
               row_number() over (order by (w.topic is null), random()) rk
        from vle_units un join vle_families f on f.family_id = un.family_id
        left join (select skill, topic from mcq where first_unassisted group by skill, topic
                   having count(*) >= 5 and avg(case when is_correct then 1 else 0 end) < 0.7) w
               on w.skill = un.skill and w.topic = un.topic
        where un.status = 'published' and f.split = 'practice'
          and not (un.skill = 'listening' and coalesce(un.public_payload->>'audio_status', 'missing') <> 'ready')
          and not exists (select 1 from att where att.family_id = un.family_id)
        limit 5) r)
  ) into res from (select 1) one;
  return res;
end $$;


-- ---------- DX-15/12: Edge Function xin quyền chấm trước khi gọi Gemini ----------
-- Trả: cached (đã chấm đúng nội dung này), busy (đang chấm, < 3 phút), quota (hết lượt ngày), go (được gọi Gemini)
create or replace function public.vle_ai_claim(p_user uuid, p_attempt uuid, p_hash text, p_rubric text, p_cap integer default 20) returns jsonb
language plpgsql volatile security definer set search_path = public as $$
declare a vle_attempts; c vle_ai_claims; used int; asm jsonb;
begin
  select * into a from vle_attempts where id = p_attempt and user_id = p_user for update;
  if not found then return jsonb_build_object('action', 'notfound'); end if;
  -- Chỉ dùng lại kết quả cùng nội dung + cùng rubric và đã chấm đủ. Lần "chưa đủ dữ liệu" do AI thiếu tiêu chí thì cho chấm lại;
  -- riêng bài Nói không ghi âm (phát âm/trôi chảy null theo thiết kế, các tiêu chí khác đủ) thì dùng lại.
  select to_jsonb(s) into asm from vle_assessments s where s.attempt_id = a.id and s.input_hash = p_hash and s.rubric_version = p_rubric
    and (s.estimated_score is not null or (coalesce((s.feedback->>'has_audio')::boolean, false) = false
         and not exists (select 1 from jsonb_array_elements(s.criteria) cr where cr->>'name' not in ('pronunciation','fluency') and cr->'score' = 'null'::jsonb)
         and exists (select 1 from jsonb_array_elements(s.criteria) cr where cr->>'name' = 'pronunciation')))
    order by created_at desc limit 1;
  if asm is not null then return jsonb_build_object('action', 'cached'); end if;
  select * into c from vle_ai_claims where attempt_id = a.id and input_hash = p_hash and rubric_version = p_rubric;
  if found and c.status = 'pending' and c.updated_at > now() - interval '3 minutes' then return jsonb_build_object('action', 'busy'); end if;
  select coalesce(n, 0) into used from vle_ai_usage where user_id = p_user and day = (now() at time zone 'Asia/Ho_Chi_Minh')::date and kind = 'assess';
  if coalesce(used, 0) >= p_cap then return jsonb_build_object('action', 'quota', 'used', used); end if;
  insert into vle_ai_claims (attempt_id, user_id, input_hash, rubric_version, status) values (a.id, p_user, p_hash, p_rubric, 'pending')
  on conflict (attempt_id, input_hash, rubric_version) do update set status = 'pending', updated_at = now();
  insert into vle_ai_usage (user_id, day, kind, n) values (p_user, (now() at time zone 'Asia/Ho_Chi_Minh')::date, 'assess', 1)
  on conflict (user_id, day, kind) do update set n = vle_ai_usage.n + 1;
  return jsonb_build_object('action', 'go', 'used', coalesce(used, 0) + 1);
end $$;
drop function if exists public.vle_ai_release(uuid,uuid,text);
create or replace function public.vle_ai_release(p_user uuid, p_attempt uuid, p_hash text, p_rubric text) returns void
language sql volatile security definer set search_path = public as $$
  update vle_ai_claims set status = 'failed', updated_at = now()
  where attempt_id = p_attempt and user_id = p_user and input_hash = p_hash and rubric_version = p_rubric and status = 'pending'
$$;
-- Hạn mức cho các yêu cầu AI chung (soạn đề, chấm kiểu cũ) dùng key của web
create or replace function public.vle_ai_quota(p_user uuid, p_kind text, p_cap integer) returns jsonb
language plpgsql volatile security definer set search_path = public as $$
declare used int;
begin
  insert into vle_ai_usage (user_id, day, kind, n) values (p_user, (now() at time zone 'Asia/Ho_Chi_Minh')::date, p_kind, 1)
  on conflict (user_id, day, kind) do update set n = vle_ai_usage.n + 1 where vle_ai_usage.n < p_cap
  returning n into used;
  if used is null then return jsonb_build_object('ok', false); end if;
  return jsonb_build_object('ok', true, 'used', used);
end $$;

-- ---------- DX-16: quản trị danh sách người thử ----------
create or replace function public.vle_admin_pilot(p_email text, p_on boolean) returns jsonb
language plpgsql volatile security definer set search_path = public, auth as $$
declare uid uuid;
begin
  if not vle_is_admin() then raise exception 'admin_only'; end if;
  select id into uid from auth.users where lower(email) = lower(trim(p_email));
  if uid is null then raise exception 'user_not_found'; end if;
  if p_on then insert into vle_pilot_users (user_id, added_by) values (uid, auth.uid()) on conflict do nothing;
  else delete from vle_pilot_users where user_id = uid; end if;
  return jsonb_build_object('email', lower(trim(p_email)), 'pilot', p_on);
end $$;
create or replace function public.vle_admin_pilot_list() returns jsonb
language plpgsql stable security definer set search_path = public, auth as $$
declare r jsonb;
begin
  if not vle_is_admin() then raise exception 'admin_only'; end if;
  select coalesce(jsonb_agg(u.email order by u.email), '[]') into r from vle_pilot_users p join auth.users u on u.id = p.user_id;
  return r;
end $$;

-- ---------- Quyền ----------
revoke execute on function public.vle_is_pilot(), public.vle_ai_claim(uuid,uuid,text,text,integer), public.vle_ai_release(uuid,uuid,text,text),
  public.vle_ai_quota(uuid,text,integer), public.vle_admin_pilot(text,boolean), public.vle_admin_pilot_list(),
  public.vle_save_ai_assessment(uuid,uuid,jsonb,text,boolean,text), public.vle_list_units(text,integer,text,boolean),
  public.vle_start_attempt(text,integer,text,text,boolean), public.vle_submit_attempt(uuid,jsonb,integer), public.vle_progress()
  from public, anon, authenticated;
grant execute on function public.vle_is_pilot(), public.vle_admin_pilot(text,boolean), public.vle_admin_pilot_list(),
  public.vle_list_units(text,integer,text,boolean), public.vle_start_attempt(text,integer,text,text,boolean),
  public.vle_submit_attempt(uuid,jsonb,integer), public.vle_progress() to authenticated;
grant execute on function public.vle_ai_claim(uuid,uuid,text,text,integer), public.vle_ai_release(uuid,uuid,text,text),
  public.vle_ai_quota(uuid,text,integer), public.vle_save_ai_assessment(uuid,uuid,jsonb,text,boolean,text) to service_role;

commit;
