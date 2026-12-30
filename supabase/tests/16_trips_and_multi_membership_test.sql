\set ON_ERROR_STOP on
\pset pager off
reset role; reset app.current_user_id;

-- Trips as their own thing (migration 26): a solo traveler organizes, an
-- organizer runs several trips, and a traveler belongs to several trips at
-- once. Membership was never meant to be singular; these tests pin that.

insert into auth.users (id,email) values
  ('d1000000-0000-0000-0000-000000000001','morg@t'),
  ('d1000000-0000-0000-0000-000000000002','ma@t'),
  ('d1000000-0000-0000-0000-000000000003','mb@t'),
  ('d1000000-0000-0000-0000-000000000004','mlegacy@t');
update public.profiles set full_name='MOrg',profile_type='SOLO',age=31,is_onboarded=true where id='d1000000-0000-0000-0000-000000000001';
update public.profiles set full_name='MA',profile_type='SOLO',age=29,is_onboarded=true where id='d1000000-0000-0000-0000-000000000002';
update public.profiles set full_name='MB',profile_type='SOLO',age=27,is_onboarded=true where id='d1000000-0000-0000-0000-000000000003';
update public.profiles set full_name='MLegacy',profile_type='GROUP',trip_capacity=9,trip_title='Legacy Trip',is_onboarded=true where id='d1000000-0000-0000-0000-000000000004';

create temp table m_ctx (k text primary key, v uuid);

-- ---------------------------------------------------------------------------
-- A solo traveler organizes, without stopping being a solo traveler.
-- ---------------------------------------------------------------------------
set app.current_user_id='d1000000-0000-0000-0000-000000000001';
insert into m_ctx select 'trip1', public.create_trip('First Trip', '{Greece}', '{}', '$$', null, null, 4, false, null);
insert into m_ctx select 'trip2', public.create_trip('Second Trip', '{Japan}', '{}', '$$$', null, null, null, false, null);

select 'M1 a solo profile can organize a trip' as test,
       (select count(*) = 1 from public.trips
         where id = (select v from m_ctx where k='trip1')
           and organizer_id = 'd1000000-0000-0000-0000-000000000001') as passed;
select 'M2 and stays a solo traveler' as test,
       (select profile_type = 'SOLO' from public.profiles
         where id = 'd1000000-0000-0000-0000-000000000001') as passed;
select 'M3 and can organize a second trip at the same time' as test,
       (select count(*) = 2 from public.trips
         where organizer_id = 'd1000000-0000-0000-0000-000000000001') as passed;
select 'M4 both show in the organizer list as organized' as test,
       (select count(*) = 2 from public.list_my_trips() where is_organizer) as passed;

-- ---------------------------------------------------------------------------
-- Membership is plural: one traveler, several trips, simultaneously.
-- ---------------------------------------------------------------------------
set app.current_user_id='d1000000-0000-0000-0000-000000000002';
select 'M5 a trip that is not a profile can be asked to join' as test,
       (select status = 'PENDING_VOTE' from public.join_trip((select v from m_ctx where k='trip1'))) as passed;
select 'M6 and a second one right after' as test,
       (select status = 'PENDING_VOTE' from public.join_trip((select v from m_ctx where k='trip2'))) as passed;
select test_support.like_back();
select 'M7 the traveler is a member of both at once' as test,
       (select count(*) = 2 from public.trip_members
         where member_id = 'd1000000-0000-0000-0000-000000000002') as passed;
select 'M8 each join made its 1:1 match with the organizer' as test,
       (select count(*) = 1 from public.matches
         where user1_id = least('d1000000-0000-0000-0000-000000000001'::uuid, 'd1000000-0000-0000-0000-000000000002'::uuid)
           and user2_id = greatest('d1000000-0000-0000-0000-000000000001'::uuid, 'd1000000-0000-0000-0000-000000000002'::uuid)) as passed;
select 'M9 the member list shows both trips as joined, not organized' as test,
       (select count(*) = 2 from public.list_my_trips() where not is_organizer) as passed;

-- A legacy group trip is a third simultaneous membership, joined by swiping.
insert into public.swipes(swiper_id,target_id,direction)
  values ('d1000000-0000-0000-0000-000000000002','d1000000-0000-0000-0000-000000000004','LIKE');
select test_support.like_back();
select 'M10 a legacy trip is a third membership at the same time' as test,
       (select count(*) = 3 from public.trip_members
         where member_id = 'd1000000-0000-0000-0000-000000000002') as passed;
select 'M11 the legacy trip exists as a trips row under its own id' as test,
       (select count(*) = 1 from public.trips where id = 'd1000000-0000-0000-0000-000000000004') as passed;

-- The legacy organizer sees their own trip, as before.
set app.current_user_id='d1000000-0000-0000-0000-000000000004';
select 'M12 the legacy organizer still sees their trip as organized' as test,
       (select count(*) = 1 from public.list_my_trips() where is_organizer) as passed;

-- ---------------------------------------------------------------------------
-- Capacity and discovery on trips that are not profiles.
-- ---------------------------------------------------------------------------
set app.current_user_id='d1000000-0000-0000-0000-000000000001';
insert into m_ctx select 'trip3', public.create_trip('Tiny Trip', '{Peru}', '{}', '$', null, null, 2, false, null);

set app.current_user_id='d1000000-0000-0000-0000-000000000003';
select public.join_trip((select v from m_ctx where k='trip3'));
select test_support.like_back();
select 'M13 the one seat on a small trip can be taken' as test,
       (select count(*) = 1 from public.trip_members
         where group_id = (select v from m_ctx where k='trip3')) as passed;

set app.current_user_id='d1000000-0000-0000-0000-000000000002';
do $$
begin
  begin
    perform public.join_trip((select v from m_ctx where k='trip3'));
    raise exception 'JOIN_SHOULD_HAVE_FAILED';
  exception when others then
    if sqlerrm <> 'This trip is full' then raise; end if;
  end;
end $$;
select 'M14 a full trip refuses the next join' as test,
       (select count(*) = 1 from public.trip_members
         where group_id = (select v from m_ctx where k='trip3')) as passed;

-- Discovery, from the third traveler's seat: the two open trips are offered,
-- the full one they already joined is not.
set app.current_user_id='d1000000-0000-0000-0000-000000000003';
select 'M15 discovery offers trips not yet joined and hides full ones' as test,
       (select count(*) = 2 from public.discover_trips(50, 0)
         where trip_id in ((select v from m_ctx where k='trip1'),
                           (select v from m_ctx where k='trip2')))
       and
       (select count(*) = 0 from public.discover_trips(50, 0)
         where trip_id = (select v from m_ctx where k='trip3')) as passed;

-- Passing removes a trip from that traveler's discovery.
select public.pass_trip((select v from m_ctx where k='trip1'));
select 'M16 after passing, it is gone and the other remains' as test,
       (select count(*) = 0 from public.discover_trips(50, 0)
         where trip_id = (select v from m_ctx where k='trip1'))
       and
       (select count(*) = 1 from public.discover_trips(50, 0)
         where trip_id = (select v from m_ctx where k='trip2')) as passed;

reset role; reset app.current_user_id;
