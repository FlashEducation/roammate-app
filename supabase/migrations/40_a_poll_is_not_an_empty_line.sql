-- ============================================================================
-- RoamSquad — a trip whose newest message is a join poll looked silent.
--
-- The poll a swipe posts into the group chat carries no text: the card reads
-- its own state from the request it points at. list_my_trips takes the last
-- message's `content` as the preview, so a trip where somebody had just asked
-- to join showed a blank line under its name — exactly when there was
-- something worth telling the crew about.
-- ============================================================================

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
    select tm.group_id as gid, tm.joined_at as since, false as organizer
    from public.trip_members tm
    where tm.member_id = (select auth.uid())

    union all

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
    lm.preview,
    lm.created_at,
    mine.organizer
  from mine
  join public.profiles g on g.id = mine.gid
  left join lateral (
    select
      case
        when m.invite_id is not null
          then coalesce(s.full_name, 'A traveler') || ' swiped right on this trip'
        when m.deleted_at is not null then 'Message withdrawn'
        else m.content
      end as preview,
      m.created_at
    from public.messages m
    left join public.trip_invites i on i.id = m.invite_id
    left join public.profiles s on s.id = i.solo_id
    where m.group_id = g.id
    order by m.created_at desc
    limit 1
  ) lm on true
  order by coalesce(lm.created_at, mine.since) desc;
$$;

grant execute on function public.list_my_trips() to authenticated;
