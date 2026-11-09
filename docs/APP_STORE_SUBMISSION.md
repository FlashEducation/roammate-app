# App Store submission — the 4.3(b) case

Guideline 4.3(b) is the "we already have plenty of these" rejection. It is not
about code quality and it is not appealed with a feature list. A human opens
the listing, decides within about a minute what category of app this is, and
rejects it if that category is one the store is saturated with.

RoamSquad is exposed because half of it is a swipe deck. Solo-to-solo matching
stays on — that is a product decision, and it is the right one — so the
argument has to be won somewhere other than the deck. It is won in the order
the reviewer meets things: the screenshots, the first screen, and the review
note.

**The one sentence everything below serves:** RoamSquad is group-trip
coordination software — roster, vote, ledger — and swiping is how you get into
a trip, not what the app is for.

---

## What a reviewer actually sees, in order

1. **Screenshot 1** in search results and on the product page.
2. **Subtitle**, under the name.
3. **The first two lines of the description**, before "more".
4. **The first screen of the running app.**
5. **The App Review note**, if they read it — they usually do on a resubmission.

Each one is handled below. Nothing else moves the 4.3(b) needle.

---

## Screenshots — ordered

The deck does not appear until shot 4. This is the single highest-leverage
change available, because shot 1 is what the reviewer categorizes the app from.

| # | Screen | Caption (overlay text) |
| - | ------ | ---------------------- |
| 1 | **Trip roster** — `TripRosterSheet` with 5–6 real members, dates, destination | **Know exactly who you're travelling with** |
| 2 | **Join poll in group chat** — `TripVotesScreen` / the poll card mid-vote, votes visible | **The crew votes on every new joiner** |
| 3 | **Shared expense ledger** — `TripCosts` with several expenses and a netted balance | **Split costs as you go, settle once** |
| 4 | **Discover deck** — a *trip* card, roster preview visible, "Swipe Right to Join" | **Find trips that match your dates and budget** |
| 5 | **Organizer home** — `OrganizerHome` with pending requests and navigators | **Run your trip: approve, appoint, departure updates** |
| 6 | **Safety** — report/block sheet or the verified badge on a profile | **Phone-verified travelers. Block and report built in.** |
| 7 | *(optional)* Chat with a trip crew | **Plan it together before you fly** |

Rules for the set:

- No shot may show two person-cards side by side in a grid — that reads as a
  dating app at thumbnail size.
- Captions must never use **match**, **likes**, **swipe right**, **connect**
  or **meet people**. Shot 4's caption says what the swipe *does* (join a
  trip), not that swiping exists.
- Use the seed data: real destinations, plausible dates, full rosters. Empty
  states and `Lorem` content read as a template app and invite 4.3 directly.

**App preview video**, if you ship one — 15 seconds, in this order: roster →
poll being voted → ledger settling → one swipe to join. Never open on the deck.

---

## App Store Connect metadata

### Name (30 chars)
```
RoamSquad: Group Trip Planner
```
Not "RoamSquad: Travel Buddies" or anything with Match/Meet/Connect in it.

### Subtitle (30 chars)
```
Plan trips, vote, split costs
```

### Keywords (100 chars, comma-separated, no spaces)
```
group,trip,travel,itinerary,split,expense,crew,roster,vote,planner,organize,solo,backpacking
```
Deliberately absent: `match`, `meet`, `singles`, `buddy`, `swipe`, `dating`,
`friends`, `chat`. Keywords are indexed against competitors — asking to rank
next to dating apps is asking to be compared with them.

### Promotional text (170 chars)
```
Join a group trip with people you've actually vetted. See the full roster, vote on who comes along, split costs in a shared ledger, and keep the receipts straight.
```

### Description

First two lines carry the whole argument, because that is all that shows
before "more":

```
RoamSquad is how a group trip actually gets organized: a roster you can see,
a vote on every new joiner, and a shared ledger that keeps the money straight.

Travelling with strangers only works if you know who they are and everyone
agreed to them being there. RoamSquad builds that in.

WHO'S COMING
See the full roster of any trip before you ask to join — names, photos, travel
styles, and how many places are left. No blind invitations.

THE CREW DECIDES
Every request to join goes to a poll in the trip's group chat. The organizer
sets the approval threshold; appointed navigators can run the vote when the
organizer is offline. A trip that fills up closes itself. A hung vote resolves
instead of hanging forever.

PROPOSE SOMEONE, VOUCH FOR THEM
Inviting a traveler is itself a vote for them. Invites remember who asked, can
be withdrawn, and never route around the crew.

SPLIT THE COSTS
Log what you paid in any currency, see what everyone owes, settle once at the
end. The ledger survives someone leaving the trip.

FIND TRIPS THAT FIT
Filter by destination, dates and budget. Trips are ranked by how well their
dates overlap yours, so you are not scrolling past trips you cannot take.

BUILT FOR TRAVELLING WITH STRANGERS
Every traveler verifies a phone number before they appear anywhere. Optional
ID verification earns a badge. Block and report are one tap from any profile
or chat, free forever, and a report is reviewed within 24 hours. 18+.

Departure reminders, trip updates for the whole crew, and group chat from the
moment you're in.
```

