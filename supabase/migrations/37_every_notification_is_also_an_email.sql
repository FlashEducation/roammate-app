-- ============================================================================
-- RoamMate: every notification is also an email.
--
-- The website has no push, and until now a notification for somebody without
-- the iPhone app was marked done and thrown away. Everybody now gets email for
-- matches, messages and trip requests, whether or not a phone was notified.
--
-- send-notifications already runs every minute; it sends these too, from
-- claim_notification_emails() below. What keeps it from being a nuisance:
--   * a few minutes' wait, so several messages make one email
--   * nothing about a chat that has been opened or answered since
--   * one email a day at most about the same unopened chat
--   * nothing about what you did yourself, or what no longer needs you
--   * a daily ceiling, because sign-up and password emails share the allowance
-- ============================================================================

-- Rows from before this migration keep a null state and are never emailed.
alter table public.notification_queue
  add column if not exists email_state text
    check (email_state in ('DUE', 'SENDING', 'SENT', 'SKIPPED')),
  add column if not exists emailed_at timestamptz,
  add column if not exists actor_id uuid;
alter table public.notification_queue alter column email_state set default 'DUE';
-- Whoever caused it: the triggers run as part of that person's request.
alter table public.notification_queue alter column actor_id set default auth.uid();

create index if not exists notification_queue_email_due_idx
  on public.notification_queue (created_at) where email_state = 'DUE';
create index if not exists notification_queue_emailed_idx
  on public.notification_queue (emailed_at) where emailed_at is not null;

-- ---------------------------------------------------------------------------
-- What somebody wants emailed. No row means everything.
-- ---------------------------------------------------------------------------
create table if not exists public.email_preferences (
  profile_id uuid primary key references public.profiles (id) on delete cascade,
  messages   boolean not null default true,
  activity   boolean not null default true,
  -- Unsubscribing has to work from the email itself, signed in or not.
  token      uuid not null default gen_random_uuid() unique
);
alter table public.email_preferences enable row level security;
revoke all on public.email_preferences from anon, authenticated;

create or replace function public.my_email_preferences()
returns table (messages boolean, activity boolean)
language sql stable security definer set search_path = public
as $$
  select coalesce(p.messages, true), coalesce(p.activity, true)
  from (select 1) one
  left join public.email_preferences p on p.profile_id = (select auth.uid());
$$;

create or replace function public.set_my_email_preferences(p_messages boolean, p_activity boolean)
returns void
language sql security definer set search_path = public
as $$
  insert into public.email_preferences (profile_id, messages, activity)
  select (select auth.uid()), p_messages, p_activity
  where (select auth.uid()) is not null
  on conflict (profile_id) do update
    set messages = excluded.messages, activity = excluded.activity;
$$;

-- The same two, for a link in an email. The token is the whole credential and
-- reaches nothing but these two switches.
create or replace function public.email_preferences_by_token(p_token uuid)
returns table (messages boolean, activity boolean)
language sql stable security definer set search_path = public
as $$
  select p.messages, p.activity from public.email_preferences p where p.token = p_token;
$$;

create or replace function public.set_email_preferences_by_token(
  p_token uuid, p_messages boolean, p_activity boolean)
returns boolean
language plpgsql security definer set search_path = public
as $$
begin
  update public.email_preferences
     set messages = p_messages, activity = p_activity
   where token = p_token;
  return found;
end;
$$;

revoke all on function public.my_email_preferences() from public, anon;
revoke all on function public.set_my_email_preferences(boolean, boolean) from public, anon;
revoke all on function public.email_preferences_by_token(uuid) from public;
revoke all on function public.set_email_preferences_by_token(uuid, boolean, boolean) from public;
grant execute on function public.my_email_preferences() to authenticated;
grant execute on function public.set_my_email_preferences(boolean, boolean) to authenticated;
grant execute on function public.email_preferences_by_token(uuid) to anon, authenticated, service_role;
grant execute on function public.set_email_preferences_by_token(uuid, boolean, boolean)
  to anon, authenticated, service_role;

-- ---------------------------------------------------------------------------
-- When somebody last had a chat open. Only ever used here, and not shown to
-- the other side: this is not a read receipt.
-- ---------------------------------------------------------------------------
create table if not exists public.thread_seen (
  profile_id uuid not null references public.profiles (id) on delete cascade,
  thread_id  uuid not null,
  seen_at    timestamptz not null default now(),
  primary key (profile_id, thread_id)
);
alter table public.thread_seen enable row level security;
revoke all on public.thread_seen from anon, authenticated;

create or replace function public.mark_thread_seen(p_thread_id uuid)
returns void
language sql security definer set search_path = public
as $$
  insert into public.thread_seen (profile_id, thread_id)
  select me.id, p_thread_id
  from (select (select auth.uid()) as id) me
  where me.id is not null
    and (public.is_trip_member(p_thread_id, me.id)
         or exists (select 1 from public.matches m
                     where m.id = p_thread_id and me.id in (m.user1_id, m.user2_id)))
  on conflict (profile_id, thread_id) do update set seen_at = now();
$$;
revoke all on function public.mark_thread_seen(uuid) from public, anon;
grant execute on function public.mark_thread_seen(uuid) to authenticated;

