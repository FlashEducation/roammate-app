-- ============================================================================
-- RoamSquad — a notification kind for the trip itself arriving.
--
-- Everything the queue carries so far is somebody else acting: a message, a
-- request, a vote, somebody joining or leaving. A departure date is the one
-- thing that matters without anyone doing anything, and it is the one people
-- most want warning about — it is when packing, deposits and airport runs
-- stop being hypothetical.
--
-- Separate migration because Postgres refuses to use an enum value in the
-- transaction that adds it. The function lands in 46.
-- ============================================================================

alter type public.notification_kind add value if not exists 'TRIP_STARTING_SOON';
