-- ============================================================================
-- RoamMate: rewind: take back the last swipe.
--
-- The paywall has advertised "Rewind a swipe" as a RoamMate+ benefit since
-- migration 08, but nothing in the app could do it; the deck's restoreTop
-- only covers a swipe whose write failed. This is the real thing, gated by
-- the same is_plus() the rest of the Plus surface uses.
--
-- Rewinding deletes the swipe row, which is all a deck needs: cards are
-- dealt from "not yet swiped", so the card comes back at the top on the
-- next fetch. When the swipe had consequences, they are undone in the order
-- they happened:
--
--   * A solo-to-group like that seated the traveler leaves the trip: the
--     membership row goes, and the match it created goes with it (the group
--     chat thread hangs off the trip, not the match, and stays readable to
--     the members who remain).
--   * A like that is still sitting in a trip's vote (a PENDING proposal the
--     swipe created) withdraws the proposal, votes and all.
--   * A matched solo-to-solo like deletes the match, and its 1:1 messages
--     with it, through the messages match foreign key's cascade. That is
--     destructive and it is the honest meaning of un-matching here; the
--     alternative, keeping a chat with somebody you un-liked, is worse.
--   * A pass or an unmatched like just loses its row.
--
-- A swipe on a trip that is not a profile leaves no swipes row (it went
-- through join_trip), so there is nothing here to rewind for those; the
-- client only offers rewind when the last deck action was a swipe.
-- ============================================================================

create or replace function public.rewind_last_swipe()
returns table (target_id uuid, direction public.swipe_direction, had_match boolean)
language plpgsql
security definer
set search_path = public
as $$
declare
  v_uid    uuid := (select auth.uid());
  v_swipe  public.swipes%rowtype;
  v_user1  uuid;
  v_user2  uuid;
  v_match  uuid;
begin
  if v_uid is null then
    raise exception 'Not authenticated';
  end if;

  if not public.is_plus() then
    raise exception 'Rewind is a RoamMate+ benefit';
  end if;

  select * into v_swipe from public.swipes
  where swiper_id = v_uid
  order by created_at desc, id desc
  limit 1;

  if v_swipe.id is null then
    raise exception 'There is no swipe to rewind';
  end if;

  v_user1 := least(v_uid, v_swipe.target_id);
  v_user2 := greatest(v_uid, v_swipe.target_id);

  select id into v_match from public.matches
  where user1_id = v_user1 and user2_id = v_user2;

  -- A proposal this swipe is still waiting on: withdraw it. Only the
  -- traveler's own like creates one with solo_id = swiper; a group-side
  -- proposal about this swiper belongs to the group and stays.
  delete from public.trip_invites i
  where i.group_id = v_swipe.target_id
    and i.solo_id = v_uid
    and i.status = 'PENDING'
    and exists (
      select 1 from public.profiles g
      where g.id = v_swipe.target_id and g.profile_type = 'GROUP'
    );

  -- A seat this swipe took: give it back.
  delete from public.trip_members tm
  where tm.group_id = v_swipe.target_id and tm.member_id = v_uid;

  if v_match is not null then
    delete from public.matches where id = v_match;
  end if;

  delete from public.swipes where id = v_swipe.id;

  return query select v_swipe.target_id, v_swipe.direction, v_match is not null;
end;
$$;

grant execute on function public.rewind_last_swipe() to authenticated;
