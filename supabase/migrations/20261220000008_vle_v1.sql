-- VSTEP v1.0 (lô 21–25): kiểm tra đầu vào v2, bộ luyện thi 4 kỹ năng, readiness, kế hoạch ngày, hồ sơ năng lực.
-- Theo tools/vstep_placement.py, vstep_exam.py, vstep_daily.py của Đốm (nhánh work/content-dom). KHÔNG gọi API AI ở bất kỳ hàm nào.
-- Đáp án đầu vào và blueprint bộ đề nằm trong bảng không cấp quyền cho client; nạp bằng seed private (không có trong repo này).
-- Chạy sau 007. Chạy lại an toàn (if not exists / create or replace).

-- ================= 1. Kiểm tra đầu vào v2 (lô 22) =================
create table if not exists public.vle_placement_keys (
  assessment_id text not null,
  version integer not null check (version >= 1),
  public_sha256 text not null check (public_sha256 ~ '^[0-9a-f]{64}$'),
  questions jsonb not null check (jsonb_typeof(questions) = 'array'),   -- [{id, skill, level, tag}] (public metadata, server-authoritative)
  keys jsonb not null check (jsonb_typeof(keys) = 'array'),             -- [{id, answer_index, explain_vi}] PRIVATE
  listening_refs jsonb not null default '[]'::jsonb,                     -- [{id, version, level}]
  active boolean not null default false,
  created_at timestamptz not null default now(),
  primary key (assessment_id, version)
);
alter table public.vle_placement_keys enable row level security;
revoke all on public.vle_placement_keys from anon, authenticated;

create table if not exists public.vle_placement_results (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  assessment_id text not null,
  version integer not null,
  idempotency_key text not null check (length(idempotency_key) between 8 and 100),
  responses jsonb not null,
  result jsonb not null,
  created_at timestamptz not null default now(),
  unique (user_id, idempotency_key),
  foreign key (assessment_id, version) references public.vle_placement_keys(assessment_id, version)
);
create index if not exists vle_placement_results_user_idx on public.vle_placement_results(user_id, created_at desc);
alter table public.vle_placement_results enable row level security;
revoke all on public.vle_placement_results from anon, authenticated;
grant select on public.vle_placement_results to authenticated;
drop policy if exists vle_placement_results_owner on public.vle_placement_results;
create policy vle_placement_results_owner on public.vle_placement_results for select to authenticated using (auth.uid() = user_id);

-- band_summary: chỉ các mức liên tiếp quan sát đủ và đạt; thiếu câu = unknown (không suy diễn)
create or replace function public.vle_band_summary(p_counts jsonb, p_levels text[], p_threshold integer, p_total integer) returns jsonb
language plpgsql immutable set search_path = public as $$
declare lv text; a int; b int; st text; bands jsonb := '{}'; passed text; stop boolean := false; nxt text; all_obs boolean := true;
begin
  foreach lv in array p_levels loop
    a := coalesce((p_counts->lv->>'answered')::int, 0); b := coalesce((p_counts->lv->>'correct')::int, 0);
    st := case when a < p_total then 'unknown' when b >= p_threshold then 'pass' else 'review' end;
    if st = 'unknown' then all_obs := false; end if;
    bands := bands || jsonb_build_object(lv, jsonb_build_object('answered', a, 'correct', b, 'total', p_total, 'status', st));
    if not stop and st = 'pass' then passed := lv; else stop := true; end if;
  end loop;
  nxt := case when passed is null then p_levels[1]
              else p_levels[least(array_position(p_levels, passed) + 1, array_length(p_levels, 1))] end;
  return jsonb_build_object('observed_through', passed, 'entry_level', nxt, 'bands', bands,
    'confidence', case when all_obs then 'provisional' else 'incomplete' end, 'not_cefr', true);
end $$;

-- Đề đầu vào đang dùng: chỉ id/version (nội dung công khai nằm ở content/vstep/placement-v2.json)
create or replace function public.vle_placement_info() returns jsonb
language sql stable security definer set search_path = public as $$
  select coalesce((select jsonb_build_object('id', assessment_id, 'version', version, 'public_sha256', public_sha256,
      'listening_refs', listening_refs)
    from vle_placement_keys where active order by version desc limit 1), 'null'::jsonb)
$$;

-- Nộp bài đầu vào: chấm ở server, trả kết quả + đáp án/giải thích SAU khi nộp. Idempotent theo p_idem.
-- p_listening: id các lượt làm đề Nghe (vle_attempts) của chính người học, chỉ tính unit nằm trong listening_refs.
create or replace function public.vle_placement_submit(p_version integer, p_responses jsonb, p_idem text,
  p_listening uuid[] default '{}') returns jsonb
