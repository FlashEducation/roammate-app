-- ============================================================================
-- RoamSquad — the person running the trip can find it.
--
-- list_my_trips reads `trip_members`, and an organizer has no roster row for
-- their own trip: the roster is the travelers who joined. So a GROUP account
-- opened "Your trips", saw nothing, and was told "No trips joined yet. Swipe
-- right on a group trip in Discover" — advice they cannot act on, because a
-- trip cannot swipe on a trip.
--
-- Worse, the group chat is reached from that list. The organizer could not
-- open the conversation with their own travelers at all: not from Trips, which
-- was empty, and not from Messages, which lists one-to-one matches. The trip
-- they run had a chat that everybody aboard could use except them.
-- ============================================================================

-- The return type gains a column, so the old signature has to go first.
drop function if exists public.list_my_trips();
create function public.list_my_trips()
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
  -- So a screen can say "you organize this" rather than "you joined it".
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

    -- And the one run, if this account is a trip. `created_at` stands in for
    -- "since": an organizer has been on their own trip from the beginning.
    select p.id, p.created_at, true
    from public.profiles p
    where p.id = (select auth.uid())
      and p.profile_type = 'GROUP'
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
