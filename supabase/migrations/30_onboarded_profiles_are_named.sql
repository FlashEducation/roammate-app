-- ============================================================================
-- RoamSquad — an onboarded traveller always has a name.
--
-- `full_name` was nullable with nothing enforcing it. Onboarding asks for a
-- name, but that is a client rule, and the client is not where a rule like this
-- can live: anything writing through the API could leave a profile nameless,
-- and every screen that shows a person would then have to invent a stand-in.
--
-- A profile is deliberately nameless for one short window — `handle_new_user`
-- creates the row at sign-up, before onboarding has asked anything — so the
-- constraint applies from the moment the traveller is onboarded and visible to
-- anyone else, not before.
-- ============================================================================

-- Anything already onboarded without a name would block the constraint. There
-- is nothing to repair on a healthy database; this makes the migration safe to
-- run on one that drifted.
update public.profiles
   set is_onboarded = false
 where is_onboarded
   and (full_name is null or btrim(full_name) = '');

alter table public.profiles
  drop constraint if exists profiles_named_when_onboarded;

alter table public.profiles
  add constraint profiles_named_when_onboarded
  check (
    not is_onboarded
    or (full_name is not null and btrim(full_name) <> '')
  );
