-- VSTEP Learning Engine — migration 003: backend cho web một file (Supabase RPC thay cho /api/vle/*).
-- Chạy SAU 001_vle_schema.sql. Additive: không xoá, không đổi bảng cũ của web (docs, groups, shared...).
-- Mọi hàm security definer tự xác định người dùng bằng auth.uid(); không nhận user_id, điểm, đúng/sai từ trình duyệt.
begin;

-- ---------- Bảng bổ sung ----------
create table if not exists public.vle_admins (
  user_id uuid primary key references auth.users(id) on delete cascade,
  created_at timestamptz not null default now()
);
create table if not exists public.vle_unit_reviews (
  id bigint generated always as identity primary key,
  unit_id text not null,
  unit_version integer not null,
  from_status text not null,
  to_status text not null,
  reviewer uuid references auth.users(id) on delete set null,
  note text check (note is null or length(note) <= 2000),
  created_at timestamptz not null default now(),
  foreign key (unit_id, unit_version) references public.vle_units(id, version)
);
alter table public.vle_error_reviews add column if not exists consecutive_correct integer not null default 0 check (consecutive_correct >= 0);
alter table public.vle_attempts add column if not exists is_retry boolean not null default false;

alter table public.vle_admins enable row level security;
alter table public.vle_unit_reviews enable row level security;
revoke all on public.vle_admins, public.vle_unit_reviews from public, anon, authenticated;
grant all on public.vle_admins, public.vle_unit_reviews to service_role;

-- ---------- Hàm nền ----------
create or replace function public.vle_uid() returns uuid
language plpgsql stable set search_path = public as $$
declare u uuid := auth.uid();
begin
  if u is null then raise exception 'auth_required' using errcode = '28000'; end if;
  return u;
end $$;

create or replace function public.vle_is_admin() returns boolean
language sql stable security definer set search_path = public as $$
  select exists (select 1 from public.vle_admins where user_id = auth.uid())
$$;

-- Tóm tắt một lần làm (dùng chung cho start/get/submit)
create or replace function public.vle_attempt_json(p_id uuid) returns jsonb
language sql stable security definer set search_path = public as $$
  select jsonb_build_object(
    'attempt_id', a.id, 'unit_id', a.unit_id, 'unit_version', a.unit_version, 'mode', a.mode,
    'status', a.status, 'grading_status', a.grading_status, 'started_at', a.started_at,
    'submitted_at', a.submitted_at, 'duration_ms', a.duration_ms, 'raw_correct', a.raw_correct,
    'raw_total', a.raw_total, 'estimated_score', a.estimated_score, 'first_unassisted', a.first_unassisted,
    'is_retry', a.is_retry, 'skill', u.skill)
  from public.vle_attempts a join public.vle_units u on u.id = a.unit_id and u.version = a.unit_version
  where a.id = p_id
$$;

-- ---------- GET units ----------
create or replace function public.vle_list_units(p_skill text default null, p_part integer default null,
  p_topic text default null, p_admin boolean default false) returns jsonb
language plpgsql stable security definer set search_path = public as $$
declare u uuid := vle_uid(); adm boolean := coalesce(p_admin, false) and vle_is_admin(); r jsonb;
begin
  select coalesce(jsonb_agg(x order by x->>'skill', (x->>'part')::int nulls first, x->>'id'), '[]'::jsonb) into r from (
    select jsonb_build_object(
      'id', un.id, 'version', un.version, 'skill', un.skill, 'part', un.part, 'topic', un.topic,
      'status', un.status, 'split', f.split, 'target', un.public_payload->>'target',
      'title', coalesce(un.public_payload->>'title', left(un.public_payload->>'prompt', 90)),
      'n_questions', coalesce(jsonb_array_length(un.public_payload->'questions'), 0),
      'audio_status', un.public_payload->>'audio_status',
      'attempts', (select count(*) from vle_attempts a where a.user_id = u and a.unit_id = un.id and a.status in ('submitted','graded')),
      'last_score', (select a.estimated_score from vle_attempts a where a.user_id = u and a.unit_id = un.id
                     and a.status in ('submitted','graded') order by a.submitted_at desc limit 1),
      'in_progress', (select a.id from vle_attempts a where a.user_id = u and a.unit_id = un.id and a.unit_version = un.version
                      and a.status = 'in_progress' order by a.started_at desc limit 1)) x
    from vle_units un join vle_families f on f.family_id = un.family_id
    where (un.status = 'published' or (adm and un.status <> 'retired'))
      and (p_skill is null or un.skill = p_skill) and (p_part is null or un.part = p_part)
      and (p_topic is null or un.topic = p_topic)
      and un.version = (select max(v.version) from vle_units v where v.id = un.id
                        and (v.status = 'published' or (adm and v.status <> 'retired')))
  ) s;
  return r;
end $$;

-- ---------- POST attempts (bắt đầu / làm lại) ----------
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
  if not (un.status = 'published' or (adm and un.status in ('draft','reviewed','pilot'))) then
    raise exception 'unit_not_available';
  end if;
  if p_mode is null or p_mode not in ('practice','mock','diagnostic','pilot') then raise exception 'bad_mode'; end if;
  if sp in ('mock','holdout') and p_mode <> 'mock' then raise exception 'mode_split_mismatch'; end if;
  if sp = 'practice' and p_mode = 'mock' then raise exception 'mode_split_mismatch'; end if;
  if un.skill = 'listening' and coalesce(un.public_payload->>'audio_status', 'missing') <> 'ready' then
    raise exception 'audio_missing';
  end if;
  insert into vle_attempts (user_id, unit_id, unit_version, mode, idempotency_key, is_retry)
  values (u, un.id, un.version, p_mode, p_idem, coalesce(p_retry, false)) returning * into a;
  return vle_attempt_json(a.id) || jsonb_build_object('unit', un.public_payload, 'resumed', false);
end $$;

-- ---------- GET attempts/:id ----------
create or replace function public.vle_get_attempt(p_id uuid) returns jsonb
language plpgsql stable security definer set search_path = public as $$
declare u uuid := vle_uid(); a vle_attempts; pl jsonb; resp jsonb;
begin
  select * into a from vle_attempts where id = p_id and user_id = u;
  if not found then raise exception 'attempt_not_found'; end if;
  select public_payload into pl from vle_units where id = a.unit_id and version = a.unit_version;
  select coalesce(jsonb_agg(jsonb_build_object('question_id', question_id, 'selected_index', selected_index,
           'response_text', response_text, 'audio_object_key', audio_object_key) order by question_id), '[]'::jsonb)
    into resp from vle_responses where attempt_id = a.id;
  return vle_attempt_json(a.id) || jsonb_build_object('unit', pl, 'responses', resp);
end $$;

-- ---------- POST attempts/:id/submit ----------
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

  -- Lần đầu không trợ giúp: chưa từng nộp bài nào cùng family, không làm lại, không gợi ý (xác định ở server)
  first := not a.is_retry and hints = 0 and not exists (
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

    -- Ôn lặp: sai → mai ôn lại; đúng lần ôn 1 → +3 ngày, lần sau → +7 ngày; 2 lần đúng liên tiếp không gợi ý → mastered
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
        mastery = case when er.consecutive_correct + 1 >= 2 and hints = 0 then 'mastered' else 'reviewing' end,
        last_attempt_id = a.id, updated_at = now()
      from vle_responses rs
      where rs.attempt_id = a.id and rs.is_correct and er.user_id = u and er.unit_id = a.unit_id
        and er.unit_version = a.unit_version and er.question_id = rs.question_id and er.mastery <> 'mastered';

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

-- ---------- GET attempts/:id/review ----------
create or replace function public.vle_attempt_review(p_id uuid) returns jsonb
language plpgsql stable security definer set search_path = public as $$
declare u uuid := vle_uid(); a vle_attempts; un vle_units; priv jsonb; sp text; qs jsonb; resp jsonb; asm jsonb;
begin
  select * into a from vle_attempts where id = p_id and user_id = u;
  if not found then raise exception 'attempt_not_found'; end if;
  if a.status not in ('submitted','graded') then raise exception 'not_submitted'; end if;
  select * into un from vle_units where id = a.unit_id and version = a.unit_version;
  select split into sp from vle_families where family_id = un.family_id;
  if a.mode = 'mock' and sp = 'holdout' then   -- đề giữ kín: chỉ trả điểm
    return vle_attempt_json(a.id) || jsonb_build_object('locked', true);
  end if;
  select private_payload into priv from vle_unit_private where unit_id = a.unit_id and unit_version = a.unit_version;
  if un.skill in ('reading','listening') then
    select coalesce(jsonb_agg(jsonb_build_object(
        'id', pq->>'id', 'q', pq->>'q', 'options', pq->'options', 'qtype', vq->>'qtype',
        'selected_index', rs.selected_index, 'answer', (vq->>'answer')::int, 'is_correct', rs.is_correct,
        'explain_vi', vq->>'explain_vi', 'why_vi', vq->'why_vi',
        'evidence', coalesce(vq->'evidence', case when vq ? 'evidence_quote' then jsonb_build_array(jsonb_build_object('quote', vq->>'evidence_quote')) end))
        order by o), '[]'::jsonb) into qs
    from jsonb_array_elements(un.public_payload->'questions') with ordinality pq(pq, o)
    join jsonb_array_elements(priv->'questions') vq on vq->>'id' = pq->>'id'
    left join vle_responses rs on rs.attempt_id = a.id and rs.question_id = pq->>'id';
    return vle_attempt_json(a.id) || jsonb_build_object('unit', un.public_payload, 'questions', qs,
      'script', priv->'script', 'translation_vi', priv->'translation_vi');
  end if;
  select jsonb_build_object('response_text', response_text, 'audio_object_key', audio_object_key) into resp
    from vle_responses where attempt_id = a.id;
  select coalesce(jsonb_agg(jsonb_build_object('rubric_version', rubric_version, 'assessor_kind', assessor_kind,
      'model_version', model_version, 'criteria', criteria, 'estimated_score', estimated_score,
      'feedback', feedback, 'created_at', created_at) order by created_at desc), '[]'::jsonb) into asm
    from vle_assessments where attempt_id = a.id;
  return vle_attempt_json(a.id) || jsonb_build_object('unit', un.public_payload, 'response', resp, 'assessments', asm);
end $$;

-- ---------- Edge Function (service_role): lấy ngữ cảnh chấm và lưu kết quả AI ----------
create or replace function public.vle_assess_context(p_user uuid, p_attempt uuid) returns jsonb
language sql stable security definer set search_path = public as $$
  select jsonb_build_object('skill', u.skill, 'part', u.part, 'status', a.status, 'unit', u.public_payload,
      'response_text', r.response_text, 'audio_object_key', r.audio_object_key,
      'n_assessments', (select count(*) from vle_assessments s where s.attempt_id = a.id))
  from vle_attempts a join vle_units u on u.id = a.unit_id and u.version = a.unit_version
  left join vle_responses r on r.attempt_id = a.id
  where a.id = p_attempt and a.user_id = p_user and u.skill in ('writing','speaking')
$$;

create or replace function public.vle_save_ai_assessment(p_user uuid, p_attempt uuid, p_result jsonb, p_model text,
  p_has_audio boolean default false) returns jsonb
language plpgsql volatile security definer set search_path = public as $$
declare
  a vle_attempts; un vle_units; names text[]; nm text; el jsonb; sc numeric; crit jsonb := '[]'; errs jsonb := '[]';
  all_ok boolean := true; total numeric := 0; est numeric; resp text; src text; e jsonb; orig text; cat text;
  cats text[] := array['grammar','vocabulary','word_form','tense','article','preposition','spelling','punctuation',
                       'coherence','task','pronunciation','fluency','other'];
  norm text; fb jsonb; gs text;
begin
  select * into a from vle_attempts where id = p_attempt and user_id = p_user for update;
  if not found then raise exception 'attempt_not_found'; end if;
  if a.status not in ('submitted','graded') then raise exception 'not_submitted'; end if;
  if (select count(*) from vle_assessments where attempt_id = a.id) >= 5 then raise exception 'too_many_assessments'; end if;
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
  insert into vle_assessments (attempt_id, user_id, rubric_version, assessor_kind, model_version, criteria, estimated_score, feedback)
  values (a.id, p_user, 'vle-rubric-v1-' || un.skill, 'ai', left(coalesce(p_model, 'unknown'), 100), crit, est, fb);
  update vle_attempts set status = 'graded', grading_status = gs, estimated_score = est, scoring_version = 'rubric-v1'
  where id = a.id;
  -- Gom lỗi tự luận theo nhóm để ôn
  insert into vle_error_reviews (user_id, unit_id, unit_version, question_id, error_tag, error_count, last_attempt_id, due_at, mastery)
  select p_user, a.unit_id, a.unit_version, un.id, un.skill || ':' || c2, count(*), a.id, now() + interval '1 day', 'new'
  from (select x->>'cat' as c2 from jsonb_array_elements(errs) x) z group by c2
  on conflict (user_id, unit_id, unit_version, question_id, error_tag) do update
    set error_count = vle_error_reviews.error_count + excluded.error_count, last_attempt_id = excluded.last_attempt_id,
        due_at = excluded.due_at, mastery = 'reviewing', consecutive_correct = 0, updated_at = now();
  return vle_attempt_json(a.id) || jsonb_build_object('criteria', crit, 'feedback', fb);
end $$;

-- ---------- GET progress / review due / PATCH profile ----------
create or replace function public.vle_progress() returns jsonb
language plpgsql stable security definer set search_path = public as $$
declare u uuid := vle_uid(); res jsonb;
begin
  with att as (
    select a.*, un.skill, un.topic, un.part, un.family_id,
           coalesce(un.public_payload->>'title', left(un.public_payload->>'prompt', 90)) as title
    from vle_attempts a join vle_units un on un.id = a.unit_id and un.version = a.unit_version
    where a.user_id = u and a.status in ('submitted','graded')),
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

create or replace function public.vle_review_due() returns jsonb
language plpgsql stable security definer set search_path = public as $$
declare u uuid := vle_uid(); r jsonb;
begin
  select coalesce(jsonb_agg(jsonb_build_object('unit_id', er.unit_id, 'unit_version', er.unit_version,
      'question_id', er.question_id, 'error_tag', er.error_tag, 'error_count', er.error_count, 'due_at', er.due_at,
      'mastery', er.mastery, 'skill', un.skill,
      'title', coalesce(un.public_payload->>'title', left(un.public_payload->>'prompt', 90)),
      'q', (select q->>'q' from jsonb_array_elements(un.public_payload->'questions') q where q->>'id' = er.question_id),
      'retry_ok', un.status = 'published' or vle_is_admin()) order by er.due_at), '[]') into r
  from vle_error_reviews er join vle_units un on un.id = er.unit_id and un.version = er.unit_version
  where er.user_id = u and er.due_at <= now() and er.mastery <> 'mastered';
  return r;
end $$;

create or replace function public.vle_update_profile(p_goal_level text, p_goal_date date, p_minutes integer) returns jsonb
language plpgsql volatile security definer set search_path = public as $$
declare u uuid := vle_uid(); p vle_learner_profiles;
begin
  insert into vle_learner_profiles (user_id, goal_level, goal_date, preferred_daily_minutes)
  values (u, p_goal_level, p_goal_date, p_minutes)
  on conflict (user_id) do update set goal_level = excluded.goal_level, goal_date = excluded.goal_date,
    preferred_daily_minutes = excluded.preferred_daily_minutes, updated_at = now()
  returning * into p;
  return to_jsonb(p) - 'user_id';
end $$;

-- Xoá dữ liệu học tập của chính mình (trình duyệt xoá file ghi âm trong thư mục riêng trước khi gọi)
create or replace function public.vle_delete_my_data() returns jsonb
language plpgsql volatile security definer set search_path = public as $$
declare u uuid := vle_uid(); n int;
begin
  delete from vle_error_reviews where user_id = u;
  delete from vle_assessments where user_id = u;
  delete from vle_attempts where user_id = u;            -- responses xoá theo cascade
  get diagnostics n = row_count;
  delete from vle_learner_profiles where user_id = u;
  return jsonb_build_object('deleted_attempts', n);
end $$;

-- ---------- Quản trị: duyệt đề draft → reviewed → pilot → published ----------
create or replace function public.vle_admin_unit(p_id text, p_version integer) returns jsonb
language plpgsql stable security definer set search_path = public as $$
declare r jsonb;
begin
  if not vle_is_admin() then raise exception 'admin_only'; end if;
  select jsonb_build_object('id', un.id, 'version', un.version, 'status', un.status, 'split', f.split,
      'public', un.public_payload, 'private', p.private_payload,
      'log', (select coalesce(jsonb_agg(jsonb_build_object('from', from_status, 'to', to_status, 'note', note, 'at', created_at)
              order by created_at), '[]') from vle_unit_reviews rv where rv.unit_id = un.id and rv.unit_version = un.version))
    into r
  from vle_units un join vle_families f on f.family_id = un.family_id
  left join vle_unit_private p on p.unit_id = un.id and p.unit_version = un.version
  where un.id = p_id and un.version = p_version;
  if r is null then raise exception 'unit_not_found'; end if;
  return r;
end $$;

create or replace function public.vle_admin_set_status(p_id text, p_version integer, p_status text, p_note text default null) returns jsonb
language plpgsql volatile security definer set search_path = public as $$
declare un vle_units; ok boolean;
begin
  if not vle_is_admin() then raise exception 'admin_only'; end if;
  select * into un from vle_units where id = p_id and version = p_version for update;
  if not found then raise exception 'unit_not_found'; end if;
  ok := (un.status, p_status) in (('draft','reviewed'), ('reviewed','draft'), ('reviewed','pilot'), ('pilot','reviewed'),
                                  ('pilot','published'), ('published','retired'), ('draft','retired'), ('reviewed','retired'), ('pilot','retired'));
  if not ok then raise exception 'bad_transition'; end if;
  if p_status in ('pilot','published') and un.skill = 'listening'
     and coalesce(un.public_payload->>'audio_status', 'missing') <> 'ready' then raise exception 'audio_missing'; end if;
  update vle_units set status = p_status where id = p_id and version = p_version;  -- chỉ đổi trạng thái, không sửa nội dung
  insert into vle_unit_reviews (unit_id, unit_version, from_status, to_status, reviewer, note)
  values (p_id, p_version, un.status, p_status, auth.uid(), nullif(trim(p_note), ''));
  return jsonb_build_object('id', p_id, 'version', p_version, 'status', p_status);
end $$;

create or replace function public.vle_admin_reference(p_skill text default null) returns jsonb
language plpgsql stable security definer set search_path = public as $$
declare r jsonb;
begin
  if not vle_is_admin() then raise exception 'admin_only'; end if;
  select coalesce(jsonb_agg(x order by (x->>'occurrence_count')::int desc, x->>'summary_vi'), '[]') into r from (
    select jsonb_build_object('skill', payload->>'skill', 'part', payload->'part', 'topic', payload->>'topic',
             'summary_vi', payload->>'summary_vi', 'occurrence_count', coalesce((payload->>'occurrence_count')::int, 0)) x
    from vle_reference_records where kind = 'topic' and (p_skill is null or payload->>'skill' = p_skill)
    order by coalesce((payload->>'occurrence_count')::int, 0) desc limit 300) s;
  return r;
end $$;

-- ---------- Quyền gọi hàm (Supabase mặc định cấp cho anon: thu hồi hết rồi cấp lại đúng chỗ) ----------
revoke execute on function public.vle_uid(), public.vle_is_admin(), public.vle_attempt_json(uuid),
  public.vle_list_units(text,integer,text,boolean), public.vle_start_attempt(text,integer,text,text,boolean),
  public.vle_get_attempt(uuid), public.vle_submit_attempt(uuid,jsonb,integer), public.vle_attempt_review(uuid),
  public.vle_assess_context(uuid,uuid), public.vle_save_ai_assessment(uuid,uuid,jsonb,text,boolean),
  public.vle_progress(), public.vle_review_due(), public.vle_update_profile(text,date,integer),
  public.vle_delete_my_data(), public.vle_admin_unit(text,integer), public.vle_admin_set_status(text,integer,text,text),
  public.vle_admin_reference(text)
  from public, anon, authenticated;
grant execute on function public.vle_is_admin(), public.vle_list_units(text,integer,text,boolean),
  public.vle_start_attempt(text,integer,text,text,boolean), public.vle_get_attempt(uuid),
  public.vle_submit_attempt(uuid,jsonb,integer), public.vle_attempt_review(uuid), public.vle_progress(),
  public.vle_review_due(), public.vle_update_profile(text,date,integer), public.vle_delete_my_data(),
  public.vle_admin_unit(text,integer), public.vle_admin_set_status(text,integer,text,text),
  public.vle_admin_reference(text)
  to authenticated;
grant execute on function public.vle_uid() to authenticated;
grant execute on function public.vle_assess_context(uuid,uuid), public.vle_save_ai_assessment(uuid,uuid,jsonb,text,boolean),
  public.vle_attempt_json(uuid) to service_role;

-- ---------- Ghi âm bài Nói: bucket riêng tư, mỗi người chỉ thấy thư mục <user_id>/ của mình ----------
insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values ('vle-audio', 'vle-audio', false, 10485760, array['audio/wav'])
on conflict (id) do nothing;
drop policy if exists vle_audio_owner_select on storage.objects;
create policy vle_audio_owner_select on storage.objects for select to authenticated
  using (bucket_id = 'vle-audio' and (storage.foldername(name))[1] = auth.uid()::text);
drop policy if exists vle_audio_owner_insert on storage.objects;
create policy vle_audio_owner_insert on storage.objects for insert to authenticated
  with check (bucket_id = 'vle-audio' and (storage.foldername(name))[1] = auth.uid()::text);
drop policy if exists vle_audio_owner_delete on storage.objects;
create policy vle_audio_owner_delete on storage.objects for delete to authenticated
  using (bucket_id = 'vle-audio' and (storage.foldername(name))[1] = auth.uid()::text);

commit;
