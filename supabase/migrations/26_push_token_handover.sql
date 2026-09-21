-- ============================================================================
-- RoamSquad — push tokens must follow the signed-in traveller.
--
-- Expo issues one token per install, not per account. The client upserted it
-- directly, which works until a second person signs in on the same phone: the
-- row already belongs to someone else, the UPDATE arm of the upsert fails the
-- `profile_id = auth.uid()` policy, and the insert raises
--
--   new row violates row level security policy (USING expression)
--
-- The failure is worse than a lost notification. The token stays attached to
-- the previous account, so the person who has since signed out keeps receiving
-- the new user's matches and messages on a phone they no longer hold.
--
-- Reassignment cannot be expressed as a policy — the caller legitimately has
-- no rights over the row they need to take over — so it happens in a
-- security-definer function that only ever writes auth.uid() as the owner.
-- ============================================================================

create or replace function public.register_push_token(p_token text, p_platform text)
returns void
language plpgsql
security definer
set search_path = public
as $$
declare
  v_user uuid := (select auth.uid());
begin
  if v_user is null then
    raise exception 'Not authenticated';
  end if;

  if p_platform not in ('ios', 'android') then
    raise exception 'Unsupported platform: %', p_platform;
  end if;

  insert into public.push_tokens (token, profile_id, platform, last_seen_at)
  values (p_token, v_user, p_platform, now())
  on conflict (token) do update
    set profile_id   = excluded.profile_id,
        platform     = excluded.platform,
        last_seen_at = now();
end;
$$;

-- Sign-out detaches the device so the account stops receiving pushes on it.
-- Scoped to the caller: you can only ever drop a token you currently own.
create or replace function public.unregister_push_token(p_token text)
returns void
language plpgsql
security definer
set search_path = public
as $$
begin
  delete from public.push_tokens
  where token = p_token
    and profile_id = (select auth.uid());
end;
$$;

grant execute on function public.register_push_token(text, text) to authenticated;
grant execute on function public.unregister_push_token(text) to authenticated;
