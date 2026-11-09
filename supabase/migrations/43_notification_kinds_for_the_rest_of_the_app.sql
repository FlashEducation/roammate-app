-- ============================================================================
-- RoamSquad — the rest of the things worth telling someone about.
--
-- The queue has carried five kinds: MATCH, MESSAGE, TRIP_MESSAGE, TRIP_INVITE
-- and TRIP_INVITE_SETTLED. That covers getting in and talking, and nothing
-- about being on a trip with other people, which is the part of this app that
-- lasts longer than a swipe:
--
--   TRIP_MEMBER_JOINED   Somebody new is coming. The crew voted them in and
--                        then nobody told the crew it happened.
--   TRIP_MEMBER_LEFT     Somebody is not coming any more. Costs were being
--                        split between people who are no longer all there.
--   TRIP_UPDATED         The dates or the destinations changed. People book
--                        flights against those, so this is the one where
--                        silence is actually expensive.
--   TRIP_INVITE_EXPIRING A vote nobody finished, about to lapse by default.
--
-- Postgres refuses to use an enum value in the same transaction that adds it,
-- so the values land here and the triggers that use them land in 44.
-- ============================================================================

alter type public.notification_kind add value if not exists 'TRIP_MEMBER_JOINED';
alter type public.notification_kind add value if not exists 'TRIP_MEMBER_LEFT';
alter type public.notification_kind add value if not exists 'TRIP_UPDATED';
alter type public.notification_kind add value if not exists 'TRIP_INVITE_EXPIRING';
