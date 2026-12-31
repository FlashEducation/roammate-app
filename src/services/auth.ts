import type { Session, User } from '@supabase/supabase-js';
import * as AppleAuthentication from 'expo-apple-authentication';
import { Platform } from 'react-native';

import { GOOGLE_IOS_CLIENT_ID, GOOGLE_WEB_CLIENT_ID } from '@/constants/config';
import { GoogleSignin, statusCodes } from '@/lib/googleSignin';
import { supabase } from '@/lib/supabase';
import { isWeb, webReturnUrl } from '@/lib/webUrl';

export class AuthCanceledError extends Error {
  constructor() {
    super('Sign-in was canceled');
    this.name = 'AuthCanceledError';
  }
}

let googleConfigured = false;

function configureGoogle(): void {
  if (googleConfigured) return;
  GoogleSignin.configure({
    // Supabase validates the ID token against the *web* client ID.
    webClientId: GOOGLE_WEB_CLIENT_ID,
    iosClientId: GOOGLE_IOS_CLIENT_ID || undefined,
    scopes: ['profile', 'email'],
    offlineAccess: false,
  });
  googleConfigured = true;
}

/**
 * The google-signin SDK changed its return shape in v13 (`{ data: { idToken } }`)
 * from the flat `{ idToken }` of earlier versions. Read both.
 */
function extractIdToken(response: unknown): string | null {
  if (!response || typeof response !== 'object') return null;
  const flat = response as { idToken?: string | null };
  if (typeof flat.idToken === 'string' && flat.idToken.length > 0) {
    return flat.idToken;
  }
  const wrapped = response as { data?: { idToken?: string | null } | null };
  const nested = wrapped.data?.idToken;
  return typeof nested === 'string' && nested.length > 0 ? nested : null;
}

function isCancellation(error: unknown): boolean {
  const code = (error as { code?: string | number } | null)?.code;
  return (
    code === statusCodes.SIGN_IN_CANCELLED ||
    code === 'ERR_REQUEST_CANCELED' ||
    code === 'ERR_CANCELED'
  );
}

/**
 * Google: take the native ID token and exchange it for a Supabase session.
 */
export async function signInWithGoogle(): Promise<Session> {
  if (isWeb) {
    const { error } = await supabase.auth.signInWithOAuth({
      provider: 'google',
      options: { redirectTo: webReturnUrl() },
    });
    if (error) throw error;
    // The page is leaving for Google; the session arrives on the way back.
    return new Promise<Session>(() => undefined);
  }

  if (!GOOGLE_WEB_CLIENT_ID) {
    throw new Error('Google sign-in is not configured (EXPO_PUBLIC_GOOGLE_WEB_CLIENT_ID).');
  }

  configureGoogle();

  try {
    await GoogleSignin.hasPlayServices({ showPlayServicesUpdateDialog: true });
    const response = await GoogleSignin.signIn();
    const idToken = extractIdToken(response);

    if (!idToken) {
      throw new Error('Google did not return an ID token.');
    }

    const { data, error } = await supabase.auth.signInWithIdToken({
      provider: 'google',
      token: idToken,
    });

    if (error) throw error;
    if (!data.session) throw new Error('Supabase did not return a session.');

    return data.session;
  } catch (error) {
    if (isCancellation(error)) throw new AuthCanceledError();
    throw error;
  }
}

/**
 * Apple: same exchange, using the identity token from the native sheet.
 * Apple only returns the user's name on the very first authorisation, so it is
 * persisted into user metadata right away.
 */
export async function signInWithApple(): Promise<Session> {
  if (Platform.OS !== 'ios') {
    throw new Error('Sign in with Apple is only available on iOS.');
  }

  const available = await AppleAuthentication.isAvailableAsync();
  if (!available) {
    throw new Error('Sign in with Apple is not available on this device.');
  }

  try {
    const credential = await AppleAuthentication.signInAsync({
      requestedScopes: [
        AppleAuthentication.AppleAuthenticationScope.FULL_NAME,
        AppleAuthentication.AppleAuthenticationScope.EMAIL,
      ],
    });

    if (!credential.identityToken) {
      throw new Error('Apple did not return an identity token.');
    }

    const { data, error } = await supabase.auth.signInWithIdToken({
      provider: 'apple',
      token: credential.identityToken,
    });

    if (error) throw error;
    if (!data.session) throw new Error('Supabase did not return a session.');

    const fullName = [credential.fullName?.givenName, credential.fullName?.familyName]
      .filter(Boolean)
      .join(' ')
      .trim();

    if (fullName) {
      await supabase.auth.updateUser({ data: { full_name: fullName } });
      await supabase
        .from('profiles')
        .update({ full_name: fullName })
        .eq('id', data.session.user.id)
        .is('full_name', null);
    }

    return data.session;
  } catch (error) {
    if (isCancellation(error)) throw new AuthCanceledError();
    throw error;
  }
}

export async function signOut(): Promise<void> {
  try {
    if (googleConfigured) {
      await GoogleSignin.signOut().catch(() => undefined);
    }
  } finally {
    const { error } = await supabase.auth.signOut();
    if (error) throw error;
  }
}

