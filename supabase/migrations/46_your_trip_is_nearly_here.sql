-- ============================================================================
-- RoamSquad — "your trip starts in N days", and one thing for cron to call.
--
-- Two milestones, a week out and the day before. The milestone decides only
-- WHEN a reminder goes; the body always states the real number of days left,
-- so a trip created four days before departure says "starts in 4 days"
-- rather than parroting the seven-day milestone that triggered it.
--
-- The window is `<= milestone` rather than `= milestone` on purpose. An exact
-- match means a scheduler that misses its run never sends at all; a trailing
-- window catches up on the next run, and the idempotence check below stops
-- the catch-up turning into a repeat.
-- ============================================================================

create or replace function public.queue_trip_start_reminders()
returns integer
language plpgsql
security definer
set search_path = public
as $$
declare
  v_count integer := 0;
  v_added integer;
  v_milestone integer;
begin
  -- A week out, then the day before. Fired separately so a traveler who joins
  -- late still gets the near one even though the far one has passed.
  foreach v_milestone in array array[7, 1] loop
    with due as (
      select g.id as group_id,
             coalesce(g.trip_title, g.full_name, 'Your trip') as trip,
             (g.trip_start_date - current_date)               as days_left
      from public.profiles g
      where g.profile_type = 'GROUP'
        and g.trip_start_date is not null
        -- Not already departed, and inside this milestone's window.
        and g.trip_start_date >= current_date
        and g.trip_start_date <= current_date + v_milestone
    ),
    queued as (
      insert into public.notification_queue (recipient_id, kind, title, body, data)
      select a.recipient_id,
             'TRIP_STARTING_SOON'::public.notification_kind,
             d.trip,
             case
               when d.days_left = 0 then 'Today is the day.'
               when d.days_left = 1 then 'You leave tomorrow.'
               else 'You leave in ' || d.days_left || ' days.'
             end,
             jsonb_build_object(
               'screen',    'Trip',
               'groupId',   d.group_id,
               -- Keyed on so a run at a later milestone does not resend the
               -- earlier one, and a repeat run sends nothing at all.
               'milestone', v_milestone
             )
      from due d
      join lateral public.trip_audience(d.group_id, null) a on true
      where not exists (
        select 1 from public.notification_queue q
        where q.recipient_id = a.recipient_id
          and q.kind = 'TRIP_STARTING_SOON'::public.notification_kind
          and q.data ->> 'groupId'   = d.group_id::text
          and (q.data ->> 'milestone')::integer = v_milestone
      )
      returning 1
    )
    select count(*)::integer into v_added from queued;

    v_count := v_count + v_added;
  end loop;

  return v_count;
end;
$$;

revoke all on function public.queue_trip_start_reminders() from public, anon, authenticated;

comment on function public.queue_trip_start_reminders() is
  'Enqueues departure reminders a week out and the day before, once per '
  'traveler per milestone. Safe to run repeatedly.';

-- ---------------------------------------------------------------------------
-- One entry point for the scheduler
-- ---------------------------------------------------------------------------
-- Both time-based jobs behind a single call, so cron has one thing to invoke
-- and a new reminder later means editing this body rather than the schedule.
create or replace function public.queue_scheduled_notifications()
returns jsonb
language plpgsql
security definer
set search_path = public
as $$
declare
  v_expiring integer;
  v_starting integer;
begin
  v_expiring := public.queue_expiring_invite_reminders();
  v_starting := public.queue_trip_start_reminders();

  return jsonb_build_object(
    'invite_expiring', v_expiring,
    'trip_starting',   v_starting,
    'total',           v_expiring + v_starting,
    'ran_at',          now()
  );
end;
$$;

revoke all on function public.queue_scheduled_notifications() from public, anon, authenticated;

comment on function public.queue_scheduled_notifications() is
  'Every time-based notification job. Run hourly; it is idempotent, so a '
  'missed run is caught up by the next one and a double run sends nothing '
  'twice. Enqueues only — send-notifications still drains the queue.';

-- ---------------------------------------------------------------------------
-- Scheduling it
-- ---------------------------------------------------------------------------
-- Same shape as 28's drain job: unschedule first so re-running this migration
-- re-points one job rather than stacking a second, and swallow the failure so
-- a stack without pg_cron still migrates.
--
-- Hourly, not per-minute. Both jobs answer questions about days — whether a
-- vote lapses today, whether a trip leaves this week — so a minute of
-- resolution buys nothing and a minute of wasted scans costs something. The
-- drain still runs every minute, so a reminder enqueued here is out within
-- sixty seconds whatever the hour it was queued at.
do $$
begin
  perform cron.unschedule('roamsquad-scheduled-notifications');
exception when others then
  null; -- no such job yet, which is the normal first run
end
$$;

do $$
begin
  perform cron.schedule(
    'roamsquad-scheduled-notifications',
    '0 * * * *',
    $cron$select public.queue_scheduled_notifications()$cron$
  );
exception when others then
  raise notice '[push] could not schedule reminders (%); run queue_scheduled_notifications() manually.', sqlerrm;
end
$$;
