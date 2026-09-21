-- ============================================================================
-- RoamSquad — push notifications.
--
-- A match or a message that arrives while the app is closed was invisible.
-- In a matching app retention is largely a function of whether people hear
-- about the thing that happened, so this is the difference between a match and
-- a match someone actually replies to.
--
-- Tokens live in their own table rather than on profiles: profiles is readable
-- by every signed-in user, and a push token is both personal and abusable.
-- ============================================================================

create table if not exists public.push_tokens (
  token       text primary key,
  profile_id  uuid not null references public.profiles (id) on delete cascade,
  platform    text not null check (platform in ('ios', 'android')),
  created_at  timestamptz not null default now(),
  last_seen_at timestamptz not null default now()
);

create index if not exists push_tokens_profile_idx on public.push_tokens (profile_id);

alter table public.push_tokens enable row level security;

-- A traveler manages only their own tokens, and can never read anyone else's.
drop policy if exists "owners read their push tokens" on public.push_tokens;
create policy "owners read their push tokens"
  on public.push_tokens for select
  to authenticated
  using (profile_id = (select auth.uid()));

drop policy if exists "owners register push tokens" on public.push_tokens;
create policy "owners register push tokens"
  on public.push_tokens for insert
  to authenticated
  with check (profile_id = (select auth.uid()));

drop policy if exists "owners refresh push tokens" on public.push_tokens;
create policy "owners refresh push tokens"
  on public.push_tokens for update
  to authenticated
  using (profile_id = (select auth.uid()))
  with check (profile_id = (select auth.uid()));

drop policy if exists "owners remove push tokens" on public.push_tokens;
create policy "owners remove push tokens"
  on public.push_tokens for delete
  to authenticated
  using (profile_id = (select auth.uid()));

-- ---------------------------------------------------------------------------
-- The queue.
--
-- Rows are written by triggers and drained by an edge function. Delivery is
-- not attempted inside the transaction that caused it: a slow or failing push
-- service must never be able to roll back somebody's message.
-- ---------------------------------------------------------------------------
do $$
begin
  if not exists (select 1 from pg_type where typname = 'notification_kind') then
    create type public.notification_kind as enum ('MATCH', 'MESSAGE', 'TRIP_MESSAGE');
  end if;
end
$$;

create table if not exists public.notification_queue (
  id          bigint generated always as identity primary key,
  recipient_id uuid not null references public.profiles (id) on delete cascade,
  kind        public.notification_kind not null,
  title       text not null,
  body        text not null,
  -- Where tapping it should land.
  data        jsonb not null default '{}'::jsonb,
  created_at  timestamptz not null default now(),
  sent_at     timestamptz,
  error       text
);

create index if not exists notification_queue_pending_idx
  on public.notification_queue (created_at) where sent_at is null;

alter table public.notification_queue enable row level security;
-- No policies: the queue belongs to the service role alone.

-- ---------------------------------------------------------------------------
-- A new message notifies everyone in the thread except the sender.
-- ---------------------------------------------------------------------------
create or replace function public.queue_message_notification()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
declare
  v_sender_name text;
  v_trip_title  text;
begin
  select coalesce(full_name, 'Someone') into v_sender_name
  from public.profiles where id = new.sender_id;

  if new.group_id is not null then
    select coalesce(trip_title, full_name, 'your trip') into v_trip_title
    from public.profiles where id = new.group_id;

    insert into public.notification_queue (recipient_id, kind, title, body, data)
    select
      member_id,
      'TRIP_MESSAGE'::public.notification_kind,
      v_trip_title,
      v_sender_name || ': ' || left(new.content, 120),
      jsonb_build_object('screen', 'Trip', 'groupId', new.group_id)
    from public.trip_members
    where group_id = new.group_id and member_id <> new.sender_id

    union all

    -- The organizer is a member of their own trip without a roster row.
    select
      new.group_id,
      'TRIP_MESSAGE'::public.notification_kind,
      v_trip_title,
      v_sender_name || ': ' || left(new.content, 120),
      jsonb_build_object('screen', 'Trip', 'groupId', new.group_id)
    where new.group_id <> new.sender_id;

    return new;
  end if;

  insert into public.notification_queue (recipient_id, kind, title, body, data)
  select
    case when m.user1_id = new.sender_id then m.user2_id else m.user1_id end,
    'MESSAGE',
    v_sender_name,
    left(new.content, 120),
    jsonb_build_object('screen', 'Chat', 'matchId', new.match_id)
  from public.matches m
  where m.id = new.match_id;

  return new;
end;
$$;

drop trigger if exists on_message_notify on public.messages;
create trigger on_message_notify
  after insert on public.messages
  for each row execute function public.queue_message_notification();

-- ---------------------------------------------------------------------------
-- A new match notifies both sides.
-- ---------------------------------------------------------------------------
create or replace function public.queue_match_notification()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
declare
  v_one text;
  v_two text;
begin
  select coalesce(trip_title, full_name, 'Someone') into v_one
  from public.profiles where id = new.user1_id;
  select coalesce(trip_title, full_name, 'Someone') into v_two
  from public.profiles where id = new.user2_id;

  insert into public.notification_queue (recipient_id, kind, title, body, data)
  values
    (new.user1_id, 'MATCH', 'New match', 'You matched with ' || v_two || '. Say hello.',
     jsonb_build_object('screen', 'Matches', 'matchId', new.id)),
    (new.user2_id, 'MATCH', 'New match', 'You matched with ' || v_one || '. Say hello.',
     jsonb_build_object('screen', 'Matches', 'matchId', new.id));

  return new;
end;
$$;

drop trigger if exists on_match_notify on public.matches;
create trigger on_match_notify
  after insert on public.matches
  for each row execute function public.queue_match_notification();

grant select, insert, update, delete on public.push_tokens to authenticated;
