\set ON_ERROR_STOP on
\pset pager off
reset role; reset app.current_user_id;

insert into auth.users (id,email) values
  ('c5000000-0000-0000-0000-000000000001','ncrew@t'),
  ('c5000000-0000-0000-0000-000000000002','nmem1@t'),
  ('c5000000-0000-0000-0000-000000000003','nmem2@t'),
  ('c5000000-0000-0000-0000-000000000004','ncand@t'),
  ('c5000000-0000-0000-0000-000000000005','nasker@t'),
  ('c5000000-0000-0000-0000-000000000006','nblocked@t');
update public.profiles set full_name='NotifyCrew',profile_type='GROUP',trip_capacity=9,trip_title='Notify Trip',is_onboarded=true where id='c5000000-0000-0000-0000-000000000001';
update public.profiles set full_name='NMem1',profile_type='SOLO',age=30,is_onboarded=true where id='c5000000-0000-0000-0000-000000000002';
update public.profiles set full_name='NMem2',profile_type='SOLO',age=30,is_onboarded=true where id='c5000000-0000-0000-0000-000000000003';
update public.profiles set full_name='NCand',profile_type='SOLO',age=30,is_onboarded=true where id='c5000000-0000-0000-0000-000000000004';
update public.profiles set full_name='NAsker',profile_type='SOLO',age=30,is_onboarded=true where id='c5000000-0000-0000-0000-000000000005';
update public.profiles set full_name='NBlocked',profile_type='SOLO',age=30,is_onboarded=true where id='c5000000-0000-0000-0000-000000000006';

insert into public.swipes(swiper_id,target_id,direction) values
  ('c5000000-0000-0000-0000-000000000002','c5000000-0000-0000-0000-000000000001','LIKE'),
  ('c5000000-0000-0000-0000-000000000003','c5000000-0000-0000-0000-000000000001','LIKE');

-- Since 31 those swipes are requests, so the trip has to accept before either
-- traveler is aboard and has a vote to be asked for.
select public.test_trip_accepts('c5000000-0000-0000-0000-000000000001');

-- ---------------------------------------------------------------------------
-- 1. Everyone whose agreement is needed is actually asked.
-- ---------------------------------------------------------------------------
insert into public.swipes(swiper_id,target_id,direction) values
  ('c5000000-0000-0000-0000-000000000001','c5000000-0000-0000-0000-000000000004','LIKE');

select 'N1 every traveler aboard is notified of the vote' as test,
       (select count(*) = 2 from public.notification_queue
         where kind='TRIP_INVITE'
           and recipient_id in ('c5000000-0000-0000-0000-000000000002','c5000000-0000-0000-0000-000000000003')) as passed;
select 'N2 the candidate is never notified about themselves' as test,
       (select count(*) = 0 from public.notification_queue
         where kind='TRIP_INVITE' and recipient_id='c5000000-0000-0000-0000-000000000004') as passed;
select 'N3 the notification lands on the votes screen' as test,
       (select data->>'screen' = 'TripVotes' from public.notification_queue
         where kind='TRIP_INVITE' limit 1) as passed;

-- A trip with nobody aboard resolves at once and should wake nobody.
insert into auth.users (id,email) values ('c5000000-0000-0000-0000-000000000007','empty@t');
update public.profiles set full_name='EmptyCrew',profile_type='GROUP',trip_capacity=4,trip_title='Empty Trip',is_onboarded=true where id='c5000000-0000-0000-0000-000000000007';
insert into public.swipes(swiper_id,target_id,direction) values
  ('c5000000-0000-0000-0000-000000000007','c5000000-0000-0000-0000-000000000005','LIKE');
select 'N4 a trip with nobody aboard notifies nobody' as test,
       (select count(*) = 0 from public.notification_queue nq
          join public.trip_invites i on i.group_id = 'c5000000-0000-0000-0000-000000000007'
         where nq.kind = 'TRIP_INVITE'
           and nq.data->>'inviteId' = i.id::text) as passed;

-- The organizer hears the outcome. Since 32 a crew no does not settle anything
-- on its own -- the bar is a count of yeses, so a single no cannot outrank it --
-- and it is the organizer, as a Navigator, whose no closes the question.
set role authenticated; set app.current_user_id='c5000000-0000-0000-0000-000000000002';
select public.vote_on_trip_invite((select id from public.trip_invites where solo_id='c5000000-0000-0000-0000-000000000004'), false) into temp nv1;
reset role;

select 'N4b a crew no leaves it open' as test,
       (select status='PENDING' from public.trip_invites
         where solo_id='c5000000-0000-0000-0000-000000000004') as passed;

set role authenticated; set app.current_user_id='c5000000-0000-0000-0000-000000000001';
select public.vote_on_trip_invite((select id from public.trip_invites where solo_id='c5000000-0000-0000-0000-000000000004'), false) into temp nv1b;
reset role; reset app.current_user_id;
select 'N5 the organizer is told how the vote went' as test,
       (select count(*) = 1 from public.notification_queue
         where kind='TRIP_INVITE_SETTLED'
           and recipient_id='c5000000-0000-0000-0000-000000000001'
           and body like '%turned down%') as passed;

