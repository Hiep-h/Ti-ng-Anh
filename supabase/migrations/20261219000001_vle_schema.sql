-- Additive migration for Supabase PostgreSQL. Review against existing repo first.
begin;
create table if not exists public.vle_families (
  family_id text primary key,
  split text not null check (split in ('practice','mock','holdout'))
);
create table if not exists public.vle_units (
  id text not null,
  version integer not null check (version>0),
  family_id text not null references public.vle_families(family_id),
  skill text not null check (skill in ('reading','listening','speaking','writing')),
  part integer,
  topic text not null,
  status text not null check (status in ('draft','reviewed','pilot','published','retired')),
  public_payload jsonb not null check (jsonb_typeof(public_payload)='object'),
  created_at timestamptz not null default now(),
  primary key(id,version)
);
-- Contains answers, evidence, explanations, transcripts, rubric/internal editorial material.
create table if not exists public.vle_unit_private (
  unit_id text not null,
  unit_version integer not null,
  private_payload jsonb not null check(jsonb_typeof(private_payload)='object'),
  primary key(unit_id,unit_version),
  foreign key(unit_id,unit_version) references public.vle_units(id,version)
);
create table if not exists public.vle_reference_records (
  dataset text not null,
  kind text not null check(kind in ('topic','occurrence','source','metadata','blueprint')),
  id text not null,
  payload jsonb not null,
  primary key(dataset,kind,id)
);
create table if not exists public.vle_learner_profiles (
  user_id uuid primary key references auth.users(id) on delete cascade,
  goal_level text check(goal_level in ('A1','A2','B1','B2','C1')),
  goal_date date,
  preferred_daily_minutes integer check(preferred_daily_minutes between 1 and 480),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
-- Write through server only. Never trust learner IDs or scores from client.
create table if not exists public.vle_attempts (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  unit_id text not null,
  unit_version integer not null,
  mode text not null check(mode in ('practice','pilot','mock','diagnostic')),
  status text not null default 'in_progress' check(status in ('in_progress','submitted','graded','abandoned')),
  started_at timestamptz not null default now(),
  submitted_at timestamptz,
  duration_ms bigint check(duration_ms>=0),
  hints_used integer not null default 0 check(hints_used>=0),
  first_unassisted boolean not null default false,
  raw_correct integer check(raw_correct>=0),
  raw_total integer check(raw_total>0),
  estimated_score numeric(5,2) check(estimated_score between 0 and 10),
  scoring_version text,
  grading_status text not null default 'pending' check(grading_status in ('pending','auto','ai_provisional','human_reviewed','unassessed')),
  idempotency_key text not null,
  unique(user_id,idempotency_key),
  unique(id,user_id),
  foreign key(unit_id,unit_version) references public.vle_units(id,version),
  check(raw_correct is null or (raw_total is not null and raw_correct<=raw_total)),
  check(submitted_at is null or submitted_at>=started_at)
);
create table if not exists public.vle_responses (
  attempt_id uuid not null,
  user_id uuid not null,
  question_id text not null,
  selected_index integer check(selected_index between 0 and 3),
  response_text text,
  -- Optional private storage object key, never a public URL. Server checks ownership.
  audio_object_key text,
  elapsed_ms bigint check(elapsed_ms>=0),
  is_correct boolean,
  feedback jsonb,
  tags text[] not null default '{}',
  created_at timestamptz not null default now(),
  primary key(attempt_id,question_id),
  foreign key(attempt_id,user_id) references public.vle_attempts(id,user_id) on delete cascade
);
create table if not exists public.vle_error_reviews (
  user_id uuid not null references auth.users(id) on delete cascade,
  unit_id text not null,
  unit_version integer not null,
  question_id text not null,
  error_tag text not null,
  error_count integer not null default 1 check(error_count>0),
  last_attempt_id uuid not null,
  due_at timestamptz not null default now(),
  mastery text not null default 'new' check(mastery in ('new','reviewing','mastered')),
  updated_at timestamptz not null default now(),
  primary key(user_id,unit_id,unit_version,question_id,error_tag),
  foreign key(unit_id,unit_version) references public.vle_units(id,version),
  foreign key(last_attempt_id,user_id) references public.vle_attempts(id,user_id) on delete cascade
);
create table if not exists public.vle_assessments (
  id uuid primary key default gen_random_uuid(),
  attempt_id uuid not null,
  user_id uuid not null,
  rubric_version text not null,
  assessor_kind text not null check(assessor_kind in ('ai','human')),
  model_version text,
  criteria jsonb not null check(jsonb_typeof(criteria)='array'),
  estimated_score numeric(5,2) check(estimated_score between 0 and 10),
  feedback jsonb not null default '{}',
  created_at timestamptz not null default now(),
  foreign key(attempt_id,user_id) references public.vle_attempts(id,user_id) on delete cascade
);
create index if not exists vle_attempts_history_idx on public.vle_attempts(user_id,started_at desc);
create index if not exists vle_attempts_unit_idx on public.vle_attempts(user_id,unit_id,unit_version,status);
create index if not exists vle_review_due_idx on public.vle_error_reviews(user_id,due_at);
create index if not exists vle_units_filter_idx on public.vle_units(skill,status,topic);

-- No browser-facing keys, transcripts, reference sources, or direct writes.
alter table public.vle_families enable row level security;
alter table public.vle_units enable row level security;
alter table public.vle_unit_private enable row level security;
alter table public.vle_reference_records enable row level security;
alter table public.vle_learner_profiles enable row level security;
alter table public.vle_attempts enable row level security;
alter table public.vle_responses enable row level security;
alter table public.vle_error_reviews enable row level security;
alter table public.vle_assessments enable row level security;

revoke all on public.vle_families, public.vle_units,public.vle_unit_private,public.vle_reference_records,
 public.vle_learner_profiles,public.vle_attempts,public.vle_responses,public.vle_error_reviews,public.vle_assessments
 from public,anon,authenticated;
grant select on public.vle_units,public.vle_learner_profiles,public.vle_attempts,public.vle_responses,public.vle_error_reviews,public.vle_assessments to authenticated;
grant all on public.vle_families,public.vle_units,public.vle_unit_private,public.vle_reference_records,
 public.vle_learner_profiles,public.vle_attempts,public.vle_responses,public.vle_error_reviews,public.vle_assessments to service_role;
drop policy if exists vle_units_published_read on public.vle_units;
create policy vle_units_published_read on public.vle_units for select to authenticated using(status='published');
drop policy if exists vle_profile_owner_read on public.vle_learner_profiles;
create policy vle_profile_owner_read on public.vle_learner_profiles for select to authenticated using(auth.uid()=user_id);
drop policy if exists vle_attempt_owner_read on public.vle_attempts;
create policy vle_attempt_owner_read on public.vle_attempts for select to authenticated using(auth.uid()=user_id);
drop policy if exists vle_response_owner_read on public.vle_responses;
create policy vle_response_owner_read on public.vle_responses for select to authenticated using(auth.uid()=user_id);
drop policy if exists vle_error_owner_read on public.vle_error_reviews;
create policy vle_error_owner_read on public.vle_error_reviews for select to authenticated using(auth.uid()=user_id);
drop policy if exists vle_assessment_owner_read on public.vle_assessments;
create policy vle_assessment_owner_read on public.vle_assessments for select to authenticated using(auth.uid()=user_id);
commit;
