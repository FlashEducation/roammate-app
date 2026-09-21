-- ============================================================================
-- RoamSquad — three ways an invite failed the people involved in it.
--
-- 1. Nobody was told a vote was waiting. A proposal needs every traveler
--    aboard before anybody can join, and the only way to discover one was to
--    open the Trips tab and notice a banner. A unanimity rule whose voters are
--    never asked is a rule that quietly never completes.
-- 2. A traveler who asked to join a vetting trip could not take it back. They
--    could withdraw a like anywhere else in the app by never sending it; here
--    a tap put them in front of a group vote with no way out.
-- 3. Blocking somebody hid them without settling the vote about them. The
--    block worked — list_trip_invites filters on it — but the invite stayed
--    PENDING, invisible to the person who blocked and still counting their
--    silence as a vote nobody could cast. That is the hang from 22 again,
--    reached by a different road.
-- ============================================================================

alter type public.notification_kind add value if not exists 'TRIP_INVITE';
alter type public.notification_kind add value if not exists 'TRIP_INVITE_SETTLED';

-- ---------------------------------------------------------------------------
-- 1. Ask the people whose agreement is required.
--
-- An AFTER trigger rather than part of resolve_trip_invite: a proposal that
-- resolves immediately (a trip with nobody aboard) should notify nobody, and
-- this way that falls out of there being no members to select.
-- ---------------------------------------------------------------------------
create or replace function public.notify_trip_invite()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
declare
  v_trip text;
  v_solo text;
begin
  if new.status is distinct from 'PENDING' then
    return new;
  end if;

  select coalesce(trip_title, full_name, 'your trip') into v_trip
  from public.profiles where id = new.group_id;
  select coalesce(full_name, 'Someone') into v_solo
  from public.profiles where id = new.solo_id;

  insert into public.notification_queue (recipient_id, kind, title, body, data)
  select
    tm.member_id,
    'TRIP_INVITE'::public.notification_kind,
    v_trip,
    v_solo || ' wants to join. Nobody is added until everyone aboard agrees.',
    jsonb_build_object('screen', 'TripVotes', 'inviteId', new.id)
  from public.trip_members tm
  where tm.group_id = new.group_id
    -- Never notify the candidate, even in the odd case where they are also
    -- aboard some other way: the vote about them is private.
    and tm.member_id <> new.solo_id
    -- A block in either direction means this person is not being asked.
    and not exists (
      select 1 from public.blocks b
      where (b.blocker_id = tm.member_id and b.blocked_id = new.solo_id)
         or (b.blocker_id = new.solo_id and b.blocked_id = tm.member_id)
    );

  return new;
end;
$$;

drop trigger if exists on_trip_invite_created on public.trip_invites;
create trigger on_trip_invite_created
  after insert on public.trip_invites
  for each row execute function public.notify_trip_invite();

-- And tell the organizer how it went, since they cannot vote and would
-- otherwise be watching a screen for a change that arrives silently.
create or replace function public.notify_trip_invite_settled()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
declare
  v_trip text;
  v_solo text;
begin
  if old.status <> 'PENDING' or new.status = 'PENDING' then
    return new;
  end if;
  -- The organizer withdrew it themselves; they know.
  if new.status = 'CANCELLED' then
    return new;
  end if;

  select coalesce(trip_title, full_name, 'your trip') into v_trip
  from public.profiles where id = new.group_id;
  select coalesce(full_name, 'A traveler') into v_solo
  from public.profiles where id = new.solo_id;

  insert into public.notification_queue (recipient_id, kind, title, body, data)
  values (
    new.group_id,
    'TRIP_INVITE_SETTLED'::public.notification_kind,
    v_trip,
    case new.status
      when 'APPROVED' then 'Everyone agreed on ' || v_solo || '. They can join now.'
      when 'DECLINED' then 'Your travelers turned down ' || v_solo || '.'
      else 'The vote on ' || v_solo || ' closed before everyone answered.'
    end,
    jsonb_build_object('screen', 'TripVotes', 'inviteId', new.id)
  );

  return new;
