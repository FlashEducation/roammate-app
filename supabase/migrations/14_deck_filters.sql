-- ============================================================================
-- RoamSquad — the filters the paywall was already selling.
--
-- discover_profiles took a destination and nothing passed it; dates and budget
-- were advertised on the paywall and did not exist at all.
--
-- Filtering is a RoamSquad+ feature, so the gate lives here rather than in the
-- screen that draws the controls: a free traveler who sends filter arguments
-- gets the unfiltered deck, not an error, because a stale client is not a
-- reason to break somebody's deck.
-- ============================================================================

-- The four-argument version from 04/08 is replaced, not overloaded: two
-- overloads leave PostgREST unable to tell which one a four-argument call
-- means.
drop function if exists public.discover_profiles(public.profile_type, integer, integer, text);

create or replace function public.discover_profiles(
  p_profile_type public.profile_type,
  p_limit        integer default 20,
  p_offset       integer default 0,
  p_destination  text default null,
  -- Trips that overlap this window at all, not only ones contained by it.
  p_start_after  date default null,
  p_end_before   date default null,
  -- Any of '$', '$$', '$$$', '$$$$'.
  p_budgets      text[] default null
)
returns setof public.profiles
language sql
stable
security definer
set search_path = public
as $$
  with gate as (select public.is_plus((select auth.uid())) as plus)
  select p.*
  from public.profiles p, gate
  where p.id <> (select auth.uid())
    and p.is_onboarded = true
    and p.profile_type = p_profile_type
    and not exists (
      select 1 from public.swipes s
      where s.swiper_id = (select auth.uid()) and s.target_id = p.id
    )
    and not exists (
      select 1 from public.blocks b
      where (b.blocker_id = (select auth.uid()) and b.blocked_id = p.id)
         or (b.blocker_id = p.id and b.blocked_id = (select auth.uid()))
    )
    -- Destination search stays free: it is how people find anything at all.
    and (
      p_destination is null
      or exists (
        select 1 from unnest(p.destinations) d
        where d ilike '%' || p_destination || '%'
      )
      or coalesce(p.trip_title, '') ilike '%' || p_destination || '%'
    )
    -- Dates and budget are the paid filters. A free traveler sending them
    -- gets the unfiltered deck rather than an error.
    and (
      not gate.plus
      or p_start_after is null
      or p.trip_end_date is null
      or p.trip_end_date >= p_start_after
    )
    and (
      not gate.plus
      or p_end_before is null
      or p.trip_start_date is null
      or p.trip_start_date <= p_end_before
    )
    and (
      not gate.plus
      or p_budgets is null
      or array_length(p_budgets, 1) is null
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
