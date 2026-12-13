\set ON_ERROR_STOP on
\pset pager off
reset role; reset app.current_user_id;

-- Legitimate invitations (migration 27): a named traveler is invited, sees
-- the trip, and answers; accepting runs the same vetting, capacity and block
-- rules as joining. Links carry a code whose hash is all that is stored.

insert into auth.users (id,email) values
  ('d2000000-0000-0000-0000-000000000001','iorg@t'),
  ('d2000000-0000-0000-0000-000000000002','im@t'),
  ('d2000000-0000-0000-0000-000000000003','ii@t'),
  ('d2000000-0000-0000-0000-000000000004','io@t'),
  ('d2000000-0000-0000-0000-000000000005','ib@t'),
  ('d2000000-0000-0000-0000-000000000006','ij@t'),
  ('d2000000-0000-0000-0000-000000000007','ik@t');
update public.profiles set full_name='IOrg',profile_type='SOLO',age=33,is_onboarded=true where id='d2000000-0000-0000-0000-000000000001';
update public.profiles set full_name='IM',profile_type='SOLO',age=30,is_onboarded=true where id='d2000000-0000-0000-0000-000000000002';
update public.profiles set full_name='II',profile_type='SOLO',age=28,is_onboarded=true where id='d2000000-0000-0000-0000-000000000003';
update public.profiles set full_name='IO',profile_type='SOLO',age=26,is_onboarded=true where id='d2000000-0000-0000-0000-000000000004';
update public.profiles set full_name='IB',profile_type='SOLO',age=25,is_onboarded=true where id='d2000000-0000-0000-0000-000000000005';
update public.profiles set full_name='IJ',profile_type='SOLO',age=24,is_onboarded=true where id='d2000000-0000-0000-0000-000000000006';
update public.profiles set full_name='IK',profile_type='SOLO',age=23,is_onboarded=true where id='d2000000-0000-0000-0000-000000000007';

create temp table i_ctx (k text primary key, v uuid);
create temp table i_codes (k text primary key, v text);

set app.current_user_id='d2000000-0000-0000-0000-000000000001';
insert into i_ctx select 'vet',  public.create_trip('Vetted Trip', '{Italy}', '{}', '$$', null, null, 5, true, null);
insert into i_ctx select 'open', public.create_trip('Open Trip', '{Spain}', '{}', '$$', null, null, 3, false, null);
insert into i_ctx select 'tiny', public.create_trip('Tiny Trip', '{Peru}', '{}', '$', null, null, 2, false, null);

-- ---------------------------------------------------------------------------
-- Personal invitations.
-- ---------------------------------------------------------------------------
set app.current_user_id='d2000000-0000-0000-0000-000000000002';
do $$
begin
  begin
    perform public.invite_to_trip((select v from i_ctx where k='open'), 'd2000000-0000-0000-0000-000000000003');
    raise exception 'INVITE_SHOULD_HAVE_FAILED';
  exception when others then
    if sqlerrm <> 'Only the trip organizer can invite travelers' then raise; end if;
  end;
end $$;
select 'I1 only the organizer can invite' as test,
       (select count(*) = 0 from public.trip_personal_invites) as passed;

set app.current_user_id='d2000000-0000-0000-0000-000000000001';
insert into i_ctx select 'inv1', public.invite_to_trip((select v from i_ctx where k='open'), 'd2000000-0000-0000-0000-000000000003', 'Come along');

set app.current_user_id='d2000000-0000-0000-0000-000000000003';
select 'I2 the invitee sees the invitation with the trip attached' as test,
       (select count(*) = 1 from public.my_trip_invites()
         where trip_id = (select v from i_ctx where k='open') and status = 'PENDING') as passed;
select 'I3 and was notified about it' as test,
       (select count(*) >= 1 from public.notification_queue
         where recipient_id = 'd2000000-0000-0000-0000-000000000003'
           and kind = 'TRIP_INVITE' and data->>'screen' = 'Trips') as passed;

select 'I4 declining answers it' as test,
       (select public.respond_to_trip_invite((select v from i_ctx where k='inv1'), false) = 'DECLINED') as passed;
