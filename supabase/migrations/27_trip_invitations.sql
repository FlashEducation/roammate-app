-- ============================================================================
-- RoamMate: invitations that mean something.
--
-- A trip's travelers could already propose a traveler to each other
-- (migration 20), but nobody could invite a specific person to a specific
-- trip and have that invitation carry weight: the traveler never saw it,
-- there was nothing to accept, and nothing an organizer could point at and
-- revoke. Two mechanisms close that gap:
--
--   * A personal invitation names one traveler. It sits in their invite
--     inbox with the trip's details, and they accept or decline it.
--     Accepting is consent, not a seat: on a trip that vets joiners the
--     acceptance becomes the same unanimous member vote a cold join raises,
--     and the seat is taken only when that vote carries. On a trip that does
--     not vet, accepting joins at once. Either way the join itself is
--     complete_trip_join, so capacity and the membership write are the ones
--     every other path uses.
--
--   * An invite link carries a code. Only the code's SHA-256 hash is stored,
--     so a database read cannot mint working links; the raw code exists in
--     the organizer's hands and in the link itself (roammate://invite/<code>)
--     and nowhere else. A link expires, can be capped, and can be revoked.
--     Redeeming one is treated exactly like asking to join: blocks refuse,
--     a full trip refuses, a trip that voted the redeemer down stays silent,
--     and a vetting trip turns the redemption into the same member vote.
--
-- Notifications ride the queue migration 10 built and 24 already uses for
-- invite events: the invited traveler hears about a personal invitation, the
-- organizer hears when one is answered or a link is redeemed into a vote.
-- ============================================================================

-- ---------------------------------------------------------------------------
-- Personal invitations.
-- ---------------------------------------------------------------------------
create table if not exists public.trip_personal_invites (
  id         uuid primary key default gen_random_uuid(),
  trip_id    uuid not null references public.trips (id) on delete cascade,
  invitee_id uuid not null references public.profiles (id) on delete cascade,
  invited_by uuid not null references public.profiles (id) on delete cascade,
  status     text not null default 'PENDING'
             check (status in ('PENDING', 'ACCEPTED', 'DECLINED', 'REVOKED', 'EXPIRED')),
  message    text,
  created_at timestamptz not null default now(),
  expires_at timestamptz not null default (now() + interval '14 days'),
  decided_at timestamptz
);

-- One live invitation per traveler per trip.
create unique index if not exists trip_personal_invites_one_pending
  on public.trip_personal_invites (trip_id, invitee_id)
  where status = 'PENDING';

create index if not exists trip_personal_invites_invitee_idx
  on public.trip_personal_invites (invitee_id, status, created_at desc);
create index if not exists trip_personal_invites_trip_idx
  on public.trip_personal_invites (trip_id, status, created_at desc);

alter table public.trip_personal_invites enable row level security;

-- Rows are read and written through the functions below only.
grant select, insert, update on public.trip_personal_invites to authenticated;

drop policy if exists "invitee reads their personal invites" on public.trip_personal_invites;
create policy "invitee reads their personal invites"
  on public.trip_personal_invites for select
  to authenticated
  using (invitee_id = (select auth.uid()));

drop policy if exists "organizer reads their trip invites" on public.trip_personal_invites;
create policy "organizer reads their trip invites"
  on public.trip_personal_invites for select
  to authenticated
  using (exists (
    select 1 from public.trips t
    where t.id = trip_id and t.organizer_id = (select auth.uid())
  ));

-- ---------------------------------------------------------------------------
-- Invite links. The hash is the lookup key; the code itself never lands.
-- ---------------------------------------------------------------------------
create table if not exists public.trip_invite_links (
  id         uuid primary key default gen_random_uuid(),
  trip_id    uuid not null references public.trips (id) on delete cascade,
  code_hash  text not null unique,
  created_by uuid not null references public.profiles (id) on delete cascade,
  max_uses   integer check (max_uses is null or max_uses > 0),
  uses       integer not null default 0,
  created_at timestamptz not null default now(),
  expires_at timestamptz not null default (now() + interval '7 days'),
  revoked_at timestamptz
);

create index if not exists trip_invite_links_trip_idx
  on public.trip_invite_links (trip_id, created_at desc);

alter table public.trip_invite_links enable row level security;

grant select, insert, update on public.trip_invite_links to authenticated;

