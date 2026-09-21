\set ON_ERROR_STOP on
\pset pager off

reset role;
reset app.current_user_id;

-- A trip can invite a traveler, and everybody already aboard has to agree.

insert into auth.users (id, email) values
  ('8a000000-0000-0000-0000-000000000001','crew@t'),
  ('8b000000-0000-0000-0000-000000000002','member1@t'),
  ('8c000000-0000-0000-0000-000000000003','member2@t'),
  ('8d000000-0000-0000-0000-000000000004','wanted@t'),
  ('8e000000-0000-0000-0000-000000000005','other@t'),
  ('8f000000-0000-0000-0000-000000000006','rival@t');

update public.profiles set full_name='InviteCrew', profile_type='GROUP', trip_capacity=6,
  trip_title='Invite Trip', is_onboarded=true,
  -- This file tests the unanimous end of the scale: everyone aboard has to
  -- agree. The bar is clamped to the people who can answer, so a high number
  -- simply means "all of them".
  approvals_required=50
  where id='8a000000-0000-0000-0000-000000000001';
update public.profiles set full_name='RivalCrew', profile_type='GROUP', trip_capacity=4,
  trip_title='Rival Trip', is_onboarded=true where id='8f000000-0000-0000-0000-000000000006';
update public.profiles set full_name='Member1', profile_type='SOLO', age=28, is_onboarded=true where id='8b000000-0000-0000-0000-000000000002';
update public.profiles set full_name='Member2', profile_type='SOLO', age=29, is_onboarded=true where id='8c000000-0000-0000-0000-000000000003';
update public.profiles set full_name='Wanted',  profile_type='SOLO', age=30, is_onboarded=true where id='8d000000-0000-0000-0000-000000000004';
update public.profiles set full_name='Other',   profile_type='SOLO', age=31, is_onboarded=true where id='8e000000-0000-0000-0000-000000000005';

-- ---------------------------------------------------------------------------
-- An empty trip has nobody to ask.
-- ---------------------------------------------------------------------------
insert into public.swipes (swiper_id, target_id, direction)
values ('8a000000-0000-0000-0000-000000000001','8e000000-0000-0000-0000-000000000005','LIKE');

-- Since 32 the organizer is a Navigator of their own trip, so even an empty
-- trip has somebody to ask: the invite waits for them rather than approving
-- itself. That is the consent that used to be missing.
select 'I1 an empty trip still waits for its organizer' as test,
       (select status = 'PENDING' from public.trip_invites
         where group_id='8a000000-0000-0000-0000-000000000001'
           and solo_id='8e000000-0000-0000-0000-000000000005') as passed;

select 'I1b the organizer settles it alone' as test,
       (select public.test_trip_accepts('8a000000-0000-0000-0000-000000000001') >= 1) as passed;

select 'I1c and it is approved' as test,
       (select status = 'APPROVED' from public.trip_invites
         where group_id='8a000000-0000-0000-0000-000000000001'
           and solo_id='8e000000-0000-0000-0000-000000000005') as passed;
select 'I2 but an approved invite is not yet a match' as test,
       (select count(*) = 0 from public.matches
         where user1_id = least('8a000000-0000-0000-0000-000000000001'::uuid,'8e000000-0000-0000-0000-000000000005'::uuid)
           and user2_id = greatest('8a000000-0000-0000-0000-000000000001'::uuid,'8e000000-0000-0000-0000-000000000005'::uuid)) as passed;

-- The traveler still has to want it. Their right swipe completes it.
insert into public.swipes (swiper_id, target_id, direction)
values ('8e000000-0000-0000-0000-000000000005','8a000000-0000-0000-0000-000000000001','LIKE');

select 'I3 the traveler swiping back joins them' as test,
       (select count(*) = 1 from public.trip_members
         where group_id='8a000000-0000-0000-0000-000000000001'
           and member_id='8e000000-0000-0000-0000-000000000005') as passed;

-- ---------------------------------------------------------------------------
-- With people aboard, the trip has to agree. Two members now: Other joined
-- above, and Member1/Member2 join by their own right swipe.
-- ---------------------------------------------------------------------------
insert into public.swipes (swiper_id, target_id, direction) values
  ('8b000000-0000-0000-0000-000000000002','8a000000-0000-0000-0000-000000000001','LIKE'),
  ('8c000000-0000-0000-0000-000000000003','8a000000-0000-0000-0000-000000000001','LIKE');

select public.test_trip_accepts('8a000000-0000-0000-0000-000000000001');

-- The organizer proposes Wanted. Three travelers are aboard.
insert into public.swipes (swiper_id, target_id, direction)
values ('8a000000-0000-0000-0000-000000000001','8d000000-0000-0000-0000-000000000004','LIKE');