language plpgsql volatile security definer set search_path = public as $$
declare u uuid := vle_uid(); k vle_placement_keys; old vle_placement_results; prof jsonb := '{}'; e jsonb; q jsonb; key jsonb;
  sel int; skill text; lv text; c jsonb; errors jsonb := '[]'; review jsonb := '[]'; lcounts jsonb := '{}'; lp jsonb;
  core text[] := array['grammar','vocabulary','reading']; s text; skills jsonb := '{}'; seen text[] := '{}'; r record;
begin
  if u is null then raise exception 'auth_required'; end if;
  if p_idem is null or length(p_idem) not between 8 and 100 then raise exception 'bad_idempotency_key'; end if;
  select * into old from vle_placement_results where user_id = u and idempotency_key = p_idem;
  if found then return old.result || jsonb_build_object('result_id', old.id, 'replayed', true); end if;
  select * into k from vle_placement_keys where active and version = p_version;
  if not found then raise exception 'placement_not_available'; end if;
  if p_responses is null or jsonb_typeof(p_responses) <> 'object' then raise exception 'bad_responses'; end if;
  for e in select jsonb_build_object('id', key_, 'v', value_) from jsonb_each(p_responses) x(key_, value_) loop
    select x into q from jsonb_array_elements(k.questions) x where x->>'id' = e->>'id';
    if q is null then raise exception 'unknown_question'; end if;
    if jsonb_typeof(e->'v') <> 'number' or (e->>'v')::numeric not in (0,1,2,3) then raise exception 'bad_option'; end if;
  end loop;
  for q in select x from jsonb_array_elements(k.questions) x loop
    select x into key from jsonb_array_elements(k.keys) x where x->>'id' = q->>'id';
    skill := q->>'skill'; lv := q->>'level';
    sel := case when p_responses ? (q->>'id') then (p_responses->>(q->>'id'))::int end;
    if sel is not null then
      c := coalesce(prof->skill->lv, '{"answered":0,"correct":0}'::jsonb);
      c := jsonb_build_object('answered', (c->>'answered')::int + 1,
                              'correct', (c->>'correct')::int + case when sel = (key->>'answer_index')::int then 1 else 0 end);
      prof := jsonb_set(case when prof ? skill then prof else prof || jsonb_build_object(skill, '{}'::jsonb) end, array[skill, lv], c);
      if sel <> (key->>'answer_index')::int then
        errors := errors || jsonb_build_object('item_id', q->>'id', 'version', k.version, 'skill', skill, 'level', lv, 'tag', q->>'tag');
      end if;
    end if;
    review := review || jsonb_build_object('id', q->>'id', 'selected_index', sel, 'answer', (key->>'answer_index')::int,
      'is_correct', sel = (key->>'answer_index')::int, 'explain_vi', key->>'explain_vi');
  end loop;
  foreach s in array core loop
    skills := skills || jsonb_build_object(s, vle_band_summary(coalesce(prof->s, '{}'), array['A1','A2','B1','B2'], 2, 3));
  end loop;
  -- Nghe: chỉ lượt đã nộp của chính người học, đúng unit/version trong listening_refs, mỗi unit tính một lần (lượt đầu)
  for r in
    select distinct on (a.unit_id) a.unit_id, a.raw_correct, a.raw_total, ref->>'level' lv
    from vle_attempts a join jsonb_array_elements(k.listening_refs) ref
      on ref->>'id' = a.unit_id and (ref->>'version')::int = a.unit_version
    where a.id = any(coalesce(p_listening, '{}')) and a.user_id = u and a.status in ('submitted','graded') and a.raw_total is not null
    order by a.unit_id, a.submitted_at
  loop
    c := coalesce(lcounts->r.lv, '{"answered":0,"correct":0}'::jsonb);
    lcounts := lcounts || jsonb_build_object(r.lv, jsonb_build_object('answered', (c->>'answered')::int + r.raw_total,
                                                                      'correct', (c->>'correct')::int + r.raw_correct));
  end loop;
  lp := vle_band_summary(lcounts, array['B1','B2'], 4, 6);
  if lp->>'observed_through' is null then
    lp := lp || jsonb_build_object('entry_level', case when lp->'bands'->'B1'->>'status' = 'review' then 'A2' end);
  end if;
  skills := skills || jsonb_build_object('listening', lp || '{"foundation_not_measured":true}');
  e := jsonb_build_object('assessment_id', k.assessment_id, 'version', k.version, 'skills', skills, 'errors', errors,
    'answered', (select count(*) from jsonb_object_keys(p_responses)), 'total', jsonb_array_length(k.questions),
    'questions', review, 'no_cefr', true, 'open_skills', 'self_check_only', 'api_calls', 0);
  insert into vle_placement_results (user_id, assessment_id, version, idempotency_key, responses, result)
  values (u, k.assessment_id, k.version, p_idem, p_responses, e) returning * into old;
  return e || jsonb_build_object('result_id', old.id, 'replayed', false);
