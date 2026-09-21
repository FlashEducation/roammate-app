-- ============================================================================
-- RoamSquad — a trip can invite a traveler, and the trip has to agree.
--
-- Until now a GROUP profile could not swipe at all: handle_swipe raised
-- 'Group profiles cannot swipe'. Discover rendered the deck for everybody
-- anyway, so an organizer got cards, an X and a heart that could never work —
-- every tap came back as a failed write.
--
-- Organizers do need to reach out: a trip with spots left wants to find people.
-- But "the group likes you" cannot mean "one person liked you", because the
-- people already on that trip are the ones who will be sharing a room with
-- whoever arrives. So an organizer's right swipe is a PROPOSAL, and it becomes
-- the group's like only when every traveler already aboard has agreed.
--
--   organizer swipes right        -> invite, PENDING
--   every member votes yes        -> APPROVED, and the group's LIKE is recorded
--   any member votes no           -> DECLINED, and nothing is recorded
--   nobody aboard yet             -> APPROVED immediately; there is nobody to ask
--
-- An approved invite is only the group's half. The traveler still has to swipe
-- right themselves — being wanted by a trip is not the same as joining one —
-- so the existing reciprocal rule finishes the match, and the existing
-- solo-swipes-right path still joins instantly while spots remain.
-- ============================================================================

do $$
begin
  if not exists (select 1 from pg_type where typname = 'trip_invite_status') then
    create type public.trip_invite_status as enum ('PENDING', 'APPROVED', 'DECLINED');
  end if;
end $$;

create table if not exists public.trip_invites (
  id          uuid primary key default gen_random_uuid(),
  group_id    uuid not null references public.profiles (id) on delete cascade,
  solo_id     uuid not null references public.profiles (id) on delete cascade,
  status      public.trip_invite_status not null default 'PENDING',
  created_at  timestamptz not null default now(),
  resolved_at timestamptz
);

-- One live proposal per traveler per trip. Resolved ones are kept, so a trip
-- that said no does not get asked to vote on the same person every week.
create unique index if not exists trip_invites_one_open
  on public.trip_invites (group_id, solo_id)
  where status = 'PENDING';
create index if not exists trip_invites_group on public.trip_invites (group_id, status);
create index if not exists trip_invites_solo on public.trip_invites (solo_id, status);

create table if not exists public.trip_invite_votes (
  invite_id  uuid not null references public.trip_invites (id) on delete cascade,
  voter_id   uuid not null references public.profiles (id) on delete cascade,
  approve    boolean not null,
  created_at timestamptz not null default now(),
  primary key (invite_id, voter_id)
);

alter table public.trip_invites enable row level security;
alter table public.trip_invite_votes enable row level security;

-- ---------------------------------------------------------------------------
-- Who can see an invite: the trip itself, and the travelers aboard it who are
-- being asked to vote. Deliberately NOT the person being discussed — a trip
-- weighing somebody up in private is the point, and showing them a pending
-- vote would turn a quiet no into a public rejection.
-- ---------------------------------------------------------------------------
drop policy if exists "the trip and its travelers read invites" on public.trip_invites;
create policy "the trip and its travelers read invites"
  on public.trip_invites for select
  using (
    group_id = (select auth.uid())
    or public.is_trip_member(group_id, (select auth.uid()))
  );

drop policy if exists "voters read the votes on their trip" on public.trip_invite_votes;
create policy "voters read the votes on their trip"
  on public.trip_invite_votes for select
  using (
    exists (
      select 1 from public.trip_invites i
      where i.id = invite_id
        and (i.group_id = (select auth.uid())
             or public.is_trip_member(i.group_id, (select auth.uid())))
    )
  );

-- Both tables are written through the functions below, never directly.
revoke insert, update, delete on public.trip_invites from authenticated;
revoke insert, update, delete on public.trip_invite_votes from authenticated;
grant select on public.trip_invites to authenticated;
grant select on public.trip_invite_votes to authenticated;

