-- ============================================================================
-- RoamSquad — more than one photo, and control over your own messages.
--
--   * a swipe app with one photo per profile gives people almost nothing to
--     decide on, and the roster made faces matter more still;
--   * anyone could report what you said, but you could not retract it, which
--     is a lopsided arrangement in an app where strangers talk.
-- ============================================================================

-- ---------------------------------------------------------------------------
-- 1. A gallery.
--
-- avatar_url stays as the card's primary image so every existing read keeps
-- working; photos holds the rest, in display order.
-- ---------------------------------------------------------------------------
alter table public.profiles
  add column if not exists photos text[] not null default '{}';

alter table public.profiles drop constraint if exists profiles_photos_limit;
alter table public.profiles
  add constraint profiles_photos_limit check (array_length(photos, 1) is null or array_length(photos, 1) <= 6);

-- ---------------------------------------------------------------------------
-- 2. You can take back what you said.
--
-- The row is kept and its text cleared rather than deleted outright: a message
-- someone reported must not vanish from the moderation queue because its
-- author thought better of it. reports.reported_text already holds its own
-- copy, so the evidence survives either way.
-- ---------------------------------------------------------------------------
alter table public.messages
  add column if not exists deleted_at timestamptz;

-- The content check has to tolerate the empty string a retraction leaves.
alter table public.messages drop constraint if exists messages_content_check;
alter table public.messages
  add constraint messages_content_check
  check (
    (deleted_at is null and char_length(btrim(content)) between 1 and 2000)
    or (deleted_at is not null and char_length(content) = 0)
  );

create or replace function public.retract_message(p_message_id uuid)
returns void
language plpgsql
security definer
set search_path = public
as $$
declare
  v_sender uuid;
begin
  select sender_id into v_sender from public.messages where id = p_message_id;

  if v_sender is null then
    raise exception 'No such message';
  end if;
  if v_sender <> (select auth.uid()) then
    raise exception 'You can only take back your own messages';
  end if;

  update public.messages
  set content = '', deleted_at = now()
  where id = p_message_id and deleted_at is null;
end;
$$;

revoke all on function public.retract_message(uuid) from public;
grant execute on function public.retract_message(uuid) to authenticated;

-- Direct deletes are no longer the way to remove a message; retracting is, so
-- that a reported message cannot be erased from under a moderator.
drop policy if exists "senders delete their own messages" on public.messages;
revoke delete on public.messages from authenticated;