end $$;

-- ================= 2. Bộ luyện thi 4 kỹ năng (lô 25) =================
create table if not exists public.vle_forms (
  id text primary key,
  version integer not null default 1,
  status text not null default 'draft' check (status in ('draft','approved','retired')),
  blueprint jsonb not null,             -- {reading:{unit_ids,unit_versions,minutes,questions}, listening:..., writing:..., speaking:...}
  created_at timestamptz not null default now()
);
alter table public.vle_forms enable row level security;
revoke all on public.vle_forms from anon, authenticated;

alter table public.vle_attempts add column if not exists form_session_id uuid;

create table if not exists public.vle_form_sessions (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  form_id text not null references public.vle_forms(id),
  form_version integer not null,
  sections text[] not null,
  units jsonb not null,                 -- pinned [{id, version, skill, part, questions, family_id}]
  idempotency_key text not null check (length(idempotency_key) between 8 and 100),
  started_at timestamptz not null default now(),
  deadline timestamptz not null,
  finished_at timestamptz,
  report jsonb,
  unique (user_id, idempotency_key)
);
create index if not exists vle_form_sessions_user_idx on public.vle_form_sessions(user_id, started_at desc);
alter table public.vle_form_sessions enable row level security;
revoke all on public.vle_form_sessions from anon, authenticated;
grant select on public.vle_form_sessions to authenticated;
drop policy if exists vle_form_sessions_owner on public.vle_form_sessions;
create policy vle_form_sessions_owner on public.vle_form_sessions for select to authenticated using (auth.uid() = user_id);

create or replace function public.vle_form_minutes(p_skill text) returns integer language sql immutable as $$
  select case p_skill when 'reading' then 60 when 'listening' then 40 when 'writing' then 60 when 'speaking' then 12 end $$;

-- Lý do chặn một bộ đề: chưa duyệt, unit thiếu/chưa xuất bản/không phải practice/thiếu audio, sai cấu trúc phần, trùng family
create or replace function public.vle_form_check(p_form text, p_sections text[]) returns jsonb
language plpgsql stable security definer set search_path = public as $$
declare f vle_forms; s text; uid text; ver int; un vle_units; sp text; blocked text[] := '{}'; units jsonb := '[]';
  fams text[] := '{}'; parts jsonb; nq int; want jsonb; pk text;
begin
  select * into f from vle_forms where id = p_form;
  if not found then return jsonb_build_object('available', false, 'blocked', array['form_not_found'], 'units', '[]'::jsonb); end if;
  if f.status <> 'approved' then blocked := blocked || 'form_not_approved'::text; end if;
  if p_sections is null or cardinality(p_sections) = 0 or not (p_sections <@ array['reading','listening','writing','speaking'])
     or cardinality(p_sections) <> (select count(distinct x) from unnest(p_sections) x) then raise exception 'bad_sections'; end if;
  foreach s in array p_sections loop
    parts := '{}';
    for uid in select jsonb_array_elements_text(f.blueprint->s->'unit_ids') loop
      ver := (f.blueprint->s->'unit_versions'->>uid)::int;
      select * into un from vle_units where id = uid and version = ver;
      select split into sp from vle_families where family_id = un.family_id;
      if un.id is null or un.status <> 'published' or un.skill <> s or sp is distinct from 'practice'
         or (s = 'listening' and not vle_audio_ready(un.id, un.version)) then
        blocked := blocked || (uid || '@' || ver || ':unavailable');
        continue;
      end if;
      if un.family_id = any(fams) then blocked := blocked || 'duplicate_family'::text; end if;
      fams := fams || un.family_id;
      nq := coalesce(jsonb_array_length(un.public_payload->'questions'), 0);
      pk := case when s = 'reading' then 'all' else coalesce(un.part::text, 'null') end;
      parts := parts || jsonb_build_object(pk, coalesce((parts->>pk)::int, 0) + 1);
      if s = 'reading' and nq <> 10 then blocked := blocked || (uid || ':reading_count'); end if;
      if s = 'listening' and nq is distinct from (case un.part when 1 then 1 when 2 then 4 when 3 then 5 end) then blocked := blocked || (uid || ':listening_count'); end if;
      units := units || jsonb_build_object('id', un.id, 'version', un.version, 'skill', s, 'part', un.part, 'questions', nq);
    end loop;
    want := case s when 'reading' then '{"all":4}' when 'listening' then '{"1":8,"2":3,"3":3}'
                   when 'writing' then '{"1":1,"2":1}' else '{"1":1,"2":1,"3":1}' end::jsonb;
    if parts <> want and not exists (select 1 from unnest(blocked) b where b like '%unavailable') then blocked := blocked || (s || ':invalid_structure'); end if;
  end loop;
  return jsonb_build_object('available', cardinality(blocked) = 0, 'blocked', to_jsonb(blocked),
    'units', case when cardinality(blocked) = 0 then units else '[]'::jsonb end);
