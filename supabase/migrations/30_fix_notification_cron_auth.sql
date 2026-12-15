-- ============================================================================
-- RoamMate: fix the push drain schedule.
--
-- Migration 29 scheduled the every-minute drain presenting the project
-- service key in the Authorization header. That no longer works on this
-- project: it uses Supabase's newer API key system, where the edge
-- runtime's injected service key is a platform-managed sb_ secret whose
-- value cannot be retrieved (it matches neither the legacy service_role
-- JWT nor the account-visible sb_ secret key), and the API gateway
-- rejects sb_ keys for function invocation. Every scheduled call failed
-- authentication and notification_queue never drained.
--
-- The drain now authenticates with a dedicated secret instead:
--   * generated once and stored in Vault as `notification_drain_secret`
--   * set as the NOTIFICATION_DRAIN_SECRET function secret
--   * presented by this cron job in the x-drain-secret header
-- The send-notifications function accepts that header (and still accepts
-- the service key where it can be presented, for manual operations).
--
-- Guarded like migration 29: where pg_cron, pg_net, Vault, or the secrets
-- are unavailable, this is a no-op with a notice instead of a failure.
-- ============================================================================

do $$
declare
  v_url text;
  v_secret text;
begin
  if not exists (select 1 from pg_extension where extname = 'pg_cron') then
    raise notice 'pg_cron is not installed; push schedule fix skipped.';
    return;
  end if;

  if not exists (select 1 from pg_extension where extname = 'pg_net') then
    raise notice 'pg_net is not installed; push schedule fix skipped.';
    return;
  end if;

  if not exists (select 1 from pg_namespace where nspname = 'vault') then
    raise notice 'Vault is not available; push schedule fix skipped.';
    return;
  end if;

  select decrypted_secret into v_url
  from vault.decrypted_secrets where name = 'send_notifications_url';
  select decrypted_secret into v_secret
  from vault.decrypted_secrets where name = 'notification_drain_secret';

  if v_url is null or v_secret is null then
    raise notice 'Vault secrets send_notifications_url and notification_drain_secret are not both set; push schedule fix skipped.';
    return;
  end if;

  if exists (select 1 from cron.job where jobname = 'send-notifications-every-minute') then
    perform cron.unschedule('send-notifications-every-minute');
  end if;

  perform cron.schedule(
    'send-notifications-every-minute',
    '* * * * *',
    format(
      $job$select net.http_post(%L, '{}'::jsonb, '{}'::jsonb,
        jsonb_build_object('x-drain-secret', %L))$job$,
      v_url, v_secret
    )
  );
end;
$$;
