-- ============================================================================
-- RoamMate: sample travelers are shown to the demo account and nobody else.
--
-- App Review signs in to the live app, so the live app needs people and trips
-- to look at. Real travelers must not be dealt them: they would like somebody
-- who does not exist and wait for an answer that cannot come.
--
-- `is_sample` marks the sample travelers and the demo account itself, and both
-- decks only show a viewer their own side. A trip is on its organizer's side.
-- It decides what is offered, not what may be read.
--
-- Only seeding (supabase/seed_review.sql) sets it. A trigger holds it against
-- clients, because profiles grants UPDATE on the whole table.
-- ============================================================================

alter table public.profiles
  add column if not exists is_sample boolean not null default false;

create or replace function public.hold_is_sample()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
begin
  if (select auth.uid()) is not null then
    new.is_sample := case when tg_op = 'UPDATE' then old.is_sample else false end;
  end if;
  return new;
end;
$$;

drop trigger if exists hold_is_sample on public.profiles;
create trigger hold_is_sample
  before insert or update on public.profiles
  for each row execute function public.hold_is_sample();

-- As in 23, plus the one line.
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
    select destinations, budget_range, is_sample,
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
    and p.is_sample = me.is_sample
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

-- As in 26, plus the one line.
create or replace function public.discover_trips(
  p_limit       integer default 20,
  p_offset      integer default 0,
  p_destination text    default null,
  p_start_after date    default null,
  p_end_before  date    default null,
  p_budgets     text[]  default null
)
returns table (
  trip_id         uuid,
  organizer_id    uuid,
  organizer_name  text,
  title           text,
  avatar_url      text,
  destinations    text[],
  travel_styles   text[],
  budget_range    text,
  start_date      date,
  end_date        date,
  capacity        integer,
  group_size      integer,
  spots_available integer,
  member_avatars  text[],
  vet_new_joiners boolean,
  is_legacy       boolean,
  created_at      timestamptz
)
language sql
stable
security definer
set search_path = public
as $$
  with gate as (select public.is_plus() as plus),
  me as (
    select destinations, budget_range, available_from, available_to, is_sample
    from public.profiles where id = (select auth.uid())
  )
  select
    t.id, t.organizer_id, o.full_name, t.title,
    coalesce(t.avatar_url, o.avatar_url),
    t.destinations, t.travel_styles, t.budget_range, t.start_date, t.end_date,
    t.capacity, t.group_size, t.spots_available, t.member_avatars,
    t.vet_new_joiners,
    exists (select 1 from public.profiles g
            where g.id = t.id and g.profile_type = 'GROUP'),
    t.created_at
  from public.trips t
  join public.profiles o on o.id = t.organizer_id
  cross join gate
  cross join me
  where t.organizer_id <> (select auth.uid())
    and o.is_sample = me.is_sample
    and coalesce(t.spots_available, 1) > 0
    and not exists (
      select 1 from public.trip_members tm
      where tm.group_id = t.id and tm.member_id = (select auth.uid())
    )
    and not exists (
      select 1 from public.trip_passes tp
      where tp.trip_id = t.id and tp.user_id = (select auth.uid())
    )
    and not exists (
      select 1 from public.swipes s
      where s.swiper_id = (select auth.uid()) and s.target_id = t.id
    )
    and not exists (
      select 1 from public.trip_invites i
      where i.group_id = t.id and i.solo_id = (select auth.uid())
        and i.status in ('DECLINED', 'PENDING')
    )
    and not exists (
      select 1 from public.blocks b
      where (b.blocker_id = (select auth.uid()) and b.blocked_id = t.organizer_id)
         or (b.blocker_id = t.organizer_id and b.blocked_id = (select auth.uid()))
    )
    and (
      p_destination is null
      or exists (select 1 from unnest(t.destinations) d where d ilike '%' || p_destination || '%')
      or coalesce(t.title, '') ilike '%' || p_destination || '%'
    )
    and (not gate.plus or p_start_after is null or t.end_date is null or t.end_date >= p_start_after)
    and (not gate.plus or p_end_before is null or t.start_date is null or t.start_date <= p_end_before)
    and (not gate.plus or p_budgets is null or array_length(p_budgets, 1) is null or t.budget_range = any (p_budgets))
  order by
    (
      me.available_from is not null
      and t.start_date is not null
      and coalesce(me.available_to, 'infinity'::date) >= t.start_date
      and coalesce(t.end_date, 'infinity'::date) >= me.available_from
    ) desc,
    cardinality(
      array(select unnest(t.destinations) intersect select unnest(me.destinations))
    ) desc,
    (t.budget_range is not distinct from me.budget_range) desc,
    t.created_at desc,
    t.id desc
  limit greatest(p_limit, 0)
  offset greatest(p_offset, 0);
$$;
