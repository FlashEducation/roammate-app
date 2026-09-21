-- ============================================================================
-- RoamSquad — a trip stops being an account.
--
-- A trip was a profile row, and a profile was one-to-one with a login. So the
-- only way to run a trip was to BE one: you stopped existing as a traveller,
-- and a second trip meant a second account. Which made the thing organizers
-- actually need — start a trip, invite the people you are travelling with,
-- keep your own profile — impossible to build.
--
-- The obvious fix is to move trips into their own table, but that repoints
-- every table that references them (matches, swipes, trip_members, messages,
-- expenses, invites, polls) and rewrites matching and discovery with it.
--
-- There is a much smaller cut. "Which account runs this trip" was never really
-- spread across the schema; it lived in one assumption — the trip's id IS the
-- organizer's user id — written out in a handful of predicates. So trips stay
-- in `profiles`, every table that points at them keeps working untouched, and
-- only that assumption changes: a trip now names its organizer.
--
--   before   trip.id = the organizer's auth user
--   after    trip.organizer_id -> the organizer's profile
--
-- Now one traveller can run several trips and still be a person, and the rows
-- that made a trip work yesterday still work today.
-- ============================================================================

-- A trip has no login, so its id can no longer be required to be one.
alter table public.profiles drop constraint if exists profiles_id_fkey;

alter table public.profiles
  add column if not exists organizer_id uuid references public.profiles (id) on delete cascade;

create index if not exists profiles_organizer_idx
  on public.profiles (organizer_id) where organizer_id is not null;

-- Existing trips were their own organizer, by construction.
update public.profiles
   set organizer_id = id
 where profile_type = 'GROUP' and organizer_id is null;

-- An account that IS a trip keeps working: it simply organizes itself. That
-- covers every trip made before this migration, and anything that turns a
-- profile into a trip the old way, without asking callers to know about the
-- new column.
create or replace function public.default_trip_organizer()
returns trigger
language plpgsql
as $$
begin
  if new.profile_type = 'GROUP' and new.organizer_id is null then
    new.organizer_id := new.id;
  elsif new.profile_type <> 'GROUP' then
    new.organizer_id := null;
  end if;
  return new;
end;
$$;

drop trigger if exists profiles_default_trip_organizer on public.profiles;
create trigger profiles_default_trip_organizer
  before insert or update of profile_type, organizer_id on public.profiles
  for each row execute function public.default_trip_organizer();

alter table public.profiles drop constraint if exists profiles_organizer_shape;
alter table public.profiles
  add constraint profiles_organizer_shape
  check (
    (profile_type = 'GROUP' and organizer_id is not null)
    or (profile_type <> 'GROUP' and organizer_id is null)
  );

comment on column public.profiles.organizer_id is
  'GROUP rows only: the traveller who runs this trip. A trip has no login of its own.';

-- ---------------------------------------------------------------------------
-- The one question everything else asks.
-- ---------------------------------------------------------------------------
create or replace function public.acts_for_trip(p_group_id uuid, p_user_id uuid default null)
returns boolean
language sql
stable
security definer
set search_path = public
as $$
  select exists (
    select 1 from public.profiles t
    where t.id = p_group_id
      and t.profile_type = 'GROUP'
      and t.organizer_id = coalesce(p_user_id, (select auth.uid()))
  );
$$;

grant execute on function public.acts_for_trip(uuid, uuid) to authenticated;

-- Membership and authority now route through the organizer, not the id.
create or replace function public.is_trip_member(p_group_id uuid, p_user_id uuid)
returns boolean
language sql
stable
security definer
set search_path = public
as $$
  select
    public.acts_for_trip(p_group_id, p_user_id)
    or exists (
      select 1 from public.trip_members tm
      where tm.group_id = p_group_id and tm.member_id = p_user_id
    );
$$;

create or replace function public.is_trip_navigator(p_group_id uuid, p_user_id uuid)
returns boolean
language sql
stable
security definer
set search_path = public
as $$
  select
    public.acts_for_trip(p_group_id, p_user_id)
    or exists (
      select 1 from public.trip_members tm
      where tm.group_id = p_group_id
        and tm.member_id = p_user_id
        and tm.role = 'NAVIGATOR'
    );
$$;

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
  if not public.acts_for_trip(p_group_id) then
    raise exception 'Only the trip can appoint Navigators';
  end if;

  if public.acts_for_trip(p_member_id) or p_member_id = p_group_id then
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

