# Roamsquad

**Travel Better, Together.** A swipe-and-match travel app for solo travelers who
want to join group trips — or find another solo traveler to split costs with.

Built with React Native (Expo SDK 51), TypeScript, NativeWind and Supabase.

---

## Architecture

```
                         ┌──────────────────────────────────┐
                         │       REACT NATIVE (EXPO)        │
                         │         Mobile Frontend          │
                         └─────────────────┬────────────────┘
                                           │
           ┌───────────────────────────────┼───────────────────────────────┐
           │                               │                               │
           ▼                               ▼                               ▼
┌────────────────────┐        ┌────────────────────┐        ┌────────────────────┐
│  Google Auth SDK   │        │  Apple Auth SDK    │        │ NativeWind / UI    │
│ (ID token exchange)│        │ (identity token)   │        │ (swipe gestures)   │
└──────────┬─────────┘        └──────────┬─────────┘        └──────────┬─────────┘
           └───────────────────────────────┼───────────────────────────────┘
                                           ▼  supabase-js
                         ┌──────────────────────────────────┐
                         │        SUPABASE BACKEND          │
                         └─────────────────┬────────────────┘
                                           │
   ┌───────────────────────────────────────┼───────────────────────────────────────┐
   ▼                                       ▼                                       ▼
┌───────────────┐                  ┌───────────────┐                  ┌───────────────┐
│ Supabase Auth │                  │  PostgreSQL   │                  │ Supabase      │
│ (JWT/session) │                  │ (RLS + match  │                  │ Realtime      │
│               │                  │  trigger)     │                  │ (live chat)   │
└───────────────┘                  └───────┬───────┘                  └───────────────┘
                                           ▼
                                 ┌─────────────────────┐
                                 │  Supabase Storage   │
                                 │ (avatars & photos)  │
                                 └─────────────────────┘
```

## Matching rules

| Swiper | Target | Swipe right means | Result |
| ------ | ------ | ----------------- | ------ |
| Solo   | Group  | Request to join the trip | Match and seat **only** when the group likes back: the organizer alone, or everyone aboard if the trip approves new travelers (migration 35) |
| Solo   | Solo   | Like | Match **only** when the like is reciprocated |
| Group  | Solo   | Propose this traveler | The travelers already aboard vote; one no settles it, unanimity seats them |

`Swipe Right` = Like / Request to Join · `Swipe Left` = Pass.

All of this is enforced in `public.handle_swipe()` (see
`supabase/migrations/01_init.sql` and the invite machinery in migrations
20-24), not in the client, so the rules hold no matter what calls the API.

## Trips and invitations

A trip is its own row (`public.trips`, migration 26), not a kind of profile.
Any traveler, solo profile included, can organize a trip from the Trips tab
without giving up their own profile, and can run several at once. Being a
member works the same way: a traveler can belong to several trips at the
same time, organized and joined in any mix. Trips created the original way
(a GROUP profile from onboarding) keep working unchanged; their profile id
is also their trip id.

Trips that are not profiles cannot be swiped on, so they are discovered and
joined in the Trips tab through `discover_trips()` / `join_trip()`, which
apply the same rules as a right swipe: full trips refuse, a trip that voted
a traveler down stays silent, and a vetting trip turns the join into the
same unanimous member vote.

Invitations (migration 27) come in two forms, both expiring and revocable:

* **Personal invitations** name one traveler. They land in the invitee's
  Trips tab with the trip's details; accepting runs through the same
  vetting, capacity and block rules as joining, and the organizer can
  revoke a pending invitation.
* **Invite links** (`roammate://invite/<code>`) carry a random code whose
  SHA-256 hash is all the database stores, so a database read cannot mint
  working links. A link can be capped and revoked; redeeming one follows
  the same join rules.

Roamsquad+ members can also **rewind** their last swipe (migration 28): the
swipe is deleted and whatever it caused is undone, including the match and
the trip seat.

---

## Getting started

### 1. Install

```bash
npm install
cp .env.example .env     # then fill it in
```

### 2. Supabase

```bash
supabase start                  # local stack, or use a hosted project
supabase db push                # applies supabase/migrations/* (01 to 29)
npm run fn:deploy               # delete-account, send-notifications, validate-receipt
supabase secrets set SERVICE_ROLE_KEY=<service-role-key>
```

The migrations create the schema, the row level security policies, the
match-making trigger, the `avatars` storage bucket and its policies, and add
`messages` / `matches` to the realtime publication.

`supabase/seed.sql` fills a local database with three group trips and three solo
travelers so the deck has something in it.

**Push scheduling.** Migration 29 schedules the `send-notifications` edge
function every minute through pg_cron + pg_net. It reads the function URL
and service role key from Supabase Vault secrets named
`send_notifications_url` and `service_role_key`; where pg_cron is
unavailable or the secrets are unset it is a no-op with a notice, so the
migration chain applies everywhere.

**Roamsquad+ purchases.** The paywall sells `roammate_plus_monthly` and
`roammate_plus_yearly` through react-native-iap. Products must exist in App
Store Connect and Play Console under those ids. Every purchase is verified
by the `validate-receipt` edge function with the store itself before it
writes the `subscriptions` row, using `APPLE_SHARED_SECRET` and
`GOOGLE_PLAY_SERVICE_ACCOUNT_JSON` from the function environment (see
`.env.example`).

### 3. Auth providers

* **Google** — create OAuth clients (Web + iOS + Android) in the Google Cloud
  console, enable the Google provider in Supabase with the *web* client ID and
  secret, and put the web/iOS client IDs in `.env`. Set `iosUrlScheme` in
  `app.json` to your reversed iOS client ID.
