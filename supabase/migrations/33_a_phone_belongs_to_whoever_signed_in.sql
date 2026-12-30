-- ============================================================================
-- RoamMate: a phone's notifications follow whoever is signed in on it.
--
-- A push token names an install, not a person. Signing out deletes the row, but
-- a session can also end without that (offline sign-out, an expired session),
-- and the next person to sign in on the phone could not take the row over: the
-- update policy only lets an owner touch it. They got no notifications, and the
-- previous traveler's kept arriving on a phone that was no longer theirs.
--
-- Holding the token is what proves it is your phone: it comes from the device
-- and no client can read anybody else's.
-- ============================================================================

create or replace function public.claim_push_token(p_token text, p_platform text)
returns void
language plpgsql
security definer
set search_path = public
as $$
begin
  if auth.uid() is null then
    raise exception 'Not signed in' using errcode = '42501';
  end if;

  if p_token is null or p_token !~ '^Expo(nent)?PushToken\[.+\]$' then
    raise exception 'Not a push token' using errcode = '22023';
  end if;

  insert into public.push_tokens (token, profile_id, platform, last_seen_at)
  values (p_token, auth.uid(), p_platform, now())
  on conflict (token) do update
    set profile_id = excluded.profile_id,
        platform = excluded.platform,
        last_seen_at = excluded.last_seen_at;
end;
$$;

revoke all on function public.claim_push_token(text, text) from public, anon;
grant execute on function public.claim_push_token(text, text) to authenticated;
