\set ON_ERROR_STOP on
\pset pager off

-- Four users; handle_new_user creates their profile rows.
insert into auth.users (id, email) values
  ('11111111-1111-1111-1111-111111111111', 'solo-a@test'),
  ('22222222-2222-2222-2222-222222222222', 'solo-b@test'),
  ('33333333-3333-3333-3333-333333333333', 'group-g@test'),
  ('44444444-4444-4444-4444-444444444444', 'solo-c@test');

select 'T0 profiles auto-created' as test,
       (select count(*) = 4 from public.profiles) as passed;

update public.profiles set full_name='Solo A', age=28, profile_type='SOLO', is_onboarded=true,
  travel_styles=array['Budget'], destinations=array['Greece'] where id='11111111-1111-1111-1111-111111111111';
update public.profiles set full_name='Solo B', age=31, profile_type='SOLO', is_onboarded=true,
  travel_styles=array['Foodie'], destinations=array['Portugal'] where id='22222222-2222-2222-2222-222222222222';
update public.profiles set full_name='Greek Crew', profile_type='GROUP', group_size=6, spots_available=8,
  trip_title='Greek Islands Adventure', is_onboarded=true,
  travel_styles=array['Beaches'], destinations=array['Santorini'] where id='33333333-3333-3333-3333-333333333333';
update public.profiles set full_name='Solo C', age=26, profile_type='SOLO', is_onboarded=true
  where id='44444444-4444-4444-4444-444444444444';

-- T1: a solo's like on a trip is a request, not a match. The trip has to agree
-- before anything happens, which is the whole point of the change in 31.
insert into public.swipes (swiper_id, target_id, direction)
values ('11111111-1111-1111-1111-111111111111','33333333-3333-3333-3333-333333333333','LIKE');

select 'T1 solo->group is a request, not a match' as test, (select count(*) = 0 from public.matches
  where user1_id = least('11111111-1111-1111-1111-111111111111'::uuid,'33333333-3333-3333-3333-333333333333'::uuid)
    and user2_id = greatest('11111111-1111-1111-1111-111111111111'::uuid,'33333333-3333-3333-3333-333333333333'::uuid)) as passed;

select 'T1b the request is waiting on the trip' as test, exists (
  select 1 from public.trip_invites
  where group_id = '33333333-3333-3333-3333-333333333333'
    and solo_id = '11111111-1111-1111-1111-111111111111'
    and status = 'PENDING') as passed;

-- The organizer is a Navigator of their own trip, so one yes settles it, and
-- the solo already swiped right — so the match forms on approval.
set role authenticated;
set app.current_user_id = '33333333-3333-3333-3333-333333333333';
select public.vote_on_trip_invite(
  (select id from public.trip_invites
    where group_id = '33333333-3333-3333-3333-333333333333'
      and solo_id = '11111111-1111-1111-1111-111111111111'
      and status = 'PENDING'), true);
reset role;
reset app.current_user_id;

select 'T1c the trip agreeing creates the match' as test, (select count(*) = 1 from public.matches
  where user1_id = least('11111111-1111-1111-1111-111111111111'::uuid,'33333333-3333-3333-3333-333333333333'::uuid)
    and user2_id = greatest('11111111-1111-1111-1111-111111111111'::uuid,'33333333-3333-3333-3333-333333333333'::uuid)) as passed;

-- T2: solo -> solo like with no reciprocal creates nothing.
insert into public.swipes (swiper_id, target_id, direction)
values ('11111111-1111-1111-1111-111111111111','22222222-2222-2222-2222-222222222222','LIKE');

select 'T2 solo->solo one-sided: no match' as test, (select count(*) = 1 from public.matches) as passed;

-- T3: the reciprocal like creates it.
insert into public.swipes (swiper_id, target_id, direction)
values ('22222222-2222-2222-2222-222222222222','11111111-1111-1111-1111-111111111111','LIKE');

select 'T3 solo<->solo reciprocal match' as test, (select count(*) = 2 from public.matches) as passed;

-- T4: a pass never matches.
insert into public.swipes (swiper_id, target_id, direction)
values ('11111111-1111-1111-1111-111111111111','44444444-4444-4444-4444-444444444444','PASS');

select 'T4 pass creates no match' as test, (select count(*) = 2 from public.matches) as passed;

-- T5: groups cannot swipe.
do $$
declare ok boolean := false;
begin
  begin
    insert into public.swipes (swiper_id, target_id, direction)
    values ('33333333-3333-3333-3333-333333333333','44444444-4444-4444-4444-444444444444','LIKE');
  exception when others then
    ok := true;
  end;
  raise notice 'T5 group cannot swipe | passed=%', ok;
end $$;

-- T6: a duplicate swipe is rejected by the unique constraint.
do $$
declare ok boolean := false;
begin
  begin
    insert into public.swipes (swiper_id, target_id, direction)
    values ('11111111-1111-1111-1111-111111111111','33333333-3333-3333-3333-333333333333','LIKE');
  exception when unique_violation then
    ok := true;
  end;
  raise notice 'T6 duplicate swipe rejected | passed=%', ok;
end $$;

