-- ============================================================================
-- RoamSquad — a trip you are already on is not a trip to discover.
--
-- Two things wrong in `discover_profiles`, both of them consequences of
-- changes made elsewhere rather than mistakes at the time it was written.
--
-- 1. MEMBERSHIP WAS ONLY EXCLUDED IN ONE DIRECTION.
--
--    23 added:
--
--      not exists (select 1 from trip_members tm
--                  where tm.group_id = auth.uid() and tm.member_id = p.id)
--
--    which reads "hide travelers who are already on MY trip", and is right for
--    a viewer who is a trip. The mirror case — hide a TRIP I am already on —
--    was never written, because it could not happen: the only way to join a
--    trip was to swipe right on it, and the swipe exclusion directly above
--    already hid it.
--
--    48 broke that assumption. `accept_trip_email_invite` puts somebody aboard
--    with no swipe at all, which is the entire point of inviting the people
--    you are already travelling with. So anyone who joins by invitation now
--    finds their own trip in their deck and can ask to join a trip they are
--    on. The seed hit it too, which is how it was found.
--
-- 2. THE DATE AND BUDGET FILTERS WERE GATED ON A TIER THAT NO LONGER EXISTS.
--
--    They were RoamSquad+ features, so the predicates were written as
--    `not gate.plus or <filter>` — inert for a free traveler. 47 withdrew the
--    tier and the app now offers every filter to everybody, so the sheet asks
--    for dates and a budget and the database quietly ignores both. A filter
--    that visibly does nothing is worse than one that is locked.
--
--    `is_plus()` and the subscriptions table stay where they are; only this
--    function stops consulting them. Re-gating is putting the three
--    predicates back.
--
-- The return type is unchanged (setof profiles), so this replaces in place.
-- `discover_profiles_ranked` delegates here and needs no edit of its own.
-- ============================================================================

create or replace function public.discover_profiles(
  p_profile_type public.profile_type,
  p_limit        integer default 20,
  p_offset       integer default 0,
  p_destination  text    default null,
  p_start_after  date    default null,
  p_end_before   date    default null,
  p_budgets      text[]  default null
)
returns setof public.profiles
language sql
stable
security definer
set search_path = public
as $$
  with me as (
    select destinations, budget_range,
           -- Whichever pair of dates this viewer actually has.
           coalesce(trip_start_date, available_from) as from_date,
           coalesce(trip_end_date,   available_to)   as to_date
    from public.profiles where id = (select auth.uid())
  )
  select p.*
  from public.profiles p, me
  where p.profile_type = p_profile_type
    and p.id <> (select auth.uid())
    and p.is_onboarded
    and (p.profile_type <> 'GROUP' or coalesce(p.spots_available, 1) > 0)
    and not exists (
      select 1 from public.swipes s
      where s.swiper_id = (select auth.uid()) and s.target_id = p.id
    )
    -- A traveler already on my trip.
    and not exists (
      select 1 from public.trip_members tm
      where tm.group_id = (select auth.uid()) and tm.member_id = p.id
    )
    -- A trip I am already on. The mirror of the clause above, and the one
    -- an emailed invitation needs, since joining that way leaves no swipe.
    and not exists (
      select 1 from public.trip_members tm
      where tm.group_id = p.id and tm.member_id = (select auth.uid())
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
    -- Free for everyone now; see the header.
    and (p_start_after is null or p.trip_end_date is null or p.trip_end_date >= p_start_after)
    and (p_end_before is null or p.trip_start_date is null or p.trip_start_date <= p_end_before)
    and (p_budgets is null or array_length(p_budgets, 1) is null or p.budget_range = any (p_budgets))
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

comment on function public.discover_profiles(public.profile_type, integer, integer, text, date, date, text[]) is
  'The swipe deck feed. Excludes yourself, anyone swiped, blocks, travelers on your trip, and trips you are on. Date and budget filters are free while RoamSquad+ is withdrawn.';
