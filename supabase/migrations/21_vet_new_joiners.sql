-- ============================================================================
-- RoamSquad — a trip can ask to vet everyone who wants in, not only the people
-- it went looking for.
--
-- 20 made an organizer's nomination need every traveler's agreement. A solo
-- traveler swiping right still joined instantly, which is the headline of the
-- whole app and worth keeping — but it left a gap an organizer can reasonably
-- object to: the trip votes carefully on the people it invites, and then a
-- stranger arrives without anyone being asked.
--
-- `vet_new_joiners` is the organizer's switch. Off by default, so the swipe
-- still means what the card says. On, and a right swipe becomes a request the
-- trip votes on — the same invite, the same unanimity, arriving from the other
-- direction.
-- ============================================================================

alter table public.profiles
  add column if not exists vet_new_joiners boolean not null default false;

comment on column public.profiles.vet_new_joiners is
  'GROUP only. When true, a solo traveler swiping right raises an invite the '
  'trip votes on instead of joining immediately.';

-- Meaningless on a solo profile, and the derivation trigger already empties
-- the other group-only columns there, so this joins them.
create or replace function public.force_trip_roster_stats()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
declare
  v_avatars  text[];
  v_people   integer;
begin
  /*
    A solo traveler has no roster, so these are emptied rather than left alone.
    Returning early here left them writable on a SOLO row: harmless to today's
    screens, which only read them for a GROUP, but `member_avatars` is rendered
    as image URLs in other people's decks, and a column a client can put
    arbitrary URLs into is not one to leave lying around.
  */
  if new.profile_type <> 'GROUP' then
    new.member_avatars   := '{}';
    new.group_size       := null;
    new.trip_capacity    := null;
    new.spots_available  := null;
    new.vet_new_joiners  := false;
    return new;
  end if;

  select avatars, people into v_avatars, v_people
  from public.trip_roster_stats(new.id);

  new.member_avatars := coalesce(v_avatars, '{}');
  new.group_size     := coalesce(v_people, 1);

  if new.trip_capacity is null and new.spots_available is not null then
    new.trip_capacity := new.spots_available + new.group_size;
  end if;

  if new.trip_capacity is not null then
    new.trip_capacity   := greatest(new.trip_capacity, new.group_size);
    new.spots_available := new.trip_capacity - new.group_size;
  end if;

  return new;
end;
$$;

-- ---------------------------------------------------------------------------
-- The swipe, with the switch honoured.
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
  v_user1       uuid;
  v_user2       uuid;
begin
  select profile_type into v_swiper_type from public.profiles where id = new.swiper_id;
  select profile_type, coalesce(vet_new_joiners, false)
    into v_target_type, v_vetting
  from public.profiles where id = new.target_id;

  -- Two trips have nothing to offer each other.
  if v_swiper_type = 'GROUP' and v_target_type = 'GROUP' then
    raise exception 'Group profiles can only swipe on solo travelers';
  end if;

  if new.direction <> 'LIKE' then
    return new;
  end if;

  -- A trip's own right swipe is a proposal until the trip agrees.
  if v_swiper_type = 'GROUP' then
    select exists (
      select 1 from public.trip_invites i
      where i.group_id = new.swiper_id
        and i.solo_id = new.target_id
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
    if exists (
      select 1 from public.trip_invites i
      where i.group_id = new.target_id
        and i.solo_id = new.swiper_id
        and i.status = 'DECLINED'
    ) then
      return new;
    end if;

    -- The organizer asked for everyone to be vetted, so this is a request
    -- rather than an arrival. An already-approved invite carries straight
    -- through, which is how an invited traveler accepting still joins at once.
    if v_vetting then
      select exists (
        select 1 from public.trip_invites i
        where i.group_id = new.target_id
          and i.solo_id = new.swiper_id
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

  -- Solo to solo needs the like returned.
  if v_target_type = 'SOLO' and v_swiper_type = 'SOLO' then
    select exists (
      select 1 from public.swipes s
      where s.swiper_id = new.target_id and s.target_id = new.swiper_id
        and s.direction = 'LIKE'
    ) into v_reciprocal;

    if not v_reciprocal then
      return new;
    end if;
  end if;

  -- A trip's approved like still needs the traveler to want it.
  if v_swiper_type = 'GROUP' then
    select exists (
      select 1 from public.swipes s
      where s.swiper_id = new.target_id and s.target_id = new.swiper_id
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
-- An approved request has to finish the join the traveler already asked for.
--
-- When the trip approves somebody who swiped right first, their swipe is
-- already in the table, so nothing re-runs handle_swipe and they would sit
-- approved but not aboard. Re-firing their original swipe closes that.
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

    -- The trip's own like, which handle_swipe now lets through.
    insert into public.swipes (swiper_id, target_id, direction)
    values (v_group, v_solo, 'LIKE')
    on conflict (swiper_id, target_id) do nothing;

    -- And, if the traveler asked first, re-run their swipe so the approval
    -- actually puts them aboard rather than leaving them waiting.
    update public.swipes
    set created_at = created_at
    where swiper_id = v_solo and target_id = v_group and direction = 'LIKE';
  end if;
end;
$$;

revoke all on function public.resolve_trip_invite(uuid) from public;

-- handle_swipe only runs on insert, so the touch above needs an update trigger
-- pointing at the same logic.
drop trigger if exists on_swipe_updated on public.swipes;
create trigger on_swipe_updated
  after update on public.swipes
  for each row execute function public.handle_swipe();
