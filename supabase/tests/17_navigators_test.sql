-- ============================================================================
-- Appointing Navigators, and what the role buys.
-- ============================================================================
\set ON_ERROR_STOP on
\pset pager off
reset role;
reset app.current_user_id;

insert into auth.users (id, email) values
  ('ca100000-0000-0000-0000-00000000001a','ntrip@t'),
  ('ca200000-0000-0000-0000-00000000002a','nnav@t'),
  ('ca300000-0000-0000-0000-00000000003a','ncrew@t'),
  ('ca400000-0000-0000-0000-00000000004a','ncand@t');

update public.profiles set full_name='NavCrew', profile_type='GROUP', group_size=8,
  trip_capacity=8, trip_title='Nav Trip', is_onboarded=true, approvals_required=50
  where id='ca100000-0000-0000-0000-00000000001a';
update public.profiles set full_name='Nav', profile_type='SOLO', age=30, is_onboarded=true where id='ca200000-0000-0000-0000-00000000002a';
update public.profiles set full_name='Crew', profile_type='SOLO', age=31, is_onboarded=true where id='ca300000-0000-0000-0000-00000000003a';
update public.profiles set full_name='Cand', profile_type='SOLO', age=32, is_onboarded=true where id='ca400000-0000-0000-0000-00000000004a';

insert into public.swipes (swiper_id, target_id, direction) values
  ('ca200000-0000-0000-0000-00000000002a','ca100000-0000-0000-0000-00000000001a','LIKE'),
  ('ca300000-0000-0000-0000-00000000003a','ca100000-0000-0000-0000-00000000001a','LIKE');
select public.test_trip_accepts('ca100000-0000-0000-0000-00000000001a');

select 'V1 everyone starts as crew' as test,
       (select count(*) = 2 from public.trip_members
         where group_id='ca100000-0000-0000-0000-00000000001a' and role='CREW') as passed;

-- The organizer appoints one.
set role authenticated;
set app.current_user_id = 'ca100000-0000-0000-0000-00000000001a';
select public.set_trip_member_role('ca100000-0000-0000-0000-00000000001a','ca200000-0000-0000-0000-00000000002a', true);
reset role;

select 'V2 the organizer can appoint a Navigator' as test,
       (select role = 'NAVIGATOR' from public.trip_members
         where group_id='ca100000-0000-0000-0000-00000000001a'
           and member_id='ca200000-0000-0000-0000-00000000002a') as passed;

-- Crew cannot appoint anybody, including themselves.
set role authenticated;
set app.current_user_id = 'ca300000-0000-0000-0000-00000000003a';
do $$
begin
  begin
    perform public.set_trip_member_role('ca100000-0000-0000-0000-00000000001a','ca300000-0000-0000-0000-00000000003a', true);
    raise exception 'APPOINT_SHOULD_HAVE_FAILED';
  exception when others then
    if sqlerrm = 'APPOINT_SHOULD_HAVE_FAILED' then raise; end if;
  end;
end $$;
reset role;
select 'V3 crew cannot promote themselves' as test, true as passed;

-- A Navigator cannot appoint either: that is how a roster gets captured.
set role authenticated;
set app.current_user_id = 'ca200000-0000-0000-0000-00000000002a';
do $$
begin
  begin
    perform public.set_trip_member_role('ca100000-0000-0000-0000-00000000001a','ca300000-0000-0000-0000-00000000003a', true);
    raise exception 'APPOINT_SHOULD_HAVE_FAILED';
  exception when others then
    if sqlerrm = 'APPOINT_SHOULD_HAVE_FAILED' then raise; end if;
  end;
end $$;
reset role;
select 'V4 a Navigator cannot appoint more Navigators' as test, true as passed;

-- The bar is everyone, but a Navigator settles it alone.
reset role;
insert into public.swipes (swiper_id, target_id, direction)
values ('ca400000-0000-0000-0000-00000000004a','ca100000-0000-0000-0000-00000000001a','LIKE');

select 'V5 the request is waiting' as test,
       (select status='PENDING' from public.trip_invites
         where solo_id='ca400000-0000-0000-0000-00000000004a') as passed;

set role authenticated;
set app.current_user_id = 'ca200000-0000-0000-0000-00000000002a';
select public.vote_on_trip_invite(
  (select id from public.trip_invites where solo_id='ca400000-0000-0000-0000-00000000004a'), true);
reset role;
reset app.current_user_id;

select 'V6 a Navigator yes admits them despite the bar' as test,
       (select status='APPROVED' from public.trip_invites
         where solo_id='ca400000-0000-0000-0000-00000000004a') as passed;

select 'V7 and they are aboard' as test,
       (select count(*) = 1 from public.trip_members
         where group_id='ca100000-0000-0000-0000-00000000001a'
           and member_id='ca400000-0000-0000-0000-00000000004a') as passed;

-- Demotion puts the power back.
set role authenticated;
set app.current_user_id = 'ca100000-0000-0000-0000-00000000001a';
select public.set_trip_member_role('ca100000-0000-0000-0000-00000000001a','ca200000-0000-0000-0000-00000000002a', false);

select 'V8 the roster says who settles requests' as test,
       (select count(*) = 1 from public.list_trip_members('ca100000-0000-0000-0000-00000000001a')
         where is_navigator) as passed;
reset role;
reset app.current_user_id;
