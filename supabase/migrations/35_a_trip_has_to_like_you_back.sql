-- ============================================================================
-- RoamMate: a trip has to like you back.
--
-- A right swipe on a group trip used to match and seat the traveler on the
-- spot, unless the trip had "approve new travelers" on. Nobody on the trip had
-- said anything, so it was a match only one side had made.
--
-- Now a like on a trip is a request, on every trip and from every screen:
--   * approval off: the organizer likes back, and that is the match;
--   * approval on:  everyone aboard has to agree, as before.
-- A personal invitation or the organizer's invite link is the group's like
-- given in advance, so accepting one still joins straight away (or goes to the
-- vote, where approval is on).
--
-- Nobody already on a trip is affected.
-- ============================================================================

-- Raises the question, or picks up the one already open, and settles it if the
-- answers are in.
create or replace function public.raise_trip_invite(p_group_id uuid, p_solo_id uuid)
returns void
language plpgsql
security definer
set search_path = public
as $$
declare
  v_invite uuid;
begin
  insert into public.trip_invites (group_id, solo_id)
  values (p_group_id, p_solo_id)
  on conflict do nothing
  returning id into v_invite;

  if v_invite is null then
    select id into v_invite from public.trip_invites
    where group_id = p_group_id and solo_id = p_solo_id and status = 'PENDING';
  end if;

  if v_invite is not null then
    perform public.resolve_trip_invite(v_invite);
  end if;
end;
$$;

-- Who must answer. With approval off that is the organizer alone.
create or replace function public.trip_invite_voters(p_invite_id uuid)
returns table (voter_id uuid, approve boolean)
language sql
stable
security definer
set search_path = public
as $$
  select t.organizer_id,
         coalesce(
           (select v.approve from public.trip_invite_votes v
             where v.invite_id = i.id and v.voter_id = t.organizer_id),
           case when exists (
             select 1 from public.trip_personal_invites pi
             where pi.trip_id = i.group_id and pi.invitee_id = i.solo_id
               and pi.status = 'ACCEPTED'
           ) or exists (
             select 1 from public.swipes s
             where s.swiper_id = i.group_id and s.target_id = i.solo_id
               and s.direction = 'LIKE'
           ) then true end
         )
  from public.trip_invites i
  join public.trips t on t.id = i.group_id
  where i.id = p_invite_id

  union all

  select tm.member_id,
         (select v.approve from public.trip_invite_votes v
           where v.invite_id = i.id and v.voter_id = tm.member_id)
  from public.trip_invites i
  join public.trips t on t.id = i.group_id
  join public.trip_members tm on tm.group_id = i.group_id
  where i.id = p_invite_id
    and (
      t.vet_new_joiners
      -- The group put forward somebody who has not liked it: that has always
      -- needed everyone aboard. Only a GROUP profile can do it, by swiping.
      or (
        exists (select 1 from public.profiles g
                 where g.id = i.group_id and g.profile_type = 'GROUP')
        and not exists (select 1 from public.swipes s
                 where s.swiper_id = i.solo_id and s.target_id = i.group_id
                   and s.direction = 'LIKE')
      )
    );
$$;

create or replace function public.handle_swipe()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
declare
  v_swiper_type public.profile_type;
  v_target_type public.profile_type;
  v_reciprocal  boolean;
  v_approved    boolean;
  v_group       uuid;
  v_user1       uuid;
  v_user2       uuid;