end $$;

-- Danh sách bộ luyện thi đã duyệt (không trả blueprint; số câu/phút để hiển thị)
create or replace function public.vle_form_list() returns jsonb
language plpgsql stable security definer set search_path = public as $$
declare u uuid := vle_uid(); out jsonb := '[]'; f vle_forms; chk jsonb; last jsonb;
begin
  if u is null then raise exception 'auth_required'; end if;
  for f in select * from vle_forms where status = 'approved' order by id loop
    chk := vle_form_check(f.id, array['reading','listening','writing','speaking']);
    select jsonb_build_object('session_id', id, 'finished', finished_at is not null, 'started_at', started_at,
        'practice_mean', report->'practice_mean') into last
      from vle_form_sessions where user_id = u and form_id = f.id order by started_at desc limit 1;
    out := out || jsonb_build_object('id', f.id, 'available', chk->'available', 'blocked', chk->'blocked',
      'minutes', 172, 'questions', 75, 'units', 23, 'last', last);
  end loop;
  return out;
end $$;

-- Mở bộ luyện thi tính giờ: ghim unit/version + thứ tự; idempotent theo p_idem. Không mở nửa bộ dưới tên "bộ đầy đủ".
create or replace function public.vle_form_start(p_form text, p_sections text[], p_idem text) returns jsonb
language plpgsql volatile security definer set search_path = public as $$
declare u uuid := vle_uid(); s vle_form_sessions; chk jsonb; f vle_forms; mins int;
begin
  if u is null then raise exception 'auth_required'; end if;
  if p_idem is null or length(p_idem) not between 8 and 100 then raise exception 'bad_idempotency_key'; end if;
  select * into s from vle_form_sessions where user_id = u and idempotency_key = p_idem;
  if found then return vle_form_session_json(s.id) || '{"resumed":true}'; end if;
  chk := vle_form_check(p_form, p_sections);
  if not (chk->>'available')::boolean then raise exception 'form_blocked: %', chk->'blocked'; end if;
  select * into f from vle_forms where id = p_form;
  select sum(vle_form_minutes(x)) into mins from unnest(p_sections) x;
  insert into vle_form_sessions (user_id, form_id, form_version, sections, units, idempotency_key, deadline)
  values (u, f.id, f.version, p_sections, chk->'units', p_idem, now() + make_interval(mins => mins + 5)) returning * into s;
  return vle_form_session_json(s.id) || '{"resumed":false}';
end $$;

create or replace function public.vle_form_session_json(p_id uuid) returns jsonb
language sql stable security definer set search_path = public as $$
  select jsonb_build_object('session_id', s.id, 'form_id', s.form_id, 'sections', to_jsonb(s.sections), 'units', s.units,
    'started_at', s.started_at, 'deadline', s.deadline, 'finished_at', s.finished_at, 'report', s.report,
    'full_four_skills', s.sections @> array['reading','listening','writing','speaking'],
    'attempts', coalesce((select jsonb_agg(jsonb_build_object('attempt_id', a.id, 'unit_id', a.unit_id, 'unit_version', a.unit_version,
        'status', a.status) order by a.started_at) from vle_attempts a where a.form_session_id = s.id), '[]'::jsonb),
    'official_exam', false, 'api_calls', 0)
  from vle_form_sessions s where s.id = p_id
$$;
revoke all on function public.vle_form_session_json(uuid), public.vle_form_check(text,text[]) from public, anon, authenticated;

create or replace function public.vle_form_get(p_session uuid) returns jsonb
language plpgsql stable security definer set search_path = public as $$
begin
  if not exists (select 1 from vle_form_sessions where id = p_session and user_id = vle_uid()) then raise exception 'session_not_found'; end if;
  return vle_form_session_json(p_session);
end $$;

-- Lượt làm một unit trong phiên: đúng unit/version đã ghim, mỗi unit một lượt (idempotent), còn hạn giờ
create or replace function public.vle_form_attempt(p_session uuid, p_unit text, p_version integer) returns jsonb
language plpgsql volatile security definer set search_path = public as $$
declare u uuid := vle_uid(); s vle_form_sessions; r jsonb;
begin
  select * into s from vle_form_sessions where id = p_session and user_id = u for update;
  if not found then raise exception 'session_not_found'; end if;
  if not exists (select 1 from jsonb_array_elements(s.units) x where x->>'id' = p_unit and (x->>'version')::int = p_version) then
    raise exception 'unit_not_in_session'; end if;
  if s.finished_at is not null then raise exception 'session_finished'; end if;
  if now() > s.deadline and not exists (select 1 from vle_attempts where user_id = u and idempotency_key = 'form:' || s.id || ':' || p_unit) then
    raise exception 'session_expired'; end if;
  r := vle_start_attempt(p_unit, p_version, 'practice', 'form:' || s.id || ':' || p_unit, false);
  update vle_attempts set form_session_id = s.id where id = (r->>'attempt_id')::uuid and form_session_id is null;
  return r || jsonb_build_object('form_session_id', s.id, 'deadline', s.deadline);
