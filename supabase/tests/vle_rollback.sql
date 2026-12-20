-- ROLLBACK VSTEP Learning Engine (001 + 003). XOÁ TOÀN BỘ dữ liệu vle_*: chỉ chạy ở staging, hoặc khi chủ dự án đồng ý và đã sao lưu.
-- Không đụng bảng cũ của web (docs, groups, group_members, shared). File ghi âm trong bucket vle-audio phải xoá trong Storage trước.
begin;
drop policy if exists vle_audio_owner_select on storage.objects;
drop policy if exists vle_audio_owner_insert on storage.objects;
drop policy if exists vle_audio_owner_delete on storage.objects;
delete from storage.buckets where id = 'vle-audio' and not exists (select 1 from storage.objects where bucket_id = 'vle-audio');
drop function if exists public.vle_is_pilot(), public.vle_ai_claim(uuid,uuid,text,text,integer), public.vle_ai_release(uuid,uuid,text,text), public.vle_ai_release(uuid,uuid,text),
  public.vle_ai_quota(uuid,text,integer), public.vle_admin_pilot(text,boolean), public.vle_admin_pilot_list(),
  public.vle_save_ai_assessment(uuid,uuid,jsonb,text,boolean,text);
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