* **Apple** — enable Sign in with Apple in your Apple developer account and in
  Supabase. `usesAppleSignIn` is already set in `app.json`.

Both providers use `supabase.auth.signInWithIdToken()`; no web redirect is
involved, which is why `detectSessionInUrl` is off. Signing in for the first
time *is* the sign-up: Supabase creates the `auth.users` row and the
`handle_new_user` trigger creates the matching profile.

### 3b. SMS verification

Every traveler confirms a phone number between signing in and onboarding. The
number is attached to the existing Apple/Google identity with
`updateUser({ phone })` + `verifyOtp({ type: 'phone_change' })`, so one person
is one account.

The number is stored **only** in `auth.users`. It is deliberately never copied
into `public.profiles`, because that table is readable by every signed-in user —
a phone column there would hand everyone's number to everyone else.

A hosted project needs an SMS provider (Twilio, MessageBird or Vonage) enabled
under Auth → Providers → Phone. Locally, `supabase/config.toml` registers fixed
test codes so the gate can be walked without sending a real message:

| Test number | Code |
| ----------- | ---- |
| +1 555 555 0100 – 0103 | `123456` |

### 4. Run

```bash
npx expo prebuild        # native modules (Google Sign-In, Apple auth) need a dev build
npm run ios              # or: npm run android
```

Expo Go cannot load `@react-native-google-signin/google-signin` or
`expo-apple-authentication`, so use a development build.

---

## Project structure

```
src/
├── components/
│   ├── auth/            OtpInput, CountryCodePicker, DevSignIn (dev builds only)
│   ├── chat/            ChatInput, MessageBubble
│   ├── swipe/           SwipeDeck (Reanimated), ProfileCard, SwipeActions, MatchOverlay
│   ├── ui/              Button, Pill, Avatar, Logo, EmptyState
│   ├── BlockModal.tsx   block confirmation
│   └── ReportModal.tsx  report sheet (reason + detail + block)
├── constants/           config (env), theme tokens, travel vocabulary
├── context/             AuthContext — session + profile + auth actions
├── hooks/               useDeck, useConversations, useChat
├── lib/                 supabase client, chunked SecureStore session storage
├── navigation/          AppNavigator (auth guard), MainTabNavigator, route types
├── screens/
│   ├── onboarding/      4-step wizard + step components
│   ├── PhoneVerificationScreen  SMS gate: number entry, OTP, resend cooldown
│   ├── LoginScreen, HomeScreen (Discover, with rewind), TripsScreen,
│   ├── CreateTripScreen (organize or edit a trip, outside onboarding),
│   ├── MatchesScreen (Messages), ChatScreen, TripScreen (roster, chat,
│   │   costs, and the organizer's invitation desk),
│   └── ProfileScreen, EditProfileScreen, BlockedUsersScreen, PaywallScreen
├── services/            auth, profiles, swipes, matches, messages, storage,
│                        moderation, trips (incl. invitations), billing, purchases
├── types/               database types (regenerate with supabase gen types)
└── utils/               date/time formatting helpers

supabase/
├── migrations/          01 to 29: schema, RLS, matching, trips, invitations,
│                        rewind, push scheduling (see each file's header)
├── functions/delete-account/     account deletion edge function
├── functions/send-notifications/ drains the push notification queue
├── functions/validate-receipt/   verifies store purchases, writes subscriptions
├── tests/                        218 SQL assertions over the schema
└── seed.sql                      local sample data
```

### Navigation flow

```
no session                              → LoginScreen
session + phone unverified              → PhoneVerificationScreen
session + verified + is_onboarded false → OnboardingScreen
session + verified + is_onboarded true  → MainTabNavigator
                                   ├── Discover  (swipe deck)
                                   ├── Trips     (group-trip matches)
                                   ├── Messages  (all conversations)
                                   └── Profile
```

Only one branch is mounted at a time, so there is no back gesture from the app
into login, or out of onboarding into a half-finished profile.

---

## Store compliance

| Requirement | Where it lives |
| ----------- | -------------- |
| Block users (Guideline 1.2) | `BlockModal`, reachable from the safety menu in Chat *and* on the Discover card; `blocks` table + `handle_block` trigger removes the match and messages |
| Report users (Guideline 1.2) | `ReportModal` from the same two menus, with "also block" on by default; `reports` table, and a report outlives the account it is about |
| Unblock | Profile → Blocked travelers, read through `list_blocked_profiles()` |
| Delete account (Guideline 5.1.1) | Profile → Account → Delete account, two confirmations; `delete-account` edge function removes storage, rows and the auth identity |
| Age gate | Onboarding requires 18+, enforced by a `CHECK` constraint on `profiles.age` |
| Privacy Policy / Terms | Linked from Login and Profile; placeholder text in `docs/` |

See `docs/STORE_COMPLIANCE.md` for the submission checklist.

---

## Scripts

| Command | What it does |
| ------- | ------------ |
| `npm start` | Expo dev server |
| `npm run ios` / `npm run android` | Build and run a dev build |
| `npm run typecheck` | `tsc --noEmit` |
| `npm run lint` | ESLint |
| `npm run db:push` | Apply migrations |
| `npm run db:test` | Run the SQL test suite against a plain Postgres (see `supabase/tests/README.md`) |
| `npm run fn:deploy` | Deploy all three edge functions |
| `npm run format` | Prettier over the repo |

### A note on Watchman

`metro.config.js` runs Metro with its own file crawler rather than Watchman.
Watchman refuses to watch some macOS folders (`~/Desktop`, `~/Documents`) until
it is granted Full Disk Access, and Metro then *hangs* on `watch-project`
instead of failing with a message. Once watchman is healthy:

```bash
ROAMMATE_USE_WATCHMAN=1 npm start
```
