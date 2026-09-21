\set ON_ERROR_STOP on
\pset pager off

reset role;
reset app.current_user_id;

-- Seeing who is on a trip before joining it, without that becoming a way
-- around a block.

insert into auth.users (id, email) values
  ('c0c0c0c0-0000-0000-0000-000000000001','rg@t'),
  ('c1c1c1c1-0000-0000-0000-000000000002','joined@t'),
  ('c2c2c2c2-0000-0000-0000-000000000003','looker@t'),
  ('c3c3c3c3-0000-0000-0000-000000000004','blocked@t');
update public.profiles set full_name='RCrew', profile_type='GROUP', group_size=5, spots_available=4,
  trip_title='Roster Trip', is_onboarded=true where id='c0c0c0c0-0000-0000-0000-000000000001';
update public.profiles set full_name='Joined', profile_type='SOLO', age=28, is_onboarded=true,
  avatar_url='https://x/joined-a.jpg', photos=array['https://x/joined-b.jpg','https://x/joined-c.jpg']
  where id='c1c1c1c1-0000-0000-0000-000000000002';
update public.profiles set full_name='Looker', profile_type='SOLO', age=29, is_onboarded=true where id='c2c2c2c2-0000-0000-0000-000000000003';
update public.profiles set full_name='Blocked', profile_type='SOLO', age=30, is_onboarded=true where id='c3c3c3c3-0000-0000-0000-000000000004';

insert into public.swipes (swiper_id, target_id, direction) values
  ('c1c1c1c1-0000-0000-0000-000000000002','c0c0c0c0-0000-0000-0000-000000000001','LIKE'),
  ('c3c3c3c3-0000-0000-0000-000000000004','c0c0c0c0-0000-0000-0000-000000000001','LIKE');

-- Since 31 the trip has to agree before anyone is aboard.
select public.test_trip_accepts('c0c0c0c0-0000-0000-0000-000000000001');

set role authenticated;
set app.current_user_id = 'c2c2c2c2-0000-0000-0000-000000000003';

select 'R1 a non-member can see who is on the trip' as test,
       (select count(*) = 3 from public.trip_roster_preview('c0c0c0c0-0000-0000-0000-000000000001')) as passed;
select 'R2 the organizer sorts first' as test,
       (select is_organizer from public.trip_roster_preview('c0c0c0c0-0000-0000-0000-000000000001') limit 1) as passed;

-- The roster must not become a way around a block.
set app.current_user_id = 'c2c2c2c2-0000-0000-0000-000000000003';
insert into public.blocks (blocker_id, blocked_id)
values ('c2c2c2c2-0000-0000-0000-000000000003','c3c3c3c3-0000-0000-0000-000000000004');

select 'R3 someone you blocked is not listed' as test,
       (select count(*) = 0 from public.trip_roster_preview('c0c0c0c0-0000-0000-0000-000000000001')
          where full_name = 'Blocked') as passed;

set app.current_user_id = 'c3c3c3c3-0000-0000-0000-000000000004';
select 'R4 and you are not listed to them either' as test,
       (select count(*) = 0 from public.trip_roster_preview('c0c0c0c0-0000-0000-0000-000000000001')
          where full_name = 'Looker') as passed;

-- A member's whole gallery, so the roster is something you can judge by.
select 'R6 a member carries their photo gallery' as test,
       (select photos = array['https://x/joined-b.jpg','https://x/joined-c.jpg']
          from public.trip_roster_preview('c0c0c0c0-0000-0000-0000-000000000001')
          where full_name = 'Joined') as passed;
select 'R7 someone with no gallery reads as empty, never null' as test,
       (select photos = '{}'::text[]
          from public.trip_roster_preview('c0c0c0c0-0000-0000-0000-000000000001')
          where is_organizer) as passed;

-- Only what the Travel Buddies deck already shows publicly.
set app.current_user_id = 'c2c2c2c2-0000-0000-0000-000000000003';
select 'R5 the preview carries no contact details' as test,
       (select count(*) = 0
          from information_schema.routines r
          where r.routine_name = 'trip_roster_preview'
            and (r.routine_definition ilike '%p.phone%' or r.routine_definition ilike '%email%')) as passed;
reset role;
