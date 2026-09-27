-- ============================================================================
-- RoamSquad — who an organizer can bring onto a trip.
--
-- Until now a trip could propose anybody in the deck. That is fine as a way to
-- find strangers, and the crew votes on it either way. But the ordinary reason
-- to start a trip is the people you are already travelling with, and there
-- were only two kinds of person: somebody the deck happened to show you, or
-- nobody at all.
--
-- So an organizer can now reach exactly two groups:
--
--   someone they have matched with   -> invited in the app, straight away
--   anyone else                      -> invited by email
--
-- The match rule is not bureaucracy. An invitation is a message from a
-- stranger otherwise, and "add anyone by user id" is how an app becomes a way
-- to pester people. A match already means both sides said yes to each other.
--
-- Email is the road for the friend who is not on RoamSquad yet. The invitation
-- is recorded here with a token; the sending itself belongs to an email
-- provider, which this project does not have yet, so a row can be created and
-- accepted but nothing is delivered until one is wired in.
-- ============================================================================

create or replace function public.have_matched(p_a uuid, p_b uuid)
returns boolean
language sql
stable
security definer
set search_path = public
as $$
  select exists (
    select 1 from public.matches m
    where (m.user1_id = least(p_a, p_b) and m.user2_id = greatest(p_a, p_b))
  );
$$;

grant execute on function public.have_matched(uuid, uuid) to authenticated;

-- ---------------------------------------------------------------------------
-- Inviting somebody you have matched with.
--
-- This creates the same proposal a trip's right swipe would, so the crew still
-- votes on it under the trip's own bar. Being invited by the organizer is not
-- the same as being waved through.
-- ---------------------------------------------------------------------------
create or replace function public.invite_to_trip(p_group_id uuid, p_solo_id uuid)
returns uuid
language plpgsql
security definer
set search_path = public
as $$
declare
  v_me     uuid := (select auth.uid());
  v_invite uuid;
begin
  if not public.acts_for_trip(p_group_id) then
    raise exception 'Only the trip can invite travelers';
  end if;

  if not public.have_matched(v_me, p_solo_id) then
    raise exception 'You can only invite travelers you have matched with';
  end if;

  if exists (select 1 from public.trip_members where group_id = p_group_id and member_id = p_solo_id) then
    raise exception 'They are already on this trip';
  end if;

  if not public.trip_has_seat(p_group_id) then
    raise exception 'This trip is full';
  end if;

  insert into public.trip_invites (group_id, solo_id)
  values (p_group_id, p_solo_id)
  on conflict do nothing
  returning id into v_invite;

  if v_invite is null then
    select id into v_invite from public.trip_invites
    where group_id = p_group_id and solo_id = p_solo_id and status = 'PENDING';
  else
    perform public.resolve_trip_invite(v_invite);
  end if;

  return v_invite;
end;
$$;

grant execute on function public.invite_to_trip(uuid, uuid) to authenticated;

-- Who the organizer could invite: matched, not aboard, not already asked.
create or replace function public.invitable_matches(p_group_id uuid)
returns table (id uuid, full_name text, avatar_url text)
language sql
stable
security definer
set search_path = public
as $$
  select p.id, p.full_name, p.avatar_url
  from public.matches m
  join public.profiles p
    on p.id = case when m.user1_id = (select auth.uid()) then m.user2_id else m.user1_id end
  where public.acts_for_trip(p_group_id)
    and ((select auth.uid()) in (m.user1_id, m.user2_id))
    and p.profile_type = 'SOLO'
    and not exists (
      select 1 from public.trip_members tm
      where tm.group_id = p_group_id and tm.member_id = p.id
    )
    and not exists (
      select 1 from public.trip_invites i
      where i.group_id = p_group_id and i.solo_id = p.id and i.status = 'PENDING'
    )
  order by p.full_name;
$$;

grant execute on function public.invitable_matches(uuid) to authenticated;

