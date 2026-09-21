\set ON_ERROR_STOP on
\pset pager off

reset role;
reset app.current_user_id;

-- A trip card's avatar stack, traveler count and seat count all have to follow
-- the roster, because the roster is what "Who's going" shows. The organizer
-- declares one number — how many people the trip is for — and the rest is
-- counted against it.

insert into auth.users (id, email) values
  ('5a5a5a5a-0000-0000-0000-000000000001','trip@t'),
  ('5b5b5b5b-0000-0000-0000-000000000002','one@t'),
  ('5c5c5c5c-0000-0000-0000-000000000003','two@t');

-- The stock faces and the invented counts are exactly what the seed used to
-- put here, so this is also the test that they cannot survive a write.
update public.profiles set full_name='StatCrew', profile_type='GROUP', trip_capacity=5,
  group_size=9, spots_available=7, trip_title='Stat Trip', is_onboarded=true,
  member_avatars=array['https://stock/nobody-1.jpg','https://stock/nobody-2.jpg']
  where id='5a5a5a5a-0000-0000-0000-000000000001';
update public.profiles set full_name='One', profile_type='SOLO', age=28, is_onboarded=true,
  avatar_url='https://x/one.jpg' where id='5b5b5b5b-0000-0000-0000-000000000002';
update public.profiles set full_name='Two', profile_type='SOLO', age=29, is_onboarded=true,
  avatar_url='https://x/two.jpg' where id='5c5c5c5c-0000-0000-0000-000000000003';

select 'S1 stock faces and invented counts do not survive the write' as test,
       (select member_avatars = '{}'::text[] and group_size = 1 and spots_available = 4
          from public.profiles where id='5a5a5a5a-0000-0000-0000-000000000001') as passed;

-- Two people join by swiping right, which is the only way in.
insert into public.swipes (swiper_id, target_id, direction) values
  ('5b5b5b5b-0000-0000-0000-000000000002','5a5a5a5a-0000-0000-0000-000000000001','LIKE'),
  ('5c5c5c5c-0000-0000-0000-000000000003','5a5a5a5a-0000-0000-0000-000000000001','LIKE');

-- Since 31 the trip has to agree before anyone is aboard.
select public.test_trip_accepts('5a5a5a5a-0000-0000-0000-000000000001');

select 'S2 the stack is the real members, in joining order' as test,
       (select member_avatars = array['https://x/one.jpg','https://x/two.jpg']
          from public.profiles where id='5a5a5a5a-0000-0000-0000-000000000001') as passed;
select 'S3 the traveler count is the roster, organizer included' as test,
       (select group_size = 3
          from public.profiles where id='5a5a5a5a-0000-0000-0000-000000000001') as passed;
select 'S4 two joins took two seats' as test,
       (select spots_available = 2
          from public.profiles where id='5a5a5a5a-0000-0000-0000-000000000001') as passed;

-- A repeat join adds no membership row, so it must not charge a seat. This
-- used to decrement unconditionally, right after an insert that did nothing.
insert into public.trip_members (group_id, member_id)
values ('5a5a5a5a-0000-0000-0000-000000000001','5b5b5b5b-0000-0000-0000-000000000002')
on conflict do nothing;

select 'S5 re-joining somebody already aboard takes no second seat' as test,
       (select spots_available = 2
          from public.profiles where id='5a5a5a5a-0000-0000-0000-000000000001') as passed;

-- A changed photo reaches every trip that person is on.
update public.profiles set avatar_url = 'https://x/one-new.jpg'
  where id='5b5b5b5b-0000-0000-0000-000000000002';

select 'S6 a traveler changing their photo changes it on the card' as test,
       (select member_avatars = array['https://x/one-new.jpg','https://x/two.jpg']
          from public.profiles where id='5a5a5a5a-0000-0000-0000-000000000001') as passed;

-- Capacity cannot be cut below the people already aboard.
update public.profiles set trip_capacity = 1
  where id='5a5a5a5a-0000-0000-0000-000000000001';

select 'S7 capacity floors at the roster rather than going negative' as test,
       (select trip_capacity = 3 and spots_available = 0
          from public.profiles where id='5a5a5a5a-0000-0000-0000-000000000001') as passed;

update public.profiles set trip_capacity = 5
  where id='5a5a5a5a-0000-0000-0000-000000000001';

-- Removing a traveler used to give the seat away permanently.
delete from public.trip_members
where group_id='5a5a5a5a-0000-0000-0000-000000000001'
  and member_id='5b5b5b5b-0000-0000-0000-000000000002';

select 'S8 removing a traveler gives the seat back' as test,
       (select spots_available = 3
          from public.profiles where id='5a5a5a5a-0000-0000-0000-000000000001') as passed;
select 'S9 and takes them off the card' as test,
       (select member_avatars = array['https://x/two.jpg'] and group_size = 2
          from public.profiles where id='5a5a5a5a-0000-0000-0000-000000000001') as passed;

-- A deleted account is a departed traveler: the seat is free again.
delete from public.profiles where id='5c5c5c5c-0000-0000-0000-000000000003';

select 'S10 a traveler deleting their account frees their seat too' as test,
       (select spots_available = 4 and member_avatars = '{}'::text[] and group_size = 1
          from public.profiles where id='5a5a5a5a-0000-0000-0000-000000000001') as passed;

-- The derived columns are not the client's to write. A column-level revoke
-- cannot express this against a table-level UPDATE grant, so the guard is the
-- trigger — which means the thing to test is the write itself, not the grant.
set role authenticated;
set app.current_user_id = '5a5a5a5a-0000-0000-0000-000000000001';

update public.profiles
set member_avatars = array['https://stock/fake.jpg'], group_size = 40, spots_available = 99
where id = '5a5a5a5a-0000-0000-0000-000000000001';

select 'S11 a signed-in client writing the derived columns is overridden' as test,
       (select member_avatars = '{}'::text[] and group_size = 1 and spots_available = 4
          from public.profiles where id='5a5a5a5a-0000-0000-0000-000000000001') as passed;

-- The Verified badge is the field most worth faking, and until now a client
-- could simply set it: the revoke meant to prevent that was a no-op.
update public.profiles set phone_verified = true
where id = '5a5a5a5a-0000-0000-0000-000000000001';

select 'S12 a client cannot award itself the Verified badge' as test,
       (select phone_verified = false
          from public.profiles where id='5a5a5a5a-0000-0000-0000-000000000001') as passed;
reset role;

-- And a genuinely verified phone still earns it.
update auth.users set phone = '+15555550100', phone_confirmed_at = now()
where id = '5a5a5a5a-0000-0000-0000-000000000001';

select 'S13 verifying a phone still awards it' as test,
       (select phone_verified
          from public.profiles where id='5a5a5a5a-0000-0000-0000-000000000001') as passed;