end $$;

-- practice_report: R/L = 10*đúng/tổng; W/S chỉ khi mọi phần có bản chấm (do người học bấm yêu cầu), Nói cần file ghi âm.
create or replace function public.vle_form_report(p_session uuid) returns jsonb
language plpgsql stable security definer set search_path = public as $$
declare s vle_form_sessions; sk text; rep jsonb := '{}'; exp int; got int; sub int; c int; t int; indep boolean; sc numeric;
  scored int; mean numeric; all_scored boolean := true; fams jsonb;
begin
  select * into s from vle_form_sessions where id = p_session;
  foreach sk in array array['reading','listening','writing','speaking'] loop
    select count(*) into exp from jsonb_array_elements(s.units) x where x->>'skill' = sk;
    if exp = 0 then rep := rep || jsonb_build_object(sk, jsonb_build_object('status', 'not_in_session', 'score', null)); all_scored := false; continue; end if;
    select count(*), count(*) filter (where a.status in ('submitted','graded')), sum(a.raw_correct), sum(a.raw_total),
           bool_and(a.first_unassisted and a.hints_used = 0 and not a.is_retry)
      into got, sub, c, t, indep
      from jsonb_array_elements(s.units) x
      join vle_attempts a on a.form_session_id = s.id and a.unit_id = x->>'id' and a.unit_version = (x->>'version')::int
      where x->>'skill' = sk;
    if sub < exp then
      rep := rep || jsonb_build_object(sk, jsonb_build_object('status', 'incomplete', 'score', null, 'done', sub, 'total', exp));
      all_scored := false; continue;
    end if;
    if sk in ('reading','listening') then
      rep := rep || jsonb_build_object(sk, jsonb_build_object('status', 'scored_practice', 'score', round(10.0 * c / t, 2),
        'correct', c, 'total', t, 'independent', coalesce(indep, false)));
    else
      select count(*), sum(z.score * case when sk = 'writing' and z.part = 2 then 2 else 1 end) / 3.0 into scored, sc
      from (select distinct on (a.id) a.id, un.part, asm.estimated_score score,
                   exists (select 1 from vle_responses r where r.attempt_id = a.id and r.audio_object_key is not null) has_audio
            from jsonb_array_elements(s.units) x
            join vle_attempts a on a.form_session_id = s.id and a.unit_id = x->>'id' and a.unit_version = (x->>'version')::int
            join vle_units un on un.id = a.unit_id and un.version = a.unit_version
            join vle_assessments asm on asm.attempt_id = a.id and asm.estimated_score is not null
            where x->>'skill' = sk order by a.id, asm.created_at desc) z
      where sk <> 'speaking' or z.has_audio;
      if scored < exp then
        rep := rep || jsonb_build_object(sk, jsonb_build_object('status', 'submitted_unscored', 'score', null));
        all_scored := false;
      else
        rep := rep || jsonb_build_object(sk, jsonb_build_object('status', 'scored_practice', 'score', round(sc, 2),
          'source', 'ai_on_request', 'independent', coalesce(indep, false)));
      end if;
    end if;
  end loop;
  all_scored := all_scored and s.sections @> array['reading','listening','writing','speaking'];
  if all_scored then
    select round(avg((rep->k->>'score')::numeric), 2) into mean from unnest(array['reading','listening','writing','speaking']) k;
  end if;
  select jsonb_agg(distinct un.family_id) into fams from jsonb_array_elements(s.units) x
    join vle_units un on un.id = x->>'id' and un.version = (x->>'version')::int;
  return jsonb_build_object('skills', rep, 'practice_mean', mean, 'family_ids', fams,
    'full_four_skills', s.sections @> array['reading','listening','writing','speaking'],
    'not_official', true, 'not_cefr', true, 'api_calls', 0);
end $$;
revoke all on function public.vle_form_report(uuid) from public, anon, authenticated;

