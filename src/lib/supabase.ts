import 'react-native-url-polyfill/auto';

import { createClient } from '@supabase/supabase-js';
import { AppState } from 'react-native';

import { SUPABASE_ANON_KEY, SUPABASE_URL } from '@/constants/config';
import { sessionStorage } from '@/lib/secureStorage';
import type { Database } from '@/types/database';

/**
 * How long a single request may hang before it is abandoned.
 *
 * Without this a request to an unreachable server never settles: fetch has no
 * timeout of its own, so on a dead connection the promise simply stays
 * pending. Every optimistic action then hangs with it — a swipe removes its
 * card, waits forever for a write that will never land, and neither records
 * the swipe nor tells the traveller anything went wrong.
 *
 * Generous enough for an avatar upload on a slow connection, short enough that
 * a lost network surfaces as an error the UI can recover from.
 */
const REQUEST_TIMEOUT_MS = 20_000;

function fetchWithTimeout(input: RequestInfo | URL, init?: RequestInit): Promise<Response> {
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), REQUEST_TIMEOUT_MS);

  // A caller's own signal still wins; this only adds an upper bound.
  init?.signal?.addEventListener('abort', () => controller.abort());

  return fetch(input, { ...init, signal: controller.signal }).finally(() => {
    clearTimeout(timeout);
  });
}

export const supabase = createClient<Database>(SUPABASE_URL, SUPABASE_ANON_KEY, {
  global: { fetch: fetchWithTimeout },
  auth: {
    storage: sessionStorage,
    autoRefreshToken: true,
    persistSession: true,
    // React Native has no URL bar to read an OAuth callback from; all sign-in
    // flows here exchange a native ID token instead.
    detectSessionInUrl: false,
  },
  realtime: {
    params: { eventsPerSecond: 10 },
  },
});

/**
 * Refresh tokens only while the app is in the foreground. Without this the
 * timer keeps firing in the background and burns through refresh attempts.
 */
AppState.addEventListener('change', (state) => {
  if (state === 'active') {
    void supabase.auth.startAutoRefresh();
  } else {
    void supabase.auth.stopAutoRefresh();
  }
});