do $$
begin
  begin
    perform public.respond_to_trip_invite((select v from i_ctx where k='inv1'), true);
    raise exception 'RESPOND_SHOULD_HAVE_FAILED';
  exception when others then
    if sqlerrm <> 'That invitation has already been answered' then raise; end if;
  end;
end $$;
select 'I5 an answered invitation cannot be answered again' as test,
       (select status = 'DECLINED' from public.trip_personal_invites
         where id = (select v from i_ctx where k='inv1')) as passed;

set app.current_user_id='d2000000-0000-0000-0000-000000000001';
insert into i_ctx select 'inv2', public.invite_to_trip((select v from i_ctx where k='open'), 'd2000000-0000-0000-0000-000000000003');
set app.current_user_id='d2000000-0000-0000-0000-000000000003';
select 'I6 accepting an open trip invitation joins at once' as test,
       (select public.respond_to_trip_invite((select v from i_ctx where k='inv2'), true) = 'JOINED') as passed;
select 'I7 with the membership and the match to show for it' as test,
       (select count(*) = 1 from public.trip_members
         where group_id = (select v from i_ctx where k='open')
           and member_id = 'd2000000-0000-0000-0000-000000000003') as passed;

-- ---------------------------------------------------------------------------
-- Accepting into a vetting trip goes through the vote, and a traveler can
-- accept a second trip's invitation while already on a first trip.
-- ---------------------------------------------------------------------------
set app.current_user_id='d2000000-0000-0000-0000-000000000001';
insert into i_ctx select 'inv3', public.invite_to_trip((select v from i_ctx where k='vet'), 'd2000000-0000-0000-0000-000000000002');
set app.current_user_id='d2000000-0000-0000-0000-000000000002';
select 'I8 the first aboard a vetting trip joins without a vote' as test,
       (select public.respond_to_trip_invite((select v from i_ctx where k='inv3'), true) = 'JOINED') as passed;

set app.current_user_id='d2000000-0000-0000-0000-000000000001';
insert into i_ctx select 'inv4', public.invite_to_trip((select v from i_ctx where k='vet'), 'd2000000-0000-0000-0000-000000000003');
set app.current_user_id='d2000000-0000-0000-0000-000000000003';
select 'I9 accepting a second trip while on a first starts its vote' as test,
       (select public.respond_to_trip_invite((select v from i_ctx where k='inv4'), true) = 'PENDING_VOTE') as passed;
select 'I10 and the traveler is not aboard until the vote carries' as test,
       (select count(*) = 0 from public.trip_members
         where group_id = (select v from i_ctx where k='vet')
           and member_id = 'd2000000-0000-0000-0000-000000000003') as passed;

set app.current_user_id='d2000000-0000-0000-0000-000000000002';
select public.vote_on_trip_invite(
  (select id from public.trip_invites
    where group_id = (select v from i_ctx where k='vet')
      and solo_id = 'd2000000-0000-0000-0000-000000000003' and status = 'PENDING'),
  true);
reset role;
select 'I11 once the vote carries, the traveler is on both trips at once' as test,
       (select count(*) = 2 from public.trip_members
         where member_id = 'd2000000-0000-0000-0000-000000000003'
           and group_id in ((select v from i_ctx where k='open'),
                            (select v from i_ctx where k='vet'))) as passed;

-- A no vote keeps the traveler out.
set app.current_user_id='d2000000-0000-0000-0000-000000000001';
insert into i_ctx select 'inv5', public.invite_to_trip((select v from i_ctx where k='vet'), 'd2000000-0000-0000-0000-000000000004');
set app.current_user_id='d2000000-0000-0000-0000-000000000004';
select public.respond_to_trip_invite((select v from i_ctx where k='inv5'), true);
set app.current_user_id='d2000000-0000-0000-0000-000000000002';
select public.vote_on_trip_invite(
  (select id from public.trip_invites
    where group_id = (select v from i_ctx where k='vet')
      and solo_id = 'd2000000-0000-0000-0000-000000000004' and status = 'PENDING'),
  false);
reset role;
select 'I12 a declined vote means no seat' as test,
       (select count(*) = 0 from public.trip_members
         where group_id = (select v from i_ctx where k='vet')
           and member_id = 'd2000000-0000-0000-0000-000000000004') as passed;