-- Kết thúc phiên (hoặc cập nhật điểm sau khi người học bấm yêu cầu chấm W/S). Idempotent.
create or replace function public.vle_form_finish(p_session uuid) returns jsonb
language plpgsql volatile security definer set search_path = public as $$
declare u uuid := vle_uid(); s vle_form_sessions;
begin
  select * into s from vle_form_sessions where id = p_session and user_id = u for update;
  if not found then raise exception 'session_not_found'; end if;
  -- lượt còn dở bị bỏ (không mở lại đáp án trong lúc phiên đang chạy)
  update vle_attempts set status = 'abandoned' where form_session_id = s.id and status = 'in_progress';
  update vle_form_sessions set finished_at = coalesce(finished_at, now()), report = vle_form_report(s.id) where id = s.id;
  return vle_form_session_json(s.id);
end $$;

-- readiness: ≥2 bộ 4 kỹ năng đầy đủ, tính giờ, độc lập, có điểm, family không trùng, trong 30 ngày. Không CEFR, không dự báo đỗ.
create or replace function public.vle_readiness() returns jsonb
language plpgsql stable security definer set search_path = public as $$
declare u uuid := vle_uid(); r record; used text[] := '{}'; fs text[]; sel jsonb := '[]'; n int := 0; avgs jsonb := '{}'; k text;
  ok boolean;
begin
  if u is null then raise exception 'auth_required'; end if;
  for r in select * from vle_form_sessions where user_id = u and finished_at is not null and report is not null
           and finished_at > now() - interval '30 days' order by finished_at desc, id loop
    select array_agg(x) into fs from jsonb_array_elements_text(r.report->'family_ids') x;
    if not coalesce((r.report->>'full_four_skills')::boolean, false) or coalesce(cardinality(fs), 0) <> 23 or fs && used then continue; end if;
    ok := true;
    foreach k in array array['reading','listening','writing','speaking'] loop
      if r.report->'skills'->k->>'status' <> 'scored_practice' or not coalesce((r.report->'skills'->k->>'independent')::boolean, false) then ok := false; end if;
    end loop;
    if not ok then continue; end if;
    sel := sel || r.report; used := used || fs; n := n + 1;
    exit when n = 2;
  end loop;
  foreach k in array array['reading','listening','writing','speaking'] loop
    avgs := avgs || jsonb_build_object(k, (select round(avg((x->'skills'->k->>'score')::numeric), 2) from jsonb_array_elements(sel) x));
  end loop;
  return jsonb_build_object('status', case when n >= 2 then 'practice_evidence_available' else 'insufficient_evidence' end,
    'forms', n, 'skills', avgs,
    'priority_skills', case when n > 0 then (select jsonb_agg(k2) from (select k2 from jsonb_each_text(avgs) e(k2, v) order by v::numeric, k2 limit 2) z) else '[]'::jsonb end,
    'not_official', true, 'not_cefr', true, 'pass_prediction', null);
end $$;

-- Đáp án không mở khi phiên luyện thi còn chạy (thay thế 006: thêm chặn form_session đang mở)
create or replace function public.vle_attempt_review(p_id uuid) returns jsonb
language plpgsql stable security definer set search_path = public as $$
declare u uuid := vle_uid(); a vle_attempts; un vle_units; priv jsonb; sp text; qs jsonb; resp jsonb; asm jsonb; sup jsonb;
begin
  select * into a from vle_attempts where id = p_id and user_id = u;
  if not found then raise exception 'attempt_not_found'; end if;
  if a.status not in ('submitted','graded') then raise exception 'not_submitted'; end if;
  if a.form_session_id is not null and exists (select 1 from vle_form_sessions where id = a.form_session_id and finished_at is null) then
    raise exception 'session_running';
  end if;
  select * into un from vle_units where id = a.unit_id and version = a.unit_version;
  select split into sp from vle_families where family_id = un.family_id;
  if a.mode = 'mock' and sp = 'holdout' then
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
    return vle_attempt_json(a.id) || jsonb_build_object('unit', vle_unit_payload(un.id, un.version, un.public_payload), 'questions', qs,
      'script', priv->'script', 'translation_vi', priv->'translation_vi');
  end if;
  select jsonb_build_object('response_text', response_text, 'audio_object_key', audio_object_key) into resp
    from vle_responses where attempt_id = a.id;
  select coalesce(jsonb_agg(jsonb_build_object('rubric_version', rubric_version, 'assessor_kind', assessor_kind,
      'model_version', model_version, 'criteria', criteria, 'estimated_score', estimated_score,
      'feedback', feedback, 'created_at', created_at) order by created_at desc), '[]'::jsonb) into asm
    from vle_assessments where attempt_id = a.id;
  if a.mode <> 'mock' then
    select jsonb_strip_nulls(jsonb_build_object('guide', s.guide, 'model', s.model)) into sup
      from vle_unit_support s where s.unit_id = a.unit_id and s.unit_version = a.unit_version;
  end if;
  return vle_attempt_json(a.id) || jsonb_build_object('unit', vle_unit_payload(un.id, un.version, un.public_payload), 'response', resp, 'assessments', asm)
    || case when sup is not null then jsonb_build_object('support', sup) else '{}'::jsonb end;
