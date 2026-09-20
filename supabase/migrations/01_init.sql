-- ============================================================================
-- RoamMate — initial schema
-- Profiles, swipes, matches, messages + RLS + the match-making trigger.
-- ============================================================================

create extension if not exists "pgcrypto";

-- ---------------------------------------------------------------------------
-- Enums
-- ---------------------------------------------------------------------------
do $$
begin
  if not exists (select 1 from pg_type where typname = 'profile_type') then
    create type public.profile_type as enum ('SOLO', 'GROUP');
  end if;
  if not exists (select 1 from pg_type where typname = 'swipe_direction') then
    create type public.swipe_direction as enum ('LIKE', 'PASS');
  end if;
end
$$;

-- ---------------------------------------------------------------------------
-- profiles
-- ---------------------------------------------------------------------------
create table if not exists public.profiles (
  id            uuid primary key references auth.users (id) on delete cascade,
  full_name     text,
  avatar_url    text,
  bio           text,
  age           integer check (age is null or age between 18 and 120),
  profile_type  public.profile_type not null default 'SOLO',
  group_size    integer check (group_size is null or group_size > 0),
  travel_styles text[] not null default '{}',
  destinations  text[] not null default '{}',
  budget_range  text,
  is_onboarded  boolean not null default false,
  created_at    timestamptz not null default now(),
  updated_at    timestamptz not null default now(),

  -- Trip detail shown on GROUP cards in the swipe deck.
  trip_title       text,
  trip_start_date  date,
  trip_end_date    date,
  spots_available  integer check (spots_available is null or spots_available >= 0),
  member_avatars   text[] not null default '{}',

  -- A GROUP profile must declare how many people are travelling.
  constraint profiles_group_size_required
    check (profile_type <> 'GROUP' or group_size is not null or is_onboarded = false),
  constraint profiles_trip_dates_ordered
    check (trip_start_date is null or trip_end_date is null or trip_end_date >= trip_start_date)
);

create index if not exists profiles_profile_type_idx on public.profiles (profile_type);
create index if not exists profiles_onboarded_idx    on public.profiles (is_onboarded);
create index if not exists profiles_created_at_idx   on public.profiles (created_at desc);
create index if not exists profiles_destinations_idx on public.profiles using gin (destinations);
create index if not exists profiles_styles_idx       on public.profiles using gin (travel_styles);

-- ---------------------------------------------------------------------------
-- swipes
-- ---------------------------------------------------------------------------
create table if not exists public.swipes (
  id         bigint generated always as identity primary key,
  swiper_id  uuid not null references public.profiles (id) on delete cascade,
  target_id  uuid not null references public.profiles (id) on delete cascade,
  direction  public.swipe_direction not null,
  created_at timestamptz not null default now(),
  constraint swipes_unique_pair unique (swiper_id, target_id),
  constraint swipes_no_self check (swiper_id <> target_id)
);

create index if not exists swipes_swiper_idx on public.swipes (swiper_id, created_at desc);
create index if not exists swipes_target_idx on public.swipes (target_id, direction);

-- ---------------------------------------------------------------------------
-- matches
-- Pairs are stored normalised (user1_id < user2_id) so a pair can only match
-- once regardless of who swiped first.
-- ---------------------------------------------------------------------------
create table if not exists public.matches (
  id         uuid primary key default gen_random_uuid(),
  user1_id   uuid not null references public.profiles (id) on delete cascade,
  user2_id   uuid not null references public.profiles (id) on delete cascade,
  created_at timestamptz not null default now(),
  constraint matches_ordered check (user1_id < user2_id),
  constraint matches_unique_pair unique (user1_id, user2_id)
);

create index if not exists matches_user1_idx on public.matches (user1_id, created_at desc);
create index if not exists matches_user2_idx on public.matches (user2_id, created_at desc);

-- ---------------------------------------------------------------------------
-- messages
-- ---------------------------------------------------------------------------
create table if not exists public.messages (
  id         uuid primary key default gen_random_uuid(),
  match_id   uuid not null references public.matches (id) on delete cascade,
  sender_id  uuid not null references public.profiles (id) on delete cascade,
  content    text not null check (char_length(btrim(content)) between 1 and 2000),
  created_at timestamptz not null default now()
);

