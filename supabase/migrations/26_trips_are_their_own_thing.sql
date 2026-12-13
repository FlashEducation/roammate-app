-- ============================================================================
-- RoamMate: a trip is its own thing, and a traveler can be on several.
--
-- Until now a trip WAS a profile: profile_type GROUP, one per account,
-- created only by choosing "group trip" in onboarding. Three limits fell out
-- of that, and all three were wrong for the people the app is for:
--
--   * A solo traveler could not organize a trip without stopping being a
--     solo traveler. Organizing and traveling are not opposites; the person
--     most likely to start a trip is a solo traveler who found a plan.
--   * Nobody could organize a second trip. One account, one profile, one
--     trip, so a serial organizer needed a second account per trip.
--   * The membership side was checked for the same shape of limit, per the
--     product decision that followed: trip_members already keys on
--     (group_id, member_id), list_my_trips already returns every membership,
--     and the overlap ranking in 23 ranks a deck without restricting who may
--     join what. Membership was never the constrained side; organizing was.
--     This migration keeps it that way and the tests in 16 pin it.
--
-- The change: a `trips` table, one row per trip, owned by a profile through
-- organizer_id. Every legacy GROUP profile gets a trips row with THE SAME id,
-- so each existing group_id across trip_members, messages, trip_invites and
-- trip_expenses stays valid untouched; those foreign keys are retargeted from
-- profiles to trips. Trip fields (title, dates, destinations, capacity,
-- vetting switch) live on trips. A GROUP profile keeps mirrored copies,
-- synced by trigger in both directions with distinct-from guards so the two
-- syncs cannot chase each other, because the legacy swipe deck and card UI
-- still read profiles.
--
-- Tradeoffs, stated plainly:
--   * New trips are not profiles, so they cannot be swipe targets: swipes
--     and matches reference profiles. Joining a new trip goes through
--     join_trip(), which applies the same rules handle_swipe applies to a
--     solo-to-group like (full trips refuse, a declined vote stays declined,
--     a vetting trip turns the join into a vote) and then does the same two
--     writes: the membership row, and a match for the 1:1 thread, with the
--     organizer rather than with the trip.
--   * Discovery for trips moves to discover_trips(), which returns legacy
--     and new trips in one list ranked the way 23 ranks profiles, and says
--     which are legacy so the client knows whether a right swipe is a swipe
--     or a join_trip call.
--   * The mirrored columns on GROUP profiles are a compatibility bridge, not
--     a second source of truth. trips is the truth; the mirrors exist so the
--     existing deck, cards and roster derivation keep working while clients
--     move over.
-- ============================================================================

-- ---------------------------------------------------------------------------
-- The trip itself.
-- ---------------------------------------------------------------------------
create table if not exists public.trips (
  id              uuid primary key default gen_random_uuid(),
  organizer_id    uuid not null references public.profiles (id) on delete cascade,
  title           text,
  avatar_url      text,
  destinations    text[] not null default '{}',
  travel_styles   text[] not null default '{}',
  budget_range    text,
  start_date      date,
  end_date        date,
  capacity        integer check (capacity is null or capacity > 0),
  vet_new_joiners boolean not null default false,

  -- Counted from the roster, like the columns of the same name on profiles.
  member_avatars  text[] not null default '{}',
  group_size      integer,
  spots_available integer check (spots_available is null or spots_available >= 0),

  created_at      timestamptz not null default now(),
  updated_at      timestamptz not null default now(),

  constraint trips_dates_ordered
    check (start_date is null or end_date is null or end_date >= start_date)
);

create index if not exists trips_organizer_idx on public.trips (organizer_id);
create index if not exists trips_created_idx   on public.trips (created_at desc);
create index if not exists trips_destinations_idx on public.trips using gin (destinations);

alter table public.trips enable row level security;

-- Readable by signed-in users, as profiles are; every write goes through the
-- functions below, so no insert, update or delete is granted here.
drop policy if exists "trips are readable by signed-in users" on public.trips;
create policy "trips are readable by signed-in users"
  on public.trips for select
  to authenticated
  using (true);

grant select on public.trips to authenticated;

-- Passes on trips that are not profiles. A legacy trip takes an ordinary
-- swipes row when passed; a new trip has no profile to point a swipe at, so
-- the pass lives here and discover_trips honors it the same way.
create table if not exists public.trip_passes (
  trip_id    uuid not null references public.trips (id) on delete cascade,
  user_id    uuid not null references public.profiles (id) on delete cascade,
  created_at timestamptz not null default now(),
  primary key (trip_id, user_id)
);

alter table public.trip_passes enable row level security;