end $$;

-- ================= 3. Kế hoạch ngày (lô 24): lưu một bản/ngày, cập nhật CAS theo revision, sự kiện idempotent =================
create table if not exists public.vle_daily_plans (
  user_id uuid not null references auth.users(id) on delete cascade,
  local_date date not null,
  revision integer not null default 1 check (revision >= 1),
  budget integer not null check (budget in (15,30,45,60)),
  plan jsonb not null check (jsonb_typeof(plan) = 'object'),
  events text[] not null default '{}',
  updated_at timestamptz not null default now(),
  primary key (user_id, local_date)
);
alter table public.vle_daily_plans enable row level security;
revoke all on public.vle_daily_plans from anon, authenticated;
grant select on public.vle_daily_plans to authenticated;
drop policy if exists vle_daily_plans_owner on public.vle_daily_plans;
create policy vle_daily_plans_owner on public.vle_daily_plans for select to authenticated using (auth.uid() = user_id);

create or replace function public.vle_daily_json(d vle_daily_plans) returns jsonb language sql immutable as $$
  select jsonb_build_object('local_date', d.local_date, 'revision', d.revision, 'budget', d.budget, 'plan', d.plan, 'updated_at', d.updated_at) $$;

create or replace function public.vle_daily_get() returns jsonb
language sql stable security definer set search_path = public as $$
  select coalesce((select vle_daily_json(d) from vle_daily_plans d where d.user_id = vle_uid() and d.local_date = vle_srs_today()), 'null'::jsonb)
$$;

-- Lưu kế hoạch hôm nay. p_expected = revision đang có (0 nếu chưa có). Sai revision → trả bản hiện tại, không ghi đè.
create or replace function public.vle_daily_save(p_expected integer, p_budget integer, p_plan jsonb) returns jsonb
language plpgsql volatile security definer set search_path = public as $$
declare u uuid := vle_uid(); d vle_daily_plans; today date := vle_srs_today();
begin
  if u is null then raise exception 'auth_required'; end if;
  if p_plan is null or jsonb_typeof(p_plan->'tasks') is distinct from 'array' or jsonb_array_length(p_plan->'tasks') > 20
     or pg_column_size(p_plan) > 16384 then raise exception 'bad_plan'; end if;
  select * into d from vle_daily_plans where user_id = u and local_date = today for update;
  if not found then
    if coalesce(p_expected, 0) <> 0 then return jsonb_build_object('stale', true, 'current', null); end if;
    insert into vle_daily_plans (user_id, local_date, budget, plan) values (u, today, p_budget, p_plan)
      on conflict (user_id, local_date) do nothing returning * into d;
    if d.user_id is null then
      select * into d from vle_daily_plans where user_id = u and local_date = today;
      return jsonb_build_object('stale', true, 'current', vle_daily_json(d));
    end if;
    return vle_daily_json(d) || '{"stale":false}';
  end if;
  if d.revision <> p_expected then return jsonb_build_object('stale', true, 'current', vle_daily_json(d)); end if;
  update vle_daily_plans set revision = revision + 1, budget = p_budget, plan = p_plan, updated_at = now()
    where user_id = u and local_date = today returning * into d;
  return vle_daily_json(d) || '{"stale":false}';
end $$;

-- Đổi trạng thái 1 bước (pending/in_progress/done/skipped). p_event duy nhất: gửi lại không nhân đôi.
create or replace function public.vle_daily_step(p_slot integer, p_state text, p_event text, p_attempt uuid default null) returns jsonb
language plpgsql volatile security definer set search_path = public as $$
declare u uuid := vle_uid(); d vle_daily_plans; t jsonb; i int;
begin
  if p_state not in ('pending','in_progress','done','skipped') then raise exception 'bad_state'; end if;
  if p_event is null or length(p_event) not between 8 and 100 then raise exception 'bad_event'; end if;
  select * into d from vle_daily_plans where user_id = u and local_date = vle_srs_today() for update;
  if not found then raise exception 'no_plan'; end if;
  if p_event = any(d.events) then return vle_daily_json(d) || '{"replayed":true}'; end if;
  select o - 1, x into i, t from jsonb_array_elements(d.plan->'tasks') with ordinality z(x, o) where (x->>'slot')::int = p_slot;
  if t is null then raise exception 'bad_slot'; end if;
  if p_attempt is not null and not exists (select 1 from vle_attempts where id = p_attempt and user_id = u) then raise exception 'attempt_not_found'; end if;
  t := t || jsonb_build_object('state', p_state) || case when p_attempt is not null then jsonb_build_object('attempt_id', p_attempt) else '{}'::jsonb end;
  update vle_daily_plans set plan = jsonb_set(plan, array['tasks', i::text], t), revision = revision + 1,
    events = (events || p_event)[greatest(1, cardinality(events) - 198):], updated_at = now()
    where user_id = u and local_date = d.local_date returning * into d;
  return vle_daily_json(d) || '{"replayed":false}';
