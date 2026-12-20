-- VSTEP Learning Engine – migration 006 (Claude, 20/12/2026): C07 audio cho phòng Nghe VLE.
-- Chạy SAU 005. Chỉ thêm bảng/hàm/bucket mới và định nghĩa lại một số hàm (cùng chữ ký) để đọc trạng thái audio từ bảng mới.
-- Nội dung đề (public_payload) vẫn bất biến: audio gắn vào (unit_id, version) qua bảng vle_unit_audio, không sửa payload.
-- Quy trình: (1) người nghe duyệt đạt → SQL riêng gọi vle_audio_approve (khớp hash transcript trong DB);
--            (2) admin tải đúng file MP3 trong màn Duyệt đề → vle_admin_attach_audio; (3) đề Nghe mới lên pilot/published được.
begin;

create table if not exists public.vle_unit_audio (
  unit_id text not null,
  unit_version integer not null,
  script_sha256 text not null check (script_sha256 ~ '^[0-9a-f]{64}$'),   -- sha256(transcript UTF-8) lúc render
  audio_sha256 text not null check (audio_sha256 ~ '^[0-9a-f]{64}$'),     -- sha256 file MP3 đã nghe duyệt
  duration_s numeric check (duration_s is null or duration_s > 0),
  seg_times jsonb check (seg_times is null or jsonb_typeof(seg_times) = 'array'),
  voice text,
  review_note text,                     -- ai nghe, kết quả (vd 'Antigravity PASS 20/12')
  approved_at timestamptz not null default now(),
  object_key text unique check (object_key is null or object_key = 'units/' || unit_id || '/' || unit_version || '.mp3'),
  attached_at timestamptz,
  created_at timestamptz not null default now(),
  primary key (unit_id, unit_version),
  foreign key (unit_id, unit_version) references public.vle_units(id, version) on delete cascade,
  check ((object_key is null) = (attached_at is null))
);
alter table public.vle_unit_audio enable row level security;
-- không policy: chỉ đi qua các hàm security definer bên dưới
revoke all on public.vle_unit_audio from anon, authenticated;

-- Đề Nghe có audio dùng được: đã duyệt + đã tải file; vẫn tôn trọng audio_status='ready' cũ trong payload (nếu có)
create or replace function public.vle_audio_ready(p_id text, p_version integer) returns boolean
language sql stable security definer set search_path = public as $$
  select exists (select 1 from vle_unit_audio where unit_id = p_id and unit_version = p_version and object_key is not null)
      or exists (select 1 from vle_units where id = p_id and version = p_version and public_payload->>'audio_status' = 'ready');
$$;

-- Payload trả cho người làm bài: public_payload + audio_status/audio_key/seg_times (không trả hash, không trả URL)
create or replace function public.vle_unit_payload(p_id text, p_version integer, p_payload jsonb) returns jsonb
language sql stable security definer set search_path = public as $$
  select case when au.object_key is null then p_payload
    else p_payload || jsonb_strip_nulls(jsonb_build_object('audio_status', 'ready', 'audio_key', au.object_key,
                                       'seg_times', au.seg_times, 'duration_s', au.duration_s)) end
  from (select 1) one left join vle_unit_audio au on au.unit_id = p_id and au.unit_version = p_version;
$$;

-- (1) Ghi nhận audio đã nghe duyệt. Chỉ chạy bằng SQL Editor/service_role (không cấp cho người dùng).
create or replace function public.vle_audio_approve(p_id text, p_version integer, p_script_sha256 text, p_audio_sha256 text,
  p_duration numeric default null, p_voice text default null, p_note text default null, p_seg_times jsonb default null) returns jsonb
