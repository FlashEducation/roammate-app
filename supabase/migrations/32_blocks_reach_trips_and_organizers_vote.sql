-- ============================================================================
-- RoamMate — a block that reaches trips, reports that keep their evidence, and
-- an organizer whose vote counts.
--
--   * Blocking only ever deleted the match. Two people sharing a trip still
--     read each other in its thread. Now: if one of them organizes the trip,
--     the other leaves it; if both are travelers on somebody else's trip,
--     neither may evict the other, so each stops receiving what the other says.
--   * Report-and-block deleted the match, and with it the conversation the
--     report was about. A report now copies the recent messages as it is filed.
--   * The organizer could vote on a request but was not counted: a solo ask on
--     an empty trip carried with nobody consulted, and the organizer's "no"
--     was ignored. They are a voter now. Inviting somebody is still their yes.
--
-- No function changes its signature, so released app builds keep working.
-- ============================================================================

-- ---------------------------------------------------------------------------
-- 1. Blocks reach shared trips.
-- ---------------------------------------------------------------------------
create or replace function public.is_blocked_pair(p_a uuid, p_b uuid)
returns boolean
language sql
stable
security definer
set search_path = public
as $$
  select exists (
    select 1 from public.blocks b
    where (b.blocker_id = p_a and b.blocked_id = p_b)
       or (b.blocker_id = p_b and b.blocked_id = p_a)
  );
$$;

-- Not for clients: it would tell anyone who has blocked whom.
revoke all on function public.is_blocked_pair(uuid, uuid) from public;

create or replace function public.handle_block()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
begin
  delete from public.matches m
  where (m.user1_id = new.blocker_id and m.user2_id = new.blocked_id)
     or (m.user1_id = new.blocked_id and m.user2_id = new.blocker_id);

  -- Whichever of the two organizes a trip, the other one leaves it.
  delete from public.trip_members tm
  using public.trips t
  where t.id = tm.group_id
    and (
      (t.organizer_id = new.blocker_id and tm.member_id = new.blocked_id)
      or (t.organizer_id = new.blocked_id and tm.member_id = new.blocker_id)
    );

  return new;
end;
$$;

-- Blocks made before this migration get the same treatment.
delete from public.trip_members tm
using public.trips t, public.blocks b
where t.id = tm.group_id
  and (
    (t.organizer_id = b.blocker_id and tm.member_id = b.blocked_id)
    or (t.organizer_id = b.blocked_id and tm.member_id = b.blocker_id)
  );

-- Realtime checks this policy too, so it covers live messages as well.
drop policy if exists "participants read match messages" on public.messages;
create policy "participants read match messages"
  on public.messages for select
  to authenticated
  using (
    (match_id is not null and public.is_match_participant(match_id, (select auth.uid())))
    or (group_id is not null
        and public.is_trip_member(group_id, (select auth.uid()))
        and not public.is_blocked_with(sender_id))
  );

create or replace function public.queue_message_notification()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
declare
  v_sender_name text;
  v_trip_title  text;
  v_organizer   uuid;
begin
  select coalesce(full_name, 'Someone') into v_sender_name
  from public.profiles where id = new.sender_id;

  if new.group_id is not null then
    select coalesce(t.title, o.full_name, 'your trip'), t.organizer_id
      into v_trip_title, v_organizer
    from public.trips t
    join public.profiles o on o.id = t.organizer_id
    where t.id = new.group_id;

    insert into public.notification_queue (recipient_id, kind, title, body, data)
    select
      member_id,
      'TRIP_MESSAGE'::public.notification_kind,
      v_trip_title,
      v_sender_name || ': ' || left(new.content, 120),
      jsonb_build_object('screen', 'Trip', 'groupId', new.group_id)
    from public.trip_members
    where group_id = new.group_id and member_id <> new.sender_id
      and not public.is_blocked_pair(member_id, new.sender_id)

    union all

    -- The organizer is a member of their own trip without a roster row.
    select
      v_organizer,
      'TRIP_MESSAGE'::public.notification_kind,
      v_trip_title,
      v_sender_name || ': ' || left(new.content, 120),
      jsonb_build_object('screen', 'Trip', 'groupId', new.group_id)
    where v_organizer is not null and v_organizer <> new.sender_id
      and not public.is_blocked_pair(v_organizer, new.sender_id);

    return new;
  end if;

  insert into public.notification_queue (recipient_id, kind, title, body, data)
  select
    case when m.user1_id = new.sender_id then m.user2_id else m.user1_id end,
    'MESSAGE',
    v_sender_name,
    left(new.content, 120),
    jsonb_build_object('screen', 'Chat', 'matchId', new.match_id)
  from public.matches m
  where m.id = new.match_id;

  return new;
end;
$$;

-- ---------------------------------------------------------------------------
-- 2. A report keeps the conversation it is about.
-- ---------------------------------------------------------------------------
alter table public.reports
  add column if not exists trip_id uuid references public.trips (id) on delete set null,
  add column if not exists conversation jsonb;

