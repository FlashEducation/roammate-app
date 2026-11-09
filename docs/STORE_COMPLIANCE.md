# Store compliance checklist

RoamSquad carries user-generated content (profiles, photos, chat), so both stores
apply their UGC rules. This is what is already implemented and what still needs
a human before submission.

## Implemented in the app

### Guideline 1.2 — user-generated content

- **Report** — two entry points, because a traveler has to be reportable
  before there is ever a conversation: the safety menu in `ChatScreen` (⋮ in the
  header) and the flag button on the Discover card. Both open `ReportModal`:
  six reasons, an optional free-text field, and an "also block" toggle that
  defaults to on. Reports land in `public.reports` with status `PENDING`, and a
  report is retained if the reported account is later deleted (the row keeps its
  reason, detail and timestamp; the identifiers are nulled).
- **Block** — `BlockModal` from either of those menus. Inserting into `public.blocks`
  fires `handle_block`, which deletes the match and its messages. The `profiles`
  SELECT policy then hides both users from each other, and `discover_profiles`
  filters them out of the deck.
- **Unblock** — Profile → Blocked travelers, which reads `list_blocked_profiles()`.
  It has to be an RPC: the `profiles` policy hides everyone in a block
  relationship with you, so a direct query would always come back empty.
- **Filtering** — blocked users never appear in the deck, in conversations, or
  in profile reads.
- **Terms of use** — linked on the login screen, acceptance is part of signing in.

### Guideline 5.1.1(v) — account deletion

Profile → Account → **Delete account**, behind two confirmations. It calls the
`delete-account` edge function, which uses the service role to remove:

1. every object under `avatars/<user-id>/`
2. messages, matches, swipes, blocks and the profile row
3. the `auth.users` record itself

If the function is unreachable the client falls back to the
`delete_my_account()` RPC (data only) and still signs the user out — deploy the
function before shipping so the auth record goes too.

### Trust and safety

- **Phone verification is mandatory.** Nobody reaches the deck without
  confirming an SMS code, which makes a report actionable and makes a banned
  account expensive to replace. The number lives in `auth.users` only — never in
  `public.profiles`, which every signed-in user can read.

### Other

- 18+ age gate in onboarding, backed by `CHECK (age between 18 and 120)`.
- Sessions are stored in the device keychain/keystore (chunked SecureStore), not
  in plain AsyncStorage.
- All table access goes through row level security; the client never holds a
  service-role key.

### Guideline 2.1 — RoamSquad+ is withdrawn from v1

The purchase button could not complete a purchase, which is a 2.1 rejection on
its own. Rather than ship untested StoreKit code, the tier is switched off:
`PLUS_ENABLED = false` in `src/constants/config.ts` removes every upsell entry
point, and migration 47 lifts the daily like cap and ungates requests to join
so nothing is left enforcing a tier that is no longer sold. `PaywallScreen`,
`subscriptions` and `is_plus()` are untouched, so 1.1 restores the tier with
the flag, a real purchase flow, and migration 47 reversed.

## Still needs a human before submission

- [ ] Publish real Privacy Policy and Terms URLs and set
      `EXPO_PUBLIC_PRIVACY_POLICY_URL` / `EXPO_PUBLIC_TERMS_URL`.
      `docs/PRIVACY_POLICY.md` and `docs/TERMS_OF_SERVICE.md` are drafts, not
      legal advice — have counsel review them.
- [ ] Commit to a **24-hour** moderation turnaround for reports (that promise is
      in the report confirmation copy) and staff a queue for
      `select * from reports where status = 'PENDING'`.
- [ ] Replace the placeholder artwork in `assets/`.
- [ ] Fill in App Store privacy nutrition labels: name, photo, email address,
      user content (messages), identifiers.
- [ ] Enable an SMS provider (Twilio / MessageBird / Vonage) under Auth →
      Providers → Phone, and budget for the per-message cost. Without one the
      phone gate blocks **every** sign-in, including App Review's.
- [ ] Provide a demo account for App Review — sign-in is Google/Apple only. The
      `__DEV__`-only email sign-in (`DevSignIn`) is the intended mechanism:
      ship a review build with it enabled, or register a reviewer phone number
      in the provider's test-number list so the SMS gate can be passed.
- [ ] Apple: confirm Sign in with Apple is offered wherever another third-party
      sign-in is (4.8) — it is, on iOS.
- [ ] Google Play: complete the Data Safety form and the Photo/Video permissions
      declaration for the avatar picker.
