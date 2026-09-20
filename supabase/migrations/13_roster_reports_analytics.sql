-- ============================================================================
-- RoamMate — three gaps that only show up once a trip has people in it.
--
--   * an organiser could not remove anyone from their own trip, so the first
--     time a trip went wrong there was nothing to do about it;
--   * a traveller could report a person but not a specific message, which is
--     what a moderator actually needs to judge a report;
--   * nothing was measured, so there was no way to know whether any of this
--     works.
-- ============================================================================

-- ---------------------------------------------------------------------------
-- 1. An organiser can remove a member from their own trip.
--
-- The existing policy only let a member remove themselves. Removal is the
-- organiser's moderation tool, and it is scoped to their own trip: group_id is
-- the organiser's own profile id, so "my trip" and "me" are the same check.
-- ---------------------------------------------------------------------------
drop policy if exists "organisers remove members" on public.trip_members;
create policy "organisers remove members"
  on public.trip_members for delete
  to authenticated
  using (group_id = (select auth.uid()));

-- ---------------------------------------------------------------------------
-- 2. Reports can name the message they are about.
--
-- Set null on delete, like the other participant columns in 03: the report
-- outlives the message so a moderator can still see that one was reported,
-- and the quoted text is kept on the report itself because the original can be
-- deleted by its sender.
-- ---------------------------------------------------------------------------
alter table public.reports
  add column if not exists message_id uuid references public.messages (id) on delete set null,
  add column if not exists reported_text text check (
    reported_text is null or char_length(reported_text) <= 2000
  );

create index if not exists reports_message_idx
  on public.reports (message_id) where message_id is not null;

-- ---------------------------------------------------------------------------
-- 3. Product analytics.
--
-- Deliberately narrow: an event name, the traveller it belongs to, and a small
-- JSON payload. No message contents, no names, no phone numbers — an analytics
-- table is the easiest place to accidentally build a second copy of everything
-- private, so the client is only ever meant to send counts and identifiers.
-- ---------------------------------------------------------------------------
create table if not exists public.analytics_events (
  id         bigint generated always as identity primary key,
  profile_id uuid references public.profiles (id) on delete set null,
  name       text not null check (char_length(name) between 1 and 60),
  props      jsonb not null default '{}'::jsonb,
  created_at timestamptz not null default now()
);

create index if not exists analytics_events_name_idx on public.analytics_events (name, created_at desc);
create index if not exists analytics_events_profile_idx on public.analytics_events (profile_id, created_at desc);

alter table public.analytics_events enable row level security;

-- Write-only for travellers: you may record your own events and read none,
-- including your own. Reading is a service-role job.
drop policy if exists "travellers record their own events" on public.analytics_events;
create policy "travellers record their own events"
  on public.analytics_events for insert
  to authenticated
  with check (profile_id = (select auth.uid()));

grant insert on public.analytics_events to authenticated;

-- ---------------------------------------------------------------------------
-- The funnel, for whoever is reading with the service role.
-- ---------------------------------------------------------------------------
create or replace view public.analytics_funnel as
  select
    name,
    count(*)                        as events,
    count(distinct profile_id)      as travellers,
    min(created_at)                 as first_seen,
    max(created_at)                 as last_seen
  from public.analytics_events
  group by name
  order by count(*) desc;

revoke all on public.analytics_funnel from anon, authenticated;
