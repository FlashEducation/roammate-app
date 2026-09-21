-- ============================================================================
-- RoamSquad — a full trip stays full, a vote cannot hang, and the organizer
-- runs their trip.
--
-- Three things, each proved on a throwaway database before this was written:
--
-- 1. A full trip could still be joined. spots_available floored at zero but
--    nothing refused the join, so "Trip full" on the card was a promise the
--    database did not keep: capacity 2, two aboard, a third walks in.
-- 2. A vote could hang forever. Resolution only ran when somebody voted, so
--    if the last person who had not voted left the trip, the invite stayed
--    PENDING with everyone remaining having said yes. And a member who never
--    opened the app could block a trip indefinitely.
-- 3. The organizer had no say over a proposal once made — no way to withdraw
--    one, and no way to close a vote that had gone stale.
-- ============================================================================

alter type public.trip_invite_status add value if not exists 'EXPIRED';
alter type public.trip_invite_status add value if not exists 'CANCELLED';

-- How long a trip has to make up its mind. After this a silent traveler no
-- longer holds the proposal open; it lapses rather than passes, because
-- silence is not agreement and the organizer can always ask again.
alter table public.trip_invites
  add column if not exists expires_at timestamptz not null default now() + interval '7 days';

create index if not exists trip_invites_pending_expiry
  on public.trip_invites (expires_at) where status = 'PENDING';

-- ---------------------------------------------------------------------------
-- Seats.
-- ---------------------------------------------------------------------------
create or replace function public.trip_has_seat(p_group_id uuid)
returns boolean
language sql
stable
security definer
set search_path = public
as $$
  select coalesce(p.trip_capacity, 0) = 0  -- no capacity declared: never full
      or p.trip_capacity > 1 + (select count(*) from public.trip_members tm where tm.group_id = p.id)
  from public.profiles p
  where p.id = p_group_id;
$$;

revoke all on function public.trip_has_seat(uuid) from public;
grant execute on function public.trip_has_seat(uuid) to authenticated;

-- ---------------------------------------------------------------------------
-- Resolution, now aware of time and of a full trip.
-- ---------------------------------------------------------------------------
create or replace function public.resolve_trip_invite(p_invite_id uuid)
returns void
language plpgsql
security definer
set search_path = public
as $$
declare
  v_group     uuid;
  v_solo      uuid;
  v_status    public.trip_invite_status;
  v_expires   timestamptz;
  v_required  integer;
  v_approvals integer;
  v_declines  integer;
begin
  select group_id, solo_id, status, expires_at
    into v_group, v_solo, v_status, v_expires
  from public.trip_invites where id = p_invite_id;

  if v_status is distinct from 'PENDING' then
    return;
  end if;

  if v_expires <= now() then
    update public.trip_invites set status = 'EXPIRED', resolved_at = now()
    where id = p_invite_id;
    return;
  end if;

  select count(*) into v_required
  from public.trip_members where group_id = v_group;

  -- Only votes from people still aboard count, so someone leaving mid-vote
  -- takes their vote with them and the arithmetic below is against the people
  -- who will actually travel.
  select count(*) filter (where v.approve),
         count(*) filter (where not v.approve)
    into v_approvals, v_declines
  from public.trip_invite_votes v
  join public.trip_members tm
    on tm.member_id = v.voter_id and tm.group_id = v_group
  where v.invite_id = p_invite_id;

  if v_declines > 0 then
    update public.trip_invites set status = 'DECLINED', resolved_at = now()
    where id = p_invite_id;
    return;
  end if;

  if v_approvals >= v_required then
    update public.trip_invites set status = 'APPROVED', resolved_at = now()
    where id = p_invite_id;

    insert into public.swipes (swiper_id, target_id, direction)
    values (v_group, v_solo, 'LIKE')
    on conflict (swiper_id, target_id) do nothing;

    update public.swipes
    set created_at = created_at
    where swiper_id = v_solo and target_id = v_group and direction = 'LIKE';
  end if;
end;
$$;

