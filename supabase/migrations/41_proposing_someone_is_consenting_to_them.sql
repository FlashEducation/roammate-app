-- ============================================================================
-- RoamSquad — an organizer who proposes someone has already said yes.
--
-- 31 made the organizer a voter, and 32 gave the trip a bar to clear. Neither
-- recorded the one vote that is implied by the act of proposing, so:
--
--   * An organizer swipes right on a traveler. An invite is created needing
--     `least(approvals_required, 1 + crew)` yeses — one, on an empty trip.
--     Nobody votes, because the only person who could is the organizer, and
--     the screen they land on offers them "Withdraw this proposal" and
--     nothing else. There is no approve button, because approving your own
--     proposal is a strange thing to ask someone to do.
--
--   * So a brand-new trip can never take its first traveler. Not "rarely" —
--     never, from either direction. A local run of seed.sql plus a pass
--     through the app produced 8 pending invites, 0 matches and 0 members
--     joined through the invite flow.
--
-- The fix is to record what the swipe already meant. When a trip swipes right
-- on a traveler, the organizer's approval goes in with the invite, and
-- resolution runs after it rather than before.
--
-- A solo's request is unaffected: they are asking, not consenting on the
-- trip's behalf, so it stays pending until the crew answers.
--
-- Also fixes the denominator. `list_trip_invites` reported crew size, which
-- on an empty trip is 0 — the vote screen read "0 of 0 agreed so far" while
-- the resolver was waiting for 1. Both now ask the same question.
-- ============================================================================

-- ---------------------------------------------------------------------------
-- 1. handle_swipe: the proposal carries the organizer's yes
-- ---------------------------------------------------------------------------
-- Reproduced from 31 unchanged except for the marked block, so the two can be
-- diffed. Everything else — the full-trip check, the DECLINED guard, the
-- reciprocal rule, boarding — behaves exactly as before.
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

  if v_swiper_type = 'GROUP' or v_target_type = 'GROUP' then
    declare
      v_solo uuid := case when v_swiper_type = 'GROUP' then new.target_id else new.swiper_id end;
    begin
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
          -- ▼▼ THE CHANGE ▼▼
          -- The trip itself swiped, which is the organizer choosing this
          -- traveler. Record that as their yes before resolving, so an empty
          -- trip clears its bar of one and a crewed trip starts at 1 of N
          -- instead of 0. `is_trip_member` counts the trip's own id as the
          -- organizer, so this vote is counted by the resolver.
          if v_swiper_type = 'GROUP' then
            insert into public.trip_invite_votes (invite_id, voter_id, approve)
            values (v_invite, v_group, true)
            on conflict do nothing;
          end if;
          -- ▲▲ THE CHANGE ▲▲

          perform public.resolve_trip_invite(v_invite);
        end if;

        if not exists (
          select 1 from public.trip_invites i
          where i.group_id = v_group and i.solo_id = v_solo and i.status = 'APPROVED'
        ) then
          return new;
        end if;
      end if;
    end;
  end if;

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

-- ---------------------------------------------------------------------------
-- 2. list_trip_invites: show the bar the resolver actually uses
-- ---------------------------------------------------------------------------
-- The `required` column returned crew size. The resolver uses
-- `least(approvals_required, 1 + crew)`, counting the organizer among those
-- who can answer. On an empty trip that read "0 of 0 agreed so far" beside an
-- invite that was waiting for one yes.
CREATE OR REPLACE FUNCTION public.list_trip_invites()
 RETURNS TABLE(invite_id uuid, group_id uuid, trip_title text, solo_id uuid, full_name text, avatar_url text, photos text[], age integer, bio text, travel_styles text[], destinations text[], phone_verified boolean, id_verified_at timestamp with time zone, approvals integer, required integer, my_vote boolean, created_at timestamp with time zone, expires_at timestamp with time zone)
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
  select
    i.id, i.group_id, g.trip_title, p.id, p.full_name, p.avatar_url,
    coalesce(p.photos, '{}'), p.age, p.bio, p.travel_styles, p.destinations,
    p.phone_verified,
    p.id_verified_at,
    (select count(*)::integer
       from public.trip_invite_votes v
       join public.trip_members tm
         on tm.member_id = v.voter_id and tm.group_id = i.group_id
      where v.invite_id = i.id and v.approve),
    -- The bar the resolver actually uses: least(approvals_required, everyone
    -- who could answer), where "everyone" is the crew plus the organizer.
    -- This returned bare crew size, so an empty trip read "0 of 0 agreed"
    -- beside an invite that was waiting on one yes.
    least(
      coalesce(g.approvals_required, 1),
      1 + (select count(*)::integer from public.trip_members tm where tm.group_id = i.group_id)
    ),
    (select v.approve from public.trip_invite_votes v
      where v.invite_id = i.id and v.voter_id = (select auth.uid())),
    i.created_at,
    i.expires_at
  from public.trip_invites i
  join public.profiles g on g.id = i.group_id
  join public.profiles p on p.id = i.solo_id
  where i.status = 'PENDING'
    and i.expires_at > now()
    and (i.group_id = (select auth.uid())
         or public.is_trip_member(i.group_id, (select auth.uid())))
    and not exists (
      select 1 from public.blocks b
      where (b.blocker_id = (select auth.uid()) and b.blocked_id = p.id)
         or (b.blocker_id = p.id and b.blocked_id = (select auth.uid()))
    )
  order by i.created_at asc;
$function$;

grant execute on function public.list_trip_invites() to authenticated;

-- ---------------------------------------------------------------------------
-- 3. Unstick what is already pending
-- ---------------------------------------------------------------------------
-- Invites created before this migration carry no organizer vote and would sit
-- until they expire. Only trip-initiated ones are backfilled: a solo's request
-- still needs a real answer from the trip.
--
-- There is no record of who initiated an existing invite, so this infers it —
-- the trip swiped first if a LIKE from the trip to that traveler exists.
insert into public.trip_invite_votes (invite_id, voter_id, approve)
select i.id, i.group_id, true
from public.trip_invites i
where i.status = 'PENDING'
  and exists (
    select 1 from public.swipes s
    where s.swiper_id = i.group_id and s.target_id = i.solo_id and s.direction = 'LIKE'
  )
on conflict do nothing;

do $do$
declare
  r record;
begin
  for r in select id from public.trip_invites where status = 'PENDING' loop
    perform public.resolve_trip_invite(r.id);
  end loop;
end
$do$;
