-- ============================================================================
-- RoamSquad — the triggers behind 43's notification kinds.
--
-- Also fixes an existing gap: notify_trip_invite fans out to `trip_members`,
-- which never holds the organizer. On a trip with no crew yet the only person
-- who can answer a join request was the one person not told about it.
-- ============================================================================

-- ---------------------------------------------------------------------------
-- Helper: everyone who should hear about a trip
-- ---------------------------------------------------------------------------
-- The crew plus the organizer, minus whoever is being talked about, minus
-- anyone either side has blocked. Every trigger below funnels through this so
-- the "who gets told" rule lives in one place rather than four.
create or replace function public.trip_audience(
  p_group_id uuid,
  p_exclude  uuid default null
)
returns table (recipient_id uuid)
language sql
stable
security definer
set search_path = public
as $$
  select r.id
  from (
    select tm.member_id as id from public.trip_members tm where tm.group_id = p_group_id
    union
    select p_group_id
    union
    select g.organizer_id from public.profiles g
     where g.id = p_group_id and g.organizer_id is not null
  ) r
  where r.id is distinct from p_exclude
    and not exists (
      select 1 from public.blocks b
      where (b.blocker_id = r.id and b.blocked_id = p_exclude)
         or (b.blocker_id = p_exclude and b.blocked_id = r.id)
    );
$$;

grant execute on function public.trip_audience(uuid, uuid) to authenticated;

-- ---------------------------------------------------------------------------
-- Someone came aboard
-- ---------------------------------------------------------------------------
create or replace function public.notify_trip_member_joined()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
declare
  v_trip text;
  v_who  text;
begin
  select coalesce(trip_title, full_name, 'your trip') into v_trip
  from public.profiles where id = new.group_id;
  select coalesce(full_name, 'A traveler') into v_who
  from public.profiles where id = new.member_id;

  -- Everyone already on the trip hears who is coming. The new arrival does
  -- not: they already know, and they get TRIP_INVITE_SETTLED.
  insert into public.notification_queue (recipient_id, kind, title, body, data)
  select a.recipient_id,
         'TRIP_MEMBER_JOINED'::public.notification_kind,
         v_trip,
         v_who || ' is coming along.',
         jsonb_build_object('screen', 'Trip', 'groupId', new.group_id)
  from public.trip_audience(new.group_id, new.member_id) a;

  return new;
end;
$$;

drop trigger if exists on_trip_member_joined on public.trip_members;
create trigger on_trip_member_joined
  after insert on public.trip_members
  for each row execute function public.notify_trip_member_joined();

-- ---------------------------------------------------------------------------
-- Someone left
-- ---------------------------------------------------------------------------
create or replace function public.notify_trip_member_left()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
declare
  v_trip text;
  v_who  text;
begin
  select coalesce(trip_title, full_name, 'your trip') into v_trip
  from public.profiles where id = old.group_id;
  select coalesce(full_name, 'A traveler') into v_who
  from public.profiles where id = old.member_id;

  -- A trip being deleted cascades its roster away; that is not news.
  if not exists (select 1 from public.profiles where id = old.group_id) then
    return old;
  end if;

  insert into public.notification_queue (recipient_id, kind, title, body, data)
  select a.recipient_id,
         'TRIP_MEMBER_LEFT'::public.notification_kind,
         v_trip,
         v_who || ' is no longer on this trip.',
         jsonb_build_object('screen', 'Trip', 'groupId', old.group_id)
  from public.trip_audience(old.group_id, old.member_id) a;

  return old;
end;
$$;

drop trigger if exists on_trip_member_left on public.trip_members;
create trigger on_trip_member_left
  after delete on public.trip_members
  for each row execute function public.notify_trip_member_left();

-- ---------------------------------------------------------------------------
-- The trip itself changed
-- ---------------------------------------------------------------------------
-- Only the facts people plan around. A changed bio or photo is not worth a
-- push; a changed departure date is, because somebody has a flight.
create or replace function public.notify_trip_updated()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
declare
  v_trip    text := coalesce(new.trip_title, new.full_name, 'your trip');
  v_changes text[] := '{}';
  v_body    text;