-- Every pending proposal on a trip is re-examined whenever its roster changes:
-- the person who had not voted may just have left, which is exactly when the
-- remaining yeses become unanimous.
create or replace function public.resolve_pending_trip_invites(p_group_id uuid)
returns void
language plpgsql
security definer
set search_path = public
as $$
declare
  v_id uuid;
begin
  for v_id in
    select id from public.trip_invites
    where group_id = p_group_id and status = 'PENDING'
  loop
    perform public.resolve_trip_invite(v_id);
  end loop;
end;
$$;

revoke all on function public.resolve_pending_trip_invites(uuid) from public;

create or replace function public.on_trip_membership_changed()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
declare
  v_group uuid := coalesce(new.group_id, old.group_id);
begin
  perform public.refresh_trip_roster_stats(v_group);
  perform public.resolve_pending_trip_invites(v_group);
  return coalesce(new, old);
end;
$$;

-- Sweep for the ones nobody has touched since they lapsed. Cheap, idempotent,
-- and called from the read path so a stale row never reaches a screen.
create or replace function public.expire_stale_trip_invites()
returns integer
language plpgsql
security definer
set search_path = public
as $$
declare v_n integer;
begin
  update public.trip_invites
  set status = 'EXPIRED', resolved_at = now()
  where status = 'PENDING' and expires_at <= now();
  get diagnostics v_n = row_count;
  return v_n;
end;
$$;

grant execute on function public.expire_stale_trip_invites() to authenticated;

-- ---------------------------------------------------------------------------
-- The organizer's controls.
-- ---------------------------------------------------------------------------
create or replace function public.cancel_trip_invite(p_invite_id uuid)
returns void
language plpgsql
security definer
set search_path = public
as $$
declare v_group uuid; v_status public.trip_invite_status;
begin
  select group_id, status into v_group, v_status
  from public.trip_invites where id = p_invite_id;

  if v_group is null or v_group <> (select auth.uid()) then
    raise exception 'Only the trip organizer can withdraw a proposal';
  end if;
  if v_status is distinct from 'PENDING' then
    raise exception 'That proposal has already been settled';
  end if;

  update public.trip_invites set status = 'CANCELLED', resolved_at = now()
  where id = p_invite_id;
end;
$$;

grant execute on function public.cancel_trip_invite(uuid) to authenticated;

-- A vote on a lapsed proposal is refused, not silently counted.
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

  insert into public.trip_invite_votes (invite_id, voter_id, approve)
  values (p_invite_id, (select auth.uid()), p_approve)
  on conflict (invite_id, voter_id) do update set approve = excluded.approve;

  perform public.resolve_trip_invite(p_invite_id);

  select status into v_status from public.trip_invites where id = p_invite_id;
  return v_status;
end;
$$;

-- The read path carries the deadline so a screen can show it.
drop function if exists public.list_trip_invites();
create function public.list_trip_invites()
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
    i.id, i.group_id, g.trip_title, p.id, p.full_name, p.avatar_url,
    coalesce(p.photos, '{}'), p.age, p.bio, p.travel_styles, p.destinations,
    p.phone_verified,
    (select count(*)::integer
       from public.trip_invite_votes v
       join public.trip_members tm
         on tm.member_id = v.voter_id and tm.group_id = i.group_id
      where v.invite_id = i.id and v.approve),
    (select count(*)::integer from public.trip_members tm where tm.group_id = i.group_id),
    (select v.approve from public.trip_invite_votes v
      where v.invite_id = i.id and v.voter_id = (select auth.uid())),
    i.created_at,
    i.expires_at
  from public.trip_invites i
  join public.profiles g on g.id = i.group_id
  join public.profiles p on p.id = i.solo_id
  where i.status = 'PENDING'
    and i.expires_at > now()
    and (i.group_id = (select auth.uid())
         or public.is_trip_member(i.group_id, (select auth.uid())))
    and not exists (
      select 1 from public.blocks b
      where (b.blocker_id = (select auth.uid()) and b.blocked_id = p.id)
         or (b.blocker_id = p.id and b.blocked_id = (select auth.uid()))
    )
  order by i.created_at asc;
$$;

grant execute on function public.list_trip_invites() to authenticated;