create index if not exists messages_match_idx on public.messages (match_id, created_at asc);

-- ---------------------------------------------------------------------------
-- Helpers
-- ---------------------------------------------------------------------------

-- Keeps updated_at honest.
create or replace function public.touch_updated_at()
returns trigger
language plpgsql
as $$
begin
  new.updated_at := now();
  return new;
end;
$$;

drop trigger if exists profiles_touch_updated_at on public.profiles;
create trigger profiles_touch_updated_at
  before update on public.profiles
  for each row execute function public.touch_updated_at();

-- Creates an empty profile row the moment a user signs up, so the app always
-- has a row to read and onboarding just fills it in.
create or replace function public.handle_new_user()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
begin
  insert into public.profiles (id, full_name, avatar_url)
  values (
    new.id,
    coalesce(new.raw_user_meta_data ->> 'full_name', new.raw_user_meta_data ->> 'name'),
    coalesce(new.raw_user_meta_data ->> 'avatar_url', new.raw_user_meta_data ->> 'picture')
  )
  on conflict (id) do nothing;
  return new;
end;
$$;

drop trigger if exists on_auth_user_created on auth.users;
create trigger on_auth_user_created
  after insert on auth.users
  for each row execute function public.handle_new_user();

-- Used by RLS on messages without re-triggering RLS on matches.
create or replace function public.is_match_participant(p_match_id uuid, p_user_id uuid)
returns boolean
language sql
stable
security definer
set search_path = public
as $$
  select exists (
    select 1
    from public.matches m
    where m.id = p_match_id
      and (m.user1_id = p_user_id or m.user2_id = p_user_id)
  );
$$;

-- ---------------------------------------------------------------------------
-- Match-making trigger
--
--   SOLO -> GROUP : a right swipe is a request to join, and RoamMate treats it
--                   as an instant match so the traveller can talk to the crew.
--   SOLO -> SOLO  : a match is created only when the like is reciprocated.
--   GROUP -> *    : rejected. Groups never swipe; solos initiate.
-- ---------------------------------------------------------------------------
create or replace function public.handle_swipe()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
declare
  v_swiper_type public.profile_type;
  v_target_type public.profile_type;
  v_reciprocal  boolean;
  v_user1       uuid;
  v_user2       uuid;
begin
  select profile_type into v_swiper_type from public.profiles where id = new.swiper_id;
  select profile_type into v_target_type from public.profiles where id = new.target_id;

  if v_swiper_type is null or v_target_type is null then
    raise exception 'Both swiper and target must have a profile';
  end if;

  if v_swiper_type = 'GROUP' then
    raise exception 'Group profiles cannot swipe; solo travellers initiate matches';
  end if;

  if new.direction <> 'LIKE' then
    return new;
  end if;

  if v_target_type = 'SOLO' then
    select exists (
      select 1
      from public.swipes s
      where s.swiper_id = new.target_id
        and s.target_id = new.swiper_id
        and s.direction = 'LIKE'
    ) into v_reciprocal;

    if not v_reciprocal then
      return new;
    end if;
  end if;

  v_user1 := least(new.swiper_id, new.target_id);
  v_user2 := greatest(new.swiper_id, new.target_id);

  insert into public.matches (user1_id, user2_id)
  values (v_user1, v_user2)
  on conflict (user1_id, user2_id) do nothing;

  return new;
end;
$$;

drop trigger if exists on_swipe_created on public.swipes;
create trigger on_swipe_created
  after insert on public.swipes
  for each row execute function public.handle_swipe();

-- ---------------------------------------------------------------------------
-- Row Level Security
-- ---------------------------------------------------------------------------
alter table public.profiles enable row level security;
alter table public.swipes   enable row level security;
alter table public.matches  enable row level security;
alter table public.messages enable row level security;

-- profiles ------------------------------------------------------------------
drop policy if exists "profiles are readable by signed-in users" on public.profiles;
create policy "profiles are readable by signed-in users"
  on public.profiles for select
  to authenticated
  using (true);

drop policy if exists "users insert their own profile" on public.profiles;
create policy "users insert their own profile"
  on public.profiles for insert
  to authenticated
  with check (id = (select auth.uid()));

