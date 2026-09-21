-- ============================================================================
-- RoamSquad — a join request becomes a poll in the trip's chat.
--
-- 31 and 32 made joining mutual and let a trip set how many yeses it needs.
-- What was missing was the place where those yeses get cast. A request sat in
-- a votes screen nobody opens, which is how a trip that means to say yes ends
-- up saying nothing at all.
--
-- The trip's chat is where the crew already is, so a request appears there, in
-- order, alongside everything else. Voting is a swipe on the poll: right is a
-- yes toward the trip's bar, left is a no. Reach the bar — three travelers, or
-- one, or everyone, whatever the trip set — and the traveler is aboard.
--
-- The poll is a message row so it lands in the timeline for free: same
-- ordering, same realtime channel, same read rules. It carries no text of its
-- own; the client renders it from the invite it points at, so the names and
-- the tally are always current rather than frozen at the moment it was posted.
-- ============================================================================

alter table public.messages
  add column if not exists invite_id uuid references public.trip_invites (id) on delete cascade;

-- One poll per request, however many times resolution runs.
create unique index if not exists messages_one_poll_per_invite
  on public.messages (invite_id) where invite_id is not null;

create index if not exists messages_group_poll_idx
  on public.messages (group_id, created_at desc) where invite_id is not null;

-- A poll has no author and no words, which the ordinary message checks forbid.
alter table public.messages drop constraint if exists messages_content_check;
alter table public.messages drop constraint if exists messages_content_length;
-- Three shapes are legal now: a poll (no words at all), something somebody
-- wrote, and a retraction (emptied in place, which 15 relies on).
alter table public.messages
  add constraint messages_body_or_poll
  check (
    invite_id is not null
    or (deleted_at is null and char_length(btrim(content)) between 1 and 2000)
    or (deleted_at is not null and char_length(content) = 0)
  );

alter table public.messages alter column sender_id drop not null;

alter table public.messages drop constraint if exists messages_poll_belongs_to_trip;
alter table public.messages
  add constraint messages_poll_belongs_to_trip
  check (invite_id is null or group_id is not null);

comment on column public.messages.invite_id is
  'Set when this row is a join poll rather than something somebody wrote. The client renders it from the invite, so the tally stays live.';

-- ---------------------------------------------------------------------------
-- Post the poll when a request opens.
-- ---------------------------------------------------------------------------
create or replace function public.post_join_poll()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
begin
  if new.status <> 'PENDING' then
    return new;
  end if;

  insert into public.messages (group_id, sender_id, content, invite_id)
  values (new.group_id, null, '', new.id)
  on conflict (invite_id) where invite_id is not null do nothing;

  return new;
end;
$$;

drop trigger if exists on_invite_post_poll on public.trip_invites;
create trigger on_invite_post_poll
  after insert on public.trip_invites
  for each row execute function public.post_join_poll();

-- ---------------------------------------------------------------------------
-- What the client needs to draw one: who is asking, where the tally stands,
-- and whether this viewer has already answered.
-- ---------------------------------------------------------------------------
create or replace function public.join_poll(p_invite_id uuid)
returns table (
  invite_id    uuid,
  group_id     uuid,
  solo_id      uuid,
  solo_name    text,
  solo_avatar  text,
  status       public.trip_invite_status,
  approvals    integer,
  bar          integer,
  my_vote      boolean,
  can_vote     boolean,
  is_navigator boolean
)
language sql
stable
security definer
set search_path = public
as $$
  select
    i.id,
    i.group_id,
    i.solo_id,
    p.full_name,
    p.avatar_url,
    i.status,
    (select count(*)::integer from public.trip_invite_votes v
      where v.invite_id = i.id and v.approve
        and public.is_trip_member(i.group_id, v.voter_id)),
    least(
      coalesce(g.approvals_required, 1),
      1 + (select count(*)::integer from public.trip_members m where m.group_id = i.group_id)
    ),
    (select v.approve from public.trip_invite_votes v
      where v.invite_id = i.id and v.voter_id = (select auth.uid())),
    public.is_trip_member(i.group_id, (select auth.uid())) and i.status = 'PENDING',
    public.is_trip_navigator(i.group_id, (select auth.uid()))
  from public.trip_invites i
  join public.profiles p on p.id = i.solo_id
  join public.profiles g on g.id = i.group_id
  where i.id = p_invite_id
    and public.is_trip_member(i.group_id, (select auth.uid()));
$$;

grant execute on function public.join_poll(uuid) to authenticated;

-- ---------------------------------------------------------------------------
-- Voting by swipe. Right is a yes, left is a no — the same gesture the deck
-- uses, so the crew is not learning a second vocabulary.
-- ---------------------------------------------------------------------------
create or replace function public.swipe_join_poll(p_invite_id uuid, p_right boolean)
returns public.trip_invite_status
language plpgsql
security definer
set search_path = public
as $$
declare
  v_status public.trip_invite_status;
begin
  select status into v_status from public.trip_invites where id = p_invite_id;
  if v_status is null then
    raise exception 'That request no longer exists';
  end if;

  return public.vote_on_trip_invite(p_invite_id, p_right);
end;
$$;

grant execute on function public.swipe_join_poll(uuid, boolean) to authenticated;
