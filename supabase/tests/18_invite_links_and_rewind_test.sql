\set ON_ERROR_STOP on
\pset pager off
reset role; reset app.current_user_id;

-- Invite links (migration 27) and rewind (migration 28).

insert into auth.users (id,email) values
  ('d3000000-0000-0000-0000-000000000001','lorg@t'),
  ('d3000000-0000-0000-0000-000000000002','la@t'),
  ('d3000000-0000-0000-0000-000000000003','lb@t'),
  ('d3000000-0000-0000-0000-000000000004','lc@t'),
  ('d3000000-0000-0000-0000-000000000005','lp1@t'),
  ('d3000000-0000-0000-0000-000000000006','lp2@t'),
  ('d3000000-0000-0000-0000-000000000007','lgroup@t');
update public.profiles set full_name='LOrg',profile_type='SOLO',age=34,is_onboarded=true where id='d3000000-0000-0000-0000-000000000001';
update public.profiles set full_name='LA',profile_type='SOLO',age=30,is_onboarded=true where id='d3000000-0000-0000-0000-000000000002';
update public.profiles set full_name='LB',profile_type='SOLO',age=29,is_onboarded=true where id='d3000000-0000-0000-0000-000000000003';
update public.profiles set full_name='LC',profile_type='SOLO',age=28,is_onboarded=true where id='d3000000-0000-0000-0000-000000000004';
update public.profiles set full_name='LP1',profile_type='SOLO',age=27,is_onboarded=true where id='d3000000-0000-0000-0000-000000000005';
update public.profiles set full_name='LP2',profile_type='SOLO',age=26,is_onboarded=true where id='d3000000-0000-0000-0000-000000000006';
update public.profiles set full_name='LGroup',profile_type='GROUP',trip_capacity=5,trip_title='Legacy Five',is_onboarded=true where id='d3000000-0000-0000-0000-000000000007';

create temp table l_ctx (k text primary key, v uuid);
create temp table l_codes (k text primary key, v text);

set app.current_user_id='d3000000-0000-0000-0000-000000000001';
insert into l_ctx select 'open', public.create_trip('Link Trip', '{Japan}', '{}', '$$', null, null, 3, false, null);
insert into l_ctx select 'vet', public.create_trip('Link Vetted', '{Italy}', '{}', '$$', null, null, 5, true, null);

-- ---------------------------------------------------------------------------
-- Links: only the hash is stored, and the code is the credential.
-- ---------------------------------------------------------------------------
set app.current_user_id='d3000000-0000-0000-0000-000000000002';
do $$
begin
  begin
    perform public.create_trip_invite_link((select v from l_ctx where k='open'));
    raise exception 'LINK_SHOULD_HAVE_FAILED';
  exception when others then
    if sqlerrm <> 'Only the trip organizer can create invite links' then raise; end if;
  end;
end $$;
select 'L1 only the organizer can create a link' as test,
       (select count(*) = 0 from public.trip_invite_links) as passed;

set app.current_user_id='d3000000-0000-0000-0000-000000000001';
insert into l_codes select 'c1', code from public.create_trip_invite_link((select v from l_ctx where k='open'));
select 'L2 the database keeps a hash, never the code' as test,
       (select count(*) = 1 from public.trip_invite_links
         where length(code_hash) = 64
           and code_hash <> (select v from l_codes where k='c1')) as passed;

set app.current_user_id='d3000000-0000-0000-0000-000000000002';
select 'L3 the code previews the trip' as test,
       (select count(*) = 1 from public.preview_trip_invite_link((select v from l_codes where k='c1'))
         where trip_id = (select v from l_ctx where k='open')) as passed;
select 'L4 a guessed code previews nothing' as test,
       (select count(*) = 0 from public.preview_trip_invite_link('not-a-real-code-000000')) as passed;
select 'L5 redeeming joins the trip' as test,
       (select status = 'JOINED' from public.redeem_trip_invite_link((select v from l_codes where k='c1'))) as passed;
select 'L6 and spends a use' as test,
       (select uses = 1 from public.trip_invite_links
         where trip_id = (select v from l_ctx where k='open')) as passed;