end $$;

-- ================= 4. Hồ sơ năng lực (mastery) =================
-- Theo kỹ năng: bài độc lập lần đầu (không gợi ý, không làm lại) trong 60 ngày; theo tag lỗi: sổ SRS lỗi chưa giải quyết.
create or replace function public.vle_mastery() returns jsonb
language sql stable security definer set search_path = public as $$
  with a as (
    select un.skill, a.raw_correct, a.raw_total, a.estimated_score, a.submitted_at
    from vle_attempts a join vle_units un on un.id = a.unit_id and un.version = a.unit_version
    where a.user_id = vle_uid() and a.status in ('submitted','graded') and a.mode in ('practice','diagnostic')
      and a.first_unassisted and a.hints_used = 0 and not a.is_retry and a.submitted_at > now() - interval '60 days'),
  sk as (
    select skill, count(*) n, sum(raw_correct) c, sum(raw_total) t, round(avg(estimated_score), 2) score, max(submitted_at) last
    from a group by skill),
  tags as (
    select e.error_tag tag, count(*) items, sum(e.error_count) errors
    from vle_error_reviews e where e.user_id = vle_uid() group by e.error_tag order by 3 desc limit 8),
  pl as (select result from vle_placement_results where user_id = vle_uid() order by created_at desc limit 1)
  select jsonb_build_object(
    'skills', coalesce((select jsonb_object_agg(skill, jsonb_build_object('attempts', n, 'correct', c, 'total', t,
        'ratio', case when t > 0 then round(c::numeric / t, 3) end, 'score', score, 'last', last,
        'evidence', case when n >= 3 then 'enough' else 'low' end)) from sk), '{}'::jsonb),
    'weak_tags', coalesce((select jsonb_agg(jsonb_build_object('tag', tag, 'items', items, 'errors', errors)) from tags), '[]'::jsonb),
    'due_reviews', (select count(*) from vle_srs_states s where s.user_id = vle_uid() and not s.resolved and s.due_date <= vle_srs_today()),
    'placement', (select jsonb_build_object('skills', result->'skills', 'at', (select created_at from vle_placement_results where user_id = vle_uid() order by created_at desc limit 1)) from pl),
    'readiness', vle_readiness(),
    'not_cefr', true, 'api_calls', 0)
$$;

-- ================= 5. Quyền & xoá dữ liệu =================
create or replace function public.vle_delete_my_data() returns jsonb
language plpgsql volatile security definer set search_path = public as $$
declare u uuid := vle_uid(); n int;
begin
  delete from vle_daily_plans where user_id = u;
  delete from vle_placement_results where user_id = u;
  delete from vle_srs_events where user_id = u;
  delete from vle_srs_states where user_id = u;
  delete from vle_error_reviews where user_id = u;
  delete from vle_assessments where user_id = u;
  delete from vle_attempts where user_id = u;
  get diagnostics n = row_count;
  delete from vle_form_sessions where user_id = u;
  delete from vle_learner_profiles where user_id = u;
  return jsonb_build_object('deleted_attempts', n);
end $$;

revoke all on function public.vle_band_summary(jsonb,text[],integer,integer), public.vle_placement_info(),
  public.vle_placement_submit(integer,jsonb,text,uuid[]), public.vle_form_minutes(text), public.vle_form_list(),
  public.vle_form_start(text,text[],text), public.vle_form_get(uuid), public.vle_form_attempt(uuid,text,integer),
  public.vle_form_finish(uuid), public.vle_readiness(), public.vle_attempt_review(uuid), public.vle_daily_json(vle_daily_plans),
  public.vle_daily_get(), public.vle_daily_save(integer,integer,jsonb), public.vle_daily_step(integer,text,text,uuid),
  public.vle_mastery(), public.vle_delete_my_data()
  from public, anon, authenticated;
grant execute on function public.vle_placement_info(), public.vle_placement_submit(integer,jsonb,text,uuid[]),
  public.vle_form_list(), public.vle_form_start(text,text[],text), public.vle_form_get(uuid),
  public.vle_form_attempt(uuid,text,integer), public.vle_form_finish(uuid), public.vle_readiness(),
  public.vle_attempt_review(uuid), public.vle_daily_get(), public.vle_daily_save(integer,integer,jsonb),
  public.vle_daily_step(integer,text,text,uuid), public.vle_mastery(), public.vle_delete_my_data() to authenticated;
