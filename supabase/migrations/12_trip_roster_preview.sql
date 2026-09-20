-- ============================================================================
-- RoamMate — see who is on a trip before joining it.
--
-- The deck showed a trip's title, dates and an anonymous "+6" stack. But the
-- decision a solo traveller is actually making is whether to travel with these
-- particular people, and there was no way to look at them.
--
-- list_trip_members is for people already on the trip and requires membership.
-- A prospective joiner is by definition not a member, so this is a separate,
-- deliberately narrower read: the same public profile fields the Travel
-- Buddies deck already shows for any solo traveller, and nothing more.
-- Blocks are honoured in both directions, exactly as discovery does.
-- ============================================================================

create or replace function public.trip_roster_preview(p_group_id uuid)
returns table (
  id             uuid,
  full_name      text,
  avatar_url     text,
  age            integer,
  bio            text,
  travel_styles  text[],
  destinations   text[],
  phone_verified boolean,
  is_organiser   boolean,
  joined_at      timestamptz
)
language sql
stable
security definer
set search_path = public
as $$
  with visible as (
    select p.id, p.full_name, p.avatar_url, p.age, p.bio, p.travel_styles,
           p.destinations, p.phone_verified, true as organiser, p.created_at as since
    from public.profiles p
    where p.id = p_group_id
      and p.profile_type = 'GROUP'

    union all

    select p.id, p.full_name, p.avatar_url, p.age, p.bio, p.travel_styles,
           p.destinations, p.phone_verified, false, tm.joined_at
    from public.trip_members tm
    join public.profiles p on p.id = tm.member_id
    where tm.group_id = p_group_id
  )
  select v.id, v.full_name, v.avatar_url, v.age, v.bio, v.travel_styles,
         v.destinations, v.phone_verified, v.organiser, v.since
  from visible v
  where
    -- Somebody you have blocked, or who blocked you, stays out of sight here
    -- too; otherwise the deck would be a way around a block.
    not exists (
      select 1 from public.blocks b
      where (b.blocker_id = (select auth.uid()) and b.blocked_id = v.id)
         or (b.blocker_id = v.id and b.blocked_id = (select auth.uid()))
    )
  order by 9 desc, 10 asc;
$$;

grant execute on function public.trip_roster_preview(uuid) to authenticated;