begin
  select profile_type into v_swiper_type from public.profiles where id = new.swiper_id;
  select profile_type into v_target_type
  from public.profiles where id = new.target_id;

  if v_swiper_type = 'GROUP' and v_target_type = 'GROUP' then
    raise exception 'Group profiles can only swipe on solo travelers';
  end if;

  if new.direction <> 'LIKE' then
    return new;
  end if;

  v_group := case when v_swiper_type = 'GROUP' then new.swiper_id else new.target_id end;

  -- The one rule that applies to every way in. A pass on a full trip is still
  -- recorded above; a like is refused here, before it can become anything.
  -- Not for somebody already aboard: approving a request lands both likes in
  -- turn, and the first may have just taken the last seat for them.
  if (v_swiper_type = 'GROUP' or v_target_type = 'GROUP')
     and not public.trip_has_seat(v_group)
     and not exists (
       select 1 from public.trip_members tm
       where tm.group_id = v_group
         and tm.member_id in (new.swiper_id, new.target_id)
     ) then
    raise exception 'This trip is full';
  end if;

  if v_swiper_type = 'GROUP' then
    select exists (
      select 1 from public.trip_invites i
      where i.group_id = new.swiper_id and i.solo_id = new.target_id
        and i.status = 'APPROVED'
    ) into v_approved;

    if not v_approved then
      -- Either a new proposal, or the answer to a traveler already waiting.
      perform public.raise_trip_invite(new.swiper_id, new.target_id);
      return new;
    end if;
  end if;

  if v_swiper_type = 'SOLO' and v_target_type = 'GROUP' then
    if exists (
      select 1 from public.trip_invites i
      where i.group_id = new.target_id and i.solo_id = new.swiper_id
        and i.status = 'DECLINED'
    ) then
      return new;
    end if;

    -- A like is a request, never a seat: the group has to like back first.
    select exists (
      select 1 from public.trip_invites i
      where i.group_id = new.target_id and i.solo_id = new.swiper_id
        and i.status = 'APPROVED'
    ) into v_approved;

    if not v_approved then
      perform public.raise_trip_invite(new.target_id, new.swiper_id);
      return new;
    end if;
  end if;

  if v_target_type = 'SOLO' and v_swiper_type = 'SOLO' then
    select exists (
      select 1 from public.swipes s
      where s.swiper_id = new.target_id and s.target_id = new.swiper_id
        and s.direction = 'LIKE'
    ) into v_reciprocal;
    if not v_reciprocal then return new; end if;
  end if;

  if v_swiper_type = 'GROUP' then
    select exists (
      select 1 from public.swipes s
      where s.swiper_id = new.target_id and s.target_id = new.swiper_id
        and s.direction = 'LIKE'
    ) into v_reciprocal;
    if not v_reciprocal then return new; end if;
  end if;

  v_user1 := least(new.swiper_id, new.target_id);
  v_user2 := greatest(new.swiper_id, new.target_id);

  insert into public.matches (user1_id, user2_id)
  values (v_user1, v_user2)
  on conflict (user1_id, user2_id) do nothing;

  -- Re-checked at the moment of boarding: the approval path re-fires an old
  -- swipe, and seats may have gone in the meantime. Nothing is raised here
  -- because this can run inside a vote; the traveler simply stays approved
  -- and boards the moment a seat frees (the roster trigger re-resolves).
  if public.trip_has_seat(v_group) then
    if v_target_type = 'GROUP' then
      insert into public.trip_members (group_id, member_id)
      values (new.target_id, new.swiper_id) on conflict do nothing;
    elsif v_swiper_type = 'GROUP' then
      insert into public.trip_members (group_id, member_id)
      values (new.swiper_id, new.target_id) on conflict do nothing;
    end if;
  end if;

  return new;
end;
$$;

drop function if exists public.request_or_join_trip(uuid, uuid);
create or replace function public.request_or_join_trip(
  p_trip_id uuid,
  p_user_id uuid,
  p_invited boolean
)
returns table (status text, match_id uuid)
language plpgsql
security definer
set search_path = public
as $$
declare
  v_organizer uuid;
  v_vet       boolean;
  v_invite    uuid;
  v_status    public.trip_invite_status;