drop policy if exists "users read their own trip passes" on public.trip_passes;
create policy "users read their own trip passes"
  on public.trip_passes for select
  to authenticated
  using (user_id = (select auth.uid()));

grant select on public.trip_passes to authenticated;

-- ---------------------------------------------------------------------------
-- Every trip that already exists becomes a row, under its own id.
-- ---------------------------------------------------------------------------
insert into public.trips (
  id, organizer_id, title, avatar_url, destinations, travel_styles,
  budget_range, start_date, end_date, capacity, vet_new_joiners, created_at
)
select
  p.id, p.id, p.trip_title, p.avatar_url, p.destinations, p.travel_styles,
  p.budget_range, p.trip_start_date, p.trip_end_date, p.trip_capacity,
  coalesce(p.vet_new_joiners, false), p.created_at
from public.profiles p
where p.profile_type = 'GROUP'
on conflict (id) do nothing;

-- ---------------------------------------------------------------------------
-- group_id now names a trip. The values do not change; the legacy ids are
-- trips ids now, which is the whole point of reusing them.
-- ---------------------------------------------------------------------------
alter table public.trip_members  drop constraint if exists trip_members_group_id_fkey;
alter table public.trip_members  add  constraint trip_members_group_id_fkey
  foreign key (group_id) references public.trips (id) on delete cascade;

alter table public.messages      drop constraint if exists messages_group_id_fkey;
alter table public.messages      add  constraint messages_group_id_fkey
  foreign key (group_id) references public.trips (id) on delete cascade;

alter table public.trip_expenses drop constraint if exists trip_expenses_group_id_fkey;
alter table public.trip_expenses add  constraint trip_expenses_group_id_fkey
  foreign key (group_id) references public.trips (id) on delete cascade;

alter table public.trip_invites  drop constraint if exists trip_invites_group_id_fkey;
alter table public.trip_invites  add  constraint trip_invites_group_id_fkey
  foreign key (group_id) references public.trips (id) on delete cascade;

-- ---------------------------------------------------------------------------
-- Membership: the organizer is whoever trips says runs it. For a legacy trip
-- that is the GROUP profile itself, so the old comparison falls out of the
-- new one rather than being special-cased.
-- ---------------------------------------------------------------------------
create or replace function public.is_trip_member(p_group_id uuid, p_user_id uuid)
returns boolean
language sql
stable
security definer
set search_path = public
as $$
  select exists (
    select 1 from public.trips t
    where t.id = p_group_id and t.organizer_id = p_user_id
  )
  or exists (
    select 1 from public.trip_members tm
    where tm.group_id = p_group_id and tm.member_id = p_user_id
  );
$$;

-- Seats, read from the trip. Legacy capacities were mirrored into trips by
-- the backfill above, so this answers for both kinds of trip.
create or replace function public.trip_has_seat(p_group_id uuid)
returns boolean
language sql
stable
security definer
set search_path = public
as $$
  select coalesce(t.capacity, 0) = 0  -- no capacity declared: never full
      or t.capacity > 1 + (select count(*) from public.trip_members tm where tm.group_id = t.id)
  from public.trips t
  where t.id = p_group_id;
$$;

-- ---------------------------------------------------------------------------
-- Derived numbers on trips, forced the same way 17 forces them on profiles:
-- the roster is the only writer of group_size, member_avatars and
-- spots_available, through this trigger.
-- ---------------------------------------------------------------------------
create or replace function public.force_trip_stats()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
declare
  v_avatars text[];
  v_people  integer;
begin
  select avatars, people into v_avatars, v_people
  from public.trip_roster_stats(new.id);

  new.member_avatars := coalesce(v_avatars, '{}');
  new.group_size     := coalesce(v_people, 1);

  if new.capacity is not null then
    new.capacity        := greatest(new.capacity, new.group_size);
    new.spots_available := new.capacity - new.group_size;
  else
    new.spots_available := null;
  end if;

  new.updated_at := now();
  return new;
end;
$$;

drop trigger if exists force_trip_stats on public.trips;
create trigger force_trip_stats
  before insert or update on public.trips
  for each row execute function public.force_trip_stats();

-- Refresh now means both rows a legacy trip has: the trip, and its profile
-- mirror, whose own trigger re-derives the profile-side numbers from the
-- same roster.
create or replace function public.refresh_trip_roster_stats(p_group_id uuid)
returns void
language plpgsql
security definer
set search_path = public
as $$
begin
  update public.trips set id = id where id = p_group_id;
  update public.profiles set id = id
  where id = p_group_id and profile_type = 'GROUP';
end;
$$;

revoke all on function public.refresh_trip_roster_stats(uuid) from public;

