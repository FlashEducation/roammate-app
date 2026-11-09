-- ============================================================================
-- RoamSquad — RoamSquad+ is withdrawn from the first release.
--
-- The paywall could not ship. Its purchase button raised an alert saying the
-- product was not configured, and an app that charges for nothing is rejected
-- under Guideline 2.1 before anything else about it is considered. Wiring
-- StoreKit properly needs products in App Store Connect, a receipt-validation
-- endpoint and sandbox testers — none of which can be finished or tested from
-- here, and shipping untested purchase code is how you earn the same
-- rejection twice.
--
-- So the tier is withdrawn rather than faked. This migration removes the two
-- places the database itself enforced it, because taking the paywall out of
-- the app alone would strand people: the client would stop offering the
-- upgrade while Postgres carried on refusing the 16th like of the day, with
-- a hint pointing at a product that no longer exists.
--
-- Nothing is dropped. `subscriptions`, `is_plus()` and the entitlement plumbing
-- stay exactly as they are, so 1.1 restores the tier by raising the allowance
-- again and flipping PLUS_ENABLED in src/constants/config.ts.
-- ============================================================================

-- ---------------------------------------------------------------------------
-- The daily like limit.
--
-- The trigger stays — it is the only ceiling on a script hammering the deck,
-- and removing it would leave nothing. The bar simply moves to where no
-- traveler meets it and a bot still does.
-- ---------------------------------------------------------------------------
create or replace function public.daily_like_allowance()
returns integer
language sql
immutable
as $$ select 10000; $$;

comment on function public.daily_like_allowance() is
  'Effectively unlimited while RoamSquad+ is withdrawn. Restore to 15 when the tier ships.';

-- ---------------------------------------------------------------------------
-- Who asked to join.
--
-- For a trip this list is not a premium perk, it is the inbox: the people
-- waiting on a decision from the crew. Gating it behind a tier that does not
-- exist would hide the app's own mechanic from the person who has to act on
-- it. The only change below is the removal of the `is_plus` predicate.
-- ---------------------------------------------------------------------------
-- The signature is 37's, not 08's: 37 added id_verified_at so the screens
-- could draw the badge, and Postgres will not replace a function with one
-- that returns something different. Changing the predicate is the whole edit;
-- every output column stays exactly where it was.
create or replace function public.who_liked_me()
returns table (
  id             uuid,
  full_name      text,
  avatar_url     text,
  profile_type   public.profile_type,
  trip_title     text,
  phone_verified boolean,
  id_verified_at timestamptz,
  liked_at       timestamptz
)
language sql
stable
security definer
set search_path = public
as $$
  select p.id, p.full_name, p.avatar_url, p.profile_type, p.trip_title,
         p.phone_verified, p.id_verified_at, s.created_at
  from public.swipes s
  join public.profiles p on p.id = s.swiper_id
  where s.target_id = (select auth.uid())
    and s.direction = 'LIKE'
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

comment on function public.who_liked_me() is
  'Pending requests to join. Free while RoamSquad+ is withdrawn; re-add the is_plus predicate to gate it again.';