end;
$$;

drop trigger if exists on_trip_invite_settled on public.trip_invites;
create trigger on_trip_invite_settled
  after update of status on public.trip_invites
  for each row execute function public.notify_trip_invite_settled();

-- ---------------------------------------------------------------------------
-- 2. A traveler takes back their request.
--
-- Only their own, only while it is open, and only one they raised by asking to
-- join — an organizer's proposal is the trip's to withdraw, not the
-- candidate's, and they cannot see it in the first place.
-- ---------------------------------------------------------------------------
create or replace function public.withdraw_join_request(p_group_id uuid)
returns void
language plpgsql
security definer
set search_path = public
as $$
declare
  v_id uuid;
begin
  select id into v_id
  from public.trip_invites
  where group_id = p_group_id
    and solo_id = (select auth.uid())
    and status = 'PENDING';

  if v_id is null then
    raise exception 'You have no request waiting on this trip';
  end if;

  update public.trip_invites
  set status = 'CANCELLED', resolved_at = now()
  where id = v_id;

  -- The like goes with it, so the trip returns to their deck and they are free
  -- to change their mind later.
  delete from public.swipes
  where swiper_id = (select auth.uid())
    and target_id = p_group_id
    and direction = 'LIKE';
end;
$$;

grant execute on function public.withdraw_join_request(uuid) to authenticated;

-- A traveler needs to see the request they raised, which the read from 20
-- deliberately hides from the person being discussed. This is the narrow
-- exception: their own request, never anybody else's, and no vote tallies.
create or replace function public.my_join_requests()
returns table (
  invite_id  uuid,
  group_id   uuid,
  trip_title text,
  avatar_url text,
  created_at timestamptz,
  expires_at timestamptz
)
language sql
stable
security definer
set search_path = public
as $$
  select i.id, i.group_id, g.trip_title, g.avatar_url, i.created_at, i.expires_at
  from public.trip_invites i
  join public.profiles g on g.id = i.group_id
  where i.solo_id = (select auth.uid())
    and i.status = 'PENDING'
    and i.expires_at > now()
    -- Only ones they raised themselves. An organizer's proposal about them
    -- stays private: a trip weighing somebody up is not their business until
    -- it has decided.
    and exists (
      select 1 from public.swipes s
      where s.swiper_id = i.solo_id and s.target_id = i.group_id and s.direction = 'LIKE'
    )
  order by i.created_at desc;
$$;

grant execute on function public.my_join_requests() to authenticated;

-- ---------------------------------------------------------------------------
-- 3. A block settles the vote it touches.
-- ---------------------------------------------------------------------------
create or replace function public.cancel_invites_on_block()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
begin
  /*
    Either direction, and either role. If the blocker is a trip, every proposal
    it has open about that person closes. If the blocker is a traveler aboard,
    the proposal about the person they blocked closes too — leaving it pending
    would wait forever on a vote they can no longer be shown.
  */
  update public.trip_invites i
  set status = 'CANCELLED', resolved_at = now()
  where i.status = 'PENDING'
    and (
      (i.group_id = new.blocker_id and i.solo_id = new.blocked_id)
      or (i.group_id = new.blocked_id and i.solo_id = new.blocker_id)
      or (i.solo_id = new.blocked_id
          and public.is_trip_member(i.group_id, new.blocker_id))
      or (i.solo_id = new.blocker_id
          and public.is_trip_member(i.group_id, new.blocked_id))
    );

  return new;
end;
$$;

drop trigger if exists on_block_cancels_invites on public.blocks;
create trigger on_block_cancels_invites
  after insert on public.blocks
  for each row execute function public.cancel_invites_on_block();

-- A member leaving mid-vote already re-resolves (22). A member blocking the
-- candidate now closes it instead, which is the same hang reached differently.