select 'I4 with travelers aboard the invite waits for them' as test,
       (select status = 'PENDING' from public.trip_invites
         where group_id='8a000000-0000-0000-0000-000000000001'
           and solo_id='8d000000-0000-0000-0000-000000000004') as passed;

-- The person being weighed up must not see it.
set role authenticated;
set app.current_user_id = '8d000000-0000-0000-0000-000000000004';
select 'I5 the traveler being discussed cannot see the vote' as test,
       (select count(*) = 0 from public.trip_invites) as passed;

-- An outsider cannot vote.
set app.current_user_id = '8e000000-0000-0000-0000-000000000005';
select 'I6 a traveler aboard is asked to vote' as test,
       (select count(*) = 1 from public.list_trip_invites()
         where full_name = 'Wanted') as passed;

reset role;
set role authenticated;
set app.current_user_id = '8d000000-0000-0000-0000-000000000004';
do $$
begin
  begin
    perform public.vote_on_trip_invite(
      (select id from public.trip_invites where solo_id='8d000000-0000-0000-0000-000000000004'), true);
    raise exception 'VOTE_SHOULD_HAVE_FAILED';
  exception
    when others then
      if sqlerrm = 'VOTE_SHOULD_HAVE_FAILED' then raise; end if;
  end;
end $$;
select 'I7 somebody not on the trip cannot vote' as test, true as passed;

-- Two of three vote yes: still not enough.
set app.current_user_id = '8b000000-0000-0000-0000-000000000002';
select public.vote_on_trip_invite(
  (select id from public.trip_invites where solo_id='8d000000-0000-0000-0000-000000000004'), true) into temp t1;
set app.current_user_id = '8c000000-0000-0000-0000-000000000003';
select public.vote_on_trip_invite(
  (select id from public.trip_invites where solo_id='8d000000-0000-0000-0000-000000000004'), true) into temp t2;

reset role;
select 'I8 a majority is not enough; it waits for everyone' as test,
       (select status = 'PENDING' from public.trip_invites
         where solo_id='8d000000-0000-0000-0000-000000000004') as passed;

-- The last traveler agrees, so the trip's like is recorded.
set role authenticated;
set app.current_user_id = '8e000000-0000-0000-0000-000000000005';
select public.vote_on_trip_invite(
  (select id from public.trip_invites where solo_id='8d000000-0000-0000-0000-000000000004'), true) into temp t3;
reset role;

select 'I8b three of four is still not everyone' as test,
       (select status = 'PENDING' from public.trip_invites
         where solo_id='8d000000-0000-0000-0000-000000000004') as passed;

-- The organizer is the fourth voter, and a Navigator, so their yes settles it.
select public.test_trip_accepts('8a000000-0000-0000-0000-000000000001');

select 'I9 unanimous agreement approves the invite' as test,
       (select status = 'APPROVED' from public.trip_invites
         where solo_id='8d000000-0000-0000-0000-000000000004') as passed;
select 'I10 and records the trip''s like' as test,
       (select count(*) = 1 from public.swipes
         where swiper_id='8a000000-0000-0000-0000-000000000001'
           and target_id='8d000000-0000-0000-0000-000000000004'
           and direction='LIKE') as passed;
select 'I11 the traveler is still not aboard until they agree' as test,
       (select count(*) = 0 from public.trip_members
         where group_id='8a000000-0000-0000-0000-000000000001'
           and member_id='8d000000-0000-0000-0000-000000000004') as passed;

-- ---------------------------------------------------------------------------
-- One no is enough.
-- ---------------------------------------------------------------------------
reset role;
insert into auth.users (id, email) values ('89000000-0000-0000-0000-000000000007','nope@t');
update public.profiles set full_name='Nope', profile_type='SOLO', age=33, is_onboarded=true
  where id='89000000-0000-0000-0000-000000000007';

insert into public.swipes (swiper_id, target_id, direction)
values ('8a000000-0000-0000-0000-000000000001','89000000-0000-0000-0000-000000000007','LIKE');

set role authenticated;
set app.current_user_id = '8b000000-0000-0000-0000-000000000002';
select public.vote_on_trip_invite(
  (select id from public.trip_invites where solo_id='89000000-0000-0000-0000-000000000007'), false) into temp t4;
reset role;

-- Since 32 a trip sets how many yeses it needs, so a single crew no cannot
-- veto: if the bar is one, one yes is enough and one no must not outrank it.
-- A Navigator's no is different — that is authority, not a vote.
select 'I12 a crew no does not veto on its own' as test,
       (select status = 'PENDING' from public.trip_invites
         where solo_id='89000000-0000-0000-0000-000000000007') as passed;