-- ---------------------------------------------------------------------------
-- Revoke and expire.
-- ---------------------------------------------------------------------------
set app.current_user_id='d2000000-0000-0000-0000-000000000001';
insert into i_ctx select 'inv6', public.invite_to_trip((select v from i_ctx where k='open'), 'd2000000-0000-0000-0000-000000000005');
select public.revoke_trip_invite((select v from i_ctx where k='inv6'));
select 'I13 the organizer can revoke a pending invitation' as test,
       (select status = 'REVOKED' from public.trip_personal_invites
         where id = (select v from i_ctx where k='inv6')) as passed;

insert into i_ctx select 'inv7', public.invite_to_trip((select v from i_ctx where k='open'), 'd2000000-0000-0000-0000-000000000006');
update public.trip_personal_invites set expires_at = now() - interval '1 minute'
  where id = (select v from i_ctx where k='inv7');
set app.current_user_id='d2000000-0000-0000-0000-000000000006';
select 'I14 an expired invitation is no longer pending in the inbox' as test,
       (select count(*) = 0 from public.my_trip_invites()
         where invite_id = (select v from i_ctx where k='inv7')
           and status = 'PENDING') as passed;
reset role;
select 'I15 and is marked expired' as test,
       (select status = 'EXPIRED' from public.trip_personal_invites
         where id = (select v from i_ctx where k='inv7')) as passed;

-- ---------------------------------------------------------------------------
-- Capacity is checked again when the invitation is accepted, not only when
-- it was sent: two invitations for one seat, the second acceptance fails.
-- ---------------------------------------------------------------------------
set app.current_user_id='d2000000-0000-0000-0000-000000000001';
insert into i_ctx select 'inv8', public.invite_to_trip((select v from i_ctx where k='tiny'), 'd2000000-0000-0000-0000-000000000006');
insert into i_ctx select 'inv9', public.invite_to_trip((select v from i_ctx where k='tiny'), 'd2000000-0000-0000-0000-000000000007');
set app.current_user_id='d2000000-0000-0000-0000-000000000006';
select public.respond_to_trip_invite((select v from i_ctx where k='inv8'), true);
set app.current_user_id='d2000000-0000-0000-0000-000000000007';
do $$
begin
  begin
    perform public.respond_to_trip_invite((select v from i_ctx where k='inv9'), true);
    raise exception 'ACCEPT_SHOULD_HAVE_FAILED';
  exception when others then
    if sqlerrm <> 'This trip is full' then raise; end if;
  end;
end $$;
select 'I16 the second acceptance finds the trip full' as test,
       (select count(*) = 1 from public.trip_members
         where group_id = (select v from i_ctx where k='tiny')) as passed;

-- ---------------------------------------------------------------------------
-- Blocks close invitations in both directions.
-- ---------------------------------------------------------------------------
set app.current_user_id='d2000000-0000-0000-0000-000000000001';
insert into i_ctx select 'inv10', public.invite_to_trip((select v from i_ctx where k='vet'), 'd2000000-0000-0000-0000-000000000005');
insert into public.blocks (blocker_id, blocked_id)
  values ('d2000000-0000-0000-0000-000000000005', 'd2000000-0000-0000-0000-000000000001');
select 'I17 a block ends the pending invitation between the two' as test,
       (select status = 'REVOKED' from public.trip_personal_invites
         where id = (select v from i_ctx where k='inv10')) as passed;
do $$
begin
  begin
    perform public.invite_to_trip((select v from i_ctx where k='vet'), 'd2000000-0000-0000-0000-000000000005');
    raise exception 'INVITE_SHOULD_HAVE_FAILED';
  exception when others then
    if sqlerrm <> 'You cannot invite that traveler' then raise; end if;
  end;
end $$;
select 'I18 a blocked traveler cannot be invited again' as test,
       (select count(*) = 0 from public.trip_personal_invites
         where trip_id = (select v from i_ctx where k='vet')
           and invitee_id = 'd2000000-0000-0000-0000-000000000005'
           and status = 'PENDING') as passed;
reset role; reset app.current_user_id;