-- A capped link stops working when the cap is spent.
set app.current_user_id='d3000000-0000-0000-0000-000000000001';
insert into l_codes select 'c2', code from public.create_trip_invite_link((select v from l_ctx where k='open'), 1);
set app.current_user_id='d3000000-0000-0000-0000-000000000003';
select public.redeem_trip_invite_link((select v from l_codes where k='c2'));
set app.current_user_id='d3000000-0000-0000-0000-000000000004';
do $$
begin
  begin
    perform public.redeem_trip_invite_link((select v from l_codes where k='c2'));
    raise exception 'REDEEM_SHOULD_HAVE_FAILED';
  exception when others then
    if sqlerrm <> 'That invite link is not valid anymore' then raise; end if;
  end;
end $$;
select 'L7 a spent link refuses the next traveler' as test,
       (select count(*) = 2 from public.trip_members
         where group_id = (select v from l_ctx where k='open')) as passed;

-- The trip is full now (organizer plus two): a fresh link cannot oversell it.
set app.current_user_id='d3000000-0000-0000-0000-000000000001';
insert into l_codes select 'c3', code from public.create_trip_invite_link((select v from l_ctx where k='open'));
set app.current_user_id='d3000000-0000-0000-0000-000000000004';
do $$
begin
  begin
    perform public.redeem_trip_invite_link((select v from l_codes where k='c3'));
    raise exception 'REDEEM_SHOULD_HAVE_FAILED';
  exception when others then
    if sqlerrm <> 'This trip is full' then raise; end if;
  end;
end $$;
select 'L8 a link cannot oversell a full trip' as test,
       (select count(*) = 2 from public.trip_members
         where group_id = (select v from l_ctx where k='open')) as passed;

-- Revoked and expired links are dead.
set app.current_user_id='d3000000-0000-0000-0000-000000000001';
with created as (
  select * from public.create_trip_invite_link((select v from l_ctx where k='vet'))
),
a as (insert into l_ctx select 'link4', link_id from created),
b as (insert into l_codes select 'c4', code from created)
select 'link4 created' as note;
select public.revoke_trip_invite_link((select v from l_ctx where k='link4'));
insert into l_codes select 'c5', code from public.create_trip_invite_link((select v from l_ctx where k='vet'), null, interval '-1 hour');
set app.current_user_id='d3000000-0000-0000-0000-000000000004';
select 'L9 a revoked link previews nothing' as test,
       (select count(*) = 0 from public.preview_trip_invite_link((select v from l_codes where k='c4'))) as passed;
do $$
begin
  begin
    perform public.redeem_trip_invite_link((select v from l_codes where k='c5'));
    raise exception 'REDEEM_SHOULD_HAVE_FAILED';
  exception when others then
    if sqlerrm <> 'That invite link is not valid anymore' then raise; end if;
  end;
end $$;
select 'L10 an expired link cannot be redeemed' as test,
       (select count(*) = 0 from public.trip_members
         where group_id = (select v from l_ctx where k='vet')
           and member_id = 'd3000000-0000-0000-0000-000000000004') as passed;

-- Redeeming into a vetting trip asks for the vote, like any other join.
set app.current_user_id='d3000000-0000-0000-0000-000000000002';
select public.join_trip((select v from l_ctx where k='vet'));
set app.current_user_id='d3000000-0000-0000-0000-000000000001';
-- Even the first to ask waits for the organizer (32).
select public.vote_on_trip_invite(
  (select id from public.trip_invites
    where group_id = (select v from l_ctx where k='vet')
      and solo_id = 'd3000000-0000-0000-0000-000000000002' and status = 'PENDING'),
  true);
insert into l_codes select 'c6', code from public.create_trip_invite_link((select v from l_ctx where k='vet'));
set app.current_user_id='d3000000-0000-0000-0000-000000000004';
select 'L11 redeeming a vetting trip link starts the vote' as test,
       (select status = 'PENDING_VOTE' from public.redeem_trip_invite_link((select v from l_codes where k='c6'))) as passed;
set app.current_user_id='d3000000-0000-0000-0000-000000000002';
select public.vote_on_trip_invite(
  (select id from public.trip_invites
    where group_id = (select v from l_ctx where k='vet')
      and solo_id = 'd3000000-0000-0000-0000-000000000004' and status = 'PENDING'),
  true);
set app.current_user_id='d3000000-0000-0000-0000-000000000001';
select public.vote_on_trip_invite(
  (select id from public.trip_invites
    where group_id = (select v from l_ctx where k='vet')
      and solo_id = 'd3000000-0000-0000-0000-000000000004' and status = 'PENDING'),
  true);