set role authenticated;
set app.current_user_id = '8a000000-0000-0000-0000-000000000001';
select public.vote_on_trip_invite(
  (select id from public.trip_invites where solo_id='89000000-0000-0000-0000-000000000007'), false) into temp t4b;
reset role;
reset app.current_user_id;

select 'I12b a Navigator no settles it' as test,
       (select status = 'DECLINED' from public.trip_invites
         where solo_id='89000000-0000-0000-0000-000000000007') as passed;
-- The proposal's own swipe row stays: it is what keeps somebody the trip has
-- turned down out of its deck. What must not exist is a match or a seat.
select 'I13 a declined traveler gets no match and no seat' as test,
       (select count(*) = 0 from public.matches
          where user1_id = least('8a000000-0000-0000-0000-000000000001'::uuid,'89000000-0000-0000-0000-000000000007'::uuid)
            and user2_id = greatest('8a000000-0000-0000-0000-000000000001'::uuid,'89000000-0000-0000-0000-000000000007'::uuid))
       and (select count(*) = 0 from public.trip_members
          where group_id='8a000000-0000-0000-0000-000000000001'
            and member_id='89000000-0000-0000-0000-000000000007') as passed;

-- Even if that traveler now swipes right on the trip, a no is a no: the
-- reciprocal rule cannot resurrect a like the trip never gave.
insert into public.swipes (swiper_id, target_id, direction)
values ('89000000-0000-0000-0000-000000000007','8a000000-0000-0000-0000-000000000001','LIKE');

select 'I13b a declined traveler cannot join by swiping back' as test,
       (select count(*) = 0 from public.trip_members
          where group_id='8a000000-0000-0000-0000-000000000001'
            and member_id='89000000-0000-0000-0000-000000000007') as passed;

-- ---------------------------------------------------------------------------
-- The rules that were there before still hold.
-- ---------------------------------------------------------------------------
do $$
begin
  begin
    insert into public.swipes (swiper_id, target_id, direction)
    values ('8a000000-0000-0000-0000-000000000001','8f000000-0000-0000-0000-000000000006','LIKE');
    raise exception 'GROUP_ON_GROUP_SHOULD_HAVE_FAILED';
  exception
    when others then
      if sqlerrm = 'GROUP_ON_GROUP_SHOULD_HAVE_FAILED' then raise; end if;
  end;
end $$;
select 'I14 a trip still cannot swipe on another trip' as test, true as passed;

set role authenticated;
set app.current_user_id = '8a000000-0000-0000-0000-000000000001';
select 'I15 a traveler already aboard is not offered to the trip again' as test,
       (select count(*) = 0
          from public.discover_profiles('SOLO', 50, 0) d
          join public.trip_members tm
            on tm.member_id = d.id
           and tm.group_id = '8a000000-0000-0000-0000-000000000001') as passed;
select 'I16 a trip can still be shown travelers it has not met' as test,
       (select count(*) > 0 from public.discover_profiles('SOLO', 50, 0)) as passed;

reset role;

-- ---------------------------------------------------------------------------
-- The organizer's switch: vet everyone who asks to join, not only the people
-- the trip went looking for.
-- ---------------------------------------------------------------------------
reset role;
reset app.current_user_id;

insert into auth.users (id, email) values
  ('81000000-0000-0000-0000-000000000011','vetcrew@t'),
  ('82000000-0000-0000-0000-000000000012','vetmember@t'),
  ('83000000-0000-0000-0000-000000000013','asker@t'),
  ('84000000-0000-0000-0000-000000000014','asker2@t');

update public.profiles set full_name='VetCrew', profile_type='GROUP', trip_capacity=6,
  trip_title='Vetted Trip', is_onboarded=true where id='81000000-0000-0000-0000-000000000011';
update public.profiles set full_name='VetMember', profile_type='SOLO', age=27, is_onboarded=true where id='82000000-0000-0000-0000-000000000012';
update public.profiles set full_name='Asker',  profile_type='SOLO', age=26, is_onboarded=true where id='83000000-0000-0000-0000-000000000013';
update public.profiles set full_name='Asker2', profile_type='SOLO', age=25, is_onboarded=true where id='84000000-0000-0000-0000-000000000014';

-- One traveler joins while the switch is still off: the ordinary instant join.
insert into public.swipes (swiper_id, target_id, direction)
values ('82000000-0000-0000-0000-000000000012','81000000-0000-0000-0000-000000000011','LIKE');