language plpgsql volatile security definer set search_path = public as $$
declare un vle_units; scr text; cur vle_unit_audio;
begin
  select * into un from vle_units where id = p_id and version = p_version;
  if not found then raise exception 'unit_not_found'; end if;
  if un.skill <> 'listening' then raise exception 'not_listening'; end if;
  select private_payload->>'script' into scr from vle_unit_private where unit_id = p_id and unit_version = p_version;
  if scr is null or encode(sha256(convert_to(scr, 'UTF8')), 'hex') <> lower(p_script_sha256) then raise exception 'script_hash_mismatch'; end if;
  select * into cur from vle_unit_audio where unit_id = p_id and unit_version = p_version;
  if found then
    if cur.audio_sha256 = lower(p_audio_sha256) then return jsonb_build_object('id', p_id, 'version', p_version, 'approved', true, 'replayed', true); end if;
    raise exception 'audio_already_approved';   -- đổi file = nạp version mới của đề hoặc xoá dòng cũ có chủ đích
  end if;
  insert into vle_unit_audio (unit_id, unit_version, script_sha256, audio_sha256, duration_s, voice, review_note, seg_times)
  values (p_id, p_version, lower(p_script_sha256), lower(p_audio_sha256), p_duration, p_voice, p_note, p_seg_times);
  return jsonb_build_object('id', p_id, 'version', p_version, 'approved', true);
end $$;
revoke all on function public.vle_audio_approve(text,integer,text,text,numeric,text,text,jsonb) from public, anon, authenticated;

-- Bucket riêng cho audio đề (khác bucket ghi âm 'vle-audio' của người học): private, chỉ MP3, tối đa 8 MB
insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values ('vle-unit-audio', 'vle-unit-audio', false, 8388608, array['audio/mpeg'])
on conflict (id) do nothing;

-- Đọc file units/<id>/<version>.mp3: admin; hoặc người có lượt làm đúng unit/version đó (đề thi thử giữ kín: hết quyền sau khi nộp)
create or replace function public.vle_can_read_unit_audio(p_name text) returns boolean
language sql stable security definer set search_path = public as $$
  select vle_is_admin() or exists (
    select 1 from vle_unit_audio au
    join vle_attempts a on a.unit_id = au.unit_id and a.unit_version = au.unit_version and a.user_id = auth.uid()
    join vle_units un on un.id = au.unit_id and un.version = au.unit_version
    join vle_families f on f.family_id = un.family_id
    where au.object_key = p_name
      and not (a.mode = 'mock' and f.split = 'holdout' and a.status in ('submitted','graded')));
$$;
-- Admin chỉ tải lên được đúng khoá của audio đã duyệt mà chưa gắn file
create or replace function public.vle_can_upload_unit_audio(p_name text) returns boolean
language sql stable security definer set search_path = public as $$
  select vle_is_admin() and exists (select 1 from vle_unit_audio au where au.object_key is null
    and 'units/' || au.unit_id || '/' || au.unit_version || '.mp3' = p_name);
$$;
grant execute on function public.vle_can_read_unit_audio(text), public.vle_can_upload_unit_audio(text) to authenticated;

drop policy if exists vle_unit_audio_read on storage.objects;
create policy vle_unit_audio_read on storage.objects for select to authenticated
  using (bucket_id = 'vle-unit-audio' and public.vle_can_read_unit_audio(name));
drop policy if exists vle_unit_audio_upload on storage.objects;
create policy vle_unit_audio_upload on storage.objects for insert to authenticated
  with check (bucket_id = 'vle-unit-audio' and public.vle_can_upload_unit_audio(name));

