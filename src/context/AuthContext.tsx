import type { Session } from '@supabase/supabase-js';
import * as Linking from 'expo-linking';
import React, {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useRef,
  useState,
} from 'react';
import { Alert } from 'react-native';


import {
  type AuthLinkResult,
  consumeInitialAuthLink,
  handleAuthLink,
} from '@/lib/authLinks';
import { consumeInitialInviteLink, handleInviteLink } from '@/lib/inviteLinks';
import { supabase } from '@/lib/supabase';
import * as authService from '@/services/auth';
import { registerForPush, unregisterPush } from '@/services/notifications';
import { isPhoneVerified } from '@/services/phone';
import { getProfile } from '@/services/profiles';
import type { ProfileRow } from '@/types/database';

interface AuthContextValue {
  /** null while the stored session is still being read. */
  session: Session | null;
  profile: ProfileRow | null;
  userId: string | null;
  /** Whether this traveler has confirmed a phone number. */
  phoneVerified: boolean;
  /** True until the first session + profile read settles. */
  initializing: boolean;
  profileLoading: boolean;
  refreshProfile: () => Promise<ProfileRow | null>;
  /** Re-reads the session, e.g. right after a phone number is confirmed. */
  refreshSession: () => Promise<void>;
  setProfile: (profile: ProfileRow) => void;
  signOut: () => Promise<void>;
  deleteAccount: () => Promise<void>;
  /**
   * True from the moment a recovery link is opened until a new password is
   * set. The session it creates is a real one, so without this flag the app
   * would drop the person straight into the deck with nothing said about the
   * password they came here to change.
   */
  recovering: boolean;
  endRecovery: () => void;
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [session, setSession] = useState<Session | null>(null);
  const [profile, setProfileState] = useState<ProfileRow | null>(null);
  const [initializing, setInitializing] = useState(true);
  const [profileLoading, setProfileLoading] = useState(false);
  const [recovering, setRecovering] = useState(false);
  const mounted = useRef(true);

  const loadProfile = useCallback(async (userId: string | null) => {
    if (!userId) {
      setProfileState(null);
      return null;
    }

    setProfileLoading(true);
    try {
      const row = await getProfile(userId);

      if (!row) {
        // `handle_new_user` creates a profile row as part of sign-up, so a
        // signed-in user without one means the account was removed
        // server-side. That session can never recover — every write fails the
        // foreign key on profiles.id — and leaving it in place strands the
        // traveler on onboarding, so end it.
        const stillExists = await authService.getUser();
        if (!stillExists) {
          if (__DEV__) console.warn('[auth] session belongs to a deleted account; signing out');
          await authService.signOut().catch(() => undefined);
          if (mounted.current) {
            setProfileState(null);
            setSession(null);
          }
          return null;
        }
      }

      if (mounted.current) setProfileState(row);

      // Only once there is a profile — registering for a half-built account
      // would notify somebody who cannot yet be matched with.
      if (row?.is_onboarded) {
        void registerForPush(userId);
      }

      return row;
    } catch (error) {
      if (__DEV__) console.warn('[auth] failed to load profile', error);
      return null;
    } finally {
      if (mounted.current) setProfileLoading(false);
    }
  }, []);

  useEffect(() => {
    mounted.current = true;

    // 1. Restore whatever session is on the device.
    void (async () => {
      try {
        const restored = await authService.getSession();
        if (!mounted.current) return;
        setSession(restored);
        await loadProfile(restored?.user.id ?? null);
      } finally {
        if (mounted.current) setInitializing(false);
      }
    })();

    // 2. Then follow sign-in / sign-out / token refresh.
    const { data: subscription } = supabase.auth.onAuthStateChange((event, nextSession) => {
      if (!mounted.current) return;
      setSession(nextSession);

      if (event === 'SIGNED_OUT' || !nextSession) {
        setProfileState(null);
        setRecovering(false);
        return;
      }

      // Fired when a recovery link establishes the session.
      if (event === 'PASSWORD_RECOVERY') setRecovering(true);

      // A token refresh does not change the profile, so skip the round trip.
      if (event === 'TOKEN_REFRESHED') return;

      void loadProfile(nextSession.user.id);
    });

    return () => {
      mounted.current = false;
      subscription.subscription.unsubscribe();
    };
  }, [loadProfile]);

  const endRecovery = useCallback(() => setRecovering(false), []);

  /*
    Inbound auth links live here because the session does.

    supabase-js only emits PASSWORD_RECOVERY when it parses the URL itself,
    which it does on the web and not in a React Native app — setSession fires
    SIGNED_IN like any other sign-in. Relying on that event put somebody who
    tapped a reset link straight onto the deck, signed in, with the password
    they came to change untouched. So the link's own `type=recovery` is what
    sets this, not the auth event.
  */
  useEffect(() => {
    let active = true;

    const settle = (result: AuthLinkResult) => {
      if (!active) return;
      if (result === 'recovery') setRecovering(true);
      if (result === 'error') {
        Alert.alert(
          'That link has expired',
          'Password links can only be used once. Ask for a new one from the login screen.',
        );
      }
    };

    void consumeInitialAuthLink().then(settle);
    void consumeInitialInviteLink();
    const subscription = Linking.addEventListener('url', ({ url }) => {
      // An invite link is not an auth link; route it and stop there.
      if (handleInviteLink(url)) return;
      void handleAuthLink(url).then(settle);
    });

    return () => {
      active = false;
      subscription.remove();
    };
  }, []);

  const refreshProfile = useCallback(
    () => loadProfile(session?.user.id ?? null),
    [loadProfile, session],
  );

  const setProfile = useCallback((next: ProfileRow) => {
    setProfileState(next);
  }, []);

  const refreshSession = useCallback(async () => {
    const next = await authService.getSession();
    if (mounted.current) setSession(next);
  }, []);

  const signOut = useCallback(async () => {
    // Before the session goes: the next person to sign in on this device must
    // not inherit the previous traveler's matches.
    await unregisterPush();
    await authService.signOut();
    setProfileState(null);
    setSession(null);
  }, []);

  const deleteAccount = useCallback(async () => {
    await authService.deleteAccount();
    setProfileState(null);
    setSession(null);
  }, []);

  const value = useMemo<AuthContextValue>(
    () => ({
      session,
      profile,
      userId: session?.user.id ?? null,
      phoneVerified: isPhoneVerified(session),
      initializing,
      profileLoading,
      refreshProfile,
      refreshSession,
      setProfile,
      signOut,
      deleteAccount,
      recovering,
      endRecovery,
    }),
    [
      session,
      profile,
      initializing,
      profileLoading,
      recovering,
      endRecovery,
      refreshProfile,
      refreshSession,
      setProfile,
      signOut,
      deleteAccount,
    ],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthContextValue {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used inside an <AuthProvider>.');
  }
  return context;
}
