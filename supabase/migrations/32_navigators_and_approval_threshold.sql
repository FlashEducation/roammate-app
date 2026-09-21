-- ============================================================================
-- RoamSquad — a trip decides how many yeses it needs, and who can shortcut them.
--
-- 31 made every join mutual but set the bar at everybody: each traveler aboard,
-- plus the organizer. That is right for a trip of three and unworkable for a
-- trip of twelve, where one person on a flight stalls the whole thing.
--
-- So a trip now sets its own bar, and appoints people who can act for it.
--
--   approvals_required   how many yeses a request needs. Set at setup, and
--                        clamped to the number of people who could answer, so a
--                        bar of four on a trip of two cannot deadlock.
--
--   NAVIGATOR            a traveler aboard who can settle a request on their
--                        own: one yes approves it whatever the bar says, one no
--                        declines it. The organizer is always one.
--
-- Crew still vote; their yeses count toward the bar. What they cannot do is
-- end the question by themselves, which is the difference between having a say
-- and having authority.
-- ============================================================================

alter table public.profiles
  add column if not exists approvals_required integer not null default 1;

alter table public.profiles
  drop constraint if exists profiles_approvals_required_sane;
alter table public.profiles
  add constraint profiles_approvals_required_sane
  check (approvals_required between 1 and 50);

comment on column public.profiles.approvals_required is
  'GROUP profiles only: yeses a join request needs, clamped to the people who can answer.';

do $$
begin
  if not exists (select 1 from pg_type where typname = 'trip_member_role') then
    create type public.trip_member_role as enum ('CREW', 'NAVIGATOR');
  end if;
end $$;

alter table public.trip_members
  add column if not exists role public.trip_member_role not null default 'CREW';

-- Who can settle a request outright: the organizer, or a Navigator aboard.
create or replace function public.is_trip_navigator(p_group_id uuid, p_user_id uuid)
returns boolean
language sql
stable
security definer
set search_path = public
as $$
  select
    p_group_id = p_user_id  -- the organizer is always a Navigator of their trip
    or exists (
      select 1 from public.trip_members tm
      where tm.group_id = p_group_id
        and tm.member_id = p_user_id
        and tm.role = 'NAVIGATOR'
    );
$$;

grant execute on function public.is_trip_navigator(uuid, uuid) to authenticated;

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
  v_eligible  integer;
  v_bar       integer;
  v_approvals integer;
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

  -- A Navigator's no ends it, whatever else has been said.
  if exists (
    select 1 from public.trip_invite_votes v
    where v.invite_id = p_invite_id
      and not v.approve
      and public.is_trip_navigator(v_group, v.voter_id)
  ) then
    update public.trip_invites set status = 'DECLINED', resolved_at = now()
    where id = p_invite_id;
    return;
  end if;

  -- A Navigator's yes ends it too. This is the override: someone trusted with
  -- the trip can let a traveler in without waiting on a quorum.
  if exists (
    select 1 from public.trip_invite_votes v
    where v.invite_id = p_invite_id
      and v.approve
      and public.is_trip_navigator(v_group, v.voter_id)
  ) then
    update public.trip_invites set status = 'APPROVED', resolved_at = now()
    where id = p_invite_id;

    insert into public.swipes (swiper_id, target_id, direction)
    values (v_group, v_solo, 'LIKE')
    on conflict (swiper_id, target_id) do nothing;
    return;
  end if;

  -- Otherwise count crew yeses against the trip's bar. Everyone aboard plus
  -- the organizer could answer, so the bar can never exceed that.
  select 1 + count(*) into v_eligible
  from public.trip_members where group_id = v_group;

  select least(coalesce(approvals_required, 1), v_eligible) into v_bar
  from public.profiles where id = v_group;

  select count(*) into v_approvals
  from public.trip_invite_votes v
  where v.invite_id = p_invite_id
    and v.approve
    and public.is_trip_member(v_group, v.voter_id);

  if v_approvals >= v_bar then
    update public.trip_invites set status = 'APPROVED', resolved_at = now()
    where id = p_invite_id;

    insert into public.swipes (swiper_id, target_id, direction)
    values (v_group, v_solo, 'LIKE')
    on conflict (swiper_id, target_id) do nothing;
  end if;
end;
$$;
