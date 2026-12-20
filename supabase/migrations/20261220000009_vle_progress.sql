-- Lô 27 — Tiến độ luyện tập 7 ngày (không AI). Port của tools/vstep_progress.py sang RPC theo auth.uid().
-- Nguồn duy nhất là dữ liệu máy chủ: vle_attempts (đã nộp, chấm ở server), vle_units (family), vle_responses
-- (ghi âm đã lưu), vle_daily_plans (kế hoạch khoá ở server). Không nhận số liệu tổng hợp từ client.
-- Ngày = submitted_at AT TIME ZONE 'Asia/Ho_Chi_Minh' (không tin cột ngày do client gửi).
-- Đây là HOẠT ĐỘNG luyện tập, không phải năng lực, không CEFR, không dự báo đỗ; W/S luôn score null.
-- Tách hoàn toàn khỏi readiness L25 (vle_form_report). Chỉ đọc, không ghi, không gọi AI.
begin;

-- R/L: đúng/tổng của các lần nộp ĐẦU TIÊN theo family, không gợi ý, không làm lại; đủ ≥2 family và đủ số câu mới có %.
create or replace function public.vle_progress_rl(z jsonb, min_q integer) returns jsonb
language sql immutable set search_path = public as $$
  select jsonb_build_object(
    'submitted', coalesce((z->>'submitted')::int, 0), 'distinct_families', coalesce((z->>'fams')::int, 0),
    'independent_families', coalesce((z->>'indep_fams')::int, 0),
    'correct', coalesce((z->>'c')::int, 0), 'questions', coalesce((z->>'q')::int, 0),
    'accuracy_pct', case when coalesce((z->>'indep_fams')::int, 0) >= 2 and coalesce((z->>'q')::int, 0) >= min_q
                         then round(100.0 * (z->>'c')::numeric / (z->>'q')::numeric, 1) end,
    'evidence', case when coalesce((z->>'indep_fams')::int, 0) >= 2 and coalesce((z->>'q')::int, 0) >= min_q
                     then 'practice_accuracy' else 'insufficient_evidence' end)
$$;

create or replace function public.vle_progress_window(u uuid, lo date, hi date) returns jsonb
language sql stable security definer set search_path = public as $$
  with sub as (
    select a.id, a.unit_id, a.unit_version, a.hints_used, a.is_retry, a.raw_correct, a.raw_total, a.submitted_at,
           un.skill, un.family_id, (a.submitted_at at time zone 'Asia/Ho_Chi_Minh')::date as d
    from vle_attempts a join vle_units un on un.id = a.unit_id and un.version = a.unit_version
    where a.user_id = u and a.status in ('submitted','graded') and a.submitted_at is not null
      and a.mode in ('practice','mock','diagnostic')
  ),
  -- lần nộp sớm nhất của mỗi family trong TOÀN BỘ lịch sử (timestamp gốc, hoà thì theo id)
  firsts as (
    select distinct on (skill, family_id) id from sub order by skill, family_id, submitted_at, id
  ),
  w as (select * from sub where d between lo and hi),
  rl as (
    select w.skill,
           count(*) as submitted, count(distinct w.family_id) as fams,
           count(*) filter (where e.ok) as indep_fams,
           coalesce(sum(w.raw_correct) filter (where e.ok), 0) as c,
           coalesce(sum(w.raw_total) filter (where e.ok), 0) as q
    from w cross join lateral (select (w.id in (select id from firsts) and w.hints_used = 0 and not w.is_retry
                                        and w.raw_total is not null and w.raw_correct is not null) as ok) e
    where w.skill in ('reading','listening') group by w.skill
  ),
  ws as (
    select w.skill, count(*) as submitted, count(distinct w.family_id) as fams,
           count(*) filter (where exists (select 1 from vle_responses r where r.attempt_id = w.id and r.audio_object_key is not null)) as rec
    from w where w.skill in ('writing','speaking') group by w.skill
  )
  select jsonb_build_object(
    'active_days', (select count(distinct d) from w),
    'submissions', (select count(*) from w),
    'skills', jsonb_build_object(
      'reading', vle_progress_rl((select to_jsonb(rl) from rl where skill = 'reading'), 20),
      'listening', vle_progress_rl((select to_jsonb(rl) from rl where skill = 'listening'), 15),
      'writing', jsonb_build_object('submitted', coalesce((select submitted from ws where skill = 'writing'), 0),
                   'distinct_families', coalesce((select fams from ws where skill = 'writing'), 0),
                   'self_checked', null, 'score', null, 'evidence', 'activity_only_not_proficiency'),
      'speaking', jsonb_build_object('submitted', coalesce((select submitted from ws where skill = 'speaking'), 0),
                   'distinct_families', coalesce((select fams from ws where skill = 'speaking'), 0),
                   'recordings', coalesce((select rec from ws where skill = 'speaking'), 0),
                   'self_checked', null, 'score', null, 'evidence', 'activity_only_not_proficiency')))