-- ---------------------------------------------------------------------------
-- Resolution: count the people who must agree, and see where the vote stands.
--
-- The organizer does not vote; proposing is their yes. The voters are exactly
-- the travelers currently aboard, so somebody who joins mid-vote is asked too,
-- and somebody who leaves stops being counted.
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
  v_required  integer;
  v_approvals integer;
  v_declines  integer;
begin
  select group_id, solo_id, status into v_group, v_solo, v_status
  from public.trip_invites where id = p_invite_id;

  if v_status is distinct from 'PENDING' then
    return;
  end if;

  select count(*) into v_required
  from public.trip_members where group_id = v_group;

  select count(*) filter (where v.approve),
         count(*) filter (where not v.approve)
    into v_approvals, v_declines
  from public.trip_invite_votes v
  join public.trip_members tm
    on tm.member_id = v.voter_id and tm.group_id = v_group
  where v.invite_id = p_invite_id;

  -- One no is enough. Unanimity is the whole point of asking.
  if v_declines > 0 then
    update public.trip_invites
    set status = 'DECLINED', resolved_at = now()
    where id = p_invite_id;
    return;
  end if;

  if v_approvals >= v_required then
    update public.trip_invites
    set status = 'APPROVED', resolved_at = now()
    where id = p_invite_id;

    -- Now the group's like is real, and the ordinary matching rules apply:
    -- handle_swipe sees the approved invite and lets this through.
    insert into public.swipes (swiper_id, target_id, direction)
    values (v_group, v_solo, 'LIKE')
    on conflict (swiper_id, target_id) do nothing;
  end if;
end;
$$;

revoke all on function public.resolve_trip_invite(uuid) from public;

-- ---------------------------------------------------------------------------
-- A traveler's vote.
-- ---------------------------------------------------------------------------
create or replace function public.vote_on_trip_invite(p_invite_id uuid, p_approve boolean)
returns public.trip_invite_status
language plpgsql
security definer
set search_path = public
as $$
declare
  v_group  uuid;
  v_status public.trip_invite_status;
begin
  select group_id, status into v_group, v_status
  from public.trip_invites where id = p_invite_id;

  if v_group is null then
    raise exception 'That invite no longer exists';
  end if;

  if not public.is_trip_member(v_group, (select auth.uid())) then
    raise exception 'Only travelers on this trip can vote';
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

grant execute on function public.vote_on_trip_invite(uuid, boolean) to authenticated;

-- ---------------------------------------------------------------------------
-- What a traveler is being asked to decide, and where each vote stands.
-- ---------------------------------------------------------------------------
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
  created_at     timestamptz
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
    i.created_at
  from public.trip_invites i
  join public.profiles g on g.id = i.group_id
  join public.profiles p on p.id = i.solo_id
  where i.status = 'PENDING'
    and (i.group_id = (select auth.uid())
         or public.is_trip_member(i.group_id, (select auth.uid())))
    -- A block hides the person from the vote as it hides them everywhere else.
    and not exists (
      select 1 from public.blocks b
      where (b.blocker_id = (select auth.uid()) and b.blocked_id = p.id)
         or (b.blocker_id = p.id and b.blocked_id = (select auth.uid()))
    )
  order by i.created_at asc;
$$;

grant execute on function public.list_trip_invites() to authenticated;

-- ---------------------------------------------------------------------------
-- Swiping, with groups allowed in.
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
  v_reciprocal  boolean;
  v_approved    boolean;
  v_invite      uuid;
  v_user1       uuid;
  v_user2       uuid;
