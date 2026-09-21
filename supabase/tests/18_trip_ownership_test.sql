-- ============================================================================
-- A traveler runs trips without becoming one.
--
-- Before 35 this whole file was impossible: a trip was an account, so running
-- one meant giving up your own profile, and a second trip meant a second login.
-- ============================================================================
\set ON_ERROR_STOP on
\pset pager off
reset role;
reset app.current_user_id;

insert into auth.users (id, email) values
  ('da100000-0000-0000-0000-00000000001a','organizer@t'),
  ('da200000-0000-0000-0000-00000000002a','joiner@t'),
  ('da300000-0000-0000-0000-00000000003a','other@t');

update public.profiles set full_name='Ana', profile_type='SOLO', age=31, is_onboarded=true where id='da100000-0000-0000-0000-00000000001a';
update public.profiles set full_name='Joiner', profile_type='SOLO', age=29, is_onboarded=true where id='da200000-0000-0000-0000-00000000002a';
update public.profiles set full_name='Other', profile_type='SOLO', age=33, is_onboarded=true where id='da300000-0000-0000-0000-00000000003a';

-- Ana starts two trips and stays Ana.
set role authenticated;
set app.current_user_id = 'da100000-0000-0000-0000-00000000001a';
select public.create_trip('Lisbon in March', array['Portugal'], 6, null, null, 2) as t1 \gset
select public.create_trip('Iceland Ring Road', array['Iceland'], 4, null, null, 1) as t2 \gset
reset role;

select 'O1 a traveler can start a trip' as test,
       (select count(*) = 1 from public.profiles
         where id = :'t1' and profile_type='GROUP' and trip_title='Lisbon in March') as passed;

select 'O2 and more than one' as test,
       (select count(*) = 2 from public.profiles
         where organizer_id = 'da100000-0000-0000-0000-00000000001a') as passed;

select 'O3 the organizer is still a traveler' as test,
       (select profile_type = 'SOLO' and full_name = 'Ana' from public.profiles
         where id = 'da100000-0000-0000-0000-00000000001a') as passed;

select 'O4 a trip has no login of its own' as test,
       (select count(*) = 0 from auth.users where id = :'t1') as passed;

select 'O5 the bar set at creation is kept' as test,
       (select approvals_required = 2 from public.profiles where id = :'t1') as passed;

-- Ana still settles her trip's requests, through the trip she runs.
set role authenticated;
set app.current_user_id = 'da100000-0000-0000-0000-00000000001a';
select 'O6 the organizer counts as aboard her own trip' as test,
       public.is_trip_member(:'t1', 'da100000-0000-0000-0000-00000000001a') as passed;
select 'O7 and settles requests on it' as test,
       public.is_trip_navigator(:'t1', 'da100000-0000-0000-0000-00000000001a') as passed;
select 'O8 but not on a trip she does not run' as test,
       not public.acts_for_trip(:'t1', 'da300000-0000-0000-0000-00000000003a') as passed;
reset role;

-- Joining works exactly as before, through the trip's id.
insert into public.swipes (swiper_id, target_id, direction)
values ('da200000-0000-0000-0000-00000000002a', :'t1', 'LIKE');

select 'O9 a request reaches the trip' as test,
       (select status='PENDING' from public.trip_invites
         where group_id = :'t1' and solo_id='da200000-0000-0000-0000-00000000002a') as passed;

-- The organizer answers as the trip, not as herself.
set role authenticated;
set app.current_user_id = 'da100000-0000-0000-0000-00000000001a';
select public.vote_on_trip_invite(
  (select id from public.trip_invites where group_id = :'t1'
    and solo_id='da200000-0000-0000-0000-00000000002a'), true);
reset role;
reset app.current_user_id;

select 'O10 the organizer admits them' as test,
       (select count(*) = 1 from public.trip_members
         where group_id = :'t1' and member_id='da200000-0000-0000-0000-00000000002a') as passed;

-- Somebody else cannot run Ana's trip.
set role authenticated;
set app.current_user_id = 'da300000-0000-0000-0000-00000000003a';
do $$
begin
  begin
    perform public.set_trip_member_role((select id from public.profiles where trip_title='Lisbon in March'),
                                        'da200000-0000-0000-0000-00000000002a', true);
    raise exception 'APPOINT_SHOULD_HAVE_FAILED';
  exception when others then
    if sqlerrm = 'APPOINT_SHOULD_HAVE_FAILED' then raise; end if;
  end;
end $$;
reset role;
reset app.current_user_id;
select 'O11 an outsider cannot run somebody else''s trip' as test, true as passed;

-- And a trip cannot start a trip.
set role authenticated;
select set_config('app.current_user_id', :'t1', false);
do $$
begin
  begin
    perform public.create_trip('Trip made by a trip');
    raise exception 'CREATE_SHOULD_HAVE_FAILED';
  exception when others then
    if sqlerrm = 'CREATE_SHOULD_HAVE_FAILED' then raise; end if;
  end;
end $$;
reset role;
reset app.current_user_id;
select 'O12 a trip cannot start a trip' as test, true as passed;

-- One traveler, two trips, and both of them under "Your trips". This is the
-- whole point of a trip not being an account: list_my_trips used to find the
-- one you ran by asking whether you *were* it, so a trip made with
-- create_trip() was invisible to the person who started it.
set role authenticated;
select set_config('app.current_user_id','da100000-0000-0000-0000-00000000001a',false);
select 'O13 both trips I run show up under my trips' as test,
       (select count(*) = 2 from public.list_my_trips() where is_organizer) as passed;
select 'O14 the crew list names the organizer, not the trip' as test,
       (select m.id = 'da100000-0000-0000-0000-00000000001a'::uuid
        from public.list_trip_members(
          (select group_id from public.list_my_trips() where is_organizer order by group_id limit 1)
        ) m where m.is_organizer) as passed;
reset role;
reset app.current_user_id;
