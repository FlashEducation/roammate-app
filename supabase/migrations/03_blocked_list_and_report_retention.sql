-- ============================================================================
-- RoamMate — two corrections to the moderation layer.
--
-- 1. The "Blocked travellers" screen could never list anyone: the profiles
--    SELECT policy hides exactly the rows a blocked list is made of, so the
--    screen has to read them through a security-definer function instead.
-- 2. A report vanished the moment the reported traveller deleted their
--    account, because reports.reported_id cascaded. Moderation evidence has to
--    outlive the account it is about.
-- ============================================================================

-- ---------------------------------------------------------------------------
-- 1. Blocked list
--
-- `blocks` rows are readable by the blocker, but `profiles` is not: the policy
-- from 02 reads `not public.is_blocked_with(id)`, which is false for precisely
-- these people. This function runs as the definer and returns only the columns
-- the unblock list needs, for people the caller has blocked themselves.
-- ---------------------------------------------------------------------------
create or replace function public.list_blocked_profiles()
returns table (
  id         uuid,
  full_name  text,
  avatar_url text,
  blocked_at timestamptz
)
language sql
stable
security definer
set search_path = public
as $$
  select p.id, p.full_name, p.avatar_url, b.created_at
  from public.blocks b
  join public.profiles p on p.id = b.blocked_id
  where b.blocker_id = (select auth.uid())
  order by b.created_at desc;
$$;

revoke all on function public.list_blocked_profiles() from public;
grant execute on function public.list_blocked_profiles() to authenticated;

-- ---------------------------------------------------------------------------
-- 2. Report retention
--
-- Both participant columns become nullable and stop cascading, so deleting an
-- account empties the report of personal identifiers while the reason, the
-- detail and the timestamp stay in the moderation queue.
-- ---------------------------------------------------------------------------
alter table public.reports
  alter column reporter_id drop not null,
  alter column reported_id drop not null;

alter table public.reports drop constraint if exists reports_reporter_id_fkey;
alter table public.reports
  add constraint reports_reporter_id_fkey
  foreign key (reporter_id) references public.profiles (id) on delete set null;

alter table public.reports drop constraint if exists reports_reported_id_fkey;
alter table public.reports
  add constraint reports_reported_id_fkey
  foreign key (reported_id) references public.profiles (id) on delete set null;

-- The self-report check has to tolerate the nulls that deletion now leaves.
alter table public.reports drop constraint if exists reports_no_self;
alter table public.reports
  add constraint reports_no_self
  check (reporter_id is null or reported_id is null or reporter_id <> reported_id);

-- A row whose reporter is gone is no longer readable by anyone but the service
-- role: the SELECT policy from 02 reads `reporter_id = auth.uid()`, which never
-- matches null. The INSERT policy still requires `reporter_id = auth.uid()`, so
-- a report can never be *filed* without a reporter — it can only lose one later.