drop policy if exists "organizer reads their invite links" on public.trip_invite_links;
create policy "organizer reads their invite links"
  on public.trip_invite_links for select
  to authenticated
  using (exists (
    select 1 from public.trips t
    where t.id = trip_id and t.organizer_id = (select auth.uid())
  ));

-- ---------------------------------------------------------------------------
-- Helpers.
-- ---------------------------------------------------------------------------

-- Stale invitations close themselves whenever anyone looks.
create or replace function public.expire_stale_personal_invites()
returns void
language sql
security definer
set search_path = public
as $$
  update public.trip_personal_invites
  set status = 'EXPIRED', decided_at = now()
  where status = 'PENDING' and expires_at < now();
$$;

revoke all on function public.expire_stale_personal_invites() from public;

-- An invitation is a notification, through the same queue the invite votes
-- already use.
create or replace function public.notify_personal_invite()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
declare
  v_title text;
begin
  select coalesce(title, (select full_name from public.profiles where id = organizer_id))
    into v_title
  from public.trips where id = new.trip_id;

  insert into public.notification_queue (recipient_id, kind, title, body, data)
  values (
    new.invitee_id,
    'TRIP_INVITE'::public.notification_kind,
    'You are invited to a trip',
    'You have been invited to join ' || coalesce(v_title, 'a trip') || '.',
    jsonb_build_object('screen', 'Trips', 'tripId', new.trip_id, 'inviteId', new.id)
  );

  return new;
end;
$$;

drop trigger if exists on_personal_invite_created on public.trip_personal_invites;
create trigger on_personal_invite_created
  after insert on public.trip_personal_invites
  for each row
  when (new.status = 'PENDING')
  execute function public.notify_personal_invite();

-- ---------------------------------------------------------------------------
-- Inviting a specific person.
-- ---------------------------------------------------------------------------
create or replace function public.invite_to_trip(
  p_trip_id    uuid,
  p_invitee_id uuid,
  p_message    text default null
)
returns uuid
language plpgsql
security definer
set search_path = public
as $$
declare
  v_uid       uuid := (select auth.uid());
  v_organizer uuid;
  v_id        uuid;
begin
  if v_uid is null then
    raise exception 'Not authenticated';
  end if;

  select organizer_id into v_organizer from public.trips where id = p_trip_id;
  if v_organizer is null then
    raise exception 'That trip no longer exists';
  end if;
  if v_organizer <> v_uid then
    raise exception 'Only the trip organizer can invite travelers';
  end if;
  if p_invitee_id = v_uid then
    raise exception 'You are already on this trip';
  end if;

  perform public.expire_stale_personal_invites();

  if exists (
    select 1 from public.trip_members
    where group_id = p_trip_id and member_id = p_invitee_id
  ) then
    raise exception 'That traveler is already on this trip';
  end if;

  if exists (
    select 1 from public.blocks b
    where (b.blocker_id = v_uid and b.blocked_id = p_invitee_id)
       or (b.blocker_id = p_invitee_id and b.blocked_id = v_uid)
  ) then
    raise exception 'You cannot invite that traveler';
  end if;

  if not public.trip_has_seat(p_trip_id) then
    raise exception 'This trip is full';
  end if;

  insert into public.trip_personal_invites (trip_id, invitee_id, invited_by, message)
  values (p_trip_id, p_invitee_id, v_uid, nullif(btrim(coalesce(p_message, '')), ''))
  on conflict do nothing
  returning id into v_id;

  if v_id is null then
    select id into v_id from public.trip_personal_invites
    where trip_id = p_trip_id and invitee_id = p_invitee_id and status = 'PENDING';
  end if;

  return v_id;
end;
$$;

grant execute on function public.invite_to_trip(uuid, uuid, text) to authenticated;

-- The invitee's inbox: pending invitations with enough of the trip to
-- decide on, and recently answered ones so an answer is visible somewhere.
create or replace function public.my_trip_invites()
returns table (
  invite_id       uuid,
  trip_id         uuid,
  trip_title      text,
  avatar_url      text,
  destinations    text[],
  start_date      date,
  end_date        date,
  organizer_id    uuid,
  organizer_name  text,
  group_size      integer,
  spots_available integer,
  vet_new_joiners boolean,
  message         text,
  status          text,
  created_at      timestamptz,
  expires_at      timestamptz
)
language plpgsql
security definer
set search_path = public
as $$
declare
  v_uid uuid := (select auth.uid());
