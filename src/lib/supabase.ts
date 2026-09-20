import 'react-native-url-polyfill/auto';

import { createClient } from '@supabase/supabase-js';
import { AppState } from 'react-native';

import { SUPABASE_ANON_KEY, SUPABASE_URL } from '@/constants/config';
import { sessionStorage } from '@/lib/secureStorage';
import type { Database } from '@/types/database';

export const supabase = createClient<Database>(SUPABASE_URL, SUPABASE_ANON_KEY, {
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