begin
  select organizer_id, vet_new_joiners into v_organizer, v_vet
  from public.trips where id = p_trip_id;

  if v_organizer is null then
    raise exception 'That trip no longer exists';
  end if;
  if v_organizer = p_user_id then
    raise exception 'You organize this trip';
  end if;

  if exists (
    select 1 from public.trip_members
    where group_id = p_trip_id and member_id = p_user_id
  ) then
    return query select 'ALREADY_MEMBER'::text, null::uuid;
    return;
  end if;

  -- A block in either direction closes this road entirely.
  if exists (
    select 1 from public.blocks b
    where (b.blocker_id = p_user_id and b.blocked_id = v_organizer)
       or (b.blocker_id = v_organizer and b.blocked_id = p_user_id)
  ) then
    raise exception 'You cannot join this trip';
  end if;

  -- A trip that has said no stays said, silently, as on the swipe path.
  if exists (
    select 1 from public.trip_invites i
    where i.group_id = p_trip_id and i.solo_id = p_user_id and i.status = 'DECLINED'
  ) then
    return query select 'NOT_JOINED'::text, null::uuid;
    return;
  end if;

  if not public.trip_has_seat(p_trip_id) then
    raise exception 'This trip is full';
  end if;

  -- The trip already agreed to this traveler: consent is on file, so the
  -- join completes now regardless of the vetting switch.
  select i.status into v_status from public.trip_invites i
  where i.group_id = p_trip_id and i.solo_id = p_user_id and i.status = 'APPROVED';

  if v_status = 'APPROVED' then
    return query
      select 'JOINED'::text, public.complete_trip_join(p_trip_id, p_user_id);
    return;
  end if;

  -- Without an invitation this is only the traveler's like; the group has to
  -- like back. Holding the organizer's link is that like already given.
  if v_vet or not p_invited then
    insert into public.trip_invites (group_id, solo_id)
    values (p_trip_id, p_user_id)
    on conflict do nothing
    returning id into v_invite;

    if v_invite is not null then
      perform public.resolve_trip_invite(v_invite);
      select i.status into v_status from public.trip_invites i where i.id = v_invite;

      if v_status = 'APPROVED' then
        return query
          select 'JOINED'::text, public.complete_trip_join(p_trip_id, p_user_id);
        return;
      end if;
    end if;

    return query select 'PENDING_VOTE'::text, null::uuid;
    return;
  end if;

  return query
    select 'JOINED'::text, public.complete_trip_join(p_trip_id, p_user_id);
end;
$$;

create or replace function public.join_trip(p_trip_id uuid)
returns table (status text, match_id uuid)
language plpgsql
security definer
set search_path = public
as $$
declare
  v_uid uuid := (select auth.uid());
begin
  if v_uid is null then
    raise exception 'Not authenticated';
  end if;

  -- A legacy group account is joined the way it always was: by swiping.
  if exists (
    select 1 from public.profiles where id = p_trip_id and profile_type = 'GROUP'
  ) then
    raise exception 'This trip is joined by swiping right on its card';
  end if;

  return query select * from public.request_or_join_trip(p_trip_id, v_uid, false);
end;
$$;

create or replace function public.redeem_trip_invite_link(p_code text)
returns table (status text, match_id uuid, trip_id uuid)
language plpgsql
security definer
set search_path = public, extensions
as $$
declare
  v_uid    uuid := (select auth.uid());
  v_link   public.trip_invite_links%rowtype;
  v_result record;
begin
  if v_uid is null then
    raise exception 'Not authenticated';
  end if;

  select * into v_link from public.trip_invite_links
  where code_hash = encode(digest(coalesce(p_code, ''), 'sha256'), 'hex');

  if v_link.id is null
     or v_link.revoked_at is not null
     or v_link.expires_at <= now()
     or (v_link.max_uses is not null and v_link.uses >= v_link.max_uses) then
    raise exception 'That invite link is not valid anymore';
  end if;

  select * into v_result
  from public.request_or_join_trip(v_link.trip_id, v_uid, true);

  -- A use is spent only when the redemption actually moved the traveler
  -- toward the trip; a refusal (full, declined before) spends nothing.
  if v_result.status in ('JOINED', 'PENDING_VOTE') then
    update public.trip_invite_links set uses = uses + 1 where id = v_link.id;
  end if;

  return query select v_result.status, v_result.match_id, v_link.trip_id;
