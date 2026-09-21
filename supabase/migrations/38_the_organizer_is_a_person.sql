-- ============================================================================
-- RoamSquad — a trip's organizer is a traveler, not the trip.
--
-- Migration 35 separated the two: a trip is a GROUP row owned by
-- `organizer_id`, and the traveler who runs it keeps their own SOLO profile
-- and their own login. Three listing functions were never moved over and
-- still ask the old question, "is this account the trip?":
--
--   * list_my_trips finds the trip you run with `p.id = auth.uid()`, which is
--     true only for a legacy trip-as-account. A trip made with create_trip()
--     therefore never appeared under "Your trips" at all — no roster, and no
--     way into the group chat, for the one person who started it.
--
--   * list_trip_members and trip_roster_preview return the trip's own profile
--     row as the organizer. Since 35 that row's name is the trip title and
--     its avatar is the trip's photo, so the crew list showed "Andalusia in
--     April" sitting in the roster as a person, and the actual organizer was
--     nowhere in it. A solo deciding whether to join could not see the one
--     traveler already committed to going.
--
-- The fix in all three is the same: follow organizer_id. Legacy trips carry
-- `organizer_id = id` (migration 35 backfilled them and the trigger keeps it
-- that way), so the join resolves back to the trip row for those and nothing
-- about them changes.
--
-- While here: both roster functions predate id_verification, so the client
-- read `id_verified_at` off rows that never carried it and the badge could
-- not appear on a roster however verified the traveler was.
-- ============================================================================

-- ---------------------------------------------------------------------------
-- Your trips — including the ones you run.
-- ---------------------------------------------------------------------------
create or replace function public.list_my_trips()
returns table (
  group_id        uuid,
  trip_title      text,
  avatar_url      text,
  destinations    text[],
  trip_start_date date,
  trip_end_date   date,
  member_count    integer,
  joined_at       timestamptz,
  last_message    text,
  last_message_at timestamptz,
  is_organizer    boolean
)
language sql
stable
security definer
set search_path = public
as $$
  with mine as (
    -- Trips joined.
    select tm.group_id as gid, tm.joined_at as since, false as organizer
    from public.trip_members tm
    where tm.member_id = (select auth.uid())

    union all

    -- Trips run. `created_at` stands in for "since": an organizer has been on
    -- their own trip from the beginning. This is a list, not a row: a trip is
    -- no longer an account, so one traveler can run several.
    select p.id, p.created_at, true
    from public.profiles p
    where p.profile_type = 'GROUP'
      and p.organizer_id = (select auth.uid())
  )
  select
    g.id,
    coalesce(g.trip_title, g.full_name),
    g.avatar_url,
    g.destinations,
    g.trip_start_date,
    g.trip_end_date,
    (select count(*)::int + 1 from public.trip_members t2 where t2.group_id = g.id),
    mine.since,
    lm.content,
    lm.created_at,
    mine.organizer
  from mine
  join public.profiles g on g.id = mine.gid
  left join lateral (
    select m.content, m.created_at
    from public.messages m
    where m.group_id = g.id
    order by m.created_at desc
    limit 1
  ) lm on true
  order by coalesce(lm.created_at, mine.since) desc;
$$;

grant execute on function public.list_my_trips() to authenticated;

-- ---------------------------------------------------------------------------
-- The crew, with the organizer as themselves.
-- ---------------------------------------------------------------------------
drop function if exists public.list_trip_members(uuid);

create function public.list_trip_members(p_group_id uuid)
returns table (
  id             uuid,
  full_name      text,
  avatar_url     text,
  phone_verified boolean,
  id_verified_at timestamptz,
  is_organizer   boolean,
  is_navigator   boolean,
  joined_at      timestamptz
)
language sql
stable
security definer
set search_path = public
as $$
  select
    o.id, o.full_name, o.avatar_url,
    o.phone_verified,
    o.id_verified_at,
    true  as is_organizer,
    true  as is_navigator,   -- the organizer always settles requests
    g.created_at as joined_at
  from public.profiles g
  join public.profiles o on o.id = g.organizer_id
  where g.id = p_group_id
    and g.profile_type = 'GROUP'
    and public.is_trip_member(p_group_id, (select auth.uid()))

  union all

  select
    p.id, p.full_name, p.avatar_url,
    p.phone_verified,
    p.id_verified_at,
    false as is_organizer,
    tm.role = 'NAVIGATOR' as is_navigator,
    tm.joined_at
  from public.trip_members tm
  join public.profiles p on p.id = tm.member_id
  where tm.group_id = p_group_id
    and public.is_trip_member(p_group_id, (select auth.uid()))
  order by is_organizer desc, is_navigator desc, joined_at asc;
$$;

grant execute on function public.list_trip_members(uuid) to authenticated;

-- ---------------------------------------------------------------------------
-- The same, for somebody deciding whether to join. No membership needed:
-- the question they are answering is who they would be travelling with, and
-- the organizer is the first answer to it.
-- ---------------------------------------------------------------------------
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
  id_verified_at timestamptz,
  is_organizer   boolean,
  is_navigator   boolean,
  joined_at      timestamptz
)
language sql
stable
security definer
set search_path = public
as $$
  with visible as (
    select o.id, o.full_name, o.avatar_url, o.photos, o.age, o.bio, o.travel_styles,
           o.destinations, o.phone_verified, o.id_verified_at,
           true as organizer,
           true as navigator,        -- the organizer always settles requests
           g.created_at as since
    from public.profiles g
    join public.profiles o on o.id = g.organizer_id
    where g.id = p_group_id
      and g.profile_type = 'GROUP'

    union all

    select p.id, p.full_name, p.avatar_url, p.photos, p.age, p.bio, p.travel_styles,
           p.destinations, p.phone_verified, p.id_verified_at,
           false,
           tm.role = 'NAVIGATOR',
           tm.joined_at
    from public.trip_members tm
    join public.profiles p on p.id = tm.member_id
    where tm.group_id = p_group_id
  )
  select v.id, v.full_name, v.avatar_url, coalesce(v.photos, '{}'), v.age, v.bio,
         v.travel_styles, v.destinations, v.phone_verified, v.id_verified_at,
         v.organizer, v.navigator, v.since
  from visible v
  where
    not exists (
      select 1 from public.blocks b
      where (b.blocker_id = (select auth.uid()) and b.blocked_id = v.id)
         or (b.blocker_id = v.id and b.blocked_id = (select auth.uid()))
    )
  -- Organizer, then Navigators, then joining order. Positional, because the
  -- column names are shadowed by the OUT parameters of the same name.
  order by 11 desc, 12 desc, 13 asc;
$$;

grant execute on function public.trip_roster_preview(uuid) to authenticated;

-- ---------------------------------------------------------------------------
-- trips_i_organize existed because list_my_trips could not find them. It can
-- now, and one list of "your trips" is the thing the app actually shows, so a
-- second function returning a subset of it is only a way to drift apart.
-- ---------------------------------------------------------------------------
drop function if exists public.trips_i_organize();
