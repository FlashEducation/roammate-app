import * as Linking from 'expo-linking';

import { supabase } from '@/lib/supabase';
import { clearWebUrl, isWeb } from '@/lib/webUrl';

/**
 * Turns an inbound auth link into a session.
 *
 * Supabase sends recovery and confirmation links as `roammate://reset#...`,
 * with the tokens in the URL *fragment* rather than the query — deliberately,
 * so they never reach a server's logs. Nothing in the app read them, so the
 * link opened Roamsquad and then sat there: signed out, with the tokens on the
 * doorstep.
 *
 * Both shapes are handled. Older projects send `access_token` and
 * `refresh_token` in the fragment; newer ones send a single `code` to
 * exchange. Whichever arrives, the result is a session the app can act on.
 */
export type AuthLinkResult = 'recovery' | 'signed_in' | 'error' | 'ignored';

function paramsFrom(url: string): URLSearchParams {
  const hash = url.includes('#') ? url.slice(url.indexOf('#') + 1) : '';
  const query = url.includes('?')
    ? url.slice(url.indexOf('?') + 1, url.includes('#') ? url.indexOf('#') : undefined)
    : '';
  // The fragment wins: when a link carries both, the fragment is the auth one.
  return new URLSearchParams(hash || query);
}

export async function handleAuthLink(url: string): Promise<AuthLinkResult> {
  if (!url) return 'ignored';

  const params = paramsFrom(url);
  const type = params.get('type');

  // Supabase reports link failures in the same fragment — an expired or
  // already-used recovery link arrives here, not as a thrown error.
  if (params.get('error') || params.get('error_description')) {
    clearWebUrl();
    // In a browser, backing out of Google comes back this way too.
    if (isWeb && params.get('error_code') !== 'otp_expired') return 'ignored';
    return 'error';
  }

  const accessToken = params.get('access_token');
  const refreshToken = params.get('refresh_token');
  const code = params.get('code');

  if (accessToken && refreshToken) {
    clearWebUrl();
    const { error } = await supabase.auth.setSession({
      access_token: accessToken,
      refresh_token: refreshToken,
    });
    if (error) return 'error';
    return type === 'recovery' ? 'recovery' : 'signed_in';
  }

  if (code) {
    const { error } = await supabase.auth.exchangeCodeForSession(code);
    if (error) return 'error';
    return type === 'recovery' ? 'recovery' : 'signed_in';
  }

  return 'ignored';
}

/** The link that launched the app, if it was an auth link. */
export async function consumeInitialAuthLink(): Promise<AuthLinkResult> {
  const url = await Linking.getInitialURL();
  return url ? handleAuthLink(url) : 'ignored';
}