begin
  if new.profile_type <> 'GROUP' then
    return new;
  end if;

  if new.trip_start_date is distinct from old.trip_start_date
     or new.trip_end_date is distinct from old.trip_end_date then
    v_changes := v_changes || 'the dates'::text;
  end if;

  if new.destinations is distinct from old.destinations then
    v_changes := v_changes || 'where it goes'::text;
  end if;

  if new.trip_title is distinct from old.trip_title then
    v_changes := v_changes || 'the name'::text;
  end if;

  if array_length(v_changes, 1) is null then
    return new;
  end if;

  v_body := 'The organizer changed ' || array_to_string(v_changes, ' and ') || '.';

  -- The organizer made the change, so they are not told about it.
  insert into public.notification_queue (recipient_id, kind, title, body, data)
  select a.recipient_id,
         'TRIP_UPDATED'::public.notification_kind,
         v_trip,
         v_body,
         jsonb_build_object('screen', 'Trip', 'groupId', new.id)
  from public.trip_audience(new.id, coalesce(new.organizer_id, new.id)) a;

  return new;
end;
$$;

drop trigger if exists on_trip_updated on public.profiles;
create trigger on_trip_updated
  after update on public.profiles
  for each row
  when (
    old.trip_start_date is distinct from new.trip_start_date
    or old.trip_end_date is distinct from new.trip_end_date
    or old.destinations  is distinct from new.destinations
    or old.trip_title    is distinct from new.trip_title
  )
  execute function public.notify_trip_updated();

-- ---------------------------------------------------------------------------
-- A vote about to lapse
-- ---------------------------------------------------------------------------
-- Not a trigger: nothing happens in the database when time passes. Call this
-- on a schedule. It nudges only the people who have not voted, once per
-- invite, and only inside the final day.
create or replace function public.queue_expiring_invite_reminders()
returns integer
language plpgsql
security definer
set search_path = public
as $$
declare
  v_count integer;
begin
  with due as (
    select i.id, i.group_id, i.solo_id,
           coalesce(g.trip_title, g.full_name, 'your trip') as trip,
           coalesce(p.full_name, 'a traveler')              as who
    from public.trip_invites i
    join public.profiles g on g.id = i.group_id
    join public.profiles p on p.id = i.solo_id
    where i.status = 'PENDING'
      and i.expires_at > now()
      and i.expires_at <= now() + interval '24 hours'
  ),
  queued as (
    insert into public.notification_queue (recipient_id, kind, title, body, data)
    select a.recipient_id,
           'TRIP_INVITE_EXPIRING'::public.notification_kind,
           d.trip,
           'The vote on ' || d.who || ' closes within a day.',
           jsonb_build_object('screen', 'TripVotes', 'inviteId', d.id)
    from due d
    join lateral public.trip_audience(d.group_id, d.solo_id) a on true
    where not exists (
      -- Already voted: nothing to chase.
      select 1 from public.trip_invite_votes v
      where v.invite_id = d.id and v.voter_id = a.recipient_id
    )
    and not exists (
      -- Already nudged for this invite.
      select 1 from public.notification_queue q
      where q.recipient_id = a.recipient_id
        and q.kind = 'TRIP_INVITE_EXPIRING'::public.notification_kind
        and q.data ->> 'inviteId' = d.id::text
    )
    returning 1
  )
  select count(*)::integer into v_count from queued;

  return v_count;
end;
$$;

revoke all on function public.queue_expiring_invite_reminders() from public, anon, authenticated;

comment on function public.queue_expiring_invite_reminders() is
  'Enqueues one reminder per unvoted invite in its last 24 hours. Run on a '
  'schedule, e.g. hourly via pg_cron, alongside the queue drain.';

-- ---------------------------------------------------------------------------
-- Fix: the organizer was missing from invite notifications
-- ---------------------------------------------------------------------------
-- notify_trip_invite selected from trip_members, which never holds the
-- organizer. On a trip with no crew yet, the person who has to answer the
-- request was the only person not told it existed.
create or replace function public.notify_trip_invite()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
declare
  v_trip text;
  v_solo text;
begin
  select coalesce(trip_title, full_name, 'your trip') into v_trip
  from public.profiles where id = new.group_id;
  select coalesce(full_name, 'Someone') into v_solo
  from public.profiles where id = new.solo_id;

  insert into public.notification_queue (recipient_id, kind, title, body, data)
  select a.recipient_id,
         'TRIP_INVITE'::public.notification_kind,
         v_trip,
         case when new.initiated_by = 'SOLO'
              then v_solo || ' wants to join. You decide together.'
              else 'Your trip proposed ' || v_solo || '. Have your say.'
         end,
         jsonb_build_object('screen', 'TripVotes', 'inviteId', new.id)
  from public.trip_audience(new.group_id, new.solo_id) a;

  return new;
end;
$$;
