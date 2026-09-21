-- ============================================================================
-- Who an organizer can bring onto a trip: people they matched with, or anyone
-- at all by email.
-- ============================================================================
\set ON_ERROR_STOP on
\pset pager off
reset role;
reset app.current_user_id;

insert into auth.users (id, email) values
  ('ea100000-0000-0000-0000-00000000001a','host@t'),
  ('ea200000-0000-0000-0000-00000000002a','friend@t'),
  ('ea300000-0000-0000-0000-00000000003a','stranger@t'),
  ('ea400000-0000-0000-0000-00000000004a','byemail@t');

update public.profiles set full_name='Host', profile_type='SOLO', age=30, is_onboarded=true where id='ea100000-0000-0000-0000-00000000001a';
update public.profiles set full_name='Friend', profile_type='SOLO', age=29, is_onboarded=true where id='ea200000-0000-0000-0000-00000000002a';
update public.profiles set full_name='Stranger', profile_type='SOLO', age=31, is_onboarded=true where id='ea300000-0000-0000-0000-00000000003a';
update public.profiles set full_name='ByEmail', profile_type='SOLO', age=32, is_onboarded=true where id='ea400000-0000-0000-0000-00000000004a';

-- Host and Friend match; Stranger is nobody to Host.
insert into public.swipes (swiper_id, target_id, direction) values
  ('ea100000-0000-0000-0000-00000000001a','ea200000-0000-0000-0000-00000000002a','LIKE'),
  ('ea200000-0000-0000-0000-00000000002a','ea100000-0000-0000-0000-00000000001a','LIKE');

set role authenticated;
set app.current_user_id = 'ea100000-0000-0000-0000-00000000001a';
select public.create_trip('Host Trip', array['Spain'], 6, null, null, 1) as ht \gset
reset role;

select 'E1 matching is what the rule turns on' as test,
       (public.have_matched('ea100000-0000-0000-0000-00000000001a','ea200000-0000-0000-0000-00000000002a')
        and not public.have_matched('ea100000-0000-0000-0000-00000000001a','ea300000-0000-0000-0000-00000000003a')) as passed;

-- A stranger cannot be invited in the app.
set role authenticated;
set app.current_user_id = 'ea100000-0000-0000-0000-00000000001a';
do $$
begin
  begin
    perform public.invite_to_trip(
      (select id from public.profiles where trip_title='Host Trip'),
      'ea300000-0000-0000-0000-00000000003a');
    raise exception 'INVITE_SHOULD_HAVE_FAILED';
  exception when others then
    if sqlerrm = 'INVITE_SHOULD_HAVE_FAILED' then raise; end if;
  end;
end $$;
select 'E2 a stranger cannot be invited in the app' as test, true as passed;

-- Somebody you matched with can be.
select public.invite_to_trip(:'ht', 'ea200000-0000-0000-0000-00000000002a');
reset role;

select 'E3 a match can be invited' as test,
       (select count(*) = 1 from public.trip_invites
         where group_id = :'ht' and solo_id='ea200000-0000-0000-0000-00000000002a') as passed;

select 'E4 the invitation still goes to the crew' as test,
       (select status = 'PENDING' from public.trip_invites
         where group_id = :'ht' and solo_id='ea200000-0000-0000-0000-00000000002a') as passed;

-- Being invited by the organizer is not being waved through: the trip's own
-- bar still applies, and here the organizer is the one who has to answer.
select public.test_trip_accepts(:'ht');

select 'E4b the trip agreeing is only the trip''s half' as test,
       (select count(*) = 0 from public.trip_members
         where group_id = :'ht' and member_id='ea200000-0000-0000-0000-00000000002a') as passed;

-- Being wanted by a trip is not the same as joining one, so the traveller
-- still says yes for themselves. Their right swipe completes it.
insert into public.swipes (swiper_id, target_id, direction)
values ('ea200000-0000-0000-0000-00000000002a', :'ht', 'LIKE');

select 'E4c and the traveller accepting boards them' as test,
       (select count(*) = 1 from public.trip_members
         where group_id = :'ht' and member_id='ea200000-0000-0000-0000-00000000002a') as passed;

-- invitable_matches offers the match, never the stranger, and drops people
-- already asked.
set role authenticated;
set app.current_user_id = 'ea100000-0000-0000-0000-00000000001a';
select 'E5 the picker offers matches only' as test,
       (select count(*) = 0 from public.invitable_matches(:'ht')
         where id = 'ea300000-0000-0000-0000-00000000003a') as passed;

-- Somebody not on RoamSquad yet: by email.
select public.invite_to_trip_by_email(:'ht', 'Newcomer@Example.com ') as eid \gset
reset role;

-- Captured here, as the sender would have it. An invitee cannot read the row.
select token as etoken from public.trip_email_invites where id = :'eid' \gset

select 'E6 an email invitation is recorded' as test,
       (select email = 'newcomer@example.com' and status = 'PENDING'
          from public.trip_email_invites where id = :'eid') as passed;

select 'E7 it carries a token nobody can guess' as test,
       (select length(token) >= 32 from public.trip_email_invites where id = :'eid') as passed;

-- Only the trip invites by email.
set role authenticated;
set app.current_user_id = 'ea300000-0000-0000-0000-00000000003a';
do $$
begin
  begin
    perform public.invite_to_trip_by_email(
      (select id from public.profiles where trip_title='Host Trip'), 'x@y.com');
    raise exception 'EMAIL_SHOULD_HAVE_FAILED';
  exception when others then
    if sqlerrm = 'EMAIL_SHOULD_HAVE_FAILED' then raise; end if;
  end;
end $$;
reset role;
select 'E8 an outsider cannot invite to somebody else''s trip' as test, true as passed;

-- Accepting the token puts them aboard.
set role authenticated;
set app.current_user_id = 'ea400000-0000-0000-0000-00000000004a';
select public.accept_trip_email_invite(:'etoken');
reset role;
reset app.current_user_id;

select 'E9 accepting an email invite boards them' as test,
       (select count(*) = 1 from public.trip_members
         where group_id = :'ht' and member_id='ea400000-0000-0000-0000-00000000004a') as passed;

select 'E10 and the invitation is spent' as test,
       (select status = 'ACCEPTED' and accepted_by='ea400000-0000-0000-0000-00000000004a'
          from public.trip_email_invites where id = :'eid') as passed;

-- A spent token is not a back door.
select set_config('app.spent_token', :'etoken', false);
set role authenticated;
set app.current_user_id = 'ea300000-0000-0000-0000-00000000003a';
do $$
begin
  begin
    perform public.accept_trip_email_invite(current_setting('app.spent_token', true));
    raise exception 'REUSE_SHOULD_HAVE_FAILED';
  exception when others then
    if sqlerrm = 'REUSE_SHOULD_HAVE_FAILED' then raise; end if;
  end;
end $$;
reset role;
reset app.current_user_id;
select 'E11 a spent token cannot be reused' as test, true as passed;
