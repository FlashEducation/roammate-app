-- ============================================================================
-- RoamSquad — joining a trip is mutual, always.
--
-- A solo's right swipe on a trip used to be an instant match: the chat opened
-- and the traveler was in. `vet_new_joiners` let an organizer turn that into a
-- request, but it was off by default, so the usual path let a stranger into a
-- group without anybody aboard agreeing.
--
-- That is the wrong default for this app. The people already on a trip are the
-- ones who will share a room with whoever arrives, and the organizer is the one
-- who put the trip together. Being interested in a trip is not the same as
-- being welcome on it.
--
-- Two things change:
--
--   1. A solo's right swipe on a GROUP is always a request now, never a match.
--      `vet_new_joiners` no longer decides whether to ask — it is kept, and now
--      means only that the trip reviews requests before the organizer does.
--
--   2. The organizer counts as a voter. Before, required votes came from
--      `trip_members`, which never holds the organizer, so a trip with nobody
--      aboard yet needed zero approvals and auto-approved — the instant match
--      again, wearing a different hat. An empty trip now needs its organizer's
--      yes, which is exactly the consent that was missing.
--
-- What does not change: the solo still has to have swiped right. An approved
-- request is the trip's half, and the reciprocal rule finishes the match, so
-- nobody is ever put into a trip they did not ask to join.
-- ============================================================================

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

  -- Everyone aboard, plus the organizer. The organizer holds no roster row —
  -- `is_trip_member` treats the trip's own id as them — so they are counted
  -- separately here rather than being invisible to the arithmetic.
  select 1 + count(*) into v_required
  from public.trip_members where group_id = v_group;

  -- Only votes from people still aboard count, so someone leaving mid-vote
  -- takes their vote with them and the arithmetic is against the people who
  -- will actually travel.
  select count(*) filter (where v.approve),
         count(*) filter (where not v.approve)
    into v_approvals, v_declines
  from public.trip_invite_votes v
  where v.invite_id = p_invite_id
    and public.is_trip_member(v_group, v.voter_id);

  if v_declines > 0 then
    update public.trip_invites set status = 'DECLINED', resolved_at = now()
    where id = p_invite_id;
    return;
  end if;

  if v_approvals >= v_required then
    update public.trip_invites set status = 'APPROVED', resolved_at = now()
    where id = p_invite_id;

    insert into public.swipes (swiper_id, target_id, direction)
    values (v_group, v_solo, 'LIKE')
    on conflict (swiper_id, target_id) do nothing;

    update public.swipes
    set created_at = created_at
    where swiper_id = v_solo and target_id = v_group and direction = 'LIKE';
  end if;
end;
$$;

-- ---------------------------------------------------------------------------
-- The swipe rules, with the instant join removed.
-- ---------------------------------------------------------------------------
create or replace function public.handle_swipe()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
declare
  v_swiper_type public.profile_type;
  v_target_type public.profile_type;
  v_reciprocal  boolean;
  v_approved    boolean;
  v_invite      uuid;
  v_group       uuid;
  v_user1       uuid;
  v_user2       uuid;
begin
  select profile_type into v_swiper_type from public.profiles where id = new.swiper_id;
  select profile_type into v_target_type from public.profiles where id = new.target_id;

  if v_swiper_type is null or v_target_type is null then
    raise exception 'Both swiper and target must have a profile';
  end if;

  if v_swiper_type = 'GROUP' and v_target_type = 'GROUP' then
    raise exception 'Group profiles can only swipe on solo travelers';
  end if;

  if new.direction <> 'LIKE' then
    return new;
  end if;

  v_group := case when v_swiper_type = 'GROUP' then new.swiper_id else new.target_id end;

  if (v_swiper_type = 'GROUP' or v_target_type = 'GROUP')
     and not public.trip_has_seat(v_group) then
    raise exception 'This trip is full';
  end if;

  -- Either side swiping toward a trip opens the same question: does the trip
  -- agree? The answer is a vote, never the swipe itself.
  if v_swiper_type = 'GROUP' or v_target_type = 'GROUP' then
    declare
      v_solo uuid := case when v_swiper_type = 'GROUP' then new.target_id else new.swiper_id end;
    begin
      -- A trip that has already said no is not asked again.
      if exists (
        select 1 from public.trip_invites i
        where i.group_id = v_group and i.solo_id = v_solo and i.status = 'DECLINED'
      ) then
        return new;
      end if;

      select exists (
        select 1 from public.trip_invites i
        where i.group_id = v_group and i.solo_id = v_solo and i.status = 'APPROVED'
      ) into v_approved;

      if not v_approved then
        insert into public.trip_invites (group_id, solo_id)
        values (v_group, v_solo)
        on conflict do nothing
        returning id into v_invite;

        if v_invite is not null then
          perform public.resolve_trip_invite(v_invite);
        end if;

        -- Still pending: the swipe is recorded, the match is not.
        if not exists (
          select 1 from public.trip_invites i
          where i.group_id = v_group and i.solo_id = v_solo and i.status = 'APPROVED'
        ) then
          return new;
        end if;
      end if;
    end;
  end if;

  -- From here the ordinary reciprocal rule decides, for solos and for an
  -- approved trip alike: both sides must have swiped right.
  select exists (
    select 1 from public.swipes s
    where s.swiper_id = new.target_id
      and s.target_id = new.swiper_id
      and s.direction = 'LIKE'
  ) into v_reciprocal;

  if not v_reciprocal then
    return new;
  end if;

  v_user1 := least(new.swiper_id, new.target_id);
  v_user2 := greatest(new.swiper_id, new.target_id);

  insert into public.matches (user1_id, user2_id)
  values (v_user1, v_user2)
  on conflict (user1_id, user2_id) do nothing;

  -- Boarding. Re-checked here because the approval path re-fires a swipe made
  -- earlier, and seats may have gone since. Nothing is raised: this can run
  -- inside a vote, so the traveler stays approved and boards when a seat frees.
  if (v_swiper_type = 'GROUP' or v_target_type = 'GROUP')
     and public.trip_has_seat(v_group) then
    insert into public.trip_members (group_id, member_id)
    values (
      v_group,
      case when v_swiper_type = 'GROUP' then new.target_id else new.swiper_id end
    )
    on conflict do nothing;
  end if;

  return new;
end;
$$;

drop trigger if exists on_swipe_created on public.swipes;
create trigger on_swipe_created
  after insert on public.swipes
  for each row execute function public.handle_swipe();