end;
$$;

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

  select coalesce(t.title, o.full_name, 'your trip') into v_trip
  from public.trips t
  join public.profiles o on o.id = t.organizer_id
  where t.id = new.group_id;
  select coalesce(full_name, 'Someone') into v_solo
  from public.profiles where id = new.solo_id;

  insert into public.notification_queue (recipient_id, kind, title, body, data)
  select
    voter.voter_id,
    'TRIP_INVITE'::public.notification_kind,
    v_trip,
    v_solo || case
      when (select count(*) from public.trip_invite_voters(new.id)) = 1
        then ' liked your trip. Like them back to match.'
      else ' wants to join. Nobody is added until everyone aboard agrees.'
    end,
    jsonb_build_object('screen', 'TripVotes', 'inviteId', new.id)
  from public.trip_invite_voters(new.id) voter
  where voter.approve is null
    and voter.voter_id <> new.solo_id
    and not public.is_blocked_pair(voter.voter_id, new.solo_id);

  return new;
end;
$$;

create or replace function public.notify_trip_invite_settled()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
declare
  v_trip      text;
  v_solo      text;
  v_organizer uuid;
begin
  if old.status <> 'PENDING' or new.status = 'PENDING' then
    return new;
  end if;
  if new.status = 'CANCELLED' then
    return new;
  end if;

  select coalesce(t.title, o.full_name, 'your trip'), t.organizer_id
    into v_trip, v_organizer
  from public.trips t
  join public.profiles o on o.id = t.organizer_id
  where t.id = new.group_id;
  select coalesce(full_name, 'A traveler') into v_solo
  from public.profiles where id = new.solo_id;

  -- No need to tell the organizer about an answer they just gave.
  if v_organizer is not null and v_organizer is distinct from (select auth.uid()) then
    insert into public.notification_queue (recipient_id, kind, title, body, data)
    values (
      v_organizer,
      'TRIP_INVITE_SETTLED'::public.notification_kind,
      v_trip,
      case new.status
        when 'APPROVED' then v_solo || ' was approved and can join now.'
        when 'DECLINED' then v_solo || ' was turned down.'
        else 'The vote on ' || v_solo || ' closed before everyone answered.'
      end,
      jsonb_build_object('screen', 'TripVotes', 'inviteId', new.id)
    );
  end if;

  return new;
end;
$$;

create or replace function public.list_trip_invites()
returns table (
  invite_id      uuid,
  group_id       uuid,
  trip_title     text,
  solo_id        uuid,
  full_name      text,
  avatar_url     text,
  photos         text[],
  age            integer,
  bio            text,
  travel_styles  text[],
  destinations   text[],
  phone_verified boolean,
  approvals      integer,
  required       integer,
  my_vote        boolean,
  created_at     timestamptz,
  expires_at     timestamptz
)
language sql
stable
security definer
set search_path = public
as $$
  select
    i.id, i.group_id, coalesce(t.title, o.full_name), p.id, p.full_name, p.avatar_url,
    coalesce(p.photos, '{}'), p.age, p.bio, p.travel_styles, p.destinations,
    p.phone_verified,
    (select count(*)::integer from public.trip_invite_voters(i.id) voter where voter.approve),
    (select count(*)::integer from public.trip_invite_voters(i.id)),
    (select voter.approve from public.trip_invite_voters(i.id) voter
      where voter.voter_id = (select auth.uid())),
    i.created_at,
    i.expires_at
  from public.trip_invites i
  join public.trips t on t.id = i.group_id
  join public.profiles o on o.id = t.organizer_id
  join public.profiles p on p.id = i.solo_id
  where i.status = 'PENDING'
    and i.expires_at > now()
    -- Only the people whose answer counts.
    and exists (
      select 1 from public.trip_invite_voters(i.id) voter
      where voter.voter_id = (select auth.uid())
    )
    and not exists (
      select 1 from public.blocks b
      where (b.blocker_id = (select auth.uid()) and b.blocked_id = p.id)
         or (b.blocker_id = p.id and b.blocked_id = (select auth.uid()))
    )
  order by i.created_at asc;
$$;

create or replace function public.vote_on_trip_invite(p_invite_id uuid, p_approve boolean)
returns public.trip_invite_status
language plpgsql
security definer
set search_path = public
as $$
declare
  v_group   uuid;
  v_status  public.trip_invite_status;
  v_expires timestamptz;
