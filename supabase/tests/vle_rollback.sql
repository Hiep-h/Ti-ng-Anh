-- ROLLBACK VSTEP Learning Engine (001 + 003). XOÁ TOÀN BỘ dữ liệu vle_*: chỉ chạy ở staging, hoặc khi chủ dự án đồng ý và đã sao lưu.
-- Không đụng bảng cũ của web (docs, groups, group_members, shared). File ghi âm trong bucket vle-audio phải xoá trong Storage trước.
begin;
drop function if exists public.vle_band_summary(jsonb,text[],integer,integer), public.vle_placement_info(),  -- 008
  public.vle_placement_submit(integer,jsonb,text,uuid[]), public.vle_form_minutes(text), public.vle_form_check(text,text[]),
  public.vle_form_list(), public.vle_form_start(text,text[],text), public.vle_form_session_json(uuid), public.vle_form_get(uuid),
  public.vle_form_attempt(uuid,text,integer), public.vle_form_report(uuid), public.vle_form_finish(uuid), public.vle_readiness(),
  public.vle_daily_get(), public.vle_daily_save(integer,integer,jsonb), public.vle_daily_step(integer,text,text,uuid),
  public.vle_daily_json(public.vle_daily_plans), public.vle_mastery();
drop table if exists public.vle_daily_plans, public.vle_form_sessions, public.vle_forms, public.vle_placement_results, public.vle_placement_keys;
drop policy if exists vle_audio_owner_select on storage.objects;
drop policy if exists vle_audio_owner_insert on storage.objects;
drop policy if exists vle_audio_owner_delete on storage.objects;
delete from storage.buckets where id = 'vle-audio' and not exists (select 1 from storage.objects where bucket_id = 'vle-audio');
drop function if exists public.vle_is_pilot(), public.vle_ai_claim(uuid,uuid,text,text,integer), public.vle_ai_release(uuid,uuid,text,text), public.vle_ai_release(uuid,uuid,text),
  public.vle_ai_quota(uuid,text,integer), public.vle_admin_pilot(text,boolean), public.vle_admin_pilot_list(),
  public.vle_save_ai_assessment(uuid,uuid,jsonb,text,boolean,text);
drop policy if exists vle_unit_audio_read on storage.objects;  -- 006
drop policy if exists vle_unit_audio_upload on storage.objects;
delete from storage.buckets where id = 'vle-unit-audio' and not exists (select 1 from storage.objects where bucket_id = 'vle-unit-audio');
drop function if exists public.vle_admin_audio_list(), public.vle_admin_attach_audio(text,integer,text), public.vle_can_upload_unit_audio(text),
  public.vle_can_read_unit_audio(text), public.vle_audio_approve(text,integer,text,text,numeric,text,text,jsonb),
  public.vle_unit_payload(text,integer,jsonb), public.vle_audio_ready(text,integer);
drop table if exists public.vle_unit_audio;
drop table if exists public.vle_unit_support;  -- 005
drop table if exists public.vle_ai_claims, public.vle_ai_usage, public.vle_pilot_users;
-- schema vle_backup giữ lại (bản sao lưu), xoá tay nếu chắc chắn
drop function if exists public.vle_list_units(text,integer,text,boolean), public.vle_start_attempt(text,integer,text,text,boolean),
  public.vle_get_attempt(uuid), public.vle_submit_attempt(uuid,jsonb,integer), public.vle_attempt_review(uuid),
  public.vle_assess_context(uuid,uuid), public.vle_save_ai_assessment(uuid,uuid,jsonb,text,boolean), public.vle_progress(),
  public.vle_review_due(), public.vle_update_profile(text,date,integer), public.vle_delete_my_data(),
  public.vle_admin_unit(text,integer), public.vle_admin_set_status(text,integer,text,text), public.vle_admin_reference(text),
  public.vle_attempt_json(uuid), public.vle_is_admin(), public.vle_uid();
drop table if exists public.vle_unit_reviews, public.vle_admins, public.vle_assessments, public.vle_error_reviews,
  public.vle_responses, public.vle_attempts, public.vle_learner_profiles, public.vle_reference_records,
  public.vle_unit_private, public.vle_units, public.vle_families;
commit;