-- (2) Admin gắn file đã tải lên. Trình duyệt tính sha256 file trước khi tải; phải khớp hash đã duyệt.
create or replace function public.vle_admin_attach_audio(p_id text, p_version integer, p_audio_sha256 text) returns jsonb
language plpgsql volatile security definer set search_path = public as $$
declare au vle_unit_audio; k text := 'units/' || p_id || '/' || p_version || '.mp3';
begin
  if not vle_is_admin() then raise exception 'admin_only'; end if;
  select * into au from vle_unit_audio where unit_id = p_id and unit_version = p_version for update;
  if not found then raise exception 'audio_not_approved'; end if;
  if au.audio_sha256 <> lower(coalesce(p_audio_sha256, '')) then raise exception 'audio_hash_mismatch'; end if;
  if au.object_key is not null then return jsonb_build_object('id', p_id, 'version', p_version, 'audio_key', au.object_key, 'replayed', true); end if;
  if not exists (select 1 from storage.objects where bucket_id = 'vle-unit-audio' and name = k) then raise exception 'audio_not_uploaded'; end if;
  update vle_unit_audio set object_key = k, attached_at = now() where unit_id = p_id and unit_version = p_version;
  insert into vle_unit_reviews (unit_id, unit_version, from_status, to_status, reviewer, note)
  select p_id, p_version, un.status, un.status, auth.uid(), 'Gắn audio ' || left(au.audio_sha256, 12)
  from vle_units un where un.id = p_id and un.version = p_version;
  return jsonb_build_object('id', p_id, 'version', p_version, 'audio_key', k);
end $$;
grant execute on function public.vle_admin_attach_audio(text,integer,text) to authenticated;

-- Danh sách audio đã duyệt cho màn Duyệt đề (admin)
create or replace function public.vle_admin_audio_list() returns jsonb
language plpgsql stable security definer set search_path = public as $$
begin
  if not vle_is_admin() then raise exception 'admin_only'; end if;
  return (select coalesce(jsonb_agg(jsonb_build_object('id', unit_id, 'version', unit_version, 'audio_sha256', audio_sha256,
      'duration_s', duration_s, 'note', review_note, 'attached', object_key is not null) order by unit_id), '[]'::jsonb) from vle_unit_audio);
end $$;
grant execute on function public.vle_admin_audio_list() to authenticated;

-- ---------- vle_list_units (như 004, thêm audio C07) ----------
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
      'audio_status', case when un.skill = 'listening' then case when vle_audio_ready(un.id, un.version) then 'ready' else coalesce(un.public_payload->>'audio_status', 'missing') end end,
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

-- ---------- vle_start_attempt (như 004, thêm audio C07) ----------
create or replace function public.vle_start_attempt(p_unit_id text, p_version integer, p_mode text,
  p_idem text, p_retry boolean default false) returns jsonb
language plpgsql volatile security definer set search_path = public as $$
declare u uuid := vle_uid(); a vle_attempts; un vle_units; sp text; adm boolean := vle_is_admin(); pl jsonb;
begin
  if p_idem is null or length(p_idem) not between 8 and 100 then raise exception 'bad_idempotency_key'; end if;
  select * into a from vle_attempts where user_id = u and idempotency_key = p_idem;
  if found then
    select vle_unit_payload(id, version, public_payload) into pl from vle_units where id = a.unit_id and version = a.unit_version;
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
  if un.skill = 'listening' and not vle_audio_ready(un.id, un.version) then
    raise exception 'audio_missing';
  end if;
  insert into vle_attempts (user_id, unit_id, unit_version, mode, idempotency_key, is_retry)
  values (u, un.id, un.version, p_mode, p_idem, coalesce(p_retry, false)) returning * into a;
  return vle_attempt_json(a.id) || jsonb_build_object('unit', vle_unit_payload(un.id, un.version, un.public_payload), 'resumed', false);
end $$;

-- ---------- vle_get_attempt (như 003, thêm audio C07) ----------
create or replace function public.vle_get_attempt(p_id uuid) returns jsonb
language plpgsql stable security definer set search_path = public as $$
declare u uuid := vle_uid(); a vle_attempts; pl jsonb; resp jsonb;
begin
  select * into a from vle_attempts where id = p_id and user_id = u;
  if not found then raise exception 'attempt_not_found'; end if;
  select vle_unit_payload(id, version, public_payload) into pl from vle_units where id = a.unit_id and version = a.unit_version;
  select coalesce(jsonb_agg(jsonb_build_object('question_id', question_id, 'selected_index', selected_index,
           'response_text', response_text, 'audio_object_key', audio_object_key) order by question_id), '[]'::jsonb)
    into resp from vle_responses where attempt_id = a.id;
  return vle_attempt_json(a.id) || jsonb_build_object('unit', pl, 'responses', resp);
