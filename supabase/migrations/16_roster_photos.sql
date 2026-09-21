-- ============================================================================
-- RoamSquad — a roster member's photos, not just their thumbnail.
--
-- trip_roster_preview returned one avatar per person, so "Who's going" showed
-- a 46pt circle and nothing else however many pictures somebody had uploaded.
-- Deciding whether to travel with strangers off a single thumbnail is exactly
-- the decision the roster exists to inform.
--
-- `photos` is the same column the Travel Buddies deck already shows publicly
-- for any solo traveler, so this widens no one's visibility: it returns, for
-- people on a trip, what a swipe on that person would have shown anyway.
-- ============================================================================

-- The return type changes, so the old signature has to go first.
drop function if exists public.trip_roster_preview(uuid);

create function public.trip_roster_preview(p_group_id uuid)
returns table (
  id             uuid,
  full_name      text,
  avatar_url     text,
  photos         text[],
  age            integer,
  bio            text,
  travel_styles  text[],
  destinations   text[],
  phone_verified boolean,
  is_organizer   boolean,
  joined_at      timestamptz
)
language sql
stable
security definer
set search_path = public
as $$
  with visible as (
    select p.id, p.full_name, p.avatar_url, p.photos, p.age, p.bio, p.travel_styles,
           p.destinations, p.phone_verified, true as organizer, p.created_at as since
    from public.profiles p
    where p.id = p_group_id
      and p.profile_type = 'GROUP'

    union all

    select p.id, p.full_name, p.avatar_url, p.photos, p.age, p.bio, p.travel_styles,
           p.destinations, p.phone_verified, false, tm.joined_at
    from public.trip_members tm
    join public.profiles p on p.id = tm.member_id
    where tm.group_id = p_group_id
  )
  select v.id, v.full_name, v.avatar_url, coalesce(v.photos, '{}'), v.age, v.bio,
         v.travel_styles, v.destinations, v.phone_verified, v.organizer, v.since
  from visible v
  where
    -- Somebody you have blocked, or who blocked you, stays out of sight here
    -- too; otherwise the deck would be a way around a block.
    not exists (
      select 1 from public.blocks b
      where (b.blocker_id = (select auth.uid()) and b.blocked_id = v.id)
         or (b.blocker_id = v.id and b.blocked_id = (select auth.uid()))
    )
  -- Organizer first, then in joining order. Positional, because the column
  -- names are shadowed by the OUT parameters of the same name.
  order by 10 desc, 11 asc;
$$;

grant execute on function public.trip_roster_preview(uuid) to authenticated;
