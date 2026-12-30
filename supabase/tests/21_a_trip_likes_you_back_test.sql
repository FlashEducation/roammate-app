\set ON_ERROR_STOP on
\pset pager off

reset role;
reset app.current_user_id;

-- A like on a trip is a request. The match, and the seat, come when the trip
-- likes back.

create function pg_temp.u(n int) returns uuid language sql immutable as
$$ select ('b7000000-0000-0000-0000-' || lpad(n::text, 12, '0'))::uuid $$;
insert into auth.users (id, email) select pg_temp.u(n), 'lb' || n || '@t' from generate_series(1, 9) n;
update public.profiles set full_name = 'LB' || right(id::text, 1), profile_type = 'SOLO', age = 30, is_onboarded = true
  where id in (select pg_temp.u(n) from generate_series(2, 9) n);
update public.profiles set full_name = 'LBCrew', profile_type = 'GROUP', trip_capacity = 8, trip_title = 'Back Trip', is_onboarded = true
  where id = pg_temp.u(1);
create temp table ctx (k text primary key, v uuid); grant all on ctx to authenticated;
create function pg_temp.open(g uuid, s uuid) returns uuid language sql as
$$ select id from public.trip_invites where group_id = g and solo_id = s and status = 'PENDING' $$;

-- 1. A trip that is a group profile, approval off.
insert into public.swipes (swiper_id, target_id, direction) values (pg_temp.u(2), pg_temp.u(1), 'LIKE');
select 'B1 a like alone makes no match and takes no seat' as test,
       (select count(*) = 0 from public.matches where pg_temp.u(2) in (user1_id, user2_id))
       and (select count(*) = 0 from public.trip_members where member_id = pg_temp.u(2)) as passed;
select 'B2 the organizer is told, and nobody else' as test,
       (select count(*) = 1 and bool_and(recipient_id = pg_temp.u(1) and body like '%Like them back%')
          from public.notification_queue where data->>'inviteId' = pg_temp.open(pg_temp.u(1), pg_temp.u(2))::text) as passed;

set role authenticated;
set app.current_user_id = 'b7000000-0000-0000-0000-000000000002';
select 'B3 the traveler sees it waiting' as test,
       (select count(*) = 1 from public.my_join_requests() where trip_title = 'Back Trip') as passed;
set app.current_user_id = 'b7000000-0000-0000-0000-000000000001';
select 'B4 the organizer is asked, and has not answered' as test,
       (select count(*) = 1 and bool_and(my_vote is null and required = 1) from public.list_trip_invites()) as passed;
select public.vote_on_trip_invite(pg_temp.open(pg_temp.u(1), pg_temp.u(2)), true) as v \gset
reset role;
select 'B5 liking back is the match and the seat' as test,
       (select count(*) = 1 from public.matches where pg_temp.u(2) in (user1_id, user2_id))
       and (select count(*) = 1 from public.trip_members where member_id = pg_temp.u(2) and group_id = pg_temp.u(1)) as passed;

-- 2. The group swiping right on somebody already waiting is the like back,
--    without asking the travelers aboard, since approval is off.
insert into public.swipes (swiper_id, target_id, direction) values (pg_temp.u(3), pg_temp.u(1), 'LIKE');
insert into public.swipes (swiper_id, target_id, direction) values (pg_temp.u(1), pg_temp.u(3), 'LIKE');
select 'B6 the group swiping back matches at once' as test,
       (select count(*) = 1 from public.trip_members where member_id = pg_temp.u(3) and group_id = pg_temp.u(1))
       and (select count(*) = 1 from public.matches where pg_temp.u(3) in (user1_id, user2_id)) as passed;

-- 3. A no, and somebody without a say.
insert into public.swipes (swiper_id, target_id, direction) values (pg_temp.u(4), pg_temp.u(1), 'LIKE');
set role authenticated;
set app.current_user_id = 'b7000000-0000-0000-0000-000000000002';
select 'B7 a traveler aboard is not asked when approval is off' as test,
       (select count(*) = 0 from public.list_trip_invites()) as passed;
reset role;
insert into ctx values ('no', pg_temp.open(pg_temp.u(1), pg_temp.u(4)));
set role authenticated;
do $$
begin
  perform public.vote_on_trip_invite((select v from ctx where k = 'no'), true);
  raise exception 'SHOULD_HAVE_FAILED';
exception when others then
  if sqlerrm <> 'The organizer decides who joins this trip' then raise; end if;