-- ---------------------------------------------------------------------------
-- Keeping the mirrors honest.
--
-- A GROUP profile written by any existing path (onboarding, profile edits)
-- creates or updates its trips row. A trips row written through the trip
-- functions updates the GROUP profile mirror. Both syncs only write when a
-- value actually differs, which is what stops them triggering each other
-- forever.
-- ---------------------------------------------------------------------------
create or replace function public.sync_trip_from_profile()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
begin
  if new.profile_type <> 'GROUP' then
    return new;
  end if;

  insert into public.trips (
    id, organizer_id, title, avatar_url, destinations, travel_styles,
    budget_range, start_date, end_date, capacity, vet_new_joiners, created_at
  )
  values (
    new.id, new.id, new.trip_title, new.avatar_url, new.destinations,
    new.travel_styles, new.budget_range, new.trip_start_date, new.trip_end_date,
    new.trip_capacity, coalesce(new.vet_new_joiners, false), new.created_at
  )
  on conflict (id) do update set
    title           = excluded.title,
    avatar_url      = excluded.avatar_url,
    destinations    = excluded.destinations,
    travel_styles   = excluded.travel_styles,
    budget_range    = excluded.budget_range,
    start_date      = excluded.start_date,
    end_date        = excluded.end_date,
    capacity        = excluded.capacity,
    vet_new_joiners = excluded.vet_new_joiners
  where (trips.title, trips.avatar_url, trips.destinations, trips.travel_styles,
         trips.budget_range, trips.start_date, trips.end_date, trips.capacity,
         trips.vet_new_joiners)
        is distinct from
        (excluded.title, excluded.avatar_url, excluded.destinations,
         excluded.travel_styles, excluded.budget_range, excluded.start_date,
         excluded.end_date, excluded.capacity, excluded.vet_new_joiners);

  return new;
end;
$$;

drop trigger if exists on_profile_sync_trip on public.profiles;
create trigger on_profile_sync_trip
  after insert or update on public.profiles
  for each row execute function public.sync_trip_from_profile();

create or replace function public.sync_profile_from_trip()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
begin
  update public.profiles p
  set trip_title       = new.title,
      avatar_url       = new.avatar_url,
      destinations     = new.destinations,
      travel_styles    = new.travel_styles,
      budget_range     = new.budget_range,
      trip_start_date  = new.start_date,
      trip_end_date    = new.end_date,
      trip_capacity    = new.capacity,
      vet_new_joiners  = new.vet_new_joiners
  where p.id = new.id
    and p.profile_type = 'GROUP'
    and (p.trip_title, p.avatar_url, p.destinations, p.travel_styles,
         p.budget_range, p.trip_start_date, p.trip_end_date, p.trip_capacity,
         p.vet_new_joiners)
        is distinct from
        (new.title, new.avatar_url, new.destinations, new.travel_styles,
         new.budget_range, new.start_date, new.end_date, new.capacity,
         new.vet_new_joiners);

  return new;
end;
$$;

drop trigger if exists on_trip_sync_profile on public.trips;
create trigger on_trip_sync_profile
  after update on public.trips
  for each row execute function public.sync_profile_from_trip();

-- ---------------------------------------------------------------------------
-- The roster, read from the trip: the organizer's own profile supplies the
-- name and face, the trip supplies the "since".
-- ---------------------------------------------------------------------------
create or replace function public.list_trip_members(p_group_id uuid)
returns table (
  id             uuid,
  full_name      text,
  avatar_url     text,
  phone_verified boolean,
  is_organizer   boolean,
  joined_at      timestamptz
)
language sql
stable
security definer
set search_path = public
as $$
  select p.id, p.full_name, p.avatar_url, p.phone_verified, true, t.created_at
  from public.trips t
  join public.profiles p on p.id = t.organizer_id
  where t.id = p_group_id
    and public.is_trip_member(p_group_id, (select auth.uid()))

  union all

  select p.id, p.full_name, p.avatar_url, p.phone_verified, false, tm.joined_at
  from public.trip_members tm
  join public.profiles p on p.id = tm.member_id
  where tm.group_id = p_group_id
    and public.is_trip_member(p_group_id, (select auth.uid()))

  order by 5 desc, 6 asc;
$$;

