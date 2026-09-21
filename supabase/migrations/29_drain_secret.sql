-- ============================================================================
-- RoamSquad — give the drain its own credential.
--
-- 28 had the scheduler present the service-role key, matching what the edge
-- function reads from SUPABASE_SERVICE_ROLE_KEY. That value is not knowable
-- from outside: on a project using new-style API keys the platform injects a
-- different key than the legacy `service_role` JWT the dashboard shows, so the
-- drain returned 403 with a key that was, by every visible measure, correct.
--
-- The scheduler only needs to say "drain now". It should not be carrying a
-- credential that grants full database access if it leaks. So it now presents
-- DRAIN_SECRET — a value we set on both sides, and nothing else can use.
--
--   supabase secrets set DRAIN_SECRET=<value>        -- the function's side
--   select vault.create_secret('<value>', 'roammate_drain_secret');
--
-- The old secret name still works, so an environment set up under 28 keeps
-- running until it is moved over.
-- ============================================================================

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
  from vault.decrypted_secrets where name = 'roammate_drain_secret';

  if v_key is null then
    select decrypted_secret into v_key
    from vault.decrypted_secrets where name = 'roammate_service_role_key';
  end if;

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
