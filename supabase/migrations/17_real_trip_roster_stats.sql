-- ============================================================================
-- RoamSquad — a trip card's numbers stop being decoration.
--
-- `member_avatars`, `group_size` and `spots_available` were three columns
-- anybody could write and nothing kept true. The seed filled the first with
-- stock portraits belonging to no account, so a card advertised four faces and
-- "+2" while `trip_members` — which "Who's going" actually reads — was empty.
-- The stack and the roster were two answers to the same question. Meanwhile
-- onboarding asked the organizer for a group size AND a number of spots left,
-- then never moved either as people joined.
--
-- One number is the organizer's to declare: how many people the trip is for.
-- That is `trip_capacity`, and everything else is counted:
--
--   member_avatars  = the joined travelers' photos, in joining order
--   group_size      = 1 organizer + joined travelers
--   spots_available = trip_capacity - group_size
--
-- Two seat bugs disappear with them, because occupancy was maintained by the
-- swipe trigger rather than by membership:
--   * Removing somebody from the roster never gave the seat back, so a trip
--     lost a place permanently every time an organizer removed a traveler.
--   * The join did `insert ... on conflict do nothing` and then decremented
--     unconditionally, so a repeat swipe that added nobody still took a seat.
-- ============================================================================

-- ---------------------------------------------------------------------------
-- The one number an organizer sets.
-- ---------------------------------------------------------------------------
alter table public.profiles
  add column if not exists trip_capacity integer
    check (trip_capacity is null or trip_capacity > 0);

comment on column public.profiles.trip_capacity is
  'Total travelers the trip is for, organizer included. The only occupancy '
  'number a human sets: group_size and spots_available are counted from the '
  'roster against it.';

-- Existing trips keep the size they advertised, widened if more people are
-- already aboard than that size would allow.
update public.profiles p
set trip_capacity = greatest(
      coalesce(p.group_size, 1),
      coalesce(p.spots_available, 0) + 1,
      1 + (select count(*) from public.trip_members tm where tm.group_id = p.id)
    )
where p.profile_type = 'GROUP' and p.trip_capacity is null;

-- ---------------------------------------------------------------------------
-- Derivation, in one place.
--
-- `member_avatars` is the joined travelers, in joining order — not the
-- organizer, whose avatar on a GROUP profile is the trip's own photo and would
-- read as a stranger's face in a row of them. `group_size` does count the
-- organizer: the column is constrained positive, which is the schema saying a
-- trip always has at least the person running it, and it makes the card's
-- total match the sheet's "Organizer + 3 travelers" exactly.
-- ---------------------------------------------------------------------------
create or replace function public.trip_roster_stats(p_group_id uuid)
returns table (avatars text[], people integer)
language sql
stable
security definer
set search_path = public
as $$
  select coalesce(array_agg(p.avatar_url order by tm.joined_at, tm.member_id)
                    filter (where p.avatar_url is not null), '{}'),
         (count(*) + 1)::integer
  from public.trip_members tm
  join public.profiles p on p.id = tm.member_id
  where tm.group_id = p_group_id;
$$;

revoke all on function public.trip_roster_stats(uuid) from public;

-- ---------------------------------------------------------------------------
-- Derived columns are forced on every write, so no client, migration or seed
-- can put a number there that the roster does not support. This is the same
-- shape as the phone_verified guard: the value is not the caller's to give.
-- ---------------------------------------------------------------------------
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
    new.member_avatars  := '{}';
    new.group_size      := null;
    new.trip_capacity   := null;
    new.spots_available := null;
    return new;
  end if;

  select avatars, people into v_avatars, v_people
  from public.trip_roster_stats(new.id);

  new.member_avatars := coalesce(v_avatars, '{}');
  new.group_size     := coalesce(v_people, 1);

  -- A trip written without a capacity — a row predating this migration, or a
  -- client that has not been updated — infers one from the seats it was
  -- claiming, so occupancy never silently stops being counted.
  if new.trip_capacity is null and new.spots_available is not null then
    new.trip_capacity := new.spots_available + new.group_size;
  end if;

  -- A capacity below the people already aboard would be a lie in the other
  -- direction, so it floors at the roster.
  if new.trip_capacity is not null then
    new.trip_capacity   := greatest(new.trip_capacity, new.group_size);
    new.spots_available := new.trip_capacity - new.group_size;
  end if;

  return new;
end;
$$;

drop trigger if exists force_trip_roster_stats on public.profiles;
create trigger force_trip_roster_stats
  before insert or update on public.profiles
  for each row execute function public.force_trip_roster_stats();

-- ---------------------------------------------------------------------------
-- Membership is what moves the numbers.
--
-- A no-op `update` is enough: the BEFORE trigger above recomputes everything
-- from the roster, so there is only ever one definition of these values.
-- ---------------------------------------------------------------------------
create or replace function public.refresh_trip_roster_stats(p_group_id uuid)
returns void
language sql
security definer
set search_path = public
as $$
  update public.profiles set id = id where id = p_group_id and profile_type = 'GROUP';
$$;

revoke all on function public.refresh_trip_roster_stats(uuid) from public;

create or replace function public.on_trip_membership_changed()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
begin
  perform public.refresh_trip_roster_stats(coalesce(new.group_id, old.group_id));
  return coalesce(new, old);
end;
$$;

drop trigger if exists on_trip_membership_changed on public.trip_members;
create trigger on_trip_membership_changed
  after insert or delete on public.trip_members
  for each row execute function public.on_trip_membership_changed();

-- ---------------------------------------------------------------------------
-- A traveler changing their photo changes it on every trip they are on.
--
-- Scoped to `update of avatar_url`, so the writes the derivation itself makes
-- cannot re-enter here.
-- ---------------------------------------------------------------------------
create or replace function public.on_member_avatar_changed()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
declare
  v_group uuid;
begin
  if new.avatar_url is not distinct from old.avatar_url then
    return new;
  end if;

  for v_group in select group_id from public.trip_members where member_id = new.id loop
    perform public.refresh_trip_roster_stats(v_group);
  end loop;

  return new;
end;
$$;

drop trigger if exists on_member_avatar_changed on public.profiles;
create trigger on_member_avatar_changed
  after update of avatar_url on public.profiles
  for each row execute function public.on_member_avatar_changed();

-- ---------------------------------------------------------------------------
-- The swipe trigger hands occupancy over and keeps only the join itself.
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
  v_user1       uuid;
  v_user2       uuid;
begin
  select profile_type into v_swiper_type from public.profiles where id = new.swiper_id;
  select profile_type into v_target_type from public.profiles where id = new.target_id;

  -- Groups are swiped on; they never swipe.
  if v_swiper_type = 'GROUP' then
    raise exception 'Group profiles cannot swipe';
  end if;

  if new.direction <> 'LIKE' then
    return new;
  end if;

  -- Solo to solo needs the like returned. Solo to group is immediate.
  if v_target_type = 'SOLO' then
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
  end if;

  return new;
end;
$$;

-- Note on defense: `revoke update (col) ... from authenticated` would be a
-- no-op here, because `authenticated` holds a table-level UPDATE grant on
-- `profiles` and Postgres cannot subtract a column from one. The BEFORE
-- trigger above is what makes these columns unwritable, and it holds for
-- every role including the owner.

-- ---------------------------------------------------------------------------
-- Backfill: every existing trip now states what its roster actually holds.
-- ---------------------------------------------------------------------------
update public.profiles set id = id where profile_type = 'GROUP';