-- The roster preview, same widening: a prospective joiner's narrow read now
-- describes the trip from trips, with the organizer's public fields.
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
    select p.id, p.full_name, coalesce(t.avatar_url, p.avatar_url) as avatar_url,
           p.photos, p.age, p.bio, t.travel_styles, t.destinations,
           p.phone_verified, true as organizer, t.created_at as since
    from public.trips t
    join public.profiles p on p.id = t.organizer_id
    where t.id = p_group_id

    union all

    select p.id, p.full_name, p.avatar_url, p.photos, p.age, p.bio,
           p.travel_styles, p.destinations, p.phone_verified, false, tm.joined_at
    from public.trip_members tm
    join public.profiles p on p.id = tm.member_id
    where tm.group_id = p_group_id
  )
  select v.id, v.full_name, v.avatar_url, coalesce(v.photos, '{}'), v.age, v.bio,
         v.travel_styles, v.destinations, v.phone_verified, v.organizer, v.since
  from visible v
  where not exists (
    select 1 from public.blocks b
    where (b.blocker_id = (select auth.uid()) and b.blocked_id = v.id)
       or (b.blocker_id = v.id and b.blocked_id = (select auth.uid()))
  )
  order by 10 desc, 11 asc;
$$;

grant execute on function public.trip_roster_preview(uuid) to authenticated;

-- Trips this traveler organizes or belongs to. The organizer branch reads
-- trips now, so a solo traveler who organizes sees their trips here too,
-- next to the ones they joined. Several of each is normal.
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
  is_organizer    boolean,
  organizer_id    uuid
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

    select t.id, t.created_at, true
    from public.trips t
    where t.organizer_id = (select auth.uid())
  )
  select
    t.id,
    coalesce(t.title, o.full_name),
    coalesce(t.avatar_url, o.avatar_url),
    t.destinations,
    t.start_date,
    t.end_date,
    (select count(*)::int + 1 from public.trip_members t2 where t2.group_id = t.id),
    mine.since,
    lm.content,
    lm.created_at,
    mine.organizer,
    t.organizer_id
  from mine
  join public.trips t on t.id = mine.gid
  join public.profiles o on o.id = t.organizer_id
  left join lateral (
    select m.content, m.created_at
    from public.messages m
    where m.group_id = t.id
    order by m.created_at desc
    limit 1
  ) lm on true
  order by coalesce(lm.created_at, mine.since) desc;
$$;

grant execute on function public.list_my_trips() to authenticated;

-- One trip, in full, for the trip screen. Hidden from anyone blocked with
-- the organizer, in either direction, as the roster preview is.
create or replace function public.get_trip(p_trip_id uuid)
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
  where t.id = p_trip_id
    and not exists (
      select 1 from public.blocks b
      where (b.blocker_id = (select auth.uid()) and b.blocked_id = t.organizer_id)
         or (b.blocker_id = t.organizer_id and b.blocked_id = (select auth.uid()))
    );
$$;

grant execute on function public.get_trip(uuid) to authenticated;

-- ---------------------------------------------------------------------------
-- Organizing.
-- ---------------------------------------------------------------------------
create or replace function public.create_trip(
  p_title           text,
  p_destinations    text[]  default '{}',
  p_travel_styles   text[]  default '{}',
  p_budget_range    text    default null,
  p_start_date      date    default null,
  p_end_date        date    default null,
  p_capacity        integer default null,
  p_vet_new_joiners boolean default false,
  p_avatar_url      text    default null
)
returns uuid
language plpgsql
security definer
set search_path = public
as $$
declare
  v_uid uuid := (select auth.uid());
  v_id  uuid;
begin
  if v_uid is null then
    raise exception 'Not authenticated';
  end if;
  if p_title is null or length(btrim(p_title)) = 0 then
    raise exception 'Give your trip a name';
  end if;
  if p_capacity is not null and p_capacity < 2 then
    raise exception 'A trip needs room for at least 2 travelers';
  end if;
  if p_start_date is not null and p_end_date is not null and p_end_date < p_start_date then
    raise exception 'The end date cannot be before the start date';
  end if;

  insert into public.trips (
    organizer_id, title, avatar_url, destinations, travel_styles,
    budget_range, start_date, end_date, capacity, vet_new_joiners
  )
  values (
    v_uid, btrim(p_title),
    coalesce(p_avatar_url, (select avatar_url from public.profiles where id = v_uid)),
    coalesce(p_destinations, '{}'), coalesce(p_travel_styles, '{}'),
    p_budget_range, p_start_date, p_end_date, p_capacity,
    coalesce(p_vet_new_joiners, false)
  )
  returning id into v_id;

  return v_id;
end;
$$;

grant execute on function public.create_trip(text, text[], text[], text, date, date, integer, boolean, text) to authenticated;

create or replace function public.update_trip(
  p_trip_id         uuid,
  p_title           text,
  p_destinations    text[]  default '{}',
  p_travel_styles   text[]  default '{}',
  p_budget_range    text    default null,
  p_start_date      date    default null,
  p_end_date        date    default null,
  p_capacity        integer default null,
  p_vet_new_joiners boolean default false,
  p_avatar_url      text    default null
)
returns void
language plpgsql
security definer
set search_path = public
as $$
declare
  v_uid uuid := (select auth.uid());
