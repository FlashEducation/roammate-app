-- ============================================================================
-- RoamSquad — a trip can appoint Navigators.
--
-- 32 gave the roster a role and let a Navigator settle a join request alone.
-- Nothing could appoint one, so in practice the organizer was the only person
-- with that power — which is the situation the role was added to fix. A trip
-- of eight should not wait on one person who is on a flight.
--
-- Only the organizer appoints. Letting Navigators appoint each other would
-- make the roster a thing that can be captured: three people who agree could
-- promote each other and then admit whoever they liked.
-- ============================================================================

create or replace function public.set_trip_member_role(
  p_group_id  uuid,
  p_member_id uuid,
  p_navigator boolean
)
returns public.trip_member_role
language plpgsql
security definer
set search_path = public
as $$
declare
  v_role public.trip_member_role;
begin
  if p_group_id <> (select auth.uid()) then
    raise exception 'Only the trip can appoint Navigators';
  end if;

  -- The organizer already outranks the role; saying so avoids a confusing
  -- no-op where somebody appoints themselves and nothing appears to change.
  if p_member_id = p_group_id then
    raise exception 'You already settle requests for this trip';
  end if;

  update public.trip_members
  set role = case when p_navigator then 'NAVIGATOR' else 'CREW' end::public.trip_member_role
  where group_id = p_group_id and member_id = p_member_id
  returning role into v_role;

  if v_role is null then
    raise exception 'That traveller is not on this trip';
  end if;

  return v_role;
end;
$$;

grant execute on function public.set_trip_member_role(uuid, uuid, boolean) to authenticated;

-- The roster has to say who holds the role, or nobody can see what they set.
-- Adding a column changes the return type, which Postgres will not do in
-- place, so the old signature goes first.
drop function if exists public.list_trip_members(uuid);

create or replace function public.list_trip_members(p_group_id uuid)
returns table (
  id             uuid,
  full_name      text,
  avatar_url     text,
  phone_verified boolean,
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
    p.id, p.full_name, p.avatar_url,
    p.phone_verified,
    true  as is_organizer,
    true  as is_navigator,   -- the organizer always settles requests
    null::timestamptz as joined_at
  from public.profiles p
  where p.id = p_group_id
    and public.is_trip_member(p_group_id, (select auth.uid()))

  union all

  select
    p.id, p.full_name, p.avatar_url,
    p.phone_verified,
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
-- The roster sheet reads trip_roster_preview, not list_trip_members, so the
-- role has to surface there too or the appointment is invisible where people
-- actually look at their crew.
-- ---------------------------------------------------------------------------
drop function if exists public.trip_roster_preview(uuid);

create or replace function public.trip_roster_preview(p_group_id uuid)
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
  is_navigator   boolean,
  joined_at      timestamptz
)
language sql
stable
security definer
set search_path = public
as $$
  with visible as (
    select p.id, p.full_name, p.avatar_url, p.photos, p.age, p.bio, p.travel_styles,
           p.destinations, p.phone_verified,
           true as organizer,
           true as navigator,        -- the organizer always settles requests
           p.created_at as since
    from public.profiles p
    where p.id = p_group_id
      and p.profile_type = 'GROUP'

    union all

    select p.id, p.full_name, p.avatar_url, p.photos, p.age, p.bio, p.travel_styles,
           p.destinations, p.phone_verified,
           false,
           tm.role = 'NAVIGATOR',
           tm.joined_at
    from public.trip_members tm
    join public.profiles p on p.id = tm.member_id
    where tm.group_id = p_group_id
  )
  select v.id, v.full_name, v.avatar_url, coalesce(v.photos, '{}'), v.age, v.bio,
         v.travel_styles, v.destinations, v.phone_verified, v.organizer, v.navigator, v.since
  from visible v
  where
    not exists (
      select 1 from public.blocks b
      where (b.blocker_id = (select auth.uid()) and b.blocked_id = v.id)
         or (b.blocker_id = v.id and b.blocked_id = (select auth.uid()))
    )
  -- Organizer, then Navigators, then joining order. Positional, because the
  -- column names are shadowed by the OUT parameters of the same name.
  order by 10 desc, 11 desc, 12 asc;
$$;

grant execute on function public.trip_roster_preview(uuid) to authenticated;