-- ---------------------------------------------------------------------------
-- The emails to send now, one per person. Whatever is returned is marked
-- SENDING first, so two overlapping runs cannot both send it.
-- ---------------------------------------------------------------------------
create or replace function public.claim_notification_emails(
  p_people integer default 20, p_daily_cap integer default 60)
returns table (recipient_id uuid, email text, name text, token uuid, items jsonb)
language plpgsql security definer set search_path = public
as $$
declare
  v_room integer;
begin
  perform pg_advisory_xact_lock(hashtext('claim_notification_emails'));

  with due as (
    select q.*,
           q.kind in ('MESSAGE', 'TRIP_MESSAGE') as is_message,
           coalesce(q.data ->> 'matchId', q.data ->> 'groupId')::uuid as thread_id
    from public.notification_queue q
    where q.email_state = 'DUE'
  ), seen as (
    select d.id,
           greatest(
             (select s.seen_at from public.thread_seen s
               where s.profile_id = d.recipient_id and s.thread_id = d.thread_id),
             (select max(m.created_at) from public.messages m
               where m.sender_id = d.recipient_id
                 and (m.match_id = d.thread_id or m.group_id = d.thread_id))
           ) as at
    from due d where d.is_message
  )
  update public.notification_queue q
     set email_state = 'SKIPPED'
    from due d
    join public.profiles p on p.id = d.recipient_id
    left join auth.users u on u.id = d.recipient_id
    left join public.email_preferences pref on pref.profile_id = d.recipient_id
    left join seen on seen.id = d.id
   where q.id = d.id
     and (
       d.created_at < now() - interval '2 days'
       or p.is_sample
       or u.email is null or u.email_confirmed_at is null
       or d.actor_id = d.recipient_id
       or (d.actor_id is not null and public.is_blocked_pair(d.actor_id, d.recipient_id))
       or (d.is_message and not coalesce(pref.messages, true))
       or (not d.is_message and not coalesce(pref.activity, true))
       -- A personal invitation has an email of its own (send-invite-email).
       or d.data ->> 'screen' = 'Trips'
       -- Unmatched since.
       or (d.data ? 'matchId'
           and not exists (select 1 from public.matches m where m.id = d.thread_id))
       -- Left the trip since.
       or (d.data ? 'groupId' and not public.is_trip_member(d.thread_id, d.recipient_id))
       -- Answered, or no longer asking.
       or (d.kind = 'TRIP_INVITE' and d.data ->> 'screen' = 'TripVotes' and not exists (
             select 1 from public.trip_invites i
              where i.id = (d.data ->> 'inviteId')::uuid and i.status = 'PENDING'
                and not exists (select 1 from public.trip_invite_votes v
                                 where v.invite_id = i.id and v.voter_id = d.recipient_id)))
       or (d.is_message and (
             seen.at >= d.created_at
             -- Taken back. A message and its notification share a timestamp.
             or exists (select 1 from public.messages m
                         where (m.match_id = d.thread_id or m.group_id = d.thread_id)
                           and m.sender_id = d.actor_id and m.created_at = d.created_at
                           and m.deleted_at is not null)
             or exists (select 1 from public.notification_queue e
                         where e.recipient_id = d.recipient_id
                           and e.kind = d.kind
                           and coalesce(e.data ->> 'matchId', e.data ->> 'groupId')::uuid = d.thread_id
                           and e.email_state in ('SENDING', 'SENT')
                           and e.emailed_at > greatest(seen.at, now() - interval '1 day'))))
     );

  select p_daily_cap - count(*) into v_room
  from (select distinct e.recipient_id, e.emailed_at
          from public.notification_queue e
         where e.emailed_at > now() - interval '1 day'
           and e.email_state in ('SENDING', 'SENT')) sent;
  if v_room <= 0 then return; end if;

  return query
  with ready as (
    select q.recipient_id as who, min(q.created_at) as since
      from public.notification_queue q
     where q.email_state = 'DUE'
       and q.created_at <= now() - case when q.kind in ('MESSAGE', 'TRIP_MESSAGE')
                                        then interval '5 minutes' else interval '2 minutes' end
     group by q.recipient_id
     order by since
     limit least(p_people, v_room)
  ), taken as (
    update public.notification_queue q
       set email_state = 'SENDING', emailed_at = now()
      from ready
     where q.recipient_id = ready.who and q.email_state = 'DUE'
       and q.created_at <= now() - interval '1 minute'
    returning q.id, q.recipient_id as who, q.kind, q.title, q.body, q.data
  ), tokens as (
    insert into public.email_preferences as ep (profile_id)
    select r.who from ready r
    on conflict (profile_id) do update set profile_id = excluded.profile_id
    returning ep.profile_id, ep.token
  )
  select t.who, u.email::text, coalesce(p.full_name, ''), k.token,
         jsonb_agg(jsonb_build_object('id', t.id, 'kind', t.kind, 'title', t.title,
                                      'body', t.body, 'data', t.data) order by t.id)
    from taken t
    join tokens k on k.profile_id = t.who
    join public.profiles p on p.id = t.who
    join auth.users u on u.id = t.who
   group by t.who, u.email, p.full_name, k.token;
end;
$$;
revoke all on function public.claim_notification_emails(integer, integer)
  from public, anon, authenticated;
grant execute on function public.claim_notification_emails(integer, integer) to service_role;
grant select, insert, update on public.email_preferences to service_role;
