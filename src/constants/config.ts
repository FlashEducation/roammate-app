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
