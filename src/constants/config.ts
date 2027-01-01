import Constants from 'expo-constants';

/**
 * Environment-backed configuration.
 *
 * Everything here comes from EXPO_PUBLIC_* variables, which Expo inlines into
 * the bundle at build time, so only publishable values belong in this file.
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
  process.env.EXPO_PUBLIC_PRIVACY_POLICY_URL ?? 'https://roamsquad.app/privacy.html';
export const TERMS_URL = process.env.EXPO_PUBLIC_TERMS_URL ?? 'https://roamsquad.app/terms.html';
/** The page an invite link opens; see docs/invite.html. */
export const INVITE_PAGE_URL =
  process.env.EXPO_PUBLIC_INVITE_PAGE_URL ?? 'https://roamsquad.app/invite.html';
export const SUPPORT_EMAIL = process.env.EXPO_PUBLIC_SUPPORT_EMAIL ?? 'support@roamsquad.app';

/**
 * What Roamsquad prices in.
 *
 * Expenses still carry their own currency column, so a ledger can hold a
 * booking paid abroad; this is only what a new expense defaults to and what
 * a netted balance is shown in.
 */
export const DEFAULT_CURRENCY = 'USD';

export const AVATAR_BUCKET = 'avatars';
export const DECK_PAGE_SIZE = 20;

/**
 * Placeholder configuration, named out loud in development.
 *
 * Two values in app.json ship as REPLACE_ placeholders, and both fail
 * silently in the features that need them: push registration skips itself,
 * and Google Sign-In on iOS has no reversed client ID to come back to. A
 * release build must never break over a placeholder, so this only warns,
 * only in development, and names the feature each placeholder disables.
 */
export function warnOnPlaceholderConfig(): void {
  if (!__DEV__) return;

  try {
    const projectId = Constants.expoConfig?.extra?.eas?.projectId;
    if (typeof projectId === 'string' && projectId.startsWith('REPLACE_')) {
      console.warn(
        '[config] Push notifications are disabled: the EAS project ID in app.json is still a placeholder. Set extra.eas.projectId to the real EAS project ID.',
      );
    }

    const plugins = Constants.expoConfig?.plugins ?? [];
    for (const entry of plugins) {
      const props = Array.isArray(entry) ? entry[1] : undefined;
      const scheme = (props as { iosUrlScheme?: unknown } | undefined)?.iosUrlScheme;
      if (typeof scheme === 'string' && scheme.includes('REPLACE')) {
        console.warn(
          '[config] Google Sign-In is disabled on iOS: the reversed client ID in app.json is still a placeholder. Set the Google plugin iosUrlScheme to the real reversed client ID.',
        );
      }
    }
  } catch {
    // Reading config must never be the thing that breaks a launch.
  }
}

/** Including the primary one, so the gallery holds five more. */
export const MAX_PROFILE_PHOTOS = 6;
