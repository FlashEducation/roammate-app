-- ============================================================================
-- RoamMate — give the discovery feed a deterministic order.
--
-- `discover_profiles` sorted on `created_at` alone. That column is not unique:
-- every profile created in the same transaction shares a timestamp (the seed
-- makes six of them, and in production any two sign-ups in the same
-- transaction or millisecond tie). A tie leaves the row order up to the
-- planner, which has two consequences:
--
--   * the deck can come back in a different order on any refetch, so the card
--     the traveller is looking at need not be the card at the top of the
--     client's queue — a right swipe can land on the wrong trip;
--   * LIMIT/OFFSET paging over an unstable sort silently repeats or skips
--     profiles between pages.
--
-- Adding the primary key as a tiebreaker makes the sort total and both
-- problems go away.
-- ============================================================================

create or replace function public.discover_profiles(
  p_profile_type public.profile_type,
  p_limit        integer default 20,
  p_offset       integer default 0,
  p_destination  text default null
)
returns setof public.profiles
language sql
stable
security definer
set search_path = public
as $$
  select p.*
  from public.profiles p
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
    and (
      p_destination is null
      or exists (
        select 1 from unnest(p.destinations) d
        where d ilike '%' || p_destination || '%'
      )
      or coalesce(p.trip_title, '') ilike '%' || p_destination || '%'
    )
  order by p.created_at desc, p.id desc
  limit greatest(p_limit, 0)
  offset greatest(p_offset, 0);
$$;

grant execute on function public.discover_profiles(public.profile_type, integer, integer, text) to authenticated;

-- The same tie affects the conversation list, where two matches created
-- together could swap places between reads.
create index if not exists profiles_created_at_id_idx on public.profiles (created_at desc, id desc);