begin
  if not exists (
    select 1 from public.trips where id = p_trip_id and organizer_id = v_uid
  ) then
    raise exception 'Only the trip organizer can change this trip';
  end if;
  if p_title is null or length(btrim(p_title)) = 0 then
    raise exception 'Give your trip a name';
  end if;
  if p_capacity is not null and p_capacity < 2 then
    raise exception 'A trip needs room for at least 2 travelers';
  end if;
  if p_start_date is not null and p_end_date is not null and p_end_date < p_start_date then
    raise exception 'The end date cannot be before the start date';
  end if;

  update public.trips
  set title           = btrim(p_title),
      avatar_url      = p_avatar_url,
      destinations    = coalesce(p_destinations, '{}'),
      travel_styles   = coalesce(p_travel_styles, '{}'),
      budget_range    = p_budget_range,
      start_date      = p_start_date,
      end_date        = p_end_date,
      capacity        = p_capacity,
      vet_new_joiners = coalesce(p_vet_new_joiners, false)
  where id = p_trip_id;
end;
$$;

grant execute on function public.update_trip(uuid, text, text[], text[], text, date, date, integer, boolean, text) to authenticated;

-- ---------------------------------------------------------------------------
-- Joining a trip that is not a profile.
--
-- complete_trip_join does the two writes a solo-to-group like does, and is
-- deliberately not granted to anyone: it is the step the rules exist to
-- guard, so it runs only from the checked paths that call it.
-- ---------------------------------------------------------------------------
create or replace function public.complete_trip_join(p_trip_id uuid, p_user_id uuid)
returns uuid
language plpgsql
security definer
set search_path = public
as $$
declare
  v_organizer uuid;
  v_partner   uuid;
  v_user1     uuid;
  v_user2     uuid;
  v_match     uuid;
begin
  select organizer_id into v_organizer from public.trips where id = p_trip_id;

  if v_organizer is null then
    raise exception 'That trip no longer exists';
  end if;
  if v_organizer = p_user_id then
    return null;  -- the organizer is on their own trip by definition
  end if;

  if not exists (
    select 1 from public.trip_members
    where group_id = p_trip_id and member_id = p_user_id
  ) and not public.trip_has_seat(p_trip_id) then
    raise exception 'This trip is full';
  end if;

  insert into public.trip_members (group_id, member_id)
  values (p_trip_id, p_user_id)
  on conflict do nothing;

  -- The 1:1 thread: with the trip itself for a legacy group account (the
  -- pair the swipe flow would have made), with the organizer otherwise.
  v_partner := case
    when exists (select 1 from public.profiles
                 where id = p_trip_id and profile_type = 'GROUP')
      then p_trip_id
    else v_organizer
  end;

  v_user1 := least(p_user_id, v_partner);
  v_user2 := greatest(p_user_id, v_partner);

  insert into public.matches (user1_id, user2_id)
  values (v_user1, v_user2)
  on conflict (user1_id, user2_id) do nothing
  returning id into v_match;

  if v_match is null then
    select id into v_match from public.matches
    where user1_id = v_user1 and user2_id = v_user2;
  end if;

  return v_match;
end;
$$;

revoke all on function public.complete_trip_join(uuid, uuid) from public;

-- The rules a right swipe on a group card applies, for a trip with no card
-- in the swipe table. Returns JOINED, PENDING_VOTE, ALREADY_MEMBER or
-- NOT_JOINED (a trip that voted no, answered the way an unmatched swipe is:
-- without detail).
create or replace function public.request_or_join_trip(p_trip_id uuid, p_user_id uuid)
returns table (status text, match_id uuid)
language plpgsql
security definer
set search_path = public
as $$
declare
  v_organizer uuid;
  v_vet       boolean;
  v_invite    uuid;
  v_status    public.trip_invite_status;