drop policy if exists "users update their own profile" on public.profiles;
create policy "users update their own profile"
  on public.profiles for update
  to authenticated
  using (id = (select auth.uid()))
  with check (id = (select auth.uid()));

drop policy if exists "users delete their own profile" on public.profiles;
create policy "users delete their own profile"
  on public.profiles for delete
  to authenticated
  using (id = (select auth.uid()));

-- swipes --------------------------------------------------------------------
drop policy if exists "users read their own swipes" on public.swipes;
create policy "users read their own swipes"
  on public.swipes for select
  to authenticated
  using (swiper_id = (select auth.uid()));

drop policy if exists "users record their own swipes" on public.swipes;
create policy "users record their own swipes"
  on public.swipes for insert
  to authenticated
  with check (swiper_id = (select auth.uid()));

-- matches -------------------------------------------------------------------
-- Rows are written by the swipe trigger (security definer) only.
drop policy if exists "participants read their matches" on public.matches;
create policy "participants read their matches"
  on public.matches for select
  to authenticated
  using (user1_id = (select auth.uid()) or user2_id = (select auth.uid()));

drop policy if exists "participants unmatch" on public.matches;
create policy "participants unmatch"
  on public.matches for delete
  to authenticated
  using (user1_id = (select auth.uid()) or user2_id = (select auth.uid()));

-- messages ------------------------------------------------------------------
drop policy if exists "participants read match messages" on public.messages;
create policy "participants read match messages"
  on public.messages for select
  to authenticated
  using (public.is_match_participant(match_id, (select auth.uid())));

drop policy if exists "participants send match messages" on public.messages;
create policy "participants send match messages"
  on public.messages for insert
  to authenticated
  with check (
    sender_id = (select auth.uid())
    and public.is_match_participant(match_id, (select auth.uid()))
  );

drop policy if exists "senders delete their own messages" on public.messages;
create policy "senders delete their own messages"
  on public.messages for delete
  to authenticated
  using (sender_id = (select auth.uid()));

-- ---------------------------------------------------------------------------
-- Realtime
-- ---------------------------------------------------------------------------
do $$
begin
  if exists (select 1 from pg_publication where pubname = 'supabase_realtime') then
    begin
      alter publication supabase_realtime add table public.messages;
    exception when duplicate_object then null;
    end;
    begin
      alter publication supabase_realtime add table public.matches;
    exception when duplicate_object then null;
    end;
  end if;
end
$$;

-- ---------------------------------------------------------------------------
-- Storage: avatars bucket
-- Object paths are "<user-id>/<filename>", which is what the policies key off.
-- ---------------------------------------------------------------------------
insert into storage.buckets (id, name, public)
values ('avatars', 'avatars', true)
on conflict (id) do nothing;

drop policy if exists "avatars are publicly readable" on storage.objects;
create policy "avatars are publicly readable"
  on storage.objects for select
  using (bucket_id = 'avatars');

drop policy if exists "users upload their own avatar" on storage.objects;
create policy "users upload their own avatar"
  on storage.objects for insert
  to authenticated
  with check (
    bucket_id = 'avatars'
    and (storage.foldername(name))[1] = (select auth.uid())::text
  );

drop policy if exists "users update their own avatar" on storage.objects;
create policy "users update their own avatar"
  on storage.objects for update
  to authenticated
  using (
    bucket_id = 'avatars'
    and (storage.foldername(name))[1] = (select auth.uid())::text
  );

drop policy if exists "users delete their own avatar" on storage.objects;
create policy "users delete their own avatar"
  on storage.objects for delete
  to authenticated
  using (
    bucket_id = 'avatars'
    and (storage.foldername(name))[1] = (select auth.uid())::text
  );

-- ---------------------------------------------------------------------------
-- Grants
-- Supabase applies these by default for new tables in `public`; stating them
-- explicitly keeps the schema working on a plain Postgres instance too.
-- Rows in `matches` are written only by the swipe trigger, so `authenticated`
-- gets no INSERT there.
-- ---------------------------------------------------------------------------
grant usage on schema public to anon, authenticated;
grant select, insert, update, delete on public.profiles to authenticated;
grant select, insert on public.swipes to authenticated;
grant select, delete on public.matches to authenticated;
grant select, insert, delete on public.messages to authenticated;