end $$;
set app.current_user_id = 'b7000000-0000-0000-0000-000000000001';
select public.vote_on_trip_invite((select v from ctx where k = 'no'), false) as v \gset
reset role;
select 'B8 only the organizer can answer, and a no means no match' as test,
       (select status = 'DECLINED' from public.trip_invites where id = (select v from ctx where k = 'no'))
       and (select count(*) = 0 from public.matches where pg_temp.u(4) in (user1_id, user2_id)) as passed;

-- 4. A trip organized by a traveler, joined from the Trips tab.
set role authenticated;
set app.current_user_id = 'b7000000-0000-0000-0000-000000000005';
insert into ctx select 'open', public.create_trip('Open Trip', '{Peru}', '{}', '$', null, null, 6, false, null);
insert into ctx select 'vet', public.create_trip('Vet Trip', '{Peru}', '{}', '$', null, null, 6, true, null);
set app.current_user_id = 'b7000000-0000-0000-0000-000000000006';
select 'B9 asking to join waits for the organizer' as test,
       (select status = 'PENDING_VOTE' from public.join_trip((select v from ctx where k = 'open'))) as passed;
select 'B10 and shows as waiting' as test,
       (select count(*) = 1 from public.my_join_requests() where trip_title = 'Open Trip') as passed;
reset role;
insert into ctx values ('ask', pg_temp.open((select v from ctx where k = 'open'), pg_temp.u(6)));
set role authenticated;
set app.current_user_id = 'b7000000-0000-0000-0000-000000000005';
select public.vote_on_trip_invite((select v from ctx where k = 'ask'), true) as v \gset
reset role;
select 'B11 the organizer liking back seats and matches them' as test,
       (select count(*) = 1 from public.trip_members where member_id = pg_temp.u(6) and group_id = (select v from ctx where k = 'open'))
       and (select count(*) = 1 from public.matches where pg_temp.u(5) in (user1_id, user2_id) and pg_temp.u(6) in (user1_id, user2_id)) as passed;

-- 5. With approval on, everyone aboard still has a say.
insert into public.trip_members (group_id, member_id) values ((select v from ctx where k = 'vet'), pg_temp.u(7));
set role authenticated;
set app.current_user_id = 'b7000000-0000-0000-0000-000000000008';
select status from public.join_trip((select v from ctx where k = 'vet')) \gset
reset role;
insert into ctx values ('vetask', pg_temp.open((select v from ctx where k = 'vet'), pg_temp.u(8)));
set role authenticated;
set app.current_user_id = 'b7000000-0000-0000-0000-000000000005';
select 'B12 approval on: the organizer alone is not enough' as test,
       public.vote_on_trip_invite((select v from ctx where k = 'vetask'), true) = 'PENDING' as passed;
set app.current_user_id = 'b7000000-0000-0000-0000-000000000007';
select 'B13 and everyone agreeing is' as test,
       public.vote_on_trip_invite((select v from ctx where k = 'vetask'), true) = 'APPROVED' as passed;
reset role;

-- 6. The organizer's own invite link is their like given in advance.
set role authenticated;
set app.current_user_id = 'b7000000-0000-0000-0000-000000000005';
select * from public.create_trip_invite_link((select v from ctx where k = 'open')) \gset link_
set app.current_user_id = 'b7000000-0000-0000-0000-000000000009';
select 'B14 the organizer''s link still joins straight away' as test,
       (select status = 'JOINED' from public.redeem_trip_invite_link(:'link_code')) as passed;
reset role;

-- 7. The last seat can be given to somebody who is waiting for it.
update public.trips set capacity = 4 where id = (select v from ctx where k = 'open');
set role authenticated;
set app.current_user_id = 'b7000000-0000-0000-0000-000000000002';
select status from public.join_trip((select v from ctx where k = 'open')) \gset
reset role;
select test_support.like_back();
select 'B15 the last seat goes to the person liked back' as test,
       (select count(*) = 3 from public.trip_members where group_id = (select v from ctx where k = 'open')) as passed;

-- 8. Off the trip means starting over.
delete from public.trip_members where member_id = pg_temp.u(6);
delete from public.trip_members where member_id = pg_temp.u(3);
set role authenticated;
set app.current_user_id = 'b7000000-0000-0000-0000-000000000006';
select 'B16 somebody taken off a trip has to be liked back again' as test,
       (select status = 'PENDING_VOTE' from public.join_trip((select v from ctx where k = 'open'))) as passed;
reset role;
insert into public.swipes (swiper_id, target_id, direction) values (pg_temp.u(3), pg_temp.u(1), 'LIKE');
select 'B17 from the deck too' as test,
       (select count(*) = 0 from public.trip_members where member_id = pg_temp.u(3) and group_id = pg_temp.u(1))
       and pg_temp.open(pg_temp.u(1), pg_temp.u(3)) is not null as passed;
reset role; reset app.current_user_id;