begin
  select organizer_id, vet_new_joiners into v_organizer, v_vet
  from public.trips where id = p_trip_id;

  if v_organizer is null then
    raise exception 'That trip no longer exists';
  end if;
  if v_organizer = p_user_id then
    raise exception 'You organize this trip';
  end if;

  if exists (
    select 1 from public.trip_members
    where group_id = p_trip_id and member_id = p_user_id
  ) then
    return query select 'ALREADY_MEMBER'::text, null::uuid;
    return;
  end if;

  -- A block in either direction closes this road entirely.
  if exists (
    select 1 from public.blocks b
    where (b.blocker_id = p_user_id and b.blocked_id = v_organizer)
       or (b.blocker_id = v_organizer and b.blocked_id = p_user_id)
  ) then
    raise exception 'You cannot join this trip';
  end if;

  -- A trip that has said no stays said, silently, as on the swipe path.
  if exists (
    select 1 from public.trip_invites i
    where i.group_id = p_trip_id and i.solo_id = p_user_id and i.status = 'DECLINED'
  ) then
    return query select 'NOT_JOINED'::text, null::uuid;
    return;
  end if;

  if not public.trip_has_seat(p_trip_id) then
    raise exception 'This trip is full';
  end if;

  -- The trip already agreed to this traveler: consent is on file, so the
  -- join completes now regardless of the vetting switch.
  select i.status into v_status from public.trip_invites i
  where i.group_id = p_trip_id and i.solo_id = p_user_id and i.status = 'APPROVED';

  if v_status = 'APPROVED' then
    return query
      select 'JOINED'::text, public.complete_trip_join(p_trip_id, p_user_id);
    return;
  end if;

  if v_vet then
    insert into public.trip_invites (group_id, solo_id)
    values (p_trip_id, p_user_id)
    on conflict do nothing
    returning id into v_invite;

    if v_invite is not null then
      perform public.resolve_trip_invite(v_invite);
      select i.status into v_status from public.trip_invites i where i.id = v_invite;

      -- Nobody aboard to ask means the vote carried on the spot.
      if v_status = 'APPROVED' then
        return query
          select 'JOINED'::text, public.complete_trip_join(p_trip_id, p_user_id);
        return;
      end if;
    end if;

    return query select 'PENDING_VOTE'::text, null::uuid;
    return;
  end if;

  return query
    select 'JOINED'::text, public.complete_trip_join(p_trip_id, p_user_id);
end;
$$;

revoke all on function public.request_or_join_trip(uuid, uuid) from public;

create or replace function public.join_trip(p_trip_id uuid)
returns table (status text, match_id uuid)
language plpgsql
security definer
set search_path = public
as $$
declare
  v_uid uuid := (select auth.uid());
begin
  if v_uid is null then
    raise exception 'Not authenticated';
  end if;

  -- A legacy group account is joined the way it always was: by swiping.
  if exists (
    select 1 from public.profiles where id = p_trip_id and profile_type = 'GROUP'
  ) then
    raise exception 'This trip is joined by swiping right on its card';
  end if;

  return query select * from public.request_or_join_trip(p_trip_id, v_uid);
end;
$$;

grant execute on function public.join_trip(uuid) to authenticated;

create or replace function public.pass_trip(p_trip_id uuid)
returns void
language plpgsql
security definer
set search_path = public
as $$
declare
  v_uid uuid := (select auth.uid());
begin
  if v_uid is null then
    raise exception 'Not authenticated';
  end if;

  insert into public.trip_passes (trip_id, user_id)
  values (p_trip_id, v_uid)
  on conflict do nothing;
end;
$$;

grant execute on function public.pass_trip(uuid) to authenticated;

-- ---------------------------------------------------------------------------
-- Trip discovery.
--
-- One list for both kinds of trip, ranked the way 23 ranks the traveler
-- deck: availability first (a date clash is fatal), then shared destinations,
-- then budget, then recency. Nothing is hidden by fit. A trip leaves the
-- list when it is full, when the viewer runs it or is already aboard, when
-- the viewer passed it, when the viewer's own request is already in front of
-- its travelers, when it has voted the viewer down, or when either side has
-- blocked the other.
-- ---------------------------------------------------------------------------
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
    select destinations, budget_range, available_from, available_to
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

grant execute on function public.discover_trips(integer, integer, text, date, date, text[]) to authenticated;

grant execute on function public.is_trip_member(uuid, uuid) to authenticated;
grant execute on function public.list_trip_members(uuid) to authenticated;
grant execute on function public.get_trip(uuid) to authenticated;

-- ---------------------------------------------------------------------------
-- The invite machinery from 20 to 24, taught about trips that are not
-- profiles. Three of its functions read the trip as a profile, which for a
-- new trip is either the wrong answer or no answer at all:
--
--   * resolve_trip_invite finished an approval by writing the group's LIKE
--     swipe and re-firing the traveler's. A new trip has no profile to
--     swipe with, and its traveler never swiped, so an approval there
--     completes the join directly, through complete_trip_join.
--   * The settled notification was addressed to the group id, which is a
--     profiles foreign key: for a new trip that insert would fail outright.
--     It goes to the organizer now, which is who it always meant.
--   * Titles and avatars for a vote, a notification or a join request come
--     from trips, falling back to the organizer's profile.
-- ---------------------------------------------------------------------------
create or replace function public.resolve_trip_invite(p_invite_id uuid)
returns void
language plpgsql
security definer
set search_path = public
as $$
declare
  v_group     uuid;
  v_solo      uuid;
  v_status    public.trip_invite_status;
  v_expires   timestamptz;
  v_required  integer;
  v_approvals integer;
  v_declines  integer;
  v_legacy    boolean;
