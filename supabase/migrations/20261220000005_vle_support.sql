-- VSTEP Learning Engine – migration 005 (Claude, 20/12/2026)
-- Hỗ trợ sau khi nộp bài Nói/Viết: dàn ý, cụm từ, checklist tự kiểm và bài mẫu minh hoạ.
-- Nội dung này KHÔNG nằm trong repo (gói riêng của Đốm); nạp bằng seed riêng sau khi chạy migration này.
-- Chạy SAU 004. Chỉ thêm: 1 bảng mới + định nghĩa lại vle_attempt_review (cùng chữ ký, thêm khoá 'support').

begin;

create table if not exists public.vle_unit_support (
  unit_id text not null,
  unit_version integer not null,
  guide jsonb,            -- {outline_vi, phrases[], checklist[]}
  model jsonb,            -- {level_estimate, answer, note?}: bài mẫu minh hoạ, không phải đáp án chuẩn
  source text,            -- lô bàn giao, ví dụ 'lot11'
  created_at timestamptz not null default now(),
  primary key (unit_id, unit_version),
  foreign key (unit_id, unit_version) references public.vle_units(id, version) on delete cascade,
  check (guide is not null or model is not null)
);
alter table public.vle_unit_support enable row level security;
-- không có policy nào: anon/authenticated không đọc trực tiếp được; chỉ đi qua vle_attempt_review sau khi nộp
revoke all on public.vle_unit_support from anon, authenticated;

-- ---------- GET attempts/:id/review (như 003, thêm 'support' cho Nói/Viết) ----------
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
    return vle_attempt_json(a.id) || jsonb_build_object('unit', un.public_payload, 'questions', qs,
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
  return vle_attempt_json(a.id) || jsonb_build_object('unit', un.public_payload, 'response', resp, 'assessments', asm)
    || case when sup is not null then jsonb_build_object('support', sup) else '{}'::jsonb end;
end $$;

revoke all on function public.vle_attempt_review(uuid) from public, anon;
grant execute on function public.vle_attempt_review(uuid) to authenticated;

commit;
