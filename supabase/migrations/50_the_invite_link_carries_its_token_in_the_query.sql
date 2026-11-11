-- ============================================================================
-- RoamSquad — the invitation link carries its token in the query string.
--
-- 48 built the link as <base>/<token>, which assumed whatever served the page
-- could answer any path. The page turned out to need a plain static host:
-- Supabase rewrites HTML returned by an edge function to text/plain on its
-- default domain, so the function that was going to serve it would have shown
-- recipients the page's source. A static host has one file at one address,
-- and <base>/<token> there is a 404.
--
-- So the link is now <base>/?token=<token>. The page already reads the token
-- from either place, and so does the app, which means a future host that can
-- route paths loses nothing. Only the link-building line changes.
--
-- roammate_invite_base_url should be the page's own address with no token
-- part, for example https://flasheducation.github.io/roamsquad-invite
-- ============================================================================

create or replace function public.enqueue_trip_email_invite()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
declare
  v_trip      text;
  v_inviter   text;
  v_base      text;
  v_link      text;
  v_subject   text;
begin
  select coalesce(trip_title, full_name, 'a trip') into v_trip
  from public.profiles where id = new.group_id;

  select coalesce(full_name, 'A traveler') into v_inviter
  from public.profiles where id = new.invited_by;

  -- Set once per environment. Without it the link would be broken, so the
  -- invitation is not queued at all rather than sent half-formed.
  begin
    select decrypted_secret into v_base
    from vault.decrypted_secrets where name = 'roammate_invite_base_url';
  exception when others then
    v_base := null;
  end;

  if v_base is null or btrim(v_base) = '' then
    raise warning '[invite] roammate_invite_base_url is not set; nothing queued for %', new.email;
    return new;
  end if;

  -- The token rides in the query string, not the path. A static host serves
  -- one file at one address, and a path it has never heard of is a 404.
  v_link := rtrim(v_base, '/') || '/?token=' || new.token;
  v_subject := v_inviter || ' invited you to ' || v_trip;

  insert into public.email_queue (to_email, subject, body_text, body_html)
  values (
    new.email,
    v_subject,
    v_inviter || ' invited you to join "' || v_trip || '" on RoamSquad.' || E'\n\n'
      || 'Open this link to accept:' || E'\n' || v_link || E'\n\n'
      || 'The invitation expires in 14 days. If you were not expecting this, ignore it.',
    '<p>' || v_inviter || ' invited you to join <strong>' || v_trip
      || '</strong> on RoamSquad.</p>'
      || '<p><a href="' || v_link || '">Accept the invitation</a></p>'
      || '<p style="color:#64748b;font-size:12px">The invitation expires in 14 days. '
      || 'If you were not expecting this, ignore it.</p>'
  );

  return new;
end;
$$;