$$;

create or replace function public.vle_progress_week() returns jsonb
language plpgsql stable security definer set search_path = public as $$
declare u uuid := vle_uid(); t date := vle_srs_today(); cur jsonb; prev jsonb; plan jsonb; rec jsonb := '[]'; s text; c jsonb; p jsonb;
begin
  if u is null then raise exception 'not_authenticated'; end if;
  cur := vle_progress_window(u, t - 6, t);
  prev := vle_progress_window(u, t - 13, t - 7);
  -- kế hoạch: chỉ các ngày có kế hoạch khoá ở server trong 7 ngày; skipped không tính là xong
  select jsonb_build_object('days', count(*) filter (where n > 0), 'assigned', coalesce(sum(n), 0), 'done', coalesce(sum(k), 0),
           'completion_pct', case when sum(n) > 0 then round(100.0 * sum(k) / sum(n), 1) end)
    into plan
    from (select jsonb_array_length(dp.plan->'tasks') as n,
                 (select count(*) from jsonb_array_elements(dp.plan->'tasks') x where x->>'state' = 'done') as k
          from vle_daily_plans dp where dp.user_id = u and dp.local_date between t - 6 and t) z;
  cur := cur || jsonb_build_object('plan', plan);
  foreach s in array array['reading','listening'] loop
    c := cur->'skills'->s; p := prev->'skills'->s;
    cur := jsonb_set(cur, array['skills', s, 'delta_pp'],
      case when c->'accuracy_pct' <> 'null' and p->'accuracy_pct' <> 'null'
           then to_jsonb(round((c->>'accuracy_pct')::numeric - (p->>'accuracy_pct')::numeric, 1)) else 'null'::jsonb end);
    if c->'accuracy_pct' = 'null' then
      rec := rec || jsonb_build_object('skill', s, 'action', 'collect_fresh_practice', 'reason', 'insufficient_independent_questions');
    elsif (c->>'accuracy_pct')::numeric < 70 then
      rec := rec || jsonb_build_object('skill', s, 'action', 'review_errors_then_fresh_practice', 'reason', 'practice_accuracy_below_70');
    end if;
  end loop;
  foreach s in array array['writing','speaking'] loop
    if (cur->'skills'->s->>'distinct_families')::int < 2 then
      rec := rec || jsonb_build_object('skill', s, 'action', 'complete_two_distinct_tasks', 'reason', 'weekly_activity_target');
    end if;
  end loop;
  return jsonb_build_object('today', t, 'current', cur, 'previous', prev, 'recommendations', rec,
    'window_days', 7, 'history_complete', true, 'api_calls', 0, 'not_proficiency', true, 'not_cefr', true,
    'pass_prediction', null, 'policy_version', 1);
end $$;

revoke all on function public.vle_progress_window(uuid,date,date), public.vle_progress_rl(jsonb,integer) from public, anon, authenticated;
revoke all on function public.vle_progress_week() from public, anon;
grant execute on function public.vle_progress_week() to authenticated;
commit;
