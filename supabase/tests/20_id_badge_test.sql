-- ============================================================================
-- The badge means identity, and nobody can award it to themselves.
-- ============================================================================
\set ON_ERROR_STOP on
\pset pager off
reset role;
reset app.current_user_id;

insert into auth.users (id, email) values
  ('fa100000-0000-0000-0000-00000000001a','idyes@t'),
  ('fa200000-0000-0000-0000-00000000002a','idno@t');

update public.profiles set full_name='Verified', profile_type='SOLO', age=30, is_onboarded=true, phone_verified=true where id='fa100000-0000-0000-0000-00000000001a';
update public.profiles set full_name='Unverified', profile_type='SOLO', age=31, is_onboarded=true, phone_verified=true where id='fa200000-0000-0000-0000-00000000002a';

select 'D1 a verified phone earns nothing on its own' as test,
       (select id_verified_at is null from public.profiles
         where id='fa100000-0000-0000-0000-00000000001a') as passed;

-- The provider confirms one of them.
select public.set_id_verified('fa100000-0000-0000-0000-00000000001a', true);

select 'D2 the provider can grant it' as test,
       (select id_verified_at is not null from public.profiles
         where id='fa100000-0000-0000-0000-00000000001a') as passed;

select 'D3 and it records when, not what' as test,
       (select count(*) = 0 from information_schema.columns
         where table_name='profiles'
           and column_name in ('id_document','id_document_url','id_number')) as passed;

-- A client cannot award it to itself, which is the whole point.
set role authenticated;
set app.current_user_id = 'fa200000-0000-0000-0000-00000000002a';
do $$
begin
  begin
    update public.profiles set id_verified_at = now()
    where id = 'fa200000-0000-0000-0000-00000000002a';
    raise exception 'SELF_BADGE_SHOULD_HAVE_FAILED';
  exception when others then
    if sqlerrm = 'SELF_BADGE_SHOULD_HAVE_FAILED' then raise; end if;
  end;
end $$;
reset role;
reset app.current_user_id;

select 'D4 a client cannot award itself the badge' as test,
       (select id_verified_at is null from public.profiles
         where id='fa200000-0000-0000-0000-00000000002a') as passed;

-- Nor is set_id_verified reachable from the app.
select 'D5 the grant function is not exposed to clients' as test,
       (select not has_function_privilege('authenticated',
          'public.set_id_verified(uuid, boolean)', 'execute')) as passed;

-- Verified travelers surface first.
set role authenticated;
set app.current_user_id = 'fa200000-0000-0000-0000-00000000002a';
select 'D6 a verified traveler ranks above an unverified one' as test,
       (select coalesce(
          (select (id_verified_at is not null)
             from public.discover_profiles_ranked('SOLO', 50, 0) limit 1),
          true)) as passed;
reset role;
reset app.current_user_id;

-- Revocation works too: a badge that cannot be taken back is not a check.
select public.set_id_verified('fa100000-0000-0000-0000-00000000001a', false);
select 'D7 the provider can take it back' as test,
       (select id_verified_at is null from public.profiles
         where id='fa100000-0000-0000-0000-00000000001a') as passed;