begin
  select group_id, solo_id, status, expires_at
    into v_group, v_solo, v_status, v_expires
  from public.trip_invites where id = p_invite_id;

  if v_status is distinct from 'PENDING' then
    return;
  end if;

  if v_expires <= now() then
    update public.trip_invites set status = 'EXPIRED', resolved_at = now()
    where id = p_invite_id;
    return;
  end if;

  select count(*) into v_required
  from public.trip_members where group_id = v_group;

  select count(*) filter (where v.approve),
         count(*) filter (where not v.approve)
    into v_approvals, v_declines
  from public.trip_invite_votes v
  join public.trip_members tm
    on tm.member_id = v.voter_id and tm.group_id = v_group
  where v.invite_id = p_invite_id;

  if v_declines > 0 then
    update public.trip_invites set status = 'DECLINED', resolved_at = now()
    where id = p_invite_id;
    return;
  end if;

  if v_approvals >= v_required then
    update public.trip_invites set status = 'APPROVED', resolved_at = now()
    where id = p_invite_id;

    v_legacy := exists (
      select 1 from public.profiles
      where id = v_group and profile_type = 'GROUP'
    );

    if v_legacy then
      -- The original finish: the group's like lands, and the traveler's own
      -- like is re-fired so the swipe trigger completes the join.
      insert into public.swipes (swiper_id, target_id, direction)
      values (v_group, v_solo, 'LIKE')
      on conflict (swiper_id, target_id) do nothing;

      update public.swipes
      set created_at = created_at
      where swiper_id = v_solo and target_id = v_group and direction = 'LIKE';
    else
      -- No profile to swipe with: the approval IS the join.
      perform public.complete_trip_join(v_group, v_solo);
    end if;
  end if;
end;
$$;

revoke all on function public.resolve_trip_invite(uuid) from public;

-- The group-message notification (10) addressed the organizer as the group
-- id itself, which is a profiles foreign key, and read the title from the
-- group profile. Both now come from the trip.
create or replace function public.queue_message_notification()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
declare
  v_sender_name text;
  v_trip_title  text;
  v_organizer   uuid;
begin
  select coalesce(full_name, 'Someone') into v_sender_name
  from public.profiles where id = new.sender_id;

  if new.group_id is not null then
    select coalesce(t.title, o.full_name, 'your trip'), t.organizer_id
      into v_trip_title, v_organizer
    from public.trips t
    join public.profiles o on o.id = t.organizer_id
    where t.id = new.group_id;

    insert into public.notification_queue (recipient_id, kind, title, body, data)
    select
      member_id,
      'TRIP_MESSAGE'::public.notification_kind,
      v_trip_title,
      v_sender_name || ': ' || left(new.content, 120),
      jsonb_build_object('screen', 'Trip', 'groupId', new.group_id)
    from public.trip_members
    where group_id = new.group_id and member_id <> new.sender_id

    union all

    -- The organizer is a member of their own trip without a roster row.
    select
      v_organizer,
      'TRIP_MESSAGE'::public.notification_kind,
      v_trip_title,
      v_sender_name || ': ' || left(new.content, 120),
      jsonb_build_object('screen', 'Trip', 'groupId', new.group_id)
    where v_organizer is not null and v_organizer <> new.sender_id;

    return new;
  end if;

  insert into public.notification_queue (recipient_id, kind, title, body, data)
  select
    case when m.user1_id = new.sender_id then m.user2_id else m.user1_id end,
    'MESSAGE',
    v_sender_name,
    left(new.content, 120),
    jsonb_build_object('screen', 'Chat', 'matchId', new.match_id)
  from public.matches m
  where m.id = new.match_id;

  return new;
end;
$$;

create or replace function public.notify_trip_invite()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
declare
  v_trip text;
  v_solo text;
begin
  if new.status is distinct from 'PENDING' then
    return new;
  end if;

  select coalesce(t.title, o.full_name, 'your trip') into v_trip
  from public.trips t
  join public.profiles o on o.id = t.organizer_id
  where t.id = new.group_id;
  select coalesce(full_name, 'Someone') into v_solo
  from public.profiles where id = new.solo_id;

  insert into public.notification_queue (recipient_id, kind, title, body, data)
  select
    tm.member_id,
    'TRIP_INVITE'::public.notification_kind,
    v_trip,
    v_solo || ' wants to join. Nobody is added until everyone aboard agrees.',
    jsonb_build_object('screen', 'TripVotes', 'inviteId', new.id)
  from public.trip_members tm
  where tm.group_id = new.group_id
    and tm.member_id <> new.solo_id
    and not exists (
      select 1 from public.blocks b
      where (b.blocker_id = tm.member_id and b.blocked_id = new.solo_id)
         or (b.blocker_id = new.solo_id and b.blocked_id = tm.member_id)
    );

  return new;
