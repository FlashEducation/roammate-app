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

import { type AuthLinkResult, consumeInitialAuthLink, handleAuthLink } from '@/lib/authLinks';
import { consumeInitialInviteLink, handleInviteLink } from '@/lib/inviteLinks';
import { consumeInitialOpenLink, handleOpenLink } from '@/lib/openLinks';
import { supabase } from '@/lib/supabase';
import * as authService from '@/services/auth';
import { registerForPush, unregisterPush } from '@/services/notifications';
import { isPhoneVerified } from '@/services/phone';
import { getProfile } from '@/services/profiles';
import type { ProfileRow } from '@/types/database';

type ProfileGap = 'unknown' | 'missing' | 'failed';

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
  /**
   * Why there is no `profile` for the current session. `missing` is an answer
   * from the server (nothing saved yet, so onboard); `failed` means the server
   * could not be asked, and must never be treated as a new traveler.
   */
  profileGap: ProfileGap;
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

/**
 * Hands the live-message connection the session's token.
 *
 * supabase-js does this for a new sign-in and a token refresh but not for a
 * session restored at launch, so chats opened after a restart subscribed as an
 * anonymous visitor and row level security sent them nothing. Must run before
 * `setSession`, which is what mounts the screens that subscribe.
 */
function authorizeRealtime(session: Session | null) {
  if (session) void supabase.realtime.setAuth(session.access_token);
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [session, setSession] = useState<Session | null>(null);
  const [profile, setProfileState] = useState<ProfileRow | null>(null);
  const [initializing, setInitializing] = useState(true);
  const [profileLoading, setProfileLoading] = useState(false);
  const [profileGap, setProfileGap] = useState<ProfileGap>('unknown');
  const [recovering, setRecovering] = useState(false);
  /** Whose profile is loaded, readable from the auth listener. */
  const loadedFor = useRef<string | null>(null);
  const mounted = useRef(true);

  const loadProfile = useCallback(async (userId: string | null) => {
    if (!userId) {
      loadedFor.current = null;
      setProfileState(null);
      setProfileGap('unknown');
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

      if (mounted.current) {
        loadedFor.current = row ? userId : null;
        setProfileGap(row ? 'unknown' : 'missing');
        setProfileState(row);
      }

      // Only once there is a profile — registering for a half-built account
      // would notify somebody who cannot yet be matched with.
      if (row?.is_onboarded) {
        void registerForPush();
      }

      return row;
    } catch (error) {
      if (__DEV__) console.warn('[auth] failed to load profile', error);
      if (mounted.current) setProfileGap('failed');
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
        authorizeRealtime(restored);
        setSession(restored);
        await loadProfile(restored?.user.id ?? null);
      } finally {
        if (mounted.current) setInitializing(false);
      }
    })();

    // 2. Then follow sign-in / sign-out / token refresh.
    const { data: subscription } = supabase.auth.onAuthStateChange((event, nextSession) => {
      if (!mounted.current) return;
      authorizeRealtime(nextSession);
      setSession(nextSession);

      if (event === 'SIGNED_OUT' || !nextSession) {
        loadedFor.current = null;
        setProfileState(null);
        setProfileGap('unknown');
        setRecovering(false);
        return;
      }

      // Fired when a recovery link establishes the session.
      if (event === 'PASSWORD_RECOVERY') setRecovering(true);

      // A token refresh does not change the profile, so skip the round trip —
      // unless there is none yet, as when the app opened offline and this
      // refresh is the first time the session worked.
      if (event === 'TOKEN_REFRESHED' && loadedFor.current === nextSession.user.id) return;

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
          'Email links can only be used once. If you were confirming your address, try logging in. Otherwise ask for a new link from the login screen.',
        );
      }
    };

    // In turn: in a browser they all read the same address, and each clears it.
    void consumeInitialAuthLink()
      .then(settle)
      .finally(consumeInitialInviteLink)
      .finally(consumeInitialOpenLink);
    const subscription = Linking.addEventListener('url', ({ url }) => {
      // An invite link is not an auth link; route it and stop there.
      if (handleInviteLink(url) || handleOpenLink(url)) return;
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

  const setProfile = useCallback(
    (next: ProfileRow) => {
      loadedFor.current = next.id;
      setProfileState(next);
      // Finishing onboarding. `loadProfile` ran before there was a profile to
      // notify, so without this a new traveler hears nothing until they next
      // open the app.
      if (next.is_onboarded && !profile?.is_onboarded) void registerForPush();
    },
    [profile],
  );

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
      profileGap,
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
      profileGap,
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