-- 31 removed the instant path entirely: vet_new_joiners no longer decides
-- whether the trip is asked, because the trip is always asked. A right swipe
-- is a request whatever the flag says.
select 'V1 vetting off no longer means instant joining' as test,
       (select count(*) = 0 from public.trip_members
         where group_id='81000000-0000-0000-0000-000000000011'
           and member_id='82000000-0000-0000-0000-000000000012') as passed;

select 'V1b the request is waiting on the trip' as test,
       (select status = 'PENDING' from public.trip_invites
         where group_id='81000000-0000-0000-0000-000000000011'
           and solo_id='82000000-0000-0000-0000-000000000012') as passed;

select public.test_trip_accepts('81000000-0000-0000-0000-000000000011');

select 'V1c approving boards them' as test,
       (select count(*) = 1 from public.trip_members
         where group_id='81000000-0000-0000-0000-000000000011'
           and member_id='82000000-0000-0000-0000-000000000012') as passed;

-- The organizer turns it on.
update public.profiles set vet_new_joiners = true
where id='81000000-0000-0000-0000-000000000011';

insert into public.swipes (swiper_id, target_id, direction)
values ('83000000-0000-0000-0000-000000000013','81000000-0000-0000-0000-000000000011','LIKE');

select 'V2 with vetting on a right swipe becomes a request' as test,
       (select status = 'PENDING' from public.trip_invites
         where group_id='81000000-0000-0000-0000-000000000011'
           and solo_id='83000000-0000-0000-0000-000000000013') as passed;
select 'V3 and does not put them aboard yet' as test,
       (select count(*) = 0 from public.trip_members
         where group_id='81000000-0000-0000-0000-000000000011'
           and member_id='83000000-0000-0000-0000-000000000013') as passed;

-- The traveler aboard approves, which must finish the join they already asked
-- for rather than leaving them approved but outside.
set role authenticated;
set app.current_user_id = '82000000-0000-0000-0000-000000000012';
select public.vote_on_trip_invite(
  (select id from public.trip_invites where solo_id='83000000-0000-0000-0000-000000000013'), true) into temp v1;
reset role;

select 'V4 approving a request puts the traveler aboard' as test,
       (select count(*) = 1 from public.trip_members
         where group_id='81000000-0000-0000-0000-000000000011'
           and member_id='83000000-0000-0000-0000-000000000013') as passed;
select 'V5 and the seat is taken' as test,
       (select spots_available = 3 from public.profiles
         where id='81000000-0000-0000-0000-000000000011') as passed;

-- A refused request leaves them out, and they cannot try again.
insert into public.swipes (swiper_id, target_id, direction)
values ('84000000-0000-0000-0000-000000000014','81000000-0000-0000-0000-000000000011','LIKE');
set role authenticated;
set app.current_user_id = '82000000-0000-0000-0000-000000000012';
select public.vote_on_trip_invite(
  (select id from public.trip_invites where solo_id='84000000-0000-0000-0000-000000000014'), false) into temp v2;
reset role;

select 'V6 a refused request keeps them out' as test,
       (select count(*) = 0 from public.trip_members
         where group_id='81000000-0000-0000-0000-000000000011'
           and member_id='84000000-0000-0000-0000-000000000014') as passed;

-- Turning the switch off again restores instant joining for the next person.
update public.profiles set vet_new_joiners = false
where id='81000000-0000-0000-0000-000000000011';
insert into auth.users (id, email) values ('85000000-0000-0000-0000-000000000015','late@t');
update public.profiles set full_name='Late', profile_type='SOLO', age=24, is_onboarded=true
  where id='85000000-0000-0000-0000-000000000015';
insert into public.swipes (swiper_id, target_id, direction)
values ('85000000-0000-0000-0000-000000000015','81000000-0000-0000-0000-000000000011','LIKE');

-- Turning the flag off no longer restores instant joining; nothing does.
select 'V7 vetting off still routes through the trip' as test,
       (select count(*) = 0 from public.trip_members
         where group_id='81000000-0000-0000-0000-000000000011'
           and member_id='85000000-0000-0000-0000-000000000015') as passed;

select public.test_trip_accepts('81000000-0000-0000-0000-000000000011');

select 'V7b and approving boards them' as test,
       (select count(*) = 1 from public.trip_members
         where group_id='81000000-0000-0000-0000-000000000011'
           and member_id='85000000-0000-0000-0000-000000000015') as passed;

-- The switch is the organizer's, and means nothing on a solo profile.
select 'V8 a solo profile cannot carry the switch' as test,
       (select vet_new_joiners = false from public.profiles
         where id='83000000-0000-0000-0000-000000000013') as passed;
