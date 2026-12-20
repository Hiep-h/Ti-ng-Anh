-- Lô 27 (mục 3–4 progress README): lịch ôn ngữ pháp và lỗi bài đầu vào chấm ở MÁY CHỦ.
-- Dùng lại lịch SRS lô 23 (vle_srs_apply, ledger vle_srs_events unique user+event_id, khoá theo mục, ngày giờ VN).
-- Ngữ pháp: máy chủ đọc khoá theo exercise_id + version bài học, tự chấm (mcq/error/type/order không tự soát).
--   Bài tự soát (rewrite, trans, order self_check_if_variant) KHÔNG có khoá ở đây: không giả đúng/sai.
--   Đây là bằng chứng luyện tập (đáp án bài công khai xem được), không phải điểm thi hay năng lực.
-- Đầu vào: mỗi câu sai được xác minh ở server vào lịch error ('placement:<assessment>#<câu>', đúng version khoá).
--   Gửi lại cùng bài (kể cả "Cập nhật kết quả Nghe") không nhân đôi. Ôn lại: server chấm, chỉ với câu đang có trong lịch.
-- Không gọi AI. Chạy sau 009. Chạy lại an toàn.

-- ================= 1. Khoá bài tập ngữ pháp (nạp từ content/grammar bằng seed sinh tự động) =================
create table if not exists public.vle_grammar_keys (
  exercise_id text not null check (exercise_id ~ '^[a-z0-9-]{3,80}$'),
  lesson_version integer not null check (lesson_version >= 1),
  lesson_id text not null,
  kind text not null check (kind in ('mcq','error','type','order')),
  answer jsonb not null,           -- mcq/error: số thứ tự phương án; type/order: mảng câu trả lời chấp nhận
  created_at timestamptz not null default now(),
  primary key (exercise_id, lesson_version)
);
alter table public.vle_grammar_keys enable row level security;
revoke all on public.vle_grammar_keys from anon, authenticated;