begin
  select group_id, status, expires_at into v_group, v_status, v_expires
  from public.trip_invites where id = p_invite_id;

  if v_group is null then
    raise exception 'That invite no longer exists';
  end if;
  if not public.is_trip_member(v_group, (select auth.uid())) then
    raise exception 'Only travelers on this trip can vote';
  end if;

  /*
    Lapse is judged on the clock, not on the stored status. Raising aborts
    this function's subtransaction, so any status write made here would be
    rolled back with the refusal — a vote refused for being late would have
    left the row PENDING, and the next caller would be refused by a write that
    no longer existed. The timestamp is the durable fact; the status catches up
    in expire_stale_trip_invites, which runs where it can commit.
  */
  if v_status = 'PENDING' and v_expires <= now() then
    raise exception 'That vote has closed; the organizer can propose them again';
  end if;
  if v_status = 'EXPIRED' then
    raise exception 'That vote has closed; the organizer can propose them again';
  end if;
  if v_status is distinct from 'PENDING' then
    raise exception 'That vote has already been settled';
  end if;

  if not exists (
    select 1 from public.trip_invite_voters(p_invite_id) voter
    where voter.voter_id = (select auth.uid())
  ) then
    raise exception 'The organizer decides who joins this trip';
  end if;

  insert into public.trip_invite_votes (invite_id, voter_id, approve)
  values (p_invite_id, (select auth.uid()), p_approve)
  on conflict (invite_id, voter_id) do update set approve = excluded.approve;

  perform public.resolve_trip_invite(p_invite_id);

  select status into v_status from public.trip_invites where id = p_invite_id;
  return v_status;
end;
$$;

-- "Waiting to hear back" only knew about trips that are profiles, because only
-- those were ever waited on. Every trip is now. A trip that is not a profile
-- cannot put anybody forward, so any question open there is the traveler's own.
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
  select i.id, i.group_id, coalesce(t.title, o.full_name),
         coalesce(t.avatar_url, o.avatar_url), i.created_at, i.expires_at
  from public.trip_invites i
  join public.trips t on t.id = i.group_id
  join public.profiles o on o.id = t.organizer_id
  where i.solo_id = (select auth.uid())
    and i.status = 'PENDING'
    and i.expires_at > now()
    -- A group's own proposal about them stays private until it is settled.
    and (
      not exists (
        select 1 from public.profiles g
        where g.id = i.group_id and g.profile_type = 'GROUP'
      )
      or exists (
        select 1 from public.swipes s
        where s.swiper_id = i.solo_id and s.target_id = i.group_id
          and s.direction = 'LIKE'
      )
    )
  order by i.created_at desc;
$$;

-- Leaving, or being removed, ends the agreement. The approval and the likes
-- used to stay on file, so somebody taken off a trip could walk back on.
create or replace function public.forget_trip_consent()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
begin
  update public.trip_invites
  set status = 'CANCELLED', resolved_at = now()
  where group_id = old.group_id and solo_id = old.member_id and status = 'APPROVED';

  -- An accepted invitation also counts as the organizer's yes.
  update public.trip_personal_invites
  set status = 'REVOKED'
  where trip_id = old.group_id and invitee_id = old.member_id and status = 'ACCEPTED';

  delete from public.swipes
  where direction = 'LIKE'
    and ((swiper_id = old.group_id and target_id = old.member_id)
      or (swiper_id = old.member_id and target_id = old.group_id));
  return old;
end;
$$;

drop trigger if exists on_trip_member_left on public.trip_members;
create trigger on_trip_member_left
  after delete on public.trip_members
  for each row execute function public.forget_trip_consent();

-- Internal functions stay internal (see migration 32).
do $$
declare
  v_role text;
  v_fn   text;
begin
  foreach v_fn in array array[
    'raise_trip_invite(uuid, uuid)',
    'forget_trip_consent()',
    'request_or_join_trip(uuid, uuid, boolean)'
  ] loop
    execute format('revoke all on function public.%s from public', v_fn);
    foreach v_role in array array['anon', 'authenticated'] loop
      continue when not exists (select 1 from pg_roles where rolname = v_role);
      execute format('revoke all on function public.%s from %I', v_fn, v_role);
    end loop;
  end loop;
end $$;