end $$;

-- ---------- vle_attempt_review (như 005, thêm audio C07) ----------
create or replace function public.vle_attempt_review(p_id uuid) returns jsonb
language plpgsql stable security definer set search_path = public as $$
declare u uuid := vle_uid(); a vle_attempts; un vle_units; priv jsonb; sp text; qs jsonb; resp jsonb; asm jsonb; sup jsonb;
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
    return vle_attempt_json(a.id) || jsonb_build_object('unit', vle_unit_payload(un.id, un.version, un.public_payload), 'questions', qs,
      'script', priv->'script', 'translation_vi', priv->'translation_vi');
  end if;
  select jsonb_build_object('response_text', response_text, 'audio_object_key', audio_object_key) into resp
    from vle_responses where attempt_id = a.id;
  select coalesce(jsonb_agg(jsonb_build_object('rubric_version', rubric_version, 'assessor_kind', assessor_kind,
      'model_version', model_version, 'criteria', criteria, 'estimated_score', estimated_score,
      'feedback', feedback, 'created_at', created_at) order by created_at desc), '[]'::jsonb) into asm
    from vle_assessments where attempt_id = a.id;
  -- dàn ý/checklist/bài mẫu: chỉ sau khi nộp, không cho đề thi thử (mock), đúng phiên bản đề đã làm
  if a.mode <> 'mock' then
    select jsonb_strip_nulls(jsonb_build_object('guide', s.guide, 'model', s.model)) into sup
      from vle_unit_support s where s.unit_id = a.unit_id and s.unit_version = a.unit_version;
  end if;
  return vle_attempt_json(a.id) || jsonb_build_object('unit', vle_unit_payload(un.id, un.version, un.public_payload), 'response', resp, 'assessments', asm)
    || case when sup is not null then jsonb_build_object('support', sup) else '{}'::jsonb end;
end $$;

-- ---------- vle_progress (như 004, thêm audio C07) ----------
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
          and not (un.skill = 'listening' and not vle_audio_ready(un.id, un.version))
          and not exists (select 1 from att where att.family_id = un.family_id)
        limit 5) r)
  ) into res from (select 1) one;
  return res;
end $$;

-- ---------- vle_admin_set_status (như 003, thêm audio C07) ----------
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
     and not vle_audio_ready(un.id, un.version) then raise exception 'audio_missing'; end if;
  update vle_units set status = p_status where id = p_id and version = p_version;  -- chỉ đổi trạng thái, không sửa nội dung
  insert into vle_unit_reviews (unit_id, unit_version, from_status, to_status, reviewer, note)
  values (p_id, p_version, un.status, p_status, auth.uid(), nullif(trim(p_note), ''));
  return jsonb_build_object('id', p_id, 'version', p_version, 'status', p_status);
end $$;

-- ---------- vle_admin_unit (như 003, thêm audio C07) ----------
create or replace function public.vle_admin_unit(p_id text, p_version integer) returns jsonb
language plpgsql stable security definer set search_path = public as $$
declare r jsonb;
begin
  if not vle_is_admin() then raise exception 'admin_only'; end if;
  select jsonb_build_object('id', un.id, 'version', un.version, 'status', un.status, 'split', f.split,
      'public', vle_unit_payload(un.id, un.version, un.public_payload), 'audio', (select to_jsonb(au) - 'created_at' from vle_unit_audio au where au.unit_id = un.id and au.unit_version = un.version), 'private', p.private_payload,
      'log', (select coalesce(jsonb_agg(jsonb_build_object('from', from_status, 'to', to_status, 'note', note, 'at', created_at)
              order by created_at), '[]') from vle_unit_reviews rv where rv.unit_id = un.id and rv.unit_version = un.version))
    into r
  from vle_units un join vle_families f on f.family_id = un.family_id
  left join vle_unit_private p on p.unit_id = un.id and p.unit_version = un.version
  where un.id = p_id and un.version = p_version;
  if r is null then raise exception 'unit_not_found'; end if;
  return r;
end $$;

commit;
