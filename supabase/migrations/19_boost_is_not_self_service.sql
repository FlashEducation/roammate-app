-- ============================================================================
-- RoamSquad — Boost stops being self-service.
--
-- The same mistake as the Verified badge, found by grepping for the shape of
-- it after 18. 08 wrote:
--
--   revoke update (boosted_until) on public.profiles from authenticated;
--
-- which does nothing: `authenticated` holds a TABLE-level UPDATE grant on
-- `profiles`, and Postgres cannot subtract a column from one, so the statement
-- matches no column-level grant and is silently a no-op. Unlike phone_verified
-- there was no trigger behind it either, so the column was simply writable.
--
-- `boosted_until` puts a profile at the top of everyone's deck and is sold.
-- Any signed-in client could set it to any date they liked and take the top of
-- the deck for free, permanently.
--
-- `subscriptions` was never exposed this way — it has its own table, RLS, and
-- only `grant select` to authenticated, so a client cannot write a PLUS tier.
-- This closes the one column that leaked the same privilege.
-- ============================================================================

/*
  Roles a purchase can legitimately arrive as. A client-facing role reaching
  this trigger keeps whatever value the row already had; everybody else writes
  freely, which is what the Edge Function handling a store receipt needs.

  An allow-list rather than a deny-list: a role added later is untrusted by
  default, which is the direction a mistake here should fail in.

  SECURITY INVOKER, deliberately and necessarily. Inside a SECURITY DEFINER
  function `current_user` is the function's OWNER, not the caller — so the
  allow-list below would match every caller and wave everyone through. This
  trigger only rewrites NEW and reads no protected table, so it needs no
  elevation at all.
*/
create or replace function public.force_boost_not_self_service()
returns trigger
language plpgsql
security invoker
set search_path = public
as $$
begin
  if current_user in ('service_role', 'postgres', 'supabase_admin') then
    return new;
  end if;

  if tg_op = 'INSERT' then
    -- Nobody signs up already boosted.
    new.boosted_until := null;
  else
    new.boosted_until := old.boosted_until;
  end if;

  return new;
end;
$$;

drop trigger if exists force_boost_not_self_service on public.profiles;
create trigger force_boost_not_self_service
  before insert or update on public.profiles
  for each row execute function public.force_boost_not_self_service();
