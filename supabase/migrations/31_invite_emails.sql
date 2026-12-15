-- ============================================================================
-- RoamMate: the email half of a personal invitation.
--
-- Migration 27 made an invitation a push notification. Luke asked for the
-- invited traveler to also get an email that leads them into the app to
-- see the trip and its members and decide. This adds that: an AFTER INSERT
-- trigger on trip_personal_invites posts the invite id over pg_net to the
-- send-invite-email edge function, which looks everything up and sends
-- through Resend.
--
-- pg_net is fire-and-forget, so an email problem can never fail or slow
-- the invite itself. And the trigger is guarded the way migrations 29
-- and 30 are: where pg_net, Vault, or the secrets are unavailable, it is
-- a no-op with a notice instead of a failure.
--
-- Caller auth follows the migration 30 lesson. On this project the edge
-- runtime's injected service key is a platform-managed sb_ secret that
-- no database-side caller can present, so the trigger authenticates with
-- a dedicated secret instead:
--   * generated once and stored in Vault as `invite_email_secret`
--   * set as the INVITE_EMAIL_SECRET function secret
--   * presented here in the x-email-secret header
-- The function URL is read from the Vault secret `invite_email_url`.
-- ============================================================================

create or replace function public.request_personal_invite_email()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
declare
  v_url text;
  v_secret text;
begin
  if not exists (select 1 from pg_extension where extname = 'pg_net') then
    raise notice 'pg_net is not installed; invite email skipped.';
    return new;
  end if;

  if not exists (select 1 from pg_namespace where nspname = 'vault') then
    raise notice 'Vault is not available; invite email skipped.';
    return new;
  end if;

  select decrypted_secret into v_url
  from vault.decrypted_secrets where name = 'invite_email_url';
  select decrypted_secret into v_secret
  from vault.decrypted_secrets where name = 'invite_email_secret';

  if v_url is null or v_secret is null then
    raise notice 'Vault secrets invite_email_url and invite_email_secret are not both set; invite email skipped.';
    return new;
  end if;

  perform net.http_post(
    v_url,
    jsonb_build_object('invite_id', new.id),
    '{}'::jsonb,
    jsonb_build_object('x-email-secret', v_secret)
  );

  return new;
end;
$$;

drop trigger if exists on_personal_invite_email on public.trip_personal_invites;
create trigger on_personal_invite_email
  after insert on public.trip_personal_invites
  for each row
  when (new.status = 'PENDING')
  execute function public.request_personal_invite_email();
