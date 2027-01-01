# Database tests

`01_matching_test.sql` exercises the parts of the schema that the client trusts
to be true: the match-making trigger, the block cascade, every RLS policy, the
discovery RPC and account deletion. 22 assertions, each printing `t` when it
passes.

## Against a plain Postgres (no Supabase required)

`00_local_shim.sql` creates the small slice of Supabase the migrations touch —
the `auth` and `storage` schemas, `auth.users`, `auth.uid()`, the
`authenticated` role and the realtime publication. `auth.uid()` reads the
`app.current_user_id` setting, so a test can act as any user with
`set app.current_user_id = '<uuid>'`.

```bash
createdb roammate
psql -d roammate -v ON_ERROR_STOP=1 \
  -f supabase/tests/00_local_shim.sql \
  -f supabase/migrations/01_init.sql \
  -f supabase/migrations/02_moderation_and_discovery.sql \
  -f supabase/migrations/03_blocked_list_and_report_retention.sql \
  -f supabase/tests/01_matching_test.sql
```

Every row should read `t`, and T5/T6 should print `passed=t`.

## Against a local Supabase stack

Skip the shim — `supabase start` provides all of it:

```bash
supabase db reset
psql "$(supabase status -o env | grep DB_URL | cut -d= -f2-)" \
  -f supabase/tests/01_matching_test.sql
```

## What each test covers

| Tests | Area |
| ----- | ---- |
| T0 | `handle_new_user` creates a profile on sign-up |
| T1–T4 | Match rules: solo→group instant, solo→solo reciprocal only, pass never matches |
| T5–T6 | Groups cannot swipe; duplicate swipes are rejected |
| T7–T8 | `discover_profiles` excludes self, already-swiped and the wrong profile type |
| T9–T13 | RLS on matches and messages: participants only |
| T14 | `list_conversations` preview and ordering |
| T15–T17 | Blocking removes the match and hides both profiles |
| T18–T19 | Reports are readable by the reporter only |
| T22–T23 | `list_blocked_profiles` — the one read that has to bypass the profiles policy |
| T20–T21 | `delete_my_account` removes profile, swipes and matches |
| T24–T25 | A report outlives the deletion of the account it is about |
| R1–R7 | `trip_roster_preview`: visible without membership, honors blocks both ways, carries each member's photo gallery |
| P1–P6 | Columns a client must not award itself: the Verified badge and a paid Boost, attempted as a signed-in client rather than inspected as grants |
| N1–N5, W1–W5, B1–B4, O1–O4 | Voters are notified; a traveler can withdraw a request they raised (but not see a proposal about them); a block settles the vote it touches; an organizer can find the trip they run |
| F1–F6, H1–H8 | A full trip refuses joins and leaves the deck; a vote re-resolves when the roster changes, lapses on a deadline, and can be withdrawn by the organizer |
| K1–K6 | The deck ranks on fit: availability first (a date clash is fatal), then shared destinations, then budget — above the paid boost |
| I1–I16, V1–V8 | Trip invites: an organizer's right swipe is a proposal; every traveler aboard must agree, one no settles it; a declined traveler cannot walk in by swiping back; the per-trip "vet new joiners" switch turns arrivals into requests and approval finishes the join |
| S1–S13 | Derived trip numbers: the avatar stack, traveler count and spots left all follow `trip_members`; seats return on removal; the Verified badge cannot be self-awarded |
| M1–M16 | Trips as their own rows: a solo traveler organizes, one organizer runs several trips, a traveler is a member of several trips at once (including a legacy group trip), capacity and discovery on trips that are not profiles |
| I1–I18 | Personal invitations: organizer only, invitee inbox and notification, accept/decline, vetting vote on accept, accepting a second trip while on a first, revoke, expiry, capacity rechecked at acceptance, blocks close invitations |
| L1–L12 | Invite links: only the hash is stored, preview and redeem, use caps, revocation, expiry, a link cannot oversell a full trip, redemption into a vetting trip starts the vote |
| R1–R9 | Rewind: Plus-gated, matched and unmatched likes, a trip seat returned by rewinding the joining swipe, a pass, and the empty case |
| E1–E22 | The organizer votes on who joins; a block reaches shared trips; a report keeps the conversation it is about |
| B1–B17 | A like on a trip is a request: no match and no seat until the trip likes back, from the deck and the Trips tab; a no, who may answer, the last seat, invite links, and starting over after leaving |
| D1–D7 | Sample travelers and trips are offered to the demo account only, real ones to everyone else, and no client can change sides |
| C1–C9 | ID and registry badges: how a check ends, a possible match waits for a person, an under-18 ID is refused and reported, and no client can award itself either badge |
| T1–T6 | A phone's push token follows whoever is signed in on it; nobody can claim one while signed out or pass off something that is not a token |
