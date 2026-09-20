-- ============================================================================
-- RoamMate — surface phone verification without leaking phone numbers.
--
-- Every traveller verifies a phone number before reaching the deck, but that
-- fact lives in auth.users, which only the owner and the service role can
-- read. So the deck could never show it — the one signal that makes a stranger
-- look like a plausible travel companion was invisible.
--
-- This mirrors *the boolean only* onto profiles. The number itself stays in
-- auth.users: profiles is readable by every signed-in user, so a phone column
-- there would hand everyone's number to everyone else.
-- ============================================================================

alter table public.profiles
  add column if not exists phone_verified boolean not null default false;

create index if not exists profiles_phone_verified_idx
  on public.profiles (phone_verified) where phone_verified;

-- ---------------------------------------------------------------------------
-- Keep the mirror honest.
--
-- Fires on the auth.users row rather than being set by the client: a traveller
-- must not be able to mark themselves verified with a profile update.
-- ---------------------------------------------------------------------------
create or replace function public.sync_phone_verified()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
begin
  update public.profiles
  set phone_verified = (new.phone is not null and new.phone_confirmed_at is not null)
  where id = new.id;
  return new;
end;
$$;

drop trigger if exists on_auth_user_phone_changed on auth.users;
create trigger on_auth_user_phone_changed
  after insert or update of phone, phone_confirmed_at on auth.users
  for each row execute function public.sync_phone_verified();

-- Backfill anyone who verified before this migration existed.
update public.profiles p
set phone_verified = true
from auth.users u
where u.id = p.id
  and u.phone is not null
  and u.phone_confirmed_at is not null
  and p.phone_verified = false;

-- The column is maintained by the trigger above; make that structural rather
-- than a convention, so a compromised client cannot fake a verified badge.
revoke update (phone_verified) on public.profiles from authenticated;
