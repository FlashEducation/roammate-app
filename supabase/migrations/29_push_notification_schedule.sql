-- ============================================================================
-- RoamMate: drain the push queue every minute.
--
-- Migration 10 built notification_queue and the send-notifications edge
-- function that drains it, and the function's header documented the
-- pg_cron + pg_net schedule that calls it. That schedule was never
-- committed, so on a fresh project nothing ever calls the function and
-- pushes silently never send. This migration commits it.
--
-- The function's URL and the service role key are deployment facts, not
-- schema, so they are read from Supabase Vault secrets named
-- `send_notifications_url` and `service_role_key`. Create them once per
-- project (dashboard, or):
--
--   select vault.create_secret('https://<ref>.functions.supabase.co/send-notifications',
--                              'send_notifications_url');
--   select vault.create_secret('<service-role-key>', 'service_role_key');
--
-- Guarded on purpose: where pg_cron or pg_net is unavailable (a plain local
-- Postgres, like the one the SQL tests run on), or the secrets are not set
-- yet, this migration is a no-op with a notice instead of a failure, so the
-- migration chain applies everywhere and the schedule appears as soon as a
-- real project is configured.
-- ============================================================================

do $$
declare
  v_url text;
  v_key text;
begin
  if not exists (select 1 from pg_extension where extname = 'pg_cron') then
    raise notice 'pg_cron is not installed; push schedule skipped. Enable pg_cron and pg_net, set the vault secrets named in migration 29, and re-run it.';
    return;
  end if;

  if not exists (select 1 from pg_extension where extname = 'pg_net') then
    raise notice 'pg_net is not installed; push schedule skipped. Enable pg_net, set the vault secrets named in migration 29, and re-run migration 29.';
    return;
  end if;

  if not exists (select 1 from pg_namespace where nspname = 'vault') then
    raise notice 'Vault is not available; push schedule skipped. Set the vault secrets named in migration 29 and re-run it.';
    return;
  end if;

  select decrypted_secret into v_url
  from vault.decrypted_secrets where name = 'send_notifications_url';
  select decrypted_secret into v_key
  from vault.decrypted_secrets where name = 'service_role_key';

  if v_url is null or v_key is null then
    raise notice 'Vault secrets send_notifications_url and service_role_key are not both set; push schedule skipped. Set them and re-run migration 29.';
    return;
  end if;

  -- Idempotent: re-running replaces the job rather than stacking copies.
  if exists (select 1 from cron.job where jobname = 'send-notifications-every-minute') then
    perform cron.unschedule('send-notifications-every-minute');
  end if;

  perform cron.schedule(
    'send-notifications-every-minute',
    '* * * * *',
    format(
      $job$select net.http_post(%L, '{}'::jsonb, '{}'::jsonb,
        jsonb_build_object('Authorization', 'Bearer ' || %L))$job$,
      v_url, v_key
    )
  );
end;
$$;