-- ---------------------------------------------------------------------------
-- 2. A traveler takes back a request they made.
-- ---------------------------------------------------------------------------
update public.profiles set vet_new_joiners = true where id='c5000000-0000-0000-0000-000000000001';
insert into public.swipes(swiper_id,target_id,direction) values
  ('c5000000-0000-0000-0000-000000000005','c5000000-0000-0000-0000-000000000001','LIKE');

set role authenticated; set app.current_user_id='c5000000-0000-0000-0000-000000000005';
select 'W1 a traveler can see the request they raised' as test,
       (select count(*) = 1 from public.my_join_requests()
         where group_id='c5000000-0000-0000-0000-000000000001') as passed;

-- But not a proposal the trip made about them.
set app.current_user_id='c5000000-0000-0000-0000-000000000004';
select 'W2 but not a proposal the trip made about them' as test,
       (select count(*) = 0 from public.my_join_requests()) as passed;

set app.current_user_id='c5000000-0000-0000-0000-000000000005';
select public.withdraw_join_request('c5000000-0000-0000-0000-000000000001');
reset role;
select 'W3 withdrawing settles the request' as test,
       (select status='CANCELLED' from public.trip_invites
         where group_id='c5000000-0000-0000-0000-000000000001'
           and solo_id='c5000000-0000-0000-0000-000000000005') as passed;
select 'W4 and takes the like with it, so the trip returns to their deck' as test,
       (select count(*) = 0 from public.swipes
         where swiper_id='c5000000-0000-0000-0000-000000000005'
           and target_id='c5000000-0000-0000-0000-000000000001') as passed;

set role authenticated; set app.current_user_id='c5000000-0000-0000-0000-000000000004';
do $$
begin
  begin
    perform public.withdraw_join_request('c5000000-0000-0000-0000-000000000001');
    raise exception 'WITHDRAW_SHOULD_HAVE_FAILED';
  exception when others then
    if sqlerrm = 'WITHDRAW_SHOULD_HAVE_FAILED' then raise; end if;
  end;
end $$;
reset role;
select 'W5 nobody can withdraw a request they did not make' as test, true as passed;

-- ---------------------------------------------------------------------------
-- 3. A block settles the vote it touches.
-- ---------------------------------------------------------------------------
insert into public.swipes(swiper_id,target_id,direction) values
  ('c5000000-0000-0000-0000-000000000001','c5000000-0000-0000-0000-000000000006','LIKE');
select 'B1 the proposal starts open' as test,
       (select status='PENDING' from public.trip_invites
         where solo_id='c5000000-0000-0000-0000-000000000006') as passed;

-- A traveler aboard blocks the candidate.
set role authenticated; set app.current_user_id='c5000000-0000-0000-0000-000000000003';
insert into public.blocks (blocker_id, blocked_id)
values ('c5000000-0000-0000-0000-000000000003','c5000000-0000-0000-0000-000000000006');
reset role;

select 'B2 a member blocking the candidate settles the vote' as test,
       (select status='CANCELLED' from public.trip_invites
         where solo_id='c5000000-0000-0000-0000-000000000006') as passed;
select 'B3 nobody is left waiting on a vote that can never be cast' as test,
       (select count(*) = 0 from public.trip_invites
         where group_id='c5000000-0000-0000-0000-000000000001' and status='PENDING') as passed;

-- A block by the trip itself closes its own proposal too.
insert into auth.users (id,email) values ('c5000000-0000-0000-0000-000000000008','bcand@t');
update public.profiles set full_name='BCand',profile_type='SOLO',age=30,is_onboarded=true where id='c5000000-0000-0000-0000-000000000008';
insert into public.swipes(swiper_id,target_id,direction) values
  ('c5000000-0000-0000-0000-000000000001','c5000000-0000-0000-0000-000000000008','LIKE');
set role authenticated; set app.current_user_id='c5000000-0000-0000-0000-000000000001';
insert into public.blocks (blocker_id, blocked_id)
values ('c5000000-0000-0000-0000-000000000001','c5000000-0000-0000-0000-000000000008');
reset role;
select 'B4 a trip blocking its own candidate closes the proposal' as test,
       (select status='CANCELLED' from public.trip_invites
         where solo_id='c5000000-0000-0000-0000-000000000008') as passed;
reset role;

-- ---------------------------------------------------------------------------
-- The organizer can find the trip they run.
-- ---------------------------------------------------------------------------
set role authenticated; set app.current_user_id='c5000000-0000-0000-0000-000000000001';
select 'O1 an organizer sees the trip they run' as test,
       (select count(*) = 1 from public.list_my_trips()
         where group_id='c5000000-0000-0000-0000-000000000001') as passed;
select 'O2 and it is marked as theirs to run, not one they joined' as test,
       (select is_organizer from public.list_my_trips()
         where group_id='c5000000-0000-0000-0000-000000000001') as passed;

set app.current_user_id='c5000000-0000-0000-0000-000000000002';
select 'O3 a traveler still sees it as one they joined' as test,
       (select is_organizer = false from public.list_my_trips()
         where group_id='c5000000-0000-0000-0000-000000000001') as passed;
select 'O4 and sees no trip they are not on' as test,
       (select count(*) = 0 from public.list_my_trips()
         where group_id='c5000000-0000-0000-0000-000000000007') as passed;
reset role;
