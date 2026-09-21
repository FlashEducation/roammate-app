\set ON_ERROR_STOP on
\pset pager off

-- Each suite starts from the superuser role: the previous file may have
-- left the session acting as `authenticated`.
reset role;
reset app.current_user_id;

-- Trip membership and the shared thread: joining, the roster, and who can
-- read or post in a trip that is not theirs.

-- One group trip, three solo travelers.
insert into auth.users (id, email) values
  ('aaaaaaaa-0000-0000-0000-000000000001','grp@t'),
  ('bbbbbbbb-0000-0000-0000-000000000002','s1@t'),
  ('cccccccc-0000-0000-0000-000000000003','s2@t'),
  ('dddddddd-0000-0000-0000-000000000004','s3@t');
update public.profiles set full_name='Crew', profile_type='GROUP', group_size=6, spots_available=3,
  trip_title='Test Trip', is_onboarded=true where id='aaaaaaaa-0000-0000-0000-000000000001';
update public.profiles set full_name='Solo1', profile_type='SOLO', age=30, is_onboarded=true where id='bbbbbbbb-0000-0000-0000-000000000002';
update public.profiles set full_name='Solo2', profile_type='SOLO', age=31, is_onboarded=true where id='cccccccc-0000-0000-0000-000000000003';
update public.profiles set full_name='Solo3', profile_type='SOLO', age=32, is_onboarded=true where id='dddddddd-0000-0000-0000-000000000004';

-- Two of them ask to join, and the organizer lets them in. Since 31 a swipe
-- alone does not put anybody on a roster: the trip has to agree first, and the
-- organizer is a Navigator of their own trip, so one yes settles each request.
insert into public.swipes (swiper_id, target_id, direction) values
  ('bbbbbbbb-0000-0000-0000-000000000002','aaaaaaaa-0000-0000-0000-000000000001','LIKE'),
  ('cccccccc-0000-0000-0000-000000000003','aaaaaaaa-0000-0000-0000-000000000001','LIKE');

set role authenticated;
set app.current_user_id = 'aaaaaaaa-0000-0000-0000-000000000001';
select public.vote_on_trip_invite(id, true)
from public.trip_invites
where group_id = 'aaaaaaaa-0000-0000-0000-000000000001' and status = 'PENDING';
reset role;
reset app.current_user_id;

select 'G1 joining the trip adds both to the roster' as test,
       (select count(*) = 2 from public.trip_members where group_id='aaaaaaaa-0000-0000-0000-000000000001') as passed;
select 'G2 each seat taken decrements spots_available' as test,
       (select spots_available = 1 from public.profiles where id='aaaaaaaa-0000-0000-0000-000000000001') as passed;

set role authenticated;
set app.current_user_id = 'bbbbbbbb-0000-0000-0000-000000000002';
select 'G3 a member sees the whole roster, organizer first' as test,
       (select count(*) = 3 and (array_agg(is_organizer order by is_organizer desc))[1]
          from public.list_trip_members('aaaaaaaa-0000-0000-0000-000000000001')) as passed;

insert into public.messages (group_id, sender_id, content)
values ('aaaaaaaa-0000-0000-0000-000000000001','bbbbbbbb-0000-0000-0000-000000000002','Hi all, when do we fly?');

set app.current_user_id = 'cccccccc-0000-0000-0000-000000000003';
select 'G4 another member reads the group message' as test,
       (select count(*) = 1 from public.messages
         where group_id='aaaaaaaa-0000-0000-0000-000000000001'
           and invite_id is null) as passed;

set app.current_user_id = 'dddddddd-0000-0000-0000-000000000004';
select 'G5 a non-member cannot read the trip thread' as test,
       (select count(*) = 0 from public.messages where group_id='aaaaaaaa-0000-0000-0000-000000000001') as passed;
select 'G6 a non-member cannot read the roster' as test,
       (select count(*) = 0 from public.list_trip_members('aaaaaaaa-0000-0000-0000-000000000001')) as passed;

do $$
declare ok boolean := false;
begin
  begin
    insert into public.messages (group_id, sender_id, content)
    values ('aaaaaaaa-0000-0000-0000-000000000001','dddddddd-0000-0000-0000-000000000004','let me in');
  exception when others then ok := true;
  end;
  raise notice 'G7 a non-member cannot post to the thread | passed=%', ok;
end $$;

do $$
declare ok boolean := false;
begin
  begin
    insert into public.messages (sender_id, content) values ('bbbbbbbb-0000-0000-0000-000000000002','no thread');
  exception when others then ok := true;
  end;
  raise notice 'G8 a message must belong to exactly one thread | passed=%', ok;
end $$;

set app.current_user_id = 'bbbbbbbb-0000-0000-0000-000000000002';
select 'G9 list_my_trips returns the trip with its preview' as test,
       (select count(*) = 1 and min(member_count) = 3 and min(last_message) = 'Hi all, when do we fly?'
          from public.list_my_trips()) as passed;
