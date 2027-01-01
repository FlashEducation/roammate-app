-- ============================================================================
-- Roamsquad — a badge for a checked ID, and one for a registry search.
--
-- The badge 05 added is for a confirmed phone number. These two are separate,
-- optional, and earned outside the app:
--
--   * ID + selfie, through Stripe Identity. The selfie is matched to the photo
--     on the document, by Stripe, on Stripe's pages.
--   * A US sex offender registry check, through Offenders.io, on the name and
--     date of birth that ID just proved. Never on a name somebody typed: a
--     check of whoever the traveler claims to be would be worse than none.
--
-- Nothing here stores a document, a selfie, a legal name, a date of birth or a
-- registry record. A row says that a check was asked for, what was agreed to,
-- and how it ended.
--
-- A record found is not a verdict. Name-and-birthday matches are wrong often
-- enough that no traveler is turned down by a machine: anything other than an
-- empty result waits for a person, who settles it with
-- resolve_registry_check().
-- ============================================================================

alter table public.profiles
  add column if not exists id_verified_at timestamptz,
  add column if not exists registry_checked_at timestamptz;

comment on column public.profiles.id_verified_at is
  'When Stripe matched this traveler to a real ID. Not writable by clients.';

comment on column public.profiles.registry_checked_at is
  'When a US sex offender registry check last came back clear. Shown for a year, then it is stale. Not writable by clients.';

create table if not exists public.verification_requests (
  id                 uuid primary key default gen_random_uuid(),
  -- Set null, not cascade: the row is how an unfinished redaction at Stripe is
  -- still findable after the account is gone. It names nobody by then.
  profile_id         uuid references public.profiles (id) on delete set null,
  stripe_session_id  text unique,
  status             text not null default 'started'
                     check (status in ('started', 'processing', 'retry', 'passed', 'refused')),
  -- Stripe's error code, or ours. Never free text about a person.
  reason             text check (reason is null or char_length(reason) <= 80),
  wants_registry     boolean not null default false,
  registry_status    text check (registry_status in
                       ('clear', 'review', 'declined', 'unsupported', 'failed')),
  -- The wording agreed to on screen, and when.
  consent_version    text not null,
  consented_at       timestamptz not null default now(),
  created_at         timestamptz not null default now(),
  settled_at         timestamptz,
  redacted_at        timestamptz
);

create index if not exists verification_requests_profile_idx
  on public.verification_requests (profile_id, created_at desc);

-- Read and written by the edge functions alone. The app asks verify-identity
-- for its own status rather than reading this.
alter table public.verification_requests enable row level security;
revoke all on public.verification_requests from public, anon, authenticated;
grant select, insert, update on public.verification_requests to service_role;

-- ---------------------------------------------------------------------------
-- Nobody awards themselves a badge. Inserts count too: a client may delete its
-- own profile row and insert another, already wearing one. The service role,
-- which the provider's callback runs as, is not affected.
-- ---------------------------------------------------------------------------
create or replace function public.guard_verification_columns()
returns trigger
language plpgsql
as $$
begin
  if tg_op = 'INSERT' then
    if new.id_verified_at is not null or new.registry_checked_at is not null then
      raise exception 'verification is set by the provider, not by the client';
    end if;
  elsif new.id_verified_at is distinct from old.id_verified_at
     or new.registry_checked_at is distinct from old.registry_checked_at then
    raise exception 'verification is set by the provider, not by the client';
  end if;
  return new;
end;
$$;

drop trigger if exists profiles_guard_id_verified on public.profiles;
create trigger profiles_guard_id_verified
  before insert or update on public.profiles
  for each row
  when (current_setting('role', true) in ('authenticated', 'anon'))
  execute function public.guard_verification_columns();

-- ---------------------------------------------------------------------------
-- How a check ends. The request and the badge move together or not at all.
-- ---------------------------------------------------------------------------
create or replace function public.settle_verification(
  p_request    uuid,
  p_status     text,
  p_reason     text default null,
  p_registry   text default null
)
returns void
language plpgsql
security definer
set search_path = public
as $$
declare
  v_row public.verification_requests;
begin
  select * into v_row from public.verification_requests
  where id = p_request for update;
  if not found then
    raise exception 'no such verification request';
  end if;

  -- Webhooks are delivered more than once and out of order. An outcome, once
  -- reached, is not reopened by a late "processing".
  if v_row.status in ('passed', 'refused') then
    return;
  end if;

  update public.verification_requests
  set status = p_status,
      reason = p_reason,
      registry_status = p_registry,
      settled_at = case when p_status in ('passed', 'refused') then now() end
  where id = p_request;

  if v_row.profile_id is null then
    return;
  end if;

  if p_status = 'passed' then
    update public.profiles
    set id_verified_at = now(),
        registry_checked_at = case
          when p_registry = 'clear' then now()
          -- A newer check that found something outranks an older clear one.
          when p_registry = 'review' then null
          else registry_checked_at
        end
    where id = v_row.profile_id and profile_type = 'SOLO';
  elsif p_status = 'refused' then
    update public.profiles
    set id_verified_at = null, registry_checked_at = null
    where id = v_row.profile_id;

    -- An ID that says under 18 is a report nobody had to file.
    if p_reason = 'under_18' then
      insert into public.reports (reporter_id, reported_id, reason, details)
      values (null, v_row.profile_id, 'UNDERAGE',
              'Raised automatically: the date of birth on a checked ID is under 18.');
    end if;
  end if;
end;
$$;

revoke all on function public.settle_verification(uuid, text, text, text)
  from public, anon, authenticated;
grant execute on function public.settle_verification(uuid, text, text, text) to service_role;

-- ---------------------------------------------------------------------------
-- A person's answer to a possible match. The ID stays at Stripe until they have
-- compared it with the registry; supabase/VERIFICATION.md has the routine.
--
--   select public.resolve_registry_check('<request id>', true);   -- not them
--   select public.resolve_registry_check('<request id>', false);
-- ---------------------------------------------------------------------------
create or replace function public.resolve_registry_check(p_request uuid, p_clear boolean)
returns void
language plpgsql
security definer
set search_path = public
as $$
declare
  v_profile uuid;
begin
  update public.verification_requests
  set registry_status = case when p_clear then 'clear' else 'declined' end
  where id = p_request and registry_status = 'review'
  returning profile_id into v_profile;

  if not found then
    raise exception 'that request is not waiting for review';
  end if;

  update public.profiles
  set registry_checked_at = case when p_clear then now() else null end
  where id = v_profile;
end;
$$;

revoke all on function public.resolve_registry_check(uuid, boolean)
  from public, anon, authenticated;
grant execute on function public.resolve_registry_check(uuid, boolean) to service_role;