-- Chuẩn hoá giống normA() ở web: chữ thường, ’` -> ', bỏ ký tự khác chữ/số/'/-/space, gộp khoảng trắng
create or replace function public.vle_grammar_norm(s text) returns text
language sql immutable as $$
  select btrim(regexp_replace(regexp_replace(translate(lower(coalesce(s, '')), '’`', ''''''), '[^a-z0-9'' -]', '', 'g'), '\s+', ' ', 'g')) $$;

-- p_events: [{event_id, id (exercise), version (bài học), response, independent}] tối đa 100, theo thứ tự gửi.
-- Không có khoá (bài tự soát / version không tồn tại) => accepted false, không đổi lịch.
create or replace function public.vle_srs_grammar_review(p_events jsonb) returns jsonb
language plpgsql volatile security definer set search_path = public as $$
declare u uuid := vle_uid(); e jsonb; out jsonb := '[]'; r jsonb; d date := vle_srs_today(); k vle_grammar_keys; ok boolean;
begin
  if p_events is null or jsonb_typeof(p_events) <> 'array' or jsonb_array_length(p_events) > 100 then raise exception 'srs_bad_events'; end if;
  for e in select * from jsonb_array_elements(p_events) loop
    if jsonb_typeof(e) <> 'object' or jsonb_typeof(e->'version') <> 'number' or jsonb_typeof(e->'independent') <> 'boolean'
       or coalesce(e->>'id', '') !~ '^[a-z0-9-]{3,80}$' or coalesce(e->>'event_id', '') !~ '^[A-Za-z0-9:_.-]{8,200}$'
       or not (e ? 'response') then
      raise exception 'srs_bad_event';
    end if;
    select * into k from vle_grammar_keys where exercise_id = e->>'id' and lesson_version = (e->>'version')::int;
    if not found then
      out := out || jsonb_build_array(jsonb_build_object('event_id', e->>'event_id', 'accepted', false, 'reason', 'no_server_key'));
      continue;
    end if;
    if k.kind in ('mcq','error') then
      ok := jsonb_typeof(e->'response') = 'number' and (e->>'response')::numeric = (k.answer #>> '{}')::numeric;
    else
      ok := jsonb_typeof(e->'response') = 'string' and length(e->>'response') <= 500
            and exists (select 1 from jsonb_array_elements_text(k.answer) a where vle_grammar_norm(a) = vle_grammar_norm(e->>'response'));
    end if;
    r := vle_srs_apply(u, 'grammar', k.exercise_id, k.lesson_version, 'g:' || (e->>'event_id'),
                       case when ok then 'good' else 'again' end, (e->>'independent')::boolean, 'grammar_scored', d);
    out := out || jsonb_build_array(jsonb_build_object('event_id', e->>'event_id', 'correct', ok) || r);
  end loop;
  return out;
end $$;

-- ================= 2. Lỗi bài đầu vào vào lịch ôn =================
-- Khoá sự kiện theo (bài, version, câu, nội dung bài làm): nộp lại y hệt không tính thêm lần sai.
create or replace function public.vle_placement_enqueue(r vle_placement_results) returns void
language plpgsql volatile security definer set search_path = public as $$
declare x jsonb; d date := (r.created_at at time zone 'Asia/Ho_Chi_Minh')::date; h text := md5(r.responses::text);
begin
  for x in select * from jsonb_array_elements(coalesce(r.result->'errors', '[]')) loop
    if coalesce(x->>'item_id', '') = '' then continue; end if;
    begin
      perform vle_srs_apply(r.user_id, 'error', 'placement:' || r.assessment_id || '#' || (x->>'item_id'), r.version,
        'pl:' || r.assessment_id || ':' || r.version || ':' || (x->>'item_id') || ':' || h, 'again', true, 'error_scored', d);
    exception when others then
      if sqlerrm <> 'srs_out_of_order' then raise; end if;   -- lịch đã có ngày mới hơn: giữ nguyên
    end;
  end loop;
end $$;

create or replace function public.vle_placement_enqueue_trg() returns trigger
language plpgsql security definer set search_path = public as $$
begin perform vle_placement_enqueue(new); return new; end $$;
drop trigger if exists vle_placement_enqueue_after on public.vle_placement_results;
create trigger vle_placement_enqueue_after after insert on public.vle_placement_results
  for each row execute function public.vle_placement_enqueue_trg();

-- Bổ sung một lần cho các bài đầu vào đã nộp trước migration này (theo thứ tự thời gian; chạy lại không nhân đôi)
do $$ declare r vle_placement_results; begin
  for r in select * from vle_placement_results order by user_id, created_at loop perform vle_placement_enqueue(r); end loop;
end $$;

-- Danh sách câu đầu vào đang cần ôn (đến hạn hoặc chưa), kèm metadata công khai; KHÔNG trả khoá.
create or replace function public.vle_placement_due() returns jsonb
language sql stable security definer set search_path = public as $$
  select coalesce(jsonb_agg(jsonb_build_object('assessment_id', split_part(substr(s.item_id, 11), '#', 1),
      'version', s.item_version, 'id', split_part(s.item_id, '#', 2), 'due_date', s.due_date, 'lapses', s.lapses,
      'skill', q->>'skill', 'level', q->>'level', 'tag', q->>'tag') order by s.due_date, s.item_id), '[]')
  from vle_srs_states s
  join vle_placement_keys k on k.assessment_id = split_part(substr(s.item_id, 11), '#', 1) and k.version = s.item_version
  left join lateral (select x from jsonb_array_elements(k.questions) x where x->>'id' = split_part(s.item_id, '#', 2)) qq(q) on true
  where s.user_id = vle_uid() and s.kind = 'error' and s.item_id like 'placement:%' and not s.resolved $$;

-- Ôn lại câu đầu vào: p_events [{event_id, assessment_id, version, id, selected_index}]. Chỉ câu đang có trong lịch của chính mình.
create or replace function public.vle_placement_review(p_events jsonb) returns jsonb
language plpgsql volatile security definer set search_path = public as $$
declare u uuid := vle_uid(); e jsonb; out jsonb := '[]'; r jsonb; d date := vle_srs_today(); k vle_placement_keys; key jsonb; item text; ok boolean;
begin
  if p_events is null or jsonb_typeof(p_events) <> 'array' or jsonb_array_length(p_events) > 50 then raise exception 'srs_bad_events'; end if;
  for e in select * from jsonb_array_elements(p_events) loop
    if jsonb_typeof(e) <> 'object' or jsonb_typeof(e->'version') <> 'number' or jsonb_typeof(e->'selected_index') <> 'number'
       or (e->>'selected_index')::numeric not in (0,1,2,3)
       or coalesce(e->>'id', '') !~ '^[A-Za-z0-9_.-]{1,80}$' or coalesce(e->>'assessment_id', '') !~ '^[A-Za-z0-9_.-]{1,80}$'
       or coalesce(e->>'event_id', '') !~ '^[A-Za-z0-9:_.-]{8,200}$' then
      raise exception 'srs_bad_event';
    end if;
    item := 'placement:' || (e->>'assessment_id') || '#' || (e->>'id');
    if not exists (select 1 from vle_srs_states where user_id = u and kind = 'error' and item_id = item and item_version = (e->>'version')::int) then
      raise exception 'not_in_review';
    end if;
    select * into k from vle_placement_keys where assessment_id = e->>'assessment_id' and version = (e->>'version')::int;
    select x into key from jsonb_array_elements(k.keys) x where x->>'id' = e->>'id';
    if key is null then raise exception 'not_in_review'; end if;
    ok := (e->>'selected_index')::int = (key->>'answer_index')::int;
    r := vle_srs_apply(u, 'error', item, k.version, 'plr:' || (e->>'event_id'), case when ok then 'good' else 'again' end, true, 'error_scored', d);
    out := out || jsonb_build_array(jsonb_build_object('event_id', e->>'event_id', 'id', e->>'id', 'correct', ok,
      'answer', (key->>'answer_index')::int, 'explain_vi', key->>'explain_vi') || r);
  end loop;
  return out;
end $$;

revoke all on function public.vle_grammar_norm(text), public.vle_srs_grammar_review(jsonb), public.vle_placement_enqueue(vle_placement_results),
  public.vle_placement_enqueue_trg(), public.vle_placement_due(), public.vle_placement_review(jsonb) from public, anon, authenticated;
grant execute on function public.vle_srs_grammar_review(jsonb), public.vle_placement_due(), public.vle_placement_review(jsonb) to authenticated;
