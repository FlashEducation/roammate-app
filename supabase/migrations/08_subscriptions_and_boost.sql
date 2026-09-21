-- ============================================================================
-- RoamSquad — the paid tier.
--
-- Entitlement is decided server-side and enforced in the database. A client
-- that decides for itself whether it is subscribed is a client that can be
-- told to say yes, and the limits below are the product.
--
-- What is deliberately NOT gated: blocking, reporting, verification and
-- account deletion. Charging for safety is both wrong and a rejection at
-- review. Only convenience is gated.
-- ============================================================================

do $$
begin
  if not exists (select 1 from pg_type where typname = 'subscription_tier') then
    create type public.subscription_tier as enum ('FREE', 'PLUS');
  end if;
end
$$;

create table if not exists public.subscriptions (
  profile_id  uuid primary key references public.profiles (id) on delete cascade,
  tier        public.subscription_tier not null default 'FREE',
  -- Null for FREE; set to the store's expiry for PLUS.
  expires_at  timestamptz,
  -- The store's own identifiers, so a receipt can be reconciled later.
  store       text check (store is null or store in ('APPLE', 'GOOGLE')),
  store_txn   text,
  updated_at  timestamptz not null default now()
);

alter table public.subscriptions enable row level security;

-- Readable by the owner; written only by the service role, because the only
-- trustworthy source is a verified store receipt, never the app.
drop policy if exists "owners read their subscription" on public.subscriptions;
create policy "owners read their subscription"
  on public.subscriptions for select
  to authenticated
  using (profile_id = (select auth.uid()));

-- ---------------------------------------------------------------------------
-- Is this traveler on the paid tier right now?
-- ---------------------------------------------------------------------------
create or replace function public.is_plus(p_user_id uuid default null)
returns boolean
language sql
stable
security definer
set search_path = public
as $$
  select exists (
    select 1
    from public.subscriptions s
    where s.profile_id = coalesce(p_user_id, (select auth.uid()))
      and s.tier = 'PLUS'
      and (s.expires_at is null or s.expires_at > now())
  );
$$;

-- ---------------------------------------------------------------------------
-- The free daily like limit.
--
-- Passes are never limited: a limit on passing would just teach people to
-- like indiscriminately, which ruins the deck for everyone.
-- ---------------------------------------------------------------------------
create or replace function public.likes_used_today(p_user_id uuid default null)
returns integer
language sql
stable
security definer
set search_path = public
as $$
  select count(*)::int
  from public.swipes s
  where s.swiper_id = coalesce(p_user_id, (select auth.uid()))
    and s.direction = 'LIKE'
    and s.created_at >= date_trunc('day', now());
$$;

create or replace function public.daily_like_allowance()
returns integer
language sql
immutable
as $$ select 15; $$;

create or replace function public.enforce_like_limit()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
begin
  if new.direction <> 'LIKE' then
    return new;
  end if;

  if public.is_plus(new.swiper_id) then
    return new;
  end if;

  if public.likes_used_today(new.swiper_id) >= public.daily_like_allowance() then
    raise exception 'DAILY_LIKE_LIMIT'
      using hint = 'Upgrade to RoamSquad+ for unlimited likes';
  end if;

  return new;
end;
$$;

-- Runs before the match trigger, so a rejected like never creates a match.
drop trigger if exists on_swipe_check_limit on public.swipes;
create trigger on_swipe_check_limit
  before insert on public.swipes
  for each row execute function public.enforce_like_limit();

-- ---------------------------------------------------------------------------
-- Who liked you — a paid answer to a question the free tier only hints at.
-- ---------------------------------------------------------------------------
create or replace function public.who_liked_me()
returns table (
  id             uuid,
  full_name      text,
  avatar_url     text,
  profile_type   public.profile_type,
  trip_title     text,
  phone_verified boolean,
  liked_at       timestamptz
)
language sql
stable
security definer
set search_path = public
as $$
  select p.id, p.full_name, p.avatar_url, p.profile_type, p.trip_title,
         p.phone_verified, s.created_at
  from public.swipes s
  join public.profiles p on p.id = s.swiper_id
  where s.target_id = (select auth.uid())
    and s.direction = 'LIKE'
    and public.is_plus((select auth.uid()))
    -- Someone you already answered is not pending.
    and not exists (
      select 1 from public.swipes mine
      where mine.swiper_id = (select auth.uid()) and mine.target_id = s.swiper_id
    )
    and not exists (
      select 1 from public.blocks b
      where (b.blocker_id = (select auth.uid()) and b.blocked_id = p.id)
         or (b.blocker_id = p.id and b.blocked_id = (select auth.uid()))
    )
  order by s.created_at desc;
$$;

-- How many are waiting. Free tier sees the count — that is the hook.
create or replace function public.likes_waiting_count()
returns integer
language sql
stable
security definer
set search_path = public
as $$
  select count(*)::int
  from public.swipes s
  join public.profiles p on p.id = s.swiper_id
  where s.target_id = (select auth.uid())
    and s.direction = 'LIKE'
    and not exists (
      select 1 from public.swipes mine
      where mine.swiper_id = (select auth.uid()) and mine.target_id = s.swiper_id
    )
    and not exists (
      select 1 from public.blocks b
      where (b.blocker_id = (select auth.uid()) and b.blocked_id = p.id)
         or (b.blocker_id = p.id and b.blocked_id = (select auth.uid()))
    );
$$;

-- ---------------------------------------------------------------------------
-- Trip boost: an organizer with seats to fill pays to surface the trip.
--
-- A trip with empty seats has real willingness to pay, and unlike a
-- subscription it is bought when the need is felt.
-- ---------------------------------------------------------------------------
alter table public.profiles
  add column if not exists boosted_until timestamptz;

create index if not exists profiles_boosted_idx
  on public.profiles (boosted_until) where boosted_until is not null;

revoke update (boosted_until) on public.profiles from authenticated;

-- Boosted trips first, then the stable ordering from 04.
create or replace function public.discover_profiles(
  p_profile_type public.profile_type,
  p_limit        integer default 20,
  p_offset       integer default 0,
  p_destination  text default null
)
returns setof public.profiles
language sql
stable
security definer
set search_path = public
as $$
  select p.*
  from public.profiles p
  where p.id <> (select auth.uid())
    and p.is_onboarded = true
    and p.profile_type = p_profile_type
    and not exists (
      select 1 from public.swipes s
      where s.swiper_id = (select auth.uid()) and s.target_id = p.id
    )
    and not exists (
      select 1 from public.blocks b
      where (b.blocker_id = (select auth.uid()) and b.blocked_id = p.id)
         or (b.blocker_id = p.id and b.blocked_id = (select auth.uid()))
    )
    and (
      p_destination is null
      or exists (
        select 1 from unnest(p.destinations) d
        where d ilike '%' || p_destination || '%'
      )
      or coalesce(p.trip_title, '') ilike '%' || p_destination || '%'
    )
  order by
    (p.boosted_until is not null and p.boosted_until > now()) desc,
    p.created_at desc,
    p.id desc
  limit greatest(p_limit, 0)
  offset greatest(p_offset, 0);
$$;

grant select on public.subscriptions to authenticated;
grant execute on function public.is_plus(uuid) to authenticated;
grant execute on function public.likes_used_today(uuid) to authenticated;
grant execute on function public.daily_like_allowance() to authenticated;
grant execute on function public.who_liked_me() to authenticated;
grant execute on function public.likes_waiting_count() to authenticated;
grant execute on function public.discover_profiles(public.profile_type, integer, integer, text) to authenticated;
