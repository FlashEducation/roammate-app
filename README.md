# RoamSquad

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

Matching happens entirely through swipe gestures — there is no separate
"request" button anywhere in the app.

| Swiper | Target | Swipe right means | Result |
| ------ | ------ | ----------------- | ------ |
| Solo   | Group  | Request to join the trip | **Instant match** — the chat opens right away |
| Solo   | Solo   | Like | Match **only** when the like is reciprocated |
| Group  | anyone | — | Groups never swipe; solos initiate. The database rejects it |

`Swipe Right` = Like / Request to Join · `Swipe Left` = Pass.

All of this is enforced in `public.handle_swipe()` (see
`supabase/migrations/01_init.sql`), not in the client, so the rules hold no
matter what calls the API.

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
supabase db push                # applies supabase/migrations/*
supabase functions deploy delete-account
supabase secrets set SERVICE_ROLE_KEY=<service-role-key>
```

The migrations create the schema, the row level security policies, the
match-making trigger, the `avatars` storage bucket and its policies, and add
`messages` / `matches` to the realtime publication.

`supabase/seed.sql` fills a local database with three group trips and three solo
travelers so the deck has something in it.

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

### 3c. Email invitations

A trip's crew comes from two places: travelers the organizer has matched with,
and people invited by email. The second is the one a group that already exists
needs, and it only works once a provider is wired in.

```bash
supabase secrets set RESEND_API_KEY=re_...
supabase secrets set INVITE_FROM="RoamSquad <invites@yourdomain>"
supabase secrets set DRAIN_SECRET=<the value the push drain already uses>
supabase functions deploy send-invite-emails
```

Then, in the SQL editor, so the values never leave the dashboard:

```sql
select vault.create_secret(
  'https://<project-ref>.functions.supabase.co/send-invite-emails',
  'roammate_email_function_url');
select vault.create_secret('https://<your-app-domain>/invite',
  'roammate_invite_base_url');
```

`roammate_invite_base_url` is what the link in the email points at, and it has
to be a page you control that redirects to `roammate://invite/<token>` — or an
Apple App Site Association domain, if you set up universal links. Without that
secret nothing is queued at all, rather than an email going out with a broken
link in it.

Migration 48 enqueues an invitation on insert and `private.drain_emails()`
sends it once a minute, the same shape as the push queue. Unsent rows stay in
`public.email_queue` with their `last_error`, and five failures retire one.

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
│   ├── LoginScreen, HomeScreen (Discover), TripsScreen,
│   ├── MatchesScreen (Messages), ChatScreen,
│   └── ProfileScreen, EditProfileScreen, BlockedUsersScreen
├── services/            auth, profiles, swipes, matches, messages, storage, moderation
├── types/               database types (regenerate with supabase gen types)
└── utils/               date/time formatting helpers

supabase/
├── migrations/01_init.sql                      schema, RLS, match trigger, storage
├── migrations/02_moderation_and_discovery.sql  blocks, reports, discovery RPCs
├── migrations/03_blocked_list_and_...sql       blocked-list RPC, report retention
├── functions/delete-account/                   account deletion edge function
├── functions/send-invite-emails/               email invitation delivery
├── tests/                                      26 SQL assertions over the schema
└── seed.sql                                    local sample data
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
| `npm run fn:deploy` | Deploy the account-deletion function |
| `npm run format` | Prettier over the repo |

### A note on Watchman

`metro.config.js` runs Metro with its own file crawler rather than Watchman.
Watchman refuses to watch some macOS folders (`~/Desktop`, `~/Documents`) until
it is granted Full Disk Access, and Metro then *hangs* on `watch-project`
instead of failing with a message. Once watchman is healthy:

```bash
ROAMMATE_USE_WATCHMAN=1 npm start
```