-- ---------------------------------------------------------------------------
-- Policies. Each one asked "is this row me?"; now it asks "is this me, or a
-- trip I run?".
-- ---------------------------------------------------------------------------
drop policy if exists "users insert their own profile" on public.profiles;
create policy "users insert their own profile"
  on public.profiles for insert
  to authenticated
  with check (
    id = (select auth.uid())
    or (profile_type = 'GROUP' and organizer_id = (select auth.uid()))
  );

drop policy if exists "users update their own profile" on public.profiles;
create policy "users update their own profile"
  on public.profiles for update
  to authenticated
  using (id = (select auth.uid()) or organizer_id = (select auth.uid()))
  with check (id = (select auth.uid()) or organizer_id = (select auth.uid()));

drop policy if exists "users delete their own profile" on public.profiles;
create policy "users delete their own profile"
  on public.profiles for delete
  to authenticated
  using (id = (select auth.uid()) or organizer_id = (select auth.uid()));

-- A trip swipes through the person running it.
drop policy if exists "users record their own swipes" on public.swipes;
create policy "users record their own swipes"
  on public.swipes for insert
  to authenticated
  with check (swiper_id = (select auth.uid()) or public.acts_for_trip(swiper_id));

drop policy if exists "users read their own swipes" on public.swipes;
create policy "users read their own swipes"
  on public.swipes for select
  to authenticated
  using (swiper_id = (select auth.uid()) or public.acts_for_trip(swiper_id));

-- So does a trip's half of a match, and its group chat.
drop policy if exists "participants read their matches" on public.matches;
create policy "participants read their matches"
  on public.matches for select
  to authenticated
  using (
    user1_id = (select auth.uid()) or user2_id = (select auth.uid())
    or public.acts_for_trip(user1_id) or public.acts_for_trip(user2_id)
  );

drop policy if exists "participants unmatch" on public.matches;
create policy "participants unmatch"
  on public.matches for delete
  to authenticated
  using (
    user1_id = (select auth.uid()) or user2_id = (select auth.uid())
    or public.acts_for_trip(user1_id) or public.acts_for_trip(user2_id)
  );

drop policy if exists "organizers remove members" on public.trip_members;
create policy "organizers remove members"
  on public.trip_members for delete
  to authenticated
  using (public.acts_for_trip(group_id));

drop policy if exists "the trip and its travelers read invites" on public.trip_invites;
create policy "the trip and its travelers read invites"
  on public.trip_invites for select
  to authenticated
  using (public.is_trip_member(group_id, (select auth.uid())));

drop policy if exists "voters read the votes on their trip" on public.trip_invite_votes;
create policy "voters read the votes on their trip"
  on public.trip_invite_votes for select
  to authenticated
  using (
    exists (
      select 1 from public.trip_invites i
      where i.id = invite_id
        and public.is_trip_member(i.group_id, (select auth.uid()))
    )
  );

-- ---------------------------------------------------------------------------
-- Starting a trip, at last.
-- ---------------------------------------------------------------------------
create or replace function public.create_trip(
  p_title        text,
  p_destinations text[] default '{}',
  p_capacity     integer default null,
  p_start_date   date default null,
  p_end_date     date default null,
  p_approvals    integer default 1
)
returns uuid
language plpgsql
security definer
set search_path = public
as $$
declare
  v_me   uuid := (select auth.uid());
  v_trip uuid := gen_random_uuid();
begin
  if v_me is null then
    raise exception 'Not authenticated';
  end if;

  if btrim(coalesce(p_title, '')) = '' then
    raise exception 'A trip needs a name';
  end if;

  -- Only a real, onboarded traveller runs a trip; a trip cannot run a trip.
  if not exists (
    select 1 from public.profiles
    where id = v_me and profile_type = 'SOLO' and is_onboarded
  ) then
    raise exception 'Finish your own profile before starting a trip';
  end if;

  insert into public.profiles (
    id, organizer_id, profile_type, is_onboarded,
    full_name, trip_title, destinations, trip_capacity,
    trip_start_date, trip_end_date, approvals_required
  )
  values (
    v_trip, v_me, 'GROUP', true,
    btrim(p_title), btrim(p_title), coalesce(p_destinations, '{}'),
    p_capacity, p_start_date, p_end_date,
    greatest(1, least(coalesce(p_approvals, 1), 50))
  );

  return v_trip;
end;
$$;

grant execute on function public.create_trip(text, text[], integer, date, date, integer) to authenticated;

-- Trips this traveller runs, which is now a list rather than a single account.
create or replace function public.trips_i_organize()
returns setof public.profiles
language sql
stable
security definer
set search_path = public
as $$
  select * from public.profiles
  where profile_type = 'GROUP'
    and organizer_id = (select auth.uid())
  order by coalesce(trip_start_date, created_at::date) asc;
$$;

grant execute on function public.trips_i_organize() to authenticated;