export async function getSession(): Promise<Session | null> {
  const { data, error } = await supabase.auth.getSession();
  if (error) throw error;
  return data.session;
}

export async function getUser(): Promise<User | null> {
  const { data, error } = await supabase.auth.getUser();
  if (error) {
    // Only the server refusing the session means the account is gone. A dropped
    // connection says nothing about it, and callers sign the person out on null.
    const refused = error.status === 401 || error.status === 403 || error.status === 404;
    if (refused || error.name === 'AuthSessionMissingError') return null;
    throw error;
  }
  return data.user;
}

/**
 * Account deletion (App Store Guideline 5.1.1).
 *
 * The `delete-account` edge function removes storage objects, the user's rows
 * and the auth identity with the service role. If it is not deployed yet, fall
 * back to the `delete_my_account` RPC so user data still goes away, then sign
 * out either way.
 */
export async function deleteAccount(): Promise<void> {
  const { error: functionError } = await supabase.functions.invoke('delete-account', {
    method: 'POST',
  });

  if (functionError) {
    const { error: rpcError } = await supabase.rpc('delete_my_account');
    if (rpcError) {
      throw new Error(
        `Could not delete the account: ${functionError.message ?? rpcError.message}`,
      );
    }
  }

  await supabase.auth.signOut().catch(() => undefined);
  if (googleConfigured) {
    await GoogleSignin.signOut().catch(() => undefined);
  }
}

/**
 * Email and password.
 *
 * The third way in, beside Apple and Google. A hosted project can require
 * the address to be confirmed before the first session exists, in which case
 * sign-up returns no session and the caller tells the person to check their
 * inbox; the local stack (see supabase/config.toml) has confirmations off and
 * hands back a session at once.
 */
export async function signInWithEmail(email: string, password: string): Promise<Session> {
  const { data, error } = await supabase.auth.signInWithPassword({
    email: email.trim().toLowerCase(),
    password,
  });

  if (error) throw error;
  if (!data.session) throw new Error('Supabase did not return a session.');
  return data.session;
}

export type EmailSignUpResult =
  | { status: 'signed_in'; session: Session }
  | { status: 'confirm_email' };

export async function signUpWithEmail(
  email: string,
  password: string,
): Promise<EmailSignUpResult> {
  const { data, error } = await supabase.auth.signUp({
    email: email.trim().toLowerCase(),
    password,
    options: { emailRedirectTo: webReturnUrl() },
  });
  if (error) throw error;

  if (data.session) return { status: 'signed_in', session: data.session };

  /*
    No session but no error means the address needs confirming. Supabase
    also answers this way for an address that already exists, on purpose, so
    an attacker cannot use the sign-up form to learn who has an account —
    the message the caller shows has to be true in both cases.
  */
  return { status: 'confirm_email' };
}

/** Sends the confirmation link again. Says nothing about whether the address exists. */
export async function resendConfirmation(email: string): Promise<void> {
  const { error } = await supabase.auth.resend({
    type: 'signup',
    email: email.trim().toLowerCase(),
    options: { emailRedirectTo: webReturnUrl() },
  });
  if (error) throw error;
}

/**
 * Where a reset link comes back to.
 *
 * The bare scheme, and deliberately so. GoTrue does not honour a path on a
 * custom scheme: asking for `roammate://reset` and measuring what arrives,
 * the link came back as the project's Site URL every time — the path never
 * matched the allow-list, whatever was listed there. So the setting that
 * decides whether a reset link opens the app at all is
 * Authentication -> URL Configuration -> **Site URL**, which must be
 * `roammate://`. A fresh project ships with `http://localhost:3000`, and a
 * link pointing there is a dead page on a phone.
 *
 * handleAuthLink ignores the path anyway — the tokens are in the fragment —
 * so this asking for exactly what it will get keeps the two honest.
 */
export const PASSWORD_RESET_URL = 'roammate://';

/** Sends the reset link. Says nothing about whether the address exists. */
export async function sendPasswordReset(email: string): Promise<void> {
  const { error } = await supabase.auth.resetPasswordForEmail(email.trim().toLowerCase(), {
    redirectTo: webReturnUrl() ?? PASSWORD_RESET_URL,
  });
  if (error) throw error;
}

/** Sets a new password for the session a recovery link established. */
export async function setNewPassword(password: string): Promise<void> {
  const { error } = await supabase.auth.updateUser({ password });
  if (error) throw error;
}

/**
 * Development-only wrappers kept for the seeded-account picker, which must
 * not be reachable in a release build even if the component were left in.
 */
function assertDevelopmentBuild(): void {
  if (!__DEV__) {
    throw new Error('The development sign-in is available in development builds only.');
  }
}

export async function signInWithEmailForDev(email: string, password: string): Promise<Session> {
  assertDevelopmentBuild();
  return signInWithEmail(email, password);
}

export async function signUpWithEmailForDev(email: string, password: string): Promise<Session> {
  assertDevelopmentBuild();
  const result = await signUpWithEmail(email, password);
  if (result.status === 'signed_in') return result.session;
  // Confirmations are off locally, so this is only reached for an address
  // that already exists: sign in instead.
  return signInWithEmail(email, password);
}
