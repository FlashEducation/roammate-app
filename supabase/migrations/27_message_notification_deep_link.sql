-- ============================================================================
-- RoamSquad — a message notification opens the conversation it came from.
--
-- The payload carried only `matchId`, but the Chat route also needs the
-- partner's id, name and avatar, so tapping a message notification could only
-- drop the reader on the Messages list and let them find the thread again.
-- For the notification that exists precisely to pull someone back into a
-- conversation, that is the wrong landing.
--
-- The sender is the partner, from the recipient's side, and the trigger
-- already has them — so the identity travels with the notification and the
-- client can route straight to the thread.
-- ============================================================================

create or replace function public.queue_message_notification()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
declare
  v_sender    public.profiles;
  v_trip_title text;
begin
  select * into v_sender from public.profiles where id = new.sender_id;

  if new.group_id is not null then
    select coalesce(trip_title, full_name, 'your trip') into v_trip_title
    from public.profiles where id = new.group_id;

    insert into public.notification_queue (recipient_id, kind, title, body, data)
    select
      member_id,
      'TRIP_MESSAGE'::public.notification_kind,
      v_trip_title,
      coalesce(v_sender.full_name, 'Someone') || ': ' || left(new.content, 120),
      jsonb_build_object('screen', 'Trip', 'groupId', new.group_id)
    from public.trip_members
    where group_id = new.group_id and member_id <> new.sender_id

    union all

    -- The organizer is a member of their own trip without a roster row.
    select
      new.group_id,
      'TRIP_MESSAGE'::public.notification_kind,
      v_trip_title,
      coalesce(v_sender.full_name, 'Someone') || ': ' || left(new.content, 120),
      jsonb_build_object('screen', 'Trip', 'groupId', new.group_id)
    where new.group_id <> new.sender_id;

    return new;
  end if;

  insert into public.notification_queue (recipient_id, kind, title, body, data)
  select
    case when m.user1_id = new.sender_id then m.user2_id else m.user1_id end,
    'MESSAGE',
    coalesce(v_sender.full_name, 'Someone'),
    left(new.content, 120),
    jsonb_build_object(
      'screen',        'Chat',
      'matchId',       new.match_id,
      'partnerId',     v_sender.id,
      'partnerName',   coalesce(v_sender.full_name, 'Traveller'),
      'partnerAvatar', v_sender.avatar_url
    )
  from public.matches m
  where m.id = new.match_id;

  return new;
end;
$$;

drop trigger if exists on_message_notify on public.messages;
create trigger on_message_notify
  after insert on public.messages
  for each row execute function public.queue_message_notification();