begin
  select profile_type into v_swiper_type from public.profiles where id = new.swiper_id;
  select profile_type into v_target_type from public.profiles where id = new.target_id;

  -- Two trips have nothing to offer each other.
  if v_swiper_type = 'GROUP' and v_target_type = 'GROUP' then
    raise exception 'Group profiles can only swipe on solo travelers';
  end if;

  if new.direction <> 'LIKE' then
    return new;
  end if;

  if v_swiper_type = 'GROUP' then
    select exists (
      select 1 from public.trip_invites i
      where i.group_id = new.swiper_id
        and i.solo_id = new.target_id
        and i.status = 'APPROVED'
    ) into v_approved;

    -- Not yet agreed: the swipe is a proposal, and stops here. The row still
    -- lands in `swipes`, which keeps the person out of the deck while the
    -- trip makes up its mind.
    if not v_approved then
      insert into public.trip_invites (group_id, solo_id)
      values (new.swiper_id, new.target_id)
      on conflict do nothing
      returning id into v_invite;

      -- A trip nobody has joined yet has nobody to ask, so it carries.
      if v_invite is not null then
        perform public.resolve_trip_invite(v_invite);
      end if;

      return new;
    end if;
    -- Approved: fall through and match like any other like.
  end if;

  /*
    A trip that has said no stays said. Without this the vote is decoration:
    the group declines somebody, and that person swipes right on the trip and
    walks in through the instant-join path anyway.

    Silently, on purpose. The swipe is recorded so the trip does not resurface
    for them, but they are told nothing — "this group voted against you" is a
    cruel thing to put on a screen, and it would leak a deliberately private
    vote. From their side it looks like a trip that did not work out, which is
    what every unmatched swipe looks like.
  */
  if v_swiper_type = 'SOLO' and v_target_type = 'GROUP' then
    if exists (
      select 1 from public.trip_invites i
      where i.group_id = new.target_id
        and i.solo_id = new.swiper_id
        and i.status = 'DECLINED'
    ) then
      return new;
    end if;
  end if;

  -- Solo to solo needs the like returned. Solo to group is immediate.
  if v_target_type = 'SOLO' and v_swiper_type = 'SOLO' then
    select exists (
      select 1
      from public.swipes s
      where s.swiper_id = new.target_id
        and s.target_id = new.swiper_id
        and s.direction = 'LIKE'
    ) into v_reciprocal;

    if not v_reciprocal then
      return new;
    end if;
  end if;

  -- A trip's approved like still needs the traveler to want it.
  if v_swiper_type = 'GROUP' then
    select exists (
      select 1
      from public.swipes s
      where s.swiper_id = new.target_id
        and s.target_id = new.swiper_id
        and s.direction = 'LIKE'
    ) into v_reciprocal;

    if not v_reciprocal then
      return new;
    end if;
  end if;

  v_user1 := least(new.swiper_id, new.target_id);
  v_user2 := greatest(new.swiper_id, new.target_id);

  insert into public.matches (user1_id, user2_id)
  values (v_user1, v_user2)
  on conflict (user1_id, user2_id) do nothing;

  -- Joining the trip is what the right swipe actually meant. The seat and the
  -- avatar stack follow from the membership row, in its own trigger.
  if v_target_type = 'GROUP' then
    insert into public.trip_members (group_id, member_id)
    values (new.target_id, new.swiper_id)
    on conflict do nothing;
  elsif v_swiper_type = 'GROUP' then
    insert into public.trip_members (group_id, member_id)
    values (new.swiper_id, new.target_id)
    on conflict do nothing;
  end if;

  return new;
end;
$$;

-- ---------------------------------------------------------------------------
-- A trip should not be shown travelers who are already aboard it.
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
    and not exists (
      select 1 from public.swipes s
      where s.swiper_id = (select auth.uid()) and s.target_id = p.id
    )
    -- Somebody already on this trip is not a candidate for it.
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
      or exists (
        select 1 from unnest(p.destinations) d
        where d ilike '%' || p_destination || '%'
      )
      or coalesce(p.trip_title, '') ilike '%' || p_destination || '%'
    )
    and (
      not gate.plus or p_start_after is null or p.trip_end_date is null
      or p.trip_end_date >= p_start_after
    )
    and (
      not gate.plus or p_end_before is null or p.trip_start_date is null
      or p.trip_start_date <= p_end_before
    )
    and (
      not gate.plus or p_budgets is null or array_length(p_budgets, 1) is null
      or p.budget_range = any (p_budgets)
    )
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
