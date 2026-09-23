-- ============================================================================
-- RoamSquad — a join poll moves while you are looking at it.
--
-- The poll card reads its tally through join_poll() once, when it mounts, and
-- again after the viewer votes. Everyone else's vote is invisible: the trip's
-- other travelers say yes, the bar is met, the traveler comes aboard — and a
-- member who had the chat open still sees "1 of 3 needed" with live Pass and
-- Welcome buttons on a decision that is already made.
--
-- The message row never changes (it carries only a pointer to the request), so
-- the thread's own subscription cannot carry this. The state lives in
-- `trip_invites` and `trip_invite_votes`, and neither was published for
-- realtime.
--
-- Both are already readable only by the trip's own travelers, and realtime
-- applies those same policies per subscriber, so publishing them tells nobody
-- anything they could not already read.
-- ============================================================================

alter publication supabase_realtime add table public.trip_invites;
alter publication supabase_realtime add table public.trip_invite_votes;

-- A vote is an update as often as an insert (people change their minds), and
-- an old-row payload is what lets a subscriber tell those apart.
alter table public.trip_invite_votes replica identity full;
alter table public.trip_invites replica identity full;