begin
  perform public.expire_stale_personal_invites();

  return query
  select
    i.id, t.id, t.title, coalesce(t.avatar_url, o.avatar_url), t.destinations,
    t.start_date, t.end_date, t.organizer_id, o.full_name, t.group_size,
    t.spots_available, t.vet_new_joiners, i.message, i.status,
    i.created_at, i.expires_at
  from public.trip_personal_invites i
  join public.trips t on t.id = i.trip_id
  join public.profiles o on o.id = t.organizer_id
  where i.invitee_id = v_uid
    and (
      i.status = 'PENDING'
      or i.decided_at > now() - interval '30 days'
    )
    and not exists (
      select 1 from public.blocks b
      where (b.blocker_id = v_uid and b.blocked_id = t.organizer_id)
         or (b.blocker_id = t.organizer_id and b.blocked_id = v_uid)
    )
  order by (i.status = 'PENDING') desc, i.created_at desc;
end;
$$;

grant execute on function public.my_trip_invites() to authenticated;

-- Answering an invitation. Accepting on a vetting trip does not seat the
-- traveler: it files their consent as the proposal the members vote on, and
-- the seat is taken when the vote carries, through resolve_trip_invite.
create or replace function public.respond_to_trip_invite(
  p_invite_id uuid,
  p_accept    boolean
)
returns text
language plpgsql
security definer
set search_path = public
as $$
declare
  v_uid     uuid := (select auth.uid());
  v_invite  public.trip_personal_invites%rowtype;
  v_vet     boolean;
  v_proposal uuid;
  v_status  public.trip_invite_status;
begin
  perform public.expire_stale_personal_invites();

  select * into v_invite from public.trip_personal_invites
  where id = p_invite_id and invitee_id = v_uid;

  if v_invite.id is null then
    raise exception 'That invitation is not yours to answer';
  end if;
  if v_invite.status <> 'PENDING' then
    raise exception 'That invitation has already been answered';
  end if;

  if not p_accept then
    update public.trip_personal_invites
    set status = 'DECLINED', decided_at = now()
    where id = p_invite_id;
    return 'DECLINED';
  end if;

  -- The world may have changed since the invitation was sent.
  if exists (
    select 1 from public.trip_members
    where group_id = v_invite.trip_id and member_id = v_uid
  ) then
    update public.trip_personal_invites
    set status = 'ACCEPTED', decided_at = now()
    where id = p_invite_id;
    return 'JOINED';
  end if;

  if exists (
    select 1 from public.blocks b
    join public.trips t on t.id = v_invite.trip_id
    where (b.blocker_id = v_uid and b.blocked_id = t.organizer_id)
       or (b.blocker_id = t.organizer_id and b.blocked_id = v_uid)
  ) then
    raise exception 'You cannot join this trip';
  end if;

  if not public.trip_has_seat(v_invite.trip_id) then
    raise exception 'This trip is full';
  end if;

  select vet_new_joiners into v_vet from public.trips where id = v_invite.trip_id;

  update public.trip_personal_invites
  set status = 'ACCEPTED', decided_at = now()
  where id = p_invite_id;

  if v_vet then
    insert into public.trip_invites (group_id, solo_id)
    values (v_invite.trip_id, v_uid)
    on conflict do nothing
    returning id into v_proposal;

    if v_proposal is null then
      select i.id, i.status into v_proposal, v_status from public.trip_invites i
      where group_id = v_invite.trip_id and solo_id = v_uid
      order by created_at desc
      limit 1;
    else
      perform public.resolve_trip_invite(v_proposal);
      select i.status into v_status from public.trip_invites i where i.id = v_proposal;
    end if;

    if v_status = 'APPROVED' then
      perform public.complete_trip_join(v_invite.trip_id, v_uid);
      return 'JOINED';
    elsif v_status = 'DECLINED' then
      return 'NOT_JOINED';
    end if;

    return 'PENDING_VOTE';
  end if;

  perform public.complete_trip_join(v_invite.trip_id, v_uid);
  return 'JOINED';
end;
$$;

grant execute on function public.respond_to_trip_invite(uuid, boolean) to authenticated;

create or replace function public.revoke_trip_invite(p_invite_id uuid)
returns void
language plpgsql
security definer
set search_path = public
as $$
declare
  v_uid uuid := (select auth.uid());
