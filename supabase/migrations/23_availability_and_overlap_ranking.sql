-- ============================================================================
-- RoamSquad — the deck ranks on whether the trip and the traveler actually fit.
--
-- An organizer's "Find travelers" deck was ordered by boost, then newest
-- first, and nothing else. A trip to Santorini in October was shown the same
-- people as a trip to Peru in March, so every proposal an organizer made — and
-- every proposal their travelers had to vote on — started from a worse
-- candidate than it needed to.
--
-- Destinations were already there to match on. Dates were not: a SOLO profile
-- carried no dates at all (0 of 18 in the seed), because onboarding only ever
-- asked a GROUP when its trip ran. So "rank by date overlap" was impossible
-- rather than merely missing, and this adds the window it needs.
--
-- The ranking is symmetric. A traveler with a window in October should see the
-- October trips first for exactly the same reason.
-- ============================================================================

alter table public.profiles
  add column if not exists available_from date,
  add column if not exists available_to   date;

alter table public.profiles drop constraint if exists profiles_availability_order;
alter table public.profiles
  add constraint profiles_availability_order
  check (available_from is null or available_to is null or available_to >= available_from);

comment on column public.profiles.available_from is
  'SOLO only: the start of when this traveler is free to travel. Optional — a '
  'traveler with no window is ranked below an overlapping one, never hidden.';

-- The window belongs to a traveler, so a trip does not carry one. The
-- derivation trigger already empties the other side''s columns; this joins it.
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
  if new.profile_type <> 'GROUP' then
    new.member_avatars   := '{}';
    new.group_size       := null;
    new.trip_capacity    := null;
    new.spots_available  := null;
    new.vet_new_joiners  := false;
    return new;
  end if;

  -- A trip's dates live in trip_start_date/trip_end_date, not in the
  -- traveller-side availability window.
  new.available_from := null;
  new.available_to   := null;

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
-- Discovery, ordered by fit.
--
-- Overlap first, then the paid boost, then recency. Boost still buys reach,
-- but it no longer outranks a trip somebody can actually go on: a boosted
-- profile that fits nothing was the loudest thing in a deck it did not belong
-- in. Nothing is filtered out by fit — a traveler who has not said when or
-- where simply sorts below one who has.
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
  with gate as (select public.is_plus() as plus),
  me as (
    select destinations, budget_range,
           -- Whichever pair of dates this viewer actually has.
           coalesce(trip_start_date, available_from) as from_date,
           coalesce(trip_end_date,   available_to)   as to_date
    from public.profiles where id = (select auth.uid())
  )
  select p.*
  from public.profiles p, gate, me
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
    /*
      Dates before destinations, because a date clash is the only one of these
      that is fatal. Ranking on destination count first put a traveler who
      matched two of the trip's stops but was free 300 days later above one who
      matched a single stop and was free that week — the first of those cannot
      come at all. Taste is a preference; availability is a precondition.

      A half-stated window still counts: an open end is treated as open rather
      than as a mismatch, so somebody who has said "from March" is not punished
      for not saying when they stop.
    */
    (
      me.from_date is not null
      and coalesce(p.trip_start_date, p.available_from) is not null
      and coalesce(me.to_date, 'infinity'::date)
            >= coalesce(p.trip_start_date, p.available_from)
      and coalesce(p.trip_end_date, p.available_to, 'infinity'::date)
            >= me.from_date
    ) desc,
    -- Then somewhere you are both going.
    cardinality(
      array(select unnest(p.destinations) intersect select unnest(me.destinations))
    ) desc,
    (p.budget_range is not distinct from me.budget_range) desc,
    (p.boosted_until is not null and p.boosted_until > now()) desc,
    p.created_at desc,
    p.id desc
  limit greatest(p_limit, 0)
  offset greatest(p_offset, 0);
$$;

grant execute on function public.discover_profiles(
  public.profile_type, integer, integer, text, date, date, text[]
) to authenticated;
