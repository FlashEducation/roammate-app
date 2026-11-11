-- ============================================================================
-- RoamSquad — where an invitation is sent from, and where its link leads.
--
-- 48 reads two addresses from Vault and does nothing without them:
--
--   roammate_email_function_url   where the drain posts to send queued mail
--   roammate_invite_base_url      what the link in the email starts with
--
-- 28 and 29 kept their Vault values out of the repository, rightly: those are
-- credentials. These two are not. One is the public URL of a deployed function
-- and the other is the public address of the invitation page, and leaving them
-- to be typed into a dashboard by hand is how the invitation pipeline stayed
-- switched off after everything else about it was built.
--
-- Each is created if absent and corrected if it already exists with another
-- value, so running this after an earlier hand-made entry does not fail on
-- the duplicate name or leave a stale address in place.
--
-- The drain still needs roammate_drain_secret, which IS a credential and
-- stays out of here. On a local stack that secret is absent, so the drain
-- remains a no-op there and nothing local ever posts to the hosted function.
-- ============================================================================

do $$
declare
  v_pairs constant text[][] := array[
    ['roammate_email_function_url',
     'https://hgdprgysrgesanbyrcps.functions.supabase.co/send-invite-emails'],
    ['roammate_invite_base_url',
     'https://flasheducation.github.io/roamsquad-invite']
  ];
  v_pair text[];
  v_id   uuid;
  v_now  text;
begin
  foreach v_pair slice 1 in array v_pairs loop
    select id into v_id from vault.secrets where name = v_pair[1];

    if v_id is null then
      perform vault.create_secret(v_pair[2], v_pair[1]);
      raise notice '[invite] vault: created %', v_pair[1];
    else
      select decrypted_secret into v_now
      from vault.decrypted_secrets where id = v_id;

      if v_now is distinct from v_pair[2] then
        perform vault.update_secret(v_id, v_pair[2]);
        raise notice '[invite] vault: corrected %', v_pair[1];
      else
        raise notice '[invite] vault: % already set', v_pair[1];
      end if;
    end if;
  end loop;
exception when others then
  -- No Vault here (a plain Postgres running the SQL tests). The pipeline is
  -- simply off in that environment, as it was before.
  raise notice '[invite] vault unavailable (%); addresses not set', sqlerrm;
end
$$;