begin
  update public.trip_personal_invites i
  set status = 'REVOKED', decided_at = now()
  from public.trips t
  where i.id = p_invite_id
    and i.status = 'PENDING'
    and t.id = i.trip_id
    and t.organizer_id = v_uid;

  if not found then
    raise exception 'Only the organizer can revoke a pending invitation';
  end if;
end;
$$;

grant execute on function public.revoke_trip_invite(uuid) to authenticated;

-- What the organizer sees: pending and recent invitations for one trip.
create or replace function public.list_trip_personal_invites(p_trip_id uuid)
returns table (
  invite_id   uuid,
  invitee_id  uuid,
  full_name   text,
  avatar_url  text,
  status      text,
  message     text,
  created_at  timestamptz,
  expires_at  timestamptz,
  decided_at  timestamptz
)
language plpgsql
security definer
set search_path = public
as $$
declare
  v_uid uuid := (select auth.uid());
begin
  if not exists (
    select 1 from public.trips where id = p_trip_id and organizer_id = v_uid
  ) then
    raise exception 'Only the trip organizer can see its invitations';
  end if;

  perform public.expire_stale_personal_invites();

  return query
  select i.id, i.invitee_id, p.full_name, p.avatar_url, i.status, i.message,
         i.created_at, i.expires_at, i.decided_at
  from public.trip_personal_invites i
  join public.profiles p on p.id = i.invitee_id
  where i.trip_id = p_trip_id
  order by (i.status = 'PENDING') desc, i.created_at desc;
end;
$$;

grant execute on function public.list_trip_personal_invites(uuid) to authenticated;

-- ---------------------------------------------------------------------------
-- Invite links.
-- ---------------------------------------------------------------------------
create or replace function public.create_trip_invite_link(
  p_trip_id    uuid,
  p_max_uses   integer default null,
  p_expires_in interval default interval '7 days'
)
returns table (link_id uuid, code text, expires_at timestamptz)
language plpgsql
security definer
set search_path = public, extensions
as $$
declare
  v_uid  uuid := (select auth.uid());
  v_code text;
  v_id   uuid;
  v_exp  timestamptz;
begin
  if not exists (
    select 1 from public.trips where id = p_trip_id and organizer_id = v_uid
  ) then
    raise exception 'Only the trip organizer can create invite links';
  end if;
  if p_max_uses is not null and p_max_uses < 1 then
    raise exception 'A link must allow at least one use';
  end if;

  -- 18 random bytes, base64url: about 144 bits, not guessable, short enough
  -- to read aloud. The raw value leaves with this call and is never stored.
  v_code := translate(
    encode(gen_random_bytes(18), 'base64'), '+/=', '-_');
  v_exp  := now() + coalesce(p_expires_in, interval '7 days');

  insert into public.trip_invite_links (trip_id, code_hash, created_by, max_uses, expires_at)
  values (
    p_trip_id,
    encode(digest(v_code, 'sha256'), 'hex'),
    v_uid, p_max_uses, v_exp
  )
  returning id into v_id;

  return query select v_id, v_code, v_exp;
end;
$$;

grant execute on function public.create_trip_invite_link(uuid, integer, interval) to authenticated;

create or replace function public.list_trip_invite_links(p_trip_id uuid)
returns table (
  link_id    uuid,
  max_uses   integer,
  uses       integer,
  created_at timestamptz,
  expires_at timestamptz,
  revoked_at timestamptz,
  is_live    boolean
)
language plpgsql
security definer
set search_path = public
as $$
declare
  v_uid uuid := (select auth.uid());
begin
  if not exists (
    select 1 from public.trips where id = p_trip_id and organizer_id = v_uid
  ) then
    raise exception 'Only the trip organizer can see its invite links';
  end if;

  return query
  select l.id, l.max_uses, l.uses, l.created_at, l.expires_at, l.revoked_at,
         (l.revoked_at is null and l.expires_at > now()
          and (l.max_uses is null or l.uses < l.max_uses))
  from public.trip_invite_links l
  where l.trip_id = p_trip_id
  order by l.created_at desc;
end;
$$;

grant execute on function public.list_trip_invite_links(uuid) to authenticated;

