-- ============================================================================
-- RoamSquad — moderation (block / report) and discovery helpers.
-- App Store Guideline 1.2 requires blocking, reporting and the ability to
-- remove your own account; the tables here back the first two.
-- ============================================================================

do $$
begin
  if not exists (select 1 from pg_type where typname = 'report_reason') then
    create type public.report_reason as enum (
      'HARASSMENT',
      'SPAM_OR_SCAM',
      'INAPPROPRIATE_CONTENT',
      'FAKE_PROFILE',
      'UNDERAGE',
      'OTHER'
    );
  end if;
  if not exists (select 1 from pg_type where typname = 'report_status') then
    create type public.report_status as enum ('PENDING', 'REVIEWED', 'ACTIONED', 'DISMISSED');
  end if;
end
$$;

-- ---------------------------------------------------------------------------
-- blocks
-- ---------------------------------------------------------------------------
create table if not exists public.blocks (
  id         uuid primary key default gen_random_uuid(),
  blocker_id uuid not null references public.profiles (id) on delete cascade,
  blocked_id uuid not null references public.profiles (id) on delete cascade,
  created_at timestamptz not null default now(),
  constraint blocks_unique_pair unique (blocker_id, blocked_id),
  constraint blocks_no_self check (blocker_id <> blocked_id)
);

create index if not exists blocks_blocker_idx on public.blocks (blocker_id);
create index if not exists blocks_blocked_idx on public.blocks (blocked_id);

-- ---------------------------------------------------------------------------
-- reports
-- ---------------------------------------------------------------------------
create table if not exists public.reports (
  id           uuid primary key default gen_random_uuid(),
  reporter_id  uuid not null references public.profiles (id) on delete cascade,
  reported_id  uuid not null references public.profiles (id) on delete cascade,
  match_id     uuid references public.matches (id) on delete set null,
  reason       public.report_reason not null,
  details      text check (details is null or char_length(details) <= 1000),
  status       public.report_status not null default 'PENDING',
  created_at   timestamptz not null default now(),
  constraint reports_no_self check (reporter_id <> reported_id)
);

create index if not exists reports_reported_idx on public.reports (reported_id, created_at desc);
create index if not exists reports_status_idx   on public.reports (status) where status = 'PENDING';

alter table public.blocks  enable row level security;
alter table public.reports enable row level security;

drop policy if exists "users read their own blocks" on public.blocks;
create policy "users read their own blocks"
  on public.blocks for select
  to authenticated
  using (blocker_id = (select auth.uid()));

drop policy if exists "users create their own blocks" on public.blocks;
create policy "users create their own blocks"
  on public.blocks for insert
  to authenticated
  with check (blocker_id = (select auth.uid()));

drop policy if exists "users remove their own blocks" on public.blocks;
create policy "users remove their own blocks"
  on public.blocks for delete
  to authenticated
  using (blocker_id = (select auth.uid()));

-- Reports are write-only for users: you can file one and read your own, but
-- never anyone else's. Moderation happens with the service role.
drop policy if exists "users read their own reports" on public.reports;
create policy "users read their own reports"
  on public.reports for select
  to authenticated
  using (reporter_id = (select auth.uid()));

drop policy if exists "users file reports" on public.reports;
create policy "users file reports"
  on public.reports for insert
  to authenticated
  with check (reporter_id = (select auth.uid()));

-- ---------------------------------------------------------------------------
-- Blocking hides profiles in both directions.
-- ---------------------------------------------------------------------------
create or replace function public.is_blocked_with(p_other_id uuid)
returns boolean
language sql
stable
security definer
set search_path = public
as $$
  select exists (
    select 1
    from public.blocks b
    where (b.blocker_id = (select auth.uid()) and b.blocked_id = p_other_id)
       or (b.blocker_id = p_other_id and b.blocked_id = (select auth.uid()))
  );
$$;

drop policy if exists "profiles are readable by signed-in users" on public.profiles;
create policy "profiles are readable by signed-in users"
  on public.profiles for select
  to authenticated
  using (id = (select auth.uid()) or not public.is_blocked_with(id));

-- Blocking someone also tears down the match and its messages.
create or replace function public.handle_block()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
begin
  delete from public.matches m
  where (m.user1_id = new.blocker_id and m.user2_id = new.blocked_id)
     or (m.user1_id = new.blocked_id and m.user2_id = new.blocker_id);
  return new;
end;
$$;

drop trigger if exists on_block_created on public.blocks;
create trigger on_block_created
  after insert on public.blocks
  for each row execute function public.handle_block();

-- ---------------------------------------------------------------------------
-- Discovery feed
-- Returns onboarded profiles of the requested type, minus yourself, anyone you
-- have already swiped, and anyone either side has blocked.
-- ---------------------------------------------------------------------------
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
  order by p.created_at desc
  limit greatest(p_limit, 0)
  offset greatest(p_offset, 0);
$$;

-- ---------------------------------------------------------------------------
-- Conversation list: every match with the other traveler's profile and the
-- most recent message, ordered by activity.
-- ---------------------------------------------------------------------------
create or replace function public.list_conversations()
returns table (
  match_id             uuid,
  matched_at           timestamptz,
  other_id             uuid,
  other_full_name      text,
  other_avatar_url     text,
  other_profile_type   public.profile_type,
  other_trip_title     text,
  last_message         text,
  last_message_at      timestamptz,
  last_message_sender  uuid
)
language sql
stable
security definer
set search_path = public
as $$
  select
    m.id,
    m.created_at,
    other.id,
    other.full_name,
    other.avatar_url,
    other.profile_type,
    other.trip_title,
    lm.content,
    lm.created_at,
    lm.sender_id
  from public.matches m
  join public.profiles other
    on other.id = case when m.user1_id = (select auth.uid()) then m.user2_id else m.user1_id end
  left join lateral (
    select msg.content, msg.created_at, msg.sender_id
    from public.messages msg
    where msg.match_id = m.id
    order by msg.created_at desc
    limit 1
  ) lm on true
  where m.user1_id = (select auth.uid()) or m.user2_id = (select auth.uid())
  order by coalesce(lm.created_at, m.created_at) desc;
$$;

-- ---------------------------------------------------------------------------
-- Account deletion (Guideline 5.1.1).
-- Wipes everything this user owns. The auth.users row itself needs the service
-- role, which the `delete-account` edge function supplies; deleting it cascades
-- back into profiles anyway.
-- ---------------------------------------------------------------------------
create or replace function public.delete_my_account()
returns void
language plpgsql
security definer
set search_path = public
as $$
declare
  v_user uuid := (select auth.uid());
begin
  if v_user is null then
    raise exception 'Not authenticated';
  end if;

  delete from public.messages where sender_id = v_user;
  delete from public.matches  where user1_id = v_user or user2_id = v_user;
  delete from public.swipes   where swiper_id = v_user or target_id = v_user;
  delete from public.blocks   where blocker_id = v_user or blocked_id = v_user;
  delete from public.profiles where id = v_user;
end;
$$;

revoke all on function public.delete_my_account() from public;
grant execute on function public.delete_my_account() to authenticated;
grant execute on function public.discover_profiles(public.profile_type, integer, integer, text) to authenticated;
grant execute on function public.list_conversations() to authenticated;
grant execute on function public.is_blocked_with(uuid) to authenticated;

grant select, insert, delete on public.blocks to authenticated;
grant select, insert on public.reports to authenticated;