-- ---------------------------------------------------------------------------
-- Inviting somebody who is not here yet.
-- ---------------------------------------------------------------------------
do $$
begin
  if not exists (select 1 from pg_type where typname = 'email_invite_status') then
    create type public.email_invite_status as enum ('PENDING', 'ACCEPTED', 'REVOKED');
  end if;
end $$;

create table if not exists public.trip_email_invites (
  id          uuid primary key default gen_random_uuid(),
  group_id    uuid not null references public.profiles (id) on delete cascade,
  invited_by  uuid not null references public.profiles (id) on delete cascade,
  email       text not null check (position('@' in email) > 1),
  -- Two v4 UUIDs rather than gen_random_bytes: that one lives in pgcrypto,
  -- which is not on the search path of a hosted Supabase project, and this
  -- migration failed there because of it. gen_random_uuid() is core Postgres
  -- and needs no extension. 64 hex characters, ~244 bits of randomness, for a
  -- token that is single-use and expires anyway.
  token       text not null unique
                default replace(gen_random_uuid()::text, '-', '')
                     || replace(gen_random_uuid()::text, '-', ''),
  status      public.email_invite_status not null default 'PENDING',
  accepted_by uuid references public.profiles (id) on delete set null,
  created_at  timestamptz not null default now(),
  accepted_at timestamptz
);

create unique index if not exists trip_email_invites_one_open
  on public.trip_email_invites (group_id, lower(email))
  where status = 'PENDING';

alter table public.trip_email_invites enable row level security;

-- The token is the whole secret, so it is never listed to anyone but the trip.
drop policy if exists "the trip reads its email invites" on public.trip_email_invites;
create policy "the trip reads its email invites"
  on public.trip_email_invites for select
  to authenticated
  using (public.is_trip_member(group_id, (select auth.uid())));

create or replace function public.invite_to_trip_by_email(p_group_id uuid, p_email text)
returns uuid
language plpgsql
security definer
set search_path = public
as $$
declare
  v_id uuid;
begin
  if not public.acts_for_trip(p_group_id) then
    raise exception 'Only the trip can invite travelers';
  end if;

  if btrim(coalesce(p_email, '')) = '' or position('@' in p_email) < 2 then
    raise exception 'That does not look like an email address';
  end if;

  insert into public.trip_email_invites (group_id, invited_by, email)
  values (p_group_id, (select auth.uid()), lower(btrim(p_email)))
  on conflict do nothing
  returning id into v_id;

  if v_id is null then
    select id into v_id from public.trip_email_invites
    where group_id = p_group_id and lower(email) = lower(btrim(p_email)) and status = 'PENDING';
  end if;

  return v_id;
end;
$$;

grant execute on function public.invite_to_trip_by_email(uuid, text) to authenticated;

-- Accepting puts them aboard directly: the organizer asked for this person by
-- name, and the token proves they reached the address it was sent to.
create or replace function public.accept_trip_email_invite(p_token text)
returns uuid
language plpgsql
security definer
set search_path = public
as $$
declare
  v_me    uuid := (select auth.uid());
  v_inv   public.trip_email_invites;
begin
  if v_me is null then
    raise exception 'Not authenticated';
  end if;

  select * into v_inv from public.trip_email_invites
  where token = p_token and status = 'PENDING';

  if v_inv.id is null then
    raise exception 'That invitation is no longer valid';
  end if;

  if not public.trip_has_seat(v_inv.group_id) then
    raise exception 'This trip is full';
  end if;

  insert into public.trip_members (group_id, member_id)
  values (v_inv.group_id, v_me)
  on conflict do nothing;

  update public.trip_email_invites
  set status = 'ACCEPTED', accepted_by = v_me, accepted_at = now()
  where id = v_inv.id;

  return v_inv.group_id;
end;
$$;

grant execute on function public.accept_trip_email_invite(text) to authenticated;

grant select on public.trip_email_invites to authenticated;