-- ---------------------------------------------------------------------------
-- The swipe: a full trip refuses, in words the client shows as they are.
-- ---------------------------------------------------------------------------
create or replace function public.handle_swipe()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
declare
  v_swiper_type public.profile_type;
  v_target_type public.profile_type;
  v_vetting     boolean;
  v_reciprocal  boolean;
  v_approved    boolean;
  v_invite      uuid;
  v_group       uuid;
  v_user1       uuid;
  v_user2       uuid;
begin
  select profile_type into v_swiper_type from public.profiles where id = new.swiper_id;
  select profile_type, coalesce(vet_new_joiners, false)
    into v_target_type, v_vetting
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
  if (v_swiper_type = 'GROUP' or v_target_type = 'GROUP')
     and not public.trip_has_seat(v_group) then
    raise exception 'This trip is full';
  end if;

  if v_swiper_type = 'GROUP' then
    select exists (
      select 1 from public.trip_invites i
      where i.group_id = new.swiper_id and i.solo_id = new.target_id
        and i.status = 'APPROVED'
    ) into v_approved;

    if not v_approved then
      insert into public.trip_invites (group_id, solo_id)
      values (new.swiper_id, new.target_id)
      on conflict do nothing
      returning id into v_invite;
      if v_invite is not null then
        perform public.resolve_trip_invite(v_invite);
      end if;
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

    if v_vetting then
      select exists (
        select 1 from public.trip_invites i
        where i.group_id = new.target_id and i.solo_id = new.swiper_id
          and i.status = 'APPROVED'
      ) into v_approved;

      if not v_approved then
        insert into public.trip_invites (group_id, solo_id)
        values (new.target_id, new.swiper_id)
        on conflict do nothing
        returning id into v_invite;
        if v_invite is not null then
          perform public.resolve_trip_invite(v_invite);
        end if;
        return new;
      end if;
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

-- ---------------------------------------------------------------------------
-- A full trip leaves the deck, so nobody swipes on a promise that cannot be
-- kept. It comes straight back when a seat frees.
-- ---------------------------------------------------------------------------
create or replace function public.discover_profiles(
  p_profile_type public.profile_type,
  p_limit        integer default 20,
  p_offset       integer default 0,
  p_destination  text default null,
  p_start_after  date default null,
  p_end_before   date default null,
  p_budgets      text[] default null
)
returns setof public.profiles
language sql
stable
security definer
set search_path = public
as $$
  with gate as (select public.is_plus() as plus)
  select p.*
  from public.profiles p, gate
  where p.profile_type = p_profile_type
    and p.id <> (select auth.uid())
    and p.is_onboarded
    and (p.profile_type <> 'GROUP' or coalesce(p.spots_available, 1) > 0)
    and not exists (
      select 1 from public.swipes s
      where s.swiper_id = (select auth.uid()) and s.target_id = p.id
    )
    and not exists (
      select 1 from public.trip_members tm
      where tm.group_id = (select auth.uid()) and tm.member_id = p.id
    )
    and not exists (
      select 1 from public.blocks b
      where (b.blocker_id = (select auth.uid()) and b.blocked_id = p.id)
         or (b.blocker_id = p.id and b.blocked_id = (select auth.uid()))
    )
    and (
      p_destination is null
      or exists (select 1 from unnest(p.destinations) d where d ilike '%' || p_destination || '%')
      or coalesce(p.trip_title, '') ilike '%' || p_destination || '%'
    )
    and (not gate.plus or p_start_after is null or p.trip_end_date is null or p.trip_end_date >= p_start_after)
    and (not gate.plus or p_end_before is null or p.trip_start_date is null or p.trip_start_date <= p_end_before)
    and (not gate.plus or p_budgets is null or array_length(p_budgets, 1) is null or p.budget_range = any (p_budgets))
  order by
    (p.boosted_until is not null and p.boosted_until > now()) desc,
    p.created_at desc,
    p.id desc
  limit greatest(p_limit, 0)
  offset greatest(p_offset, 0);
$$;

grant execute on function public.discover_profiles(
  public.profile_type, integer, integer, text, date, date, text[]
) to authenticated;