create or replace function public.attach_report_conversation()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
begin
  -- Always taken from the messages themselves, never from the client.
  select jsonb_agg(
           jsonb_build_object(
             'message_id', recent.id,
             'sender_id', recent.sender_id,
             'content', recent.content,
             'sent_at', recent.created_at)
           order by recent.created_at)
    into new.conversation
  from (
    select msg.id, msg.sender_id, msg.content, msg.created_at
    from public.messages msg
    where msg.sender_id in (new.reporter_id, new.reported_id)
      and (
        msg.match_id in (
          select m.id from public.matches m
          where (m.user1_id = new.reporter_id and m.user2_id = new.reported_id)
             or (m.user1_id = new.reported_id and m.user2_id = new.reporter_id)
        )
        or (msg.group_id = new.trip_id
            and public.is_trip_member(new.trip_id, new.reporter_id))
      )
    order by msg.created_at desc
    limit 50
  ) recent;

  return new;
end;
$$;

revoke all on function public.attach_report_conversation() from public;

drop trigger if exists on_report_filed on public.reports;
create trigger on_report_filed
  before insert on public.reports
  for each row execute function public.attach_report_conversation();

-- ---------------------------------------------------------------------------
-- 3. The organizer is a voter.
-- ---------------------------------------------------------------------------

-- Who must answer a proposal, and what each has said (null: not yet).
create or replace function public.trip_invite_voters(p_invite_id uuid)
returns table (voter_id uuid, approve boolean)
language sql
stable
security definer
set search_path = public
as $$
  select t.organizer_id,
         coalesce(
           (select v.approve from public.trip_invite_votes v
             where v.invite_id = i.id and v.voter_id = t.organizer_id),
           case when exists (
             select 1 from public.trip_personal_invites pi
             where pi.trip_id = i.group_id and pi.invitee_id = i.solo_id
               and pi.status = 'ACCEPTED'
           ) or exists (
             select 1 from public.swipes s
             where s.swiper_id = i.group_id and s.target_id = i.solo_id
               and s.direction = 'LIKE'
           ) then true end
         )
  from public.trip_invites i
  join public.trips t on t.id = i.group_id
  where i.id = p_invite_id

  union all

  select tm.member_id,
         (select v.approve from public.trip_invite_votes v
           where v.invite_id = i.id and v.voter_id = tm.member_id)
  from public.trip_invites i
  join public.trip_members tm on tm.group_id = i.group_id
  where i.id = p_invite_id;
$$;

revoke all on function public.trip_invite_voters(uuid) from public;

create or replace function public.resolve_trip_invite(p_invite_id uuid)
returns void
language plpgsql
security definer
set search_path = public
as $$
declare
  v_group     uuid;
  v_solo      uuid;
  v_status    public.trip_invite_status;
  v_expires   timestamptz;
  v_required  integer;
  v_approvals integer;
  v_declines  integer;
  v_legacy    boolean;
begin
  select group_id, solo_id, status, expires_at
    into v_group, v_solo, v_status, v_expires
  from public.trip_invites where id = p_invite_id;

  if v_status is distinct from 'PENDING' then
    return;
  end if;

  if v_expires <= now() then
    update public.trip_invites set status = 'EXPIRED', resolved_at = now()
    where id = p_invite_id;
    return;
  end if;

  -- Everyone aboard votes, the organizer included. An organizer who invited
  -- this traveler has already said yes, unless they then voted no.
  select count(*),
         count(*) filter (where voter.approve),
         count(*) filter (where not voter.approve)
    into v_required, v_approvals, v_declines
  from public.trip_invite_voters(p_invite_id) voter;

  if v_declines > 0 then
    update public.trip_invites set status = 'DECLINED', resolved_at = now()
    where id = p_invite_id;
    return;
  end if;

  if v_approvals >= v_required then
    update public.trip_invites set status = 'APPROVED', resolved_at = now()
    where id = p_invite_id;

    v_legacy := exists (
      select 1 from public.profiles
      where id = v_group and profile_type = 'GROUP'
    );

    if v_legacy then
      -- The original finish: the group's like lands, and the traveler's own
      -- like is re-fired so the swipe trigger completes the join.
      insert into public.swipes (swiper_id, target_id, direction)
      values (v_group, v_solo, 'LIKE')
      on conflict (swiper_id, target_id) do nothing;

      update public.swipes
      set created_at = created_at
      where swiper_id = v_solo and target_id = v_group and direction = 'LIKE';
    else
      -- No profile to swipe with: the approval IS the join.
      perform public.complete_trip_join(v_group, v_solo);
    end if;
  end if;
end;
$$;

revoke all on function public.resolve_trip_invite(uuid) from public;

create or replace function public.notify_trip_invite()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
declare
  v_trip text;
  v_solo text;
