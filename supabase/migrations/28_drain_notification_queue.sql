-- ============================================================================
-- RoamSquad — actually deliver what the triggers queue.
--
-- The triggers enqueue and `send-notifications` delivers, but that function
-- runs only when something calls it. Nothing did: the queue filled and no
-- notification was ever delivered on the hosted project.
--
-- This schedules the drain once a minute. A minute of latency is the right
-- trade — delivery must never sit inside the transaction that caused it, or a
-- slow push provider could hang somebody's message.
--
-- The function checks the service-role key, so the scheduler has to present
-- it. That key is NOT in this file and never should be: both values are read
-- from Vault at call time, by name.
--
-- Set them once per environment, in the SQL editor (values never leave the
-- dashboard):
--
--   select vault.create_secret(
--     'https://<project-ref>.functions.supabase.co/send-notifications',
--     'roammate_functions_url');
--   select vault.create_secret('<service-role-key>', 'roammate_service_role_key');
--
-- With either secret missing the drain is a silent no-op, which is what keeps
-- local development and the SQL tests working with no push backend at all.
-- ============================================================================

do $$
begin
  create extension if not exists pg_cron;
exception when others then
  raise notice '[push] pg_cron unavailable (%); the queue will not drain here.', sqlerrm;
end
$$;

do $$
begin
  create extension if not exists pg_net with schema extensions;
exception when others then
  raise notice '[push] pg_net unavailable (%); the queue will not drain here.', sqlerrm;
end
$$;

-- The drain is not callable by users: `private` has no grants, so only the
-- table owner and the service role reach it, and cron runs as the owner.
create schema if not exists private;
revoke all on schema private from public, anon, authenticated;

-- ---------------------------------------------------------------------------
-- The drain.
--
-- Fire-and-forget: pg_net queues the request and a background worker sends it,
-- so the cron tick never waits on the network. Every failure path is swallowed
-- — a scheduler that throws stops being a scheduler.
-- ---------------------------------------------------------------------------
create or replace function private.drain_notifications()
returns void
language plpgsql
security definer
set search_path = public, extensions
as $$
declare
  v_url text;
  v_key text;
begin
  select decrypted_secret into v_url
  from vault.decrypted_secrets where name = 'roammate_functions_url';

  select decrypted_secret into v_key
  from vault.decrypted_secrets where name = 'roammate_service_role_key';

  if v_url is null or v_key is null then
    return;
  end if;

  perform net.http_post(
    url := v_url,
    headers := jsonb_build_object(
      'Content-Type', 'application/json',
      'Authorization', 'Bearer ' || v_key
    ),
    body := '{}'::jsonb,
    timeout_milliseconds := 10000
  );
exception
  when others then
    raise warning '[push] drain failed: %', sqlerrm;
end;
$$;

-- ---------------------------------------------------------------------------
-- Every minute. Re-running this migration re-points the same job rather than
-- stacking a second one.
-- ---------------------------------------------------------------------------
do $$
begin
  perform cron.unschedule('drain-notifications');
exception when others then
  null; -- no such job yet, which is the normal first run
end
$$;

do $$
begin
  perform cron.schedule(
    'drain-notifications',
    '* * * * *',
    $cron$select private.drain_notifications()$cron$
  );
exception when others then
  raise notice '[push] could not schedule the drain (%); run it manually.', sqlerrm;
end
$$;