end;
$$;

create or replace function public.notify_trip_invite_settled()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
declare
  v_trip      text;
  v_solo      text;
  v_organizer uuid;
begin
  if old.status <> 'PENDING' or new.status = 'PENDING' then
    return new;
  end if;
  if new.status = 'CANCELLED' then
    return new;
  end if;

  select coalesce(t.title, o.full_name, 'your trip'), t.organizer_id
    into v_trip, v_organizer
  from public.trips t
  join public.profiles o on o.id = t.organizer_id
  where t.id = new.group_id;
  select coalesce(full_name, 'A traveler') into v_solo
  from public.profiles where id = new.solo_id;

  if v_organizer is not null then
    insert into public.notification_queue (recipient_id, kind, title, body, data)
    values (
      v_organizer,
      'TRIP_INVITE_SETTLED'::public.notification_kind,
      v_trip,
      case new.status
        when 'APPROVED' then 'Everyone agreed on ' || v_solo || '. They can join now.'
        when 'DECLINED' then 'Your travelers turned down ' || v_solo || '.'
        else 'The vote on ' || v_solo || ' closed before everyone answered.'
      end,
      jsonb_build_object('screen', 'TripVotes', 'inviteId', new.id)
    );
  end if;

  return new;
end;
$$;

drop function if exists public.my_join_requests();
create function public.my_join_requests()
returns table (
  invite_id  uuid,
  group_id   uuid,
  trip_title text,
  avatar_url text,
  created_at timestamptz,
  expires_at timestamptz
)
language sql
stable
security definer
set search_path = public
as $$
  select i.id, i.group_id,
         coalesce(t.title, o.full_name),
         coalesce(t.avatar_url, o.avatar_url),
         i.created_at, i.expires_at
  from public.trip_invites i
  join public.trips t on t.id = i.group_id
  join public.profiles o on o.id = t.organizer_id
  where i.solo_id = (select auth.uid())
    and i.status = 'PENDING'
    and i.expires_at > now()
    -- Only ones they raised themselves: by swiping on a legacy trip, or by
    -- asking to join a trip that is not a profile. An organizer's proposal
    -- about them stays private either way.
    and (
      exists (
        select 1 from public.swipes s
        where s.swiper_id = i.solo_id and s.target_id = i.group_id and s.direction = 'LIKE'
      )
      or not exists (
        select 1 from public.profiles g
        where g.id = i.group_id and g.profile_type = 'GROUP'
      )
    )
  order by i.created_at desc;
$$;

grant execute on function public.my_join_requests() to authenticated;

drop function if exists public.list_trip_invites();
create function public.list_trip_invites()
returns table (
  invite_id      uuid,
  group_id       uuid,
  trip_title     text,
  solo_id        uuid,
  full_name      text,
  avatar_url     text,
  photos         text[],
  age            integer,
  bio            text,
  travel_styles  text[],
  destinations   text[],
  phone_verified boolean,
  approvals      integer,
  required       integer,
  my_vote        boolean,
  created_at     timestamptz,
  expires_at     timestamptz
)
language sql
stable
security definer
set search_path = public
as $$
  select
    i.id, i.group_id, coalesce(t.title, o.full_name), p.id, p.full_name, p.avatar_url,
    coalesce(p.photos, '{}'), p.age, p.bio, p.travel_styles, p.destinations,
    p.phone_verified,
    (select count(*)::integer
       from public.trip_invite_votes v
       join public.trip_members tm
         on tm.member_id = v.voter_id and tm.group_id = i.group_id
      where v.invite_id = i.id and v.approve),
    (select count(*)::integer from public.trip_members tm where tm.group_id = i.group_id),
    (select v.approve from public.trip_invite_votes v
      where v.invite_id = i.id and v.voter_id = (select auth.uid())),
    i.created_at,
    i.expires_at
  from public.trip_invites i
  join public.trips t on t.id = i.group_id
  join public.profiles o on o.id = t.organizer_id
  join public.profiles p on p.id = i.solo_id
  where i.status = 'PENDING'
    and i.expires_at > now()
    and public.is_trip_member(i.group_id, (select auth.uid()))
    and not exists (
      select 1 from public.blocks b
      where (b.blocker_id = (select auth.uid()) and b.blocked_id = p.id)
         or (b.blocker_id = p.id and b.blocked_id = (select auth.uid()))
    )
  order by i.created_at asc;
$$;

grant execute on function public.list_trip_invites() to authenticated;