begin
  if new.status is distinct from 'PENDING' then
    return new;
  end if;

  select coalesce(t.title, o.full_name, 'your trip') into v_trip
  from public.trips t
  join public.profiles o on o.id = t.organizer_id
  where t.id = new.group_id;
  select coalesce(full_name, 'Someone') into v_solo
  from public.profiles where id = new.solo_id;

  insert into public.notification_queue (recipient_id, kind, title, body, data)
  select
    voter.voter_id,
    'TRIP_INVITE'::public.notification_kind,
    v_trip,
    v_solo || ' wants to join. Nobody is added until everyone aboard agrees.',
    jsonb_build_object('screen', 'TripVotes', 'inviteId', new.id)
  from public.trip_invite_voters(new.id) voter
  where voter.approve is null
    and voter.voter_id <> new.solo_id
    and not public.is_blocked_pair(voter.voter_id, new.solo_id);

  return new;
end;
$$;

create or replace function public.notify_trip_invite_settled()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
declare
  v_trip      text;
  v_solo      text;
  v_organizer uuid;
begin
  if old.status <> 'PENDING' or new.status = 'PENDING' then
    return new;
  end if;
  if new.status = 'CANCELLED' then
    return new;
  end if;

  select coalesce(t.title, o.full_name, 'your trip'), t.organizer_id
    into v_trip, v_organizer
  from public.trips t
  join public.profiles o on o.id = t.organizer_id
  where t.id = new.group_id;
  select coalesce(full_name, 'A traveler') into v_solo
  from public.profiles where id = new.solo_id;

  -- No need to tell the organizer about an answer they just gave.
  if v_organizer is not null and v_organizer is distinct from (select auth.uid()) then
    insert into public.notification_queue (recipient_id, kind, title, body, data)
    values (
      v_organizer,
      'TRIP_INVITE_SETTLED'::public.notification_kind,
      v_trip,
      case new.status
        when 'APPROVED' then 'Everyone agreed on ' || v_solo || '. They can join now.'
        when 'DECLINED' then 'Your travelers turned down ' || v_solo || '.'
        else 'The vote on ' || v_solo || ' closed before everyone answered.'
      end,
      jsonb_build_object('screen', 'TripVotes', 'inviteId', new.id)
    );
  end if;

  return new;
end;
$$;

create or replace function public.list_trip_invites()
returns table (
  invite_id      uuid,
  group_id       uuid,
  trip_title     text,
  solo_id        uuid,
  full_name      text,
  avatar_url     text,
  photos         text[],
  age            integer,
  bio            text,
  travel_styles  text[],
  destinations   text[],
  phone_verified boolean,
  approvals      integer,
  required       integer,
  my_vote        boolean,
  created_at     timestamptz,
  expires_at     timestamptz
)
language sql
stable
security definer
set search_path = public
as $$
  select
    i.id, i.group_id, coalesce(t.title, o.full_name), p.id, p.full_name, p.avatar_url,
    coalesce(p.photos, '{}'), p.age, p.bio, p.travel_styles, p.destinations,
    p.phone_verified,
    (select count(*)::integer from public.trip_invite_voters(i.id) voter where voter.approve),
    (select count(*)::integer from public.trip_invite_voters(i.id)),
    (select voter.approve from public.trip_invite_voters(i.id) voter
      where voter.voter_id = (select auth.uid())),
    i.created_at,
    i.expires_at
  from public.trip_invites i
  join public.trips t on t.id = i.group_id
  join public.profiles o on o.id = t.organizer_id
  join public.profiles p on p.id = i.solo_id
  where i.status = 'PENDING'
    and i.expires_at > now()
    and public.is_trip_member(i.group_id, (select auth.uid()))
    and not exists (
      select 1 from public.blocks b
      where (b.blocker_id = (select auth.uid()) and b.blocked_id = p.id)
         or (b.blocker_id = p.id and b.blocked_id = (select auth.uid()))
    )
  order by i.created_at asc;
$$;

grant execute on function public.list_trip_invites() to authenticated;

-- ---------------------------------------------------------------------------
-- 4. Internal functions are internal.
--
-- Earlier migrations revoked these from `public`, but Supabase grants execute
-- on new functions to anon and authenticated by name, so any client could call
-- complete_trip_join and seat anybody on any trip, votes or no votes. They are
-- only ever called from security definer functions, which do not need this.
-- ---------------------------------------------------------------------------
do $$
declare
  v_role text;
  v_fn   text;
begin
  foreach v_role in array array['anon', 'authenticated'] loop
    -- The plain-Postgres test shim has no anon role.
    continue when not exists (select 1 from pg_roles where rolname = v_role);
    foreach v_fn in array array[
      'is_blocked_pair(uuid, uuid)',
      'trip_invite_voters(uuid)',
      'attach_report_conversation()',
      'complete_trip_join(uuid, uuid)',
      'request_or_join_trip(uuid, uuid)',
      'resolve_trip_invite(uuid)',
      'resolve_pending_trip_invites(uuid)',
      'refresh_trip_roster_stats(uuid)',
      'trip_roster_stats(uuid)',
      'expire_stale_personal_invites()'
    ] loop
      execute format('revoke all on function public.%s from %I', v_fn, v_role);
    end loop;
  end loop;
end $$;
