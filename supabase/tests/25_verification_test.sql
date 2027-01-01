-- ============================================================================
-- Earning the badges: who can set them, and how a check ends.
-- ============================================================================
\set ON_ERROR_STOP on
\pset pager off
reset role;
reset app.current_user_id;

insert into auth.users (id, email) values
  ('fb100000-0000-0000-0000-00000000001b','v1@t'),
  ('fb200000-0000-0000-0000-00000000002b','v2@t'),
  ('fb300000-0000-0000-0000-00000000003b','v3@t');
update public.profiles set full_name='V', profile_type='SOLO', age=30, is_onboarded=true
where id in ('fb100000-0000-0000-0000-00000000001b','fb200000-0000-0000-0000-00000000002b','fb300000-0000-0000-0000-00000000003b');

insert into public.verification_requests (id, profile_id, wants_registry, consent_version) values
  ('fbaa0000-0000-0000-0000-000000000001','fb100000-0000-0000-0000-00000000001b', true, 't'),
  ('fbaa0000-0000-0000-0000-000000000002','fb200000-0000-0000-0000-00000000002b', true, 't'),
  ('fbaa0000-0000-0000-0000-000000000003','fb300000-0000-0000-0000-00000000003b', false, 't');

select public.settle_verification('fbaa0000-0000-0000-0000-000000000001','passed',null,'clear');
select 'C1 a clear check earns both badges' as test,
  (select id_verified_at is not null and registry_checked_at is not null
   from public.profiles where id='fb100000-0000-0000-0000-00000000001b') as passed;

select public.settle_verification('fbaa0000-0000-0000-0000-000000000001','processing');
select 'C2 a late event does not reopen an outcome' as test,
  (select status = 'passed' from public.verification_requests
   where id='fbaa0000-0000-0000-0000-000000000001') as passed;

select public.settle_verification('fbaa0000-0000-0000-0000-000000000002','passed',null,'review');
select 'C3 a record found earns the ID badge and no registry badge' as test,
  (select id_verified_at is not null and registry_checked_at is null
   from public.profiles where id='fb200000-0000-0000-0000-00000000002b') as passed;

select public.resolve_registry_check('fbaa0000-0000-0000-0000-000000000002', true);
select 'C4 a person can clear it' as test,
  (select registry_checked_at is not null
   from public.profiles where id='fb200000-0000-0000-0000-00000000002b') as passed;

do $$
begin
  begin
    perform public.resolve_registry_check('fbaa0000-0000-0000-0000-000000000002', false);
    raise exception 'SHOULD_HAVE_FAILED';
  exception when others then
    if sqlerrm = 'SHOULD_HAVE_FAILED' then raise; end if;
  end;
end $$;
select 'C5 but only while it is waiting' as test, true as passed;

select public.settle_verification('fbaa0000-0000-0000-0000-000000000003','refused','under_18');
select 'C6 an under-18 ID is refused and reported' as test,
  (select id_verified_at is null from public.profiles where id='fb300000-0000-0000-0000-00000000003b')
  and (select count(*) = 1 from public.reports
       where reported_id='fb300000-0000-0000-0000-00000000003b' and reason='UNDERAGE') as passed;

-- The app's own role, trying each way in.
set role authenticated;
set app.current_user_id = 'fb300000-0000-0000-0000-00000000003b';
do $$
begin
  begin
    update public.profiles set registry_checked_at = now()
    where id = 'fb300000-0000-0000-0000-00000000003b';
    raise exception 'SHOULD_HAVE_FAILED';
  exception when others then
    if sqlerrm = 'SHOULD_HAVE_FAILED' then raise; end if;
  end;
  begin
    perform 1 from public.verification_requests;
    raise exception 'SHOULD_HAVE_FAILED';
  exception when insufficient_privilege then null;
  end;
end $$;
delete from public.profiles where id = 'fb300000-0000-0000-0000-00000000003b';
do $$
begin
  insert into public.profiles (id, profile_type, id_verified_at)
  values ('fb300000-0000-0000-0000-00000000003b', 'SOLO', now());
  raise exception 'SHOULD_HAVE_FAILED';
exception when others then
  if sqlerrm not like 'verification is set by%' then raise; end if;
end $$;
-- An ordinary insert still works.
insert into public.profiles (id, profile_type) values ('fb300000-0000-0000-0000-00000000003b', 'SOLO');
reset role;
reset app.current_user_id;
select 'C7 a client cannot award itself a badge by update or by insert' as test,
  (select id_verified_at is null and registry_checked_at is null
   from public.profiles where id='fb300000-0000-0000-0000-00000000003b') as passed;
select 'C8 the request outlives the profile, naming nobody' as test,
  (select profile_id is null from public.verification_requests
   where id='fbaa0000-0000-0000-0000-000000000003') as passed;
select 'C9 the settling functions are not exposed to clients' as test,
  not has_function_privilege('authenticated','public.settle_verification(uuid,text,text,text)','execute')
  and not has_function_privilege('authenticated','public.resolve_registry_check(uuid,boolean)','execute') as passed;
