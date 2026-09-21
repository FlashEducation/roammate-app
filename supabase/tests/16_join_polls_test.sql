-- ============================================================================
-- A join request shows up as a poll in the trip's chat, and the crew swiping
-- on it is what admits somebody.
-- ============================================================================
\set ON_ERROR_STOP on
\pset pager off
reset role;
reset app.current_user_id;

insert into auth.users (id, email) values
  ('ba100000-0000-0000-0000-00000000000a','ptrip@t'),
  ('ba200000-0000-0000-0000-00000000000b','pm1@t'),
  ('ba300000-0000-0000-0000-00000000000c','pm2@t'),
  ('ba400000-0000-0000-0000-00000000000d','pm3@t'),
  ('ba500000-0000-0000-0000-00000000000e','pcand@t');

-- A trip that admits somebody on three yeses.
update public.profiles set full_name='PollCrew', profile_type='GROUP', group_size=8,
  trip_capacity=8, trip_title='Poll Trip', is_onboarded=true, approvals_required=3
  where id='ba100000-0000-0000-0000-00000000000a';
update public.profiles set full_name='PM1', profile_type='SOLO', age=30, is_onboarded=true where id='ba200000-0000-0000-0000-00000000000b';
update public.profiles set full_name='PM2', profile_type='SOLO', age=31, is_onboarded=true where id='ba300000-0000-0000-0000-00000000000c';
update public.profiles set full_name='PM3', profile_type='SOLO', age=32, is_onboarded=true where id='ba400000-0000-0000-0000-00000000000d';
update public.profiles set full_name='Cand', profile_type='SOLO', age=29, is_onboarded=true where id='ba500000-0000-0000-0000-00000000000e';

-- Three travelers aboard, admitted by the organizer.
insert into public.swipes (swiper_id, target_id, direction) values
  ('ba200000-0000-0000-0000-00000000000b','ba100000-0000-0000-0000-00000000000a','LIKE'),
  ('ba300000-0000-0000-0000-00000000000c','ba100000-0000-0000-0000-00000000000a','LIKE'),
  ('ba400000-0000-0000-0000-00000000000d','ba100000-0000-0000-0000-00000000000a','LIKE');
select public.test_trip_accepts('ba100000-0000-0000-0000-00000000000a');

select 'P1 three travelers are aboard' as test,
       (select count(*) = 3 from public.trip_members
         where group_id='ba100000-0000-0000-0000-00000000000a') as passed;

-- A candidate asks to join.
insert into public.swipes (swiper_id, target_id, direction)
values ('ba500000-0000-0000-0000-00000000000e','ba100000-0000-0000-0000-00000000000a','LIKE');

select 'P2 the request posts a poll into the trip chat' as test,
       (select count(*) = 1 from public.messages m
         join public.trip_invites i on i.id = m.invite_id
        where m.group_id = 'ba100000-0000-0000-0000-00000000000a'
          and i.solo_id = 'ba500000-0000-0000-0000-00000000000e') as passed;

select 'P3 a poll has no author and no words' as test,
       (select sender_id is null and btrim(content) = ''
          from public.messages
         where invite_id = (select id from public.trip_invites
                             where solo_id='ba500000-0000-0000-0000-00000000000e')) as passed;

-- What a member sees when the poll renders.
set role authenticated;
set app.current_user_id = 'ba200000-0000-0000-0000-00000000000b';

select 'P4 the poll names who is asking and the bar' as test,
       (select solo_name = 'Cand' and bar = 3 and approvals = 0 and can_vote
          from public.join_poll((select id from public.trip_invites
                                  where solo_id='ba500000-0000-0000-0000-00000000000e'))) as passed;

-- Two swipe right. Not enough yet.
select public.swipe_join_poll((select id from public.trip_invites
  where solo_id='ba500000-0000-0000-0000-00000000000e'), true);
set app.current_user_id = 'ba300000-0000-0000-0000-00000000000c';
select public.swipe_join_poll((select id from public.trip_invites
  where solo_id='ba500000-0000-0000-0000-00000000000e'), true);
reset role;

select 'P5 two of three yeses is not enough' as test,
       (select status = 'PENDING' from public.trip_invites
         where solo_id='ba500000-0000-0000-0000-00000000000e') as passed;

select 'P6 the tally is live, not frozen at posting' as test,
       (select count(*) = 2 from public.trip_invite_votes v
         join public.trip_invites i on i.id = v.invite_id
        where i.solo_id = 'ba500000-0000-0000-0000-00000000000e' and v.approve) as passed;

-- The third yes carries it.
set role authenticated;
set app.current_user_id = 'ba400000-0000-0000-0000-00000000000d';
select public.swipe_join_poll((select id from public.trip_invites
  where solo_id='ba500000-0000-0000-0000-00000000000e'), true);
reset role;
reset app.current_user_id;

select 'P7 the third yes admits them' as test,
       (select status = 'APPROVED' from public.trip_invites
         where solo_id='ba500000-0000-0000-0000-00000000000e') as passed;

select 'P8 and they are aboard' as test,
       (select count(*) = 1 from public.trip_members
         where group_id='ba100000-0000-0000-0000-00000000000a'
           and member_id='ba500000-0000-0000-0000-00000000000e') as passed;

select 'P9 three yeses did it, not the organizer' as test,
       (select count(*) = 0 from public.trip_invite_votes v
         join public.trip_invites i on i.id = v.invite_id
        where i.solo_id = 'ba500000-0000-0000-0000-00000000000e'
          and v.voter_id = 'ba100000-0000-0000-0000-00000000000a') as passed;

-- Somebody with no place on the trip cannot see or answer the poll. The
-- candidate themselves is aboard by now, so the outsider here is a traveler
-- who never asked.
insert into auth.users (id, email) values ('ba600000-0000-0000-0000-00000000000f','pout@t');
update public.profiles set full_name='Outsider', profile_type='SOLO', age=34, is_onboarded=true
  where id='ba600000-0000-0000-0000-00000000000f';

set role authenticated;
set app.current_user_id = 'ba600000-0000-0000-0000-00000000000f';
select 'P10 an outsider cannot read the poll' as test,
       (select count(*) = 0 from public.join_poll(
          (select id from public.trip_invites
            where solo_id='ba500000-0000-0000-0000-00000000000e'))) as passed;
reset role;
reset app.current_user_id;

select 'P11 a poll a trip never raised does not exist' as test,
       (select count(*) = 0 from public.messages
         where invite_id is not null
           and group_id = 'ba600000-0000-0000-0000-00000000000f') as passed;
