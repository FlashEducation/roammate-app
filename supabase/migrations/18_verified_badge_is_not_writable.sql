-- ============================================================================
-- RoamSquad — the Verified badge stops being self-service.
--
-- 05 maintained `profiles.phone_verified` from `auth.users` with a trigger and
-- then wrote:
--
--   revoke update (phone_verified) on public.profiles from authenticated;
--
-- That statement does nothing. `authenticated` holds a table-level UPDATE
-- grant on `profiles`, and Postgres cannot subtract a single column from a
-- table-level privilege — the revoke matches no column-level grant and is
-- silently a no-op. The trigger it relied on fires on `auth.users`, not on
-- `profiles`, so it only ever pushed the true value down; it never stopped
-- anything being pushed up.
--
-- The result: any signed-in client could `update profiles set
-- phone_verified = true where id = auth.uid()` and wear the badge. On an app
-- where strangers use that badge to decide whether to travel together, that
-- is the one field most worth faking.
--
-- The value is now forced on every write from the only place that knows it,
-- which holds for every role rather than depending on a grant.
-- ============================================================================

create or replace function public.force_phone_verified()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
declare
  v_verified boolean;
begin
  select (u.phone is not null and u.phone_confirmed_at is not null)
    into v_verified
  from auth.users u
  where u.id = new.id;

  -- No auth row means nothing to verify against: a profile cannot assert it.
  new.phone_verified := coalesce(v_verified, false);
  return new;
end;
$$;

drop trigger if exists force_phone_verified on public.profiles;
create trigger force_phone_verified
  before insert or update on public.profiles
  for each row execute function public.force_phone_verified();

-- The no-op statement in 05 is left where it is: an applied migration is
-- history, and editing one rewrites what other environments already ran. It is
-- inert either way. The trigger above is the guard, and
-- 11_privilege_columns_test.sql proves it by attempting the write.
--
-- The same shape exists in 08 for `boosted_until`; 19 closes that one.