-- ---- RLS, acting as the authenticated role ----
set role authenticated;
set app.current_user_id = '44444444-4444-4444-4444-444444444444';

select 'T7 discover hides self + swiped + wrong type' as test,
       (select count(*) = 1 and min(full_name) = 'Greek Crew'
          from public.discover_profiles('GROUP', 20, 0, null)) as passed;

select 'T8 discover SOLO excludes self' as test,
       (select count(*) = 2 and bool_and(id <> '44444444-4444-4444-4444-444444444444')
          from public.discover_profiles('SOLO', 20, 0, null)) as passed;

select 'T9 non-participant cannot read a match' as test,
       (select count(*) = 0 from public.matches) as passed;

set app.current_user_id = '11111111-1111-1111-1111-111111111111';
select 'T10 participant reads own matches' as test,
       (select count(*) = 2 from public.matches) as passed;

select 'T11 own swipes only' as test,
       (select count(*) = 3 from public.swipes) as passed;

-- Messaging inside a match.
insert into public.messages (match_id, sender_id, content)
select id, '11111111-1111-1111-1111-111111111111', 'Hey! Room for one more?'
from public.matches
where user1_id = least('11111111-1111-1111-1111-111111111111'::uuid,'33333333-3333-3333-3333-333333333333'::uuid)
  and user2_id = greatest('11111111-1111-1111-1111-111111111111'::uuid,'33333333-3333-3333-3333-333333333333'::uuid);

select 'T12 participant can send + read messages' as test,
       (select count(*) = 1 from public.messages where invite_id is null) as passed;

set app.current_user_id = '44444444-4444-4444-4444-444444444444';
select 'T13 outsider cannot read those messages' as test,
       (select count(*) = 0 from public.messages) as passed;

set app.current_user_id = '11111111-1111-1111-1111-111111111111';
select 'T14 list_conversations returns both matches with preview' as test,
       (select count(*) = 2 and count(*) filter (where last_message is not null) = 1
          from public.list_conversations()) as passed;

-- Blocking tears down the match and hides the profile both ways.
insert into public.blocks (blocker_id, blocked_id)
values ('11111111-1111-1111-1111-111111111111','22222222-2222-2222-2222-222222222222');

select 'T15 block removes the match' as test, (select count(*) = 1 from public.matches) as passed;
select 'T16 blocked profile hidden from blocker' as test,
       (select count(*) = 0 from public.profiles where id = '22222222-2222-2222-2222-222222222222') as passed;

set app.current_user_id = '22222222-2222-2222-2222-222222222222';
select 'T17 blocker hidden from the blocked user' as test,
       (select count(*) = 0 from public.profiles where id = '11111111-1111-1111-1111-111111111111') as passed;

-- The blocked list has to come from the RPC: a plain `profiles` query returns
-- nothing here, which is exactly what T16 asserts.
set app.current_user_id = '11111111-1111-1111-1111-111111111111';
select 'T22 list_blocked_profiles returns the blocked traveler' as test,
       (select count(*) = 1 and min(full_name) = 'Solo B'
          from public.list_blocked_profiles()) as passed;

set app.current_user_id = '44444444-4444-4444-4444-444444444444';
select 'T23 list_blocked_profiles is empty for someone who blocked nobody' as test,
       (select count(*) = 0 from public.list_blocked_profiles()) as passed;

-- T18 files a report as Solo B, so hand the session back to them: the tests
-- above left it acting as Solo C.
set app.current_user_id = '22222222-2222-2222-2222-222222222222';

-- Report, then account deletion.
insert into public.reports (reporter_id, reported_id, reason, details)
values ('22222222-2222-2222-2222-222222222222','44444444-4444-4444-4444-444444444444','SPAM_OR_SCAM','test');
select 'T18 report filed and readable by reporter' as test,
       (select count(*) = 1 from public.reports) as passed;

set app.current_user_id = '44444444-4444-4444-4444-444444444444';
select 'T19 reports are invisible to the reported user' as test,
       (select count(*) = 0 from public.reports) as passed;

set app.current_user_id = '11111111-1111-1111-1111-111111111111';
select public.delete_my_account();
reset role;
select 'T20 delete_my_account removes the profile' as test,
       (select count(*) = 0 from public.profiles where id = '11111111-1111-1111-1111-111111111111') as passed;
select 'T21 delete_my_account removes their swipes + matches' as test,
       (select count(*) = 0 from public.swipes where swiper_id = '11111111-1111-1111-1111-111111111111')
       and (select count(*) = 0 from public.matches) as passed;

-- A report has to outlive the account it is about, or deleting your account
-- would quietly erase the moderation queue.
set role authenticated;
set app.current_user_id = '44444444-4444-4444-4444-444444444444';
select public.delete_my_account();
reset role;

select 'T24 report survives the reported user deleting their account' as test,
       (select count(*) = 1 from public.reports where reason = 'SPAM_OR_SCAM') as passed;
select 'T25 the deleted user is detached from the report' as test,
       (select reported_id is null and reporter_id = '22222222-2222-2222-2222-222222222222'
          from public.reports where reason = 'SPAM_OR_SCAM') as passed;