create or replace function public.revoke_trip_invite_link(p_link_id uuid)
returns void
language plpgsql
security definer
set search_path = public
as $$
declare
  v_uid uuid := (select auth.uid());
begin
  update public.trip_invite_links l
  set revoked_at = now()
  from public.trips t
  where l.id = p_link_id
    and l.revoked_at is null
    and t.id = l.trip_id
    and t.organizer_id = v_uid;

  if not found then
    raise exception 'Only the organizer can revoke this link';
  end if;
end;
$$;

grant execute on function public.revoke_trip_invite_link(uuid) to authenticated;

-- What a code points at, before anyone commits to it: enough of the trip to
-- recognize it, nothing about its travelers beyond the count.
create or replace function public.preview_trip_invite_link(p_code text)
returns table (
  trip_id         uuid,
  trip_title      text,
  avatar_url      text,
  destinations    text[],
  start_date      date,
  end_date        date,
  organizer_name  text,
  group_size      integer,
  spots_available integer,
  vet_new_joiners boolean
)
language plpgsql
security definer
set search_path = public, extensions
as $$
declare
  v_uid uuid := (select auth.uid());
begin
  return query
  select t.id, t.title, coalesce(t.avatar_url, o.avatar_url), t.destinations,
         t.start_date, t.end_date, o.full_name, t.group_size,
         t.spots_available, t.vet_new_joiners
  from public.trip_invite_links l
  join public.trips t on t.id = l.trip_id
  join public.profiles o on o.id = t.organizer_id
  where l.code_hash = encode(digest(coalesce(p_code, ''), 'sha256'), 'hex')
    and l.revoked_at is null
    and l.expires_at > now()
    and (l.max_uses is null or l.uses < l.max_uses)
    and not exists (
      select 1 from public.blocks b
      where (b.blocker_id = v_uid and b.blocked_id = t.organizer_id)
         or (b.blocker_id = t.organizer_id and b.blocked_id = v_uid)
    );
end;
$$;

grant execute on function public.preview_trip_invite_link(text) to authenticated;

-- Redeeming a code is asking to join, with the code as the introduction.
create or replace function public.redeem_trip_invite_link(p_code text)
returns table (status text, match_id uuid, trip_id uuid)
language plpgsql
security definer
set search_path = public, extensions
as $$
declare
  v_uid    uuid := (select auth.uid());
  v_link   public.trip_invite_links%rowtype;
  v_result record;
begin
  if v_uid is null then
    raise exception 'Not authenticated';
  end if;

  select * into v_link from public.trip_invite_links
  where code_hash = encode(digest(coalesce(p_code, ''), 'sha256'), 'hex');

  if v_link.id is null
     or v_link.revoked_at is not null
     or v_link.expires_at <= now()
     or (v_link.max_uses is not null and v_link.uses >= v_link.max_uses) then
    raise exception 'That invite link is not valid anymore';
  end if;

  select * into v_result
  from public.request_or_join_trip(v_link.trip_id, v_uid);

  -- A use is spent only when the redemption actually moved the traveler
  -- toward the trip; a refusal (full, declined before) spends nothing.
  if v_result.status in ('JOINED', 'PENDING_VOTE') then
    update public.trip_invite_links set uses = uses + 1 where id = v_link.id;
  end if;

  return query select v_result.status, v_result.match_id, v_link.trip_id;
end;
$$;

grant execute on function public.redeem_trip_invite_link(text) to authenticated;

-- A block closes invitations too: a pending personal invitation between the
-- two people ends the moment either blocks the other, the way 24 ends
-- pending join proposals.
create or replace function public.on_block_end_personal_invites()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
begin
  update public.trip_personal_invites i
  set status = 'REVOKED', decided_at = now()
  from public.trips t
  where i.status = 'PENDING'
    and t.id = i.trip_id
    and (
      (t.organizer_id = new.blocker_id and i.invitee_id = new.blocked_id)
      or (t.organizer_id = new.blocked_id and i.invitee_id = new.blocker_id)
      or (i.invited_by = new.blocker_id and i.invitee_id = new.blocked_id)
      or (i.invited_by = new.blocked_id and i.invitee_id = new.blocker_id)
    );

  return new;
end;
$$;

drop trigger if exists on_block_ends_personal_invites on public.blocks;
create trigger on_block_ends_personal_invites
  after insert on public.blocks
  for each row execute function public.on_block_end_personal_invites();