reset role;
select 'L12 and the carried vote seats the traveler' as test,
       (select count(*) = 1 from public.trip_members
         where group_id = (select v from l_ctx where k='vet')
           and member_id = 'd3000000-0000-0000-0000-000000000004') as passed;

-- ---------------------------------------------------------------------------
-- Rewind.
-- ---------------------------------------------------------------------------
insert into public.subscriptions (profile_id, tier, expires_at)
  values ('d3000000-0000-0000-0000-000000000005', 'PLUS', now() + interval '30 days');

insert into public.swipes(swiper_id,target_id,direction)
  values ('d3000000-0000-0000-0000-000000000002','d3000000-0000-0000-0000-000000000003','PASS');
set app.current_user_id='d3000000-0000-0000-0000-000000000002';
do $$
begin
  begin
    perform public.rewind_last_swipe();
    raise exception 'REWIND_SHOULD_HAVE_FAILED';
  exception when others then
    if sqlerrm <> 'Rewind is a RoamMate+ benefit' then raise; end if;
  end;
end $$;
select 'R1 rewind is a Plus benefit, refused for free accounts' as test,
       (select count(*) = 1 from public.swipes
         where swiper_id = 'd3000000-0000-0000-0000-000000000002') as passed;

-- A matched like: the match goes with the swipe.
insert into public.swipes(swiper_id,target_id,direction)
  values ('d3000000-0000-0000-0000-000000000005','d3000000-0000-0000-0000-000000000006','LIKE'),
         ('d3000000-0000-0000-0000-000000000006','d3000000-0000-0000-0000-000000000005','LIKE');
set app.current_user_id='d3000000-0000-0000-0000-000000000005';
select 'R2 rewinding a matched like says it had a match' as test,
       (select had_match from public.rewind_last_swipe()) as passed;
select 'R3 and the match is gone, the other like untouched' as test,
       (select count(*) = 0 from public.matches
         where user1_id = 'd3000000-0000-0000-0000-000000000005')
       and
       (select count(*) = 1 from public.swipes
         where swiper_id = 'd3000000-0000-0000-0000-000000000006') as passed;

-- An unmatched like: just the swipe goes.
insert into public.swipes(swiper_id,target_id,direction)
  values ('d3000000-0000-0000-0000-000000000005','d3000000-0000-0000-0000-000000000002','LIKE');
select 'R4 rewinding an unmatched like reports no match' as test,
       (select had_match = false from public.rewind_last_swipe()) as passed;
select 'R5 and the card is unswiped, so it can be dealt again' as test,
       (select count(*) = 0 from public.swipes
         where swiper_id = 'd3000000-0000-0000-0000-000000000005'
           and target_id = 'd3000000-0000-0000-0000-000000000002') as passed;

-- A trip join by swipe: the seat and the match both go back.
insert into public.swipes(swiper_id,target_id,direction)
  values ('d3000000-0000-0000-0000-000000000005','d3000000-0000-0000-0000-000000000007','LIKE');
select test_support.like_back();
select 'R6 the join landed first' as test,
       (select count(*) = 1 from public.trip_members
         where group_id = 'd3000000-0000-0000-0000-000000000007'
           and member_id = 'd3000000-0000-0000-0000-000000000005') as passed;
select public.rewind_last_swipe();
select 'R7 rewinding it returns the seat' as test,
       (select count(*) = 0 from public.trip_members
         where group_id = 'd3000000-0000-0000-0000-000000000007'
           and member_id = 'd3000000-0000-0000-0000-000000000005')
       and
       (select spots_available = 4 from public.trips
         where id = 'd3000000-0000-0000-0000-000000000007') as passed;

-- A pass rewinds too, and then there is nothing left.
insert into public.swipes(swiper_id,target_id,direction)
  values ('d3000000-0000-0000-0000-000000000005','d3000000-0000-0000-0000-000000000003','PASS');
select 'R8 a pass can be rewound' as test,
       (select direction = 'PASS' from public.rewind_last_swipe()) as passed;
do $$
begin
  begin
    perform public.rewind_last_swipe();
    raise exception 'REWIND_SHOULD_HAVE_FAILED';
  exception when others then
    if sqlerrm <> 'There is no swipe to rewind' then raise; end if;
  end;
end $$;
select 'R9 with nothing left, rewind says so' as test,
       (select count(*) = 0 from public.swipes
         where swiper_id = 'd3000000-0000-0000-0000-000000000005') as passed;

reset role; reset app.current_user_id;