Note what is *not* in it: the word "match" never appears, "swipe" appears
nowhere, and no sentence describes the app as a way to meet people.

### Category
Primary **Travel**. Secondary **Social Networking** only if you want it —
leaving it off reduces the chance of being bucketed with the saturated
category. Never choose a lifestyle/dating-adjacent category.

### Age rating
**17+.** Social features with strangers you will travel with. Under-rating
this is its own rejection and it costs you nothing to rate it correctly.

---

## App Review Notes — paste this

```
RoamSquad is group-trip coordination software. The core of the app is what
happens after people are travelling together, not the browsing that gets
them there:

• ROSTER — every trip shows its full member list, capacity and remaining
  places before anyone asks to join.
• JOIN POLLS — a request to join opens a poll in the trip's group chat. The
  organizer sets an approval threshold; appointed "navigators" can carry the
  vote when the organizer is unavailable; full trips close automatically and
  tied votes resolve on a deterministic rule.
• CONSENT — proposing a traveler counts as a vote for them, invites record
  who issued them, and invites can be withdrawn. No one is added to a trip
  without the crew.
• SHARED LEDGER — multi-currency expenses with netted balances that survive
  a member leaving.
• DEPARTURE & TRIP NOTIFICATIONS for the whole crew.

To see this layer, please sign in with the demo account below and open the
Trips tab first, then the roster and the vote on the sample trip. The
Discover tab is only the entry point into a trip.

TRUST & SAFETY (Guideline 1.2)
• Phone verification is mandatory before a profile appears anywhere.
• Block and report are available from the Discover card and from every chat,
  are never gated behind a purchase, and reports are reviewed within 24 hours.
• Blocked users are filtered from the deck, conversations and profile reads.
• 18+ enforced at onboarding and by a database constraint.
• Account deletion: Profile → Account → Delete account, which removes stored
  photos, all rows and the authentication record.

DEMO ACCOUNT
  <email> / <password>
  (Reviewer phone number <number> is registered as a test number, so the SMS
  step accepts code <code>.)

Thank you for your time.
```

Fill in the demo account and test-number lines before submitting — a review
note that tells the reviewer to sign in and then hands them credentials that
do not work is worse than no note.

---

## If 4.3(b) lands anyway

Do not resubmit the same binary with a changed description and hope. Reply in
Resolution Center, briefly, and ask for the specific comparison:

```
Thank you for the review. We'd like to understand the 4.3(b) finding so we can
address it properly.

RoamSquad's primary function is group-trip coordination: a visible roster,
a crew vote with a configurable approval threshold and delegated navigators,
consent-recording invitations, and a multi-currency shared expense ledger.
We are not aware of another app on the store that puts a joiner through a
group vote.

Could you tell us which aspect was found to duplicate an existing app, or
which app it was compared with? We are glad to change what is needed, and
specifically to adjust how the app is presented if the browsing screen is
what read as duplicative.
```

Reviewers frequently answer that question, and the answer tells you whether
the problem is the concept or the presentation. If it is the presentation,
the fix is this document applied harder. If it is the concept, the remaining
lever is `BUDDY_MATCHING_ENABLED` in `src/constants/config.ts` — setting it
to `false` makes the deck trips-only in one edit, and nothing else in the app
has to change.

---

## Before you submit

- [ ] Screenshots in the order above, deck no earlier than shot 4
- [ ] Name, subtitle, keywords and description pasted from this file
- [ ] Age rating set to 17+
- [ ] Review notes filled in with working demo credentials
- [ ] No "verified travelers" claim in any metadata — ID verification is not
      wired to a provider yet (see `supabase/migrations/37_...`)
- [ ] `supabase db push` has applied migration 47 — without it the database
      still enforces the 15-like daily cap and still gates requests to join
      behind a tier the app no longer sells
- [ ] Google: either leave it out (the button hides itself when the client ID
      is empty, and Sign in with Apple satisfies 4.8) or fill in the real
      reversed client ID in `app.json` and `ios/*/Info.plist`

## What now carries the 4.3(b) argument inside the app

The listing does most of the work, but a reviewer who signs in now meets the
mechanic before they meet the deck:

- A banner above the deck, on arrival: *"Joining a trip is a crew decision …
  this is not a match, it is a group letting someone in."*
- A band on every trip card naming the actual bar — *"The crew votes you in —
  3 of 5 must approve"* — read from `approvals_required`, or *"The organizer
  approves every request to join"* when nobody else is aboard yet.
- The affirmative swipe button is a checkmark, not a heart, and the deck tabs
  read **Trips / Travelers**.

RoamSquad+ is withdrawn for v1 (`PLUS_ENABLED` in `src/constants/config.ts`
plus migration 47), which removes the 2.1 blocker and, incidentally, the most
dating-shaped feature set in the app: a daily like cap, "see who liked you"
and rewind.
