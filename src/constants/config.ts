/**
 * Environment-backed configuration.
 *
 * Everything here comes from EXPO_PUBLIC_* variables, which Expo inlines into
 * the bundle at build time — so only publishable values belong in this file.
 */

function required(name: string, value: string | undefined): string {
  if (!value) {
    throw new Error(
      `Missing ${name}. Copy .env.example to .env and fill it in before starting the app.`,
    );
  }
  return value;
}

export const SUPABASE_URL = required(
  'EXPO_PUBLIC_SUPABASE_URL',
  process.env.EXPO_PUBLIC_SUPABASE_URL,
);

export const SUPABASE_ANON_KEY = required(
  'EXPO_PUBLIC_SUPABASE_ANON_KEY',
  process.env.EXPO_PUBLIC_SUPABASE_ANON_KEY,
);

export const GOOGLE_WEB_CLIENT_ID = process.env.EXPO_PUBLIC_GOOGLE_WEB_CLIENT_ID ?? '';
export const GOOGLE_IOS_CLIENT_ID = process.env.EXPO_PUBLIC_GOOGLE_IOS_CLIENT_ID ?? '';

/** Store-compliance links surfaced in Login and Profile. */
export const PRIVACY_POLICY_URL =
  process.env.EXPO_PUBLIC_PRIVACY_POLICY_URL ?? 'https://roammate.app/privacy';
export const TERMS_URL = process.env.EXPO_PUBLIC_TERMS_URL ?? 'https://roammate.app/terms';
export const SUPPORT_EMAIL = process.env.EXPO_PUBLIC_SUPPORT_EMAIL ?? 'support@roammate.app';

/**
 * What RoamSquad prices in.
 *
 * Expenses still carry their own currency column, so a ledger can hold a
 * booking paid abroad; this is only what a new expense defaults to and what
 * a netted balance is shown in.
 */
export const DEFAULT_CURRENCY = 'USD';

/**
 * RoamSquad+, the paid tier.
 *
 * Off for the first release. The purchase button never worked — it raised an
 * alert saying the product was not configured — and an app that offers a
 * purchase it cannot complete is rejected under Guideline 2.1 before anything
 * else about it is looked at. Wiring StoreKit needs products in App Store
 * Connect, a receipt-validation endpoint and sandbox testers, and shipping
 * untested purchase code earns the same rejection a second time.
 *
 * With this off there is no upsell anywhere, the deck filters are free, and
 * requests to join are visible to the trip they are addressed to. The daily
 * like limit is lifted in migration 47 as well — lifting it in one layer only
 * would leave Postgres refusing a swipe and pointing at a product the app no
 * longer sells.
 *
 * Nothing is deleted. PaywallScreen, `subscriptions` and `is_plus()` all stay,
 * so 1.1 is this flag, the real purchase flow, and migration 47 reversed.
 */
export const PLUS_ENABLED = false;

export const AVATAR_BUCKET = 'avatars';
export const DECK_PAGE_SIZE = 20;

/** Including the primary one, so the gallery holds five more. */
export const MAX_PROFILE_PHOTOS = 6;

/**
 * A demo build: email sign-in is offered and the phone gate is skipped.
 *
 * Set by the `demo` EAS profile and by nothing else. It has to be the exact
 * string "1", it is baked in at build time, and the production profile does
 * not set it — so a production binary cannot be talked into this at runtime.
 *
 * The phone gate it lifts is a client-side one. No policy or function in the
 * database has ever consulted `phone_verified`; it is a badge, not a key. So
 * a demo tester sees the real app against the real data, with the same row
 * level security as everybody else.
 */
export const DEMO_BUILD = process.env.EXPO_PUBLIC_DEMO_BUILD === '1';

/**
 * Solo-to-solo matching: one traveler pairing up with another.
 *
 * On, and staying on for the first release. A solo traveler can swipe trips
 * or other travelers, and squad members can swipe solos too — finding one
 * person to go with is a real reason people open this app, not a lesser
 * version of joining a squad.
 *
 * The cost is known and accepted: this half is what App Review is most
 * likely to read as Guideline 4.3(b), a swipe deck the store already has
 * plenty of. The answer is not to cut the feature but to make sure the
 * trip-coordination layer is what a reviewer meets first — see
 * docs/APP_STORE_SUBMISSION.md for how the listing and the review notes
 * carry that argument. Turning this off is one edit if 4.3(b) ever lands.
 */
export const BUDDY_MATCHING_ENABLED = true;
