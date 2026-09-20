import { GoogleSignin, statusCodes } from '@react-native-google-signin/google-signin';
import type { Session, User } from '@supabase/supabase-js';
import * as AppleAuthentication from 'expo-apple-authentication';
import { Platform } from 'react-native';

import { GOOGLE_IOS_CLIENT_ID, GOOGLE_WEB_CLIENT_ID } from '@/constants/config';
import { supabase } from '@/lib/supabase';

export class AuthCancelledError extends Error {
  constructor() {
    super('Sign-in was cancelled');
    this.name = 'AuthCancelledError';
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
    if (isCancellation(error)) throw new AuthCancelledError();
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
    if (isCancellation(error)) throw new AuthCancelledError();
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
  if (error) return null;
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
 * Development-only email sign-in.
 *
 * RoamMate ships with Apple and Google only, which cannot be driven in a
 * simulator or by an App Store reviewer without real OAuth clients. These two
 * helpers exist so a local stack (and the review demo account) has a way in;
 * both refuse to run outside a development build, so the path cannot reach
 * production even if a button were left on screen.
 */
function assertDevelopmentBuild(): void {
  if (!__DEV__) {
    throw new Error('Email sign-in is available in development builds only.');
  }
}

export async function signInWithEmailForDev(email: string, password: string): Promise<Session> {
  assertDevelopmentBuild();

  const { data, error } = await supabase.auth.signInWithPassword({
    email: email.trim(),
    password,
  });

  if (error) throw error;
  if (!data.session) throw new Error('Supabase did not return a session.');
  return data.session;
}

export async function signUpWithEmailForDev(email: string, password: string): Promise<Session> {
  assertDevelopmentBuild();

  const { data, error } = await supabase.auth.signUp({ email: email.trim(), password });
  if (error) throw error;

  // With email confirmations off (see supabase/config.toml) sign-up returns a
  // session straight away; if they are on, fall back to signing in.
  if (data.session) return data.session;
  return signInWithEmailForDev(email, password);
}
