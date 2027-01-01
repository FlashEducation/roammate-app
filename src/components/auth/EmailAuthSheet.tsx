import { Ionicons } from '@expo/vector-icons';
import React, { useEffect, useState } from 'react';
import {
  ActivityIndicator,
  Alert,
  KeyboardAvoidingView,
  Modal,
  Platform,
  Pressable,
  ScrollView,
  Text,
  TextInput,
  View,
} from 'react-native';

import { colors } from '@/constants/theme';
import {
  resendConfirmation,
  sendPasswordReset,
  signInWithEmail,
  signUpWithEmail,
} from '@/services/auth';
import { PHONE_VERIFICATION_REQUIRED } from '@/services/phone';

export type EmailAuthMode = 'signup' | 'login';

const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
const MIN_PASSWORD = 8;

/**
 * Sign up or log in with an address and a password.
 *
 * One sheet, two modes, because the difference between them is one field and
 * one verb, and a person who tapped the wrong entry point should be able to
 * switch without losing what they typed. Nothing here navigates on success:
 * a session flips the auth state and the navigator swaps screens on its own.
 */
/*
  Providers people actually mistype, and the shapes they mistype them into.
  Not a spellchecker: a one-edit-away match against a short list of domains
  that cover most real sign-ups. Anything unrecognised is left alone, because
  guessing at somebody's company domain would be worse than saying nothing.
*/
const COMMON_DOMAINS = [
  'gmail.com',
  'googlemail.com',
  'yahoo.com',
  'hotmail.com',
  'outlook.com',
  'live.com',
  'icloud.com',
  'me.com',
  'aol.com',
  'proton.me',
  'protonmail.com',
];

/*
  Damerau-Levenshtein, not plain Levenshtein, because it counts a swap of two
  adjacent letters as one edit rather than two — and that is the typo people
  actually make. "gmial.com" is a transposition; under plain Levenshtein it
  scores 2 and a one-edit threshold misses it, which is exactly what this
  function was doing when it stayed silent on the first real test.
*/
function editDistanceWithin(a: string, b: string, max: number): boolean {
  if (Math.abs(a.length - b.length) > max) return false;

  const rows: number[][] = [];
  for (let i = 0; i <= a.length; i += 1) {
    rows[i] = new Array<number>(b.length + 1).fill(0);
    rows[i]![0] = i;
  }
  for (let j = 0; j <= b.length; j += 1) rows[0]![j] = j;

  for (let i = 1; i <= a.length; i += 1) {
    for (let j = 1; j <= b.length; j += 1) {
      const cost = a[i - 1] === b[j - 1] ? 0 : 1;
      let best = Math.min(
        rows[i - 1]![j]! + 1,
        rows[i]![j - 1]! + 1,
        rows[i - 1]![j - 1]! + cost,
      );
      // The adjacent swap.
      if (i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) {
        best = Math.min(best, rows[i - 2]![j - 2]! + 1);
      }
      rows[i]![j] = best;
    }
  }

  return rows[a.length]![b.length]! <= max;
}

/** The address they probably meant, or null when there is nothing to suggest. */
function suggestAddress(address: string): string | null {
  const at = address.lastIndexOf('@');
  if (at < 1) return null;
  const local = address.slice(0, at);
  const domain = address.slice(at + 1).toLowerCase();
  if (COMMON_DOMAINS.includes(domain)) return null;

  const match = COMMON_DOMAINS.find((d) => editDistanceWithin(domain, d, 1));
  return match ? `${local}@${match}` : null;
}

export function EmailAuthSheet({
  mode: initialMode,
  visible,
  onClose,
}: {
  mode: EmailAuthMode;
  visible: boolean;
  onClose: () => void;
}) {
  const [mode, setMode] = useState<EmailAuthMode>(initialMode);
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [confirm, setConfirm] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  /*
    Sign-up shows the address back before creating anything. Password recovery
    is the only way into an account whose password is forgotten, so an address
    with a typo in it is an account nobody can ever get back — and the typo is
    invisible at the moment it is made, because nothing is ever sent to it.
    One beat here costs almost nothing and catches it.
  */
  const [confirming, setConfirming] = useState(false);
  /** The link is on its way: how many times it has been sent. */
  const [sent, setSent] = useState(0);

  // Opening from a different entry point picks that mode; the fields survive.
  useEffect(() => {
    if (visible) {
      setMode(initialMode);
      setError(null);
      setConfirming(false);
      setSent(0);
    }
  }, [visible, initialMode]);

  const signup = mode === 'signup';
  const suggestion = confirming ? suggestAddress(email.trim().toLowerCase()) : null;

  const validate = (): string | null => {
    if (!EMAIL_PATTERN.test(email.trim())) return 'Enter a valid email address.';
    if (password.length < MIN_PASSWORD) {
      return `Use at least ${MIN_PASSWORD} characters for your password.`;
    }
    if (signup && confirm !== password) return 'Those passwords do not match.';
    return null;
  };

  const submit = async () => {
    const problem = validate();
    if (problem) {
      setError(problem);
      return;
    }
    setError(null);

    // Look once before creating the account, never before logging in: an
    // address that is wrong at login simply fails, and says so.
    if (signup && !confirming) {
      setConfirming(true);
      return;
    }

    setBusy(true);
    try {
      if (signup) {
        const result = await signUpWithEmail(email, password);
        if (result.status === 'confirm_email') setSent(1);
        // signed_in: the auth listener takes it from here.
      } else {
        await signInWithEmail(email, password);
      }
    } catch (caught) {
      setError(friendlyAuthError(caught, signup));
    } finally {
      setBusy(false);
    }
  };

  const sendAgain = async () => {
    setBusy(true);
    setError(null);
    try {
      await resendConfirmation(email);
      setSent((times) => times + 1);
    } catch (caught) {
      setError(friendlyAuthError(caught, true));
    } finally {
      setBusy(false);
    }
  };

  const forgot = async () => {
    if (!EMAIL_PATTERN.test(email.trim())) {
      setError('Enter your email address first, then tap Forgot password.');
      return;
    }
    setBusy(true);
    try {
      await sendPasswordReset(email);
      Alert.alert(
        'Check your email',
        `If there is an account for ${email.trim()}, a reset link is on its way.`,
      );
    } catch (caught) {
      setError(friendlyAuthError(caught, false));
    } finally {
      setBusy(false);
    }
  };

  return (
    <Modal visible={visible} transparent animationType="slide" onRequestClose={onClose}>
      <KeyboardAvoidingView
        className="flex-1 justify-end bg-ink-900/60"
        behavior={Platform.OS === 'ios' ? 'padding' : undefined}
      >
        <Pressable className="flex-1" onPress={onClose} accessibilityLabel="Close" />

        <View className="rounded-t-3xl bg-white px-6 pb-10 pt-3">
          <View className="mb-4 h-1 w-10 self-center rounded-full bg-ink-200" />

          <ScrollView keyboardShouldPersistTaps="handled" bounces={false}>
            <View className="flex-row items-start">
              <View className="flex-1 pr-3">
                <Text className="text-2xl font-extrabold text-ink-900">
                  {sent
                    ? 'Check your email'
                    : confirming
                      ? 'Is this right?'
                      : signup
                        ? 'Create your account'
                        : 'Welcome back'}
                </Text>
                <Text className="mt-1 text-sm text-ink-500">
                  {sent
                    ? 'Open the link we sent you to finish creating your account. It can take a minute. If you can’t see it, look in your spam folder.'
                    : confirming
                      ? 'If you ever forget your password, this is the only way back into your account.'
                      : signup
                        ? PHONE_VERIFICATION_REQUIRED
                          ? 'You will verify your phone next, so travelers know you are real.'
                          : 'Next you will add a photo and how you like to travel.'
                        : 'Log in with the email you signed up with.'}
                </Text>
              </View>
              <Pressable
                accessibilityRole="button"
                accessibilityLabel="Close"
                onPress={onClose}
              >
                <Ionicons name="close" size={24} color={colors.muted} />
              </Pressable>
            </View>

            {confirming ? (
              <>
                <View className="mt-6 rounded-2xl bg-ink-100 px-4 py-4">
                  <Text className="text-center text-lg font-semibold text-ink-900" selectable>
                    {email.trim().toLowerCase()}
                  </Text>
                </View>

                {suggestion && !sent ? (
                  <Pressable
                    accessibilityRole="button"
                    accessibilityLabel={`Use ${suggestion} instead`}
                    onPress={() => {
                      setEmail(suggestion);
                      setConfirming(false);
                    }}
                    className="mt-3 flex-row items-start rounded-2xl bg-brand-50 px-4 py-3"
                  >
                    <Ionicons name="bulb-outline" size={18} color={colors.brand} />
                    <Text className="ml-2 flex-1 text-sm text-ink-700">
                      Did you mean{' '}
                      <Text className="font-semibold text-brand-700">{suggestion}</Text>?
                    </Text>
                  </Pressable>
                ) : null}

                {error ? (
                  <View className="mt-4 flex-row items-start rounded-2xl bg-red-50 px-4 py-3">
                    <Ionicons name="alert-circle" size={18} color={colors.danger} />
                    <Text className="ml-2 flex-1 text-sm text-red-700">{error}</Text>
                  </View>
                ) : null}

                {sent > 1 && !error ? (
                  <Text className="mt-4 text-center text-sm text-ink-500">
                    Sent again. Use the newest email.
                  </Text>
                ) : null}

                <Pressable
                  accessibilityRole="button"
                  disabled={busy}
                  onPress={() => (sent ? onClose() : void submit())}
                  className={`mt-6 h-14 items-center justify-center rounded-2xl bg-brand-400 ${
                    busy ? 'opacity-60' : ''
                  }`}
                >
                  {busy ? (
                    <ActivityIndicator color={colors.ink} />
                  ) : (
                    <Text className="text-base font-bold text-ink-900">
                      {sent ? 'Done' : 'Yes, create my account'}
                    </Text>
                  )}
                </Pressable>

                <Pressable
                  accessibilityRole="button"
                  disabled={busy}
                  onPress={() => (sent ? void sendAgain() : setConfirming(false))}
                  className="mt-4 items-center"
                  hitSlop={8}
                >
                  <Text className="text-sm font-semibold text-brand-700">
                    {sent ? 'Send it again' : 'Let me change it'}
                  </Text>
                </Pressable>

                {sent ? (
                  <Pressable
                    accessibilityRole="button"
                    disabled={busy}
                    onPress={() => {
                      setSent(0);
                      setError(null);
                      setConfirming(false);
                    }}
                    className="mt-4 items-center"
                    hitSlop={8}
                  >
                    <Text className="text-sm font-semibold text-ink-500">
                      Use another address
                    </Text>
                  </Pressable>
                ) : null}
              </>
            ) : (
              <>
                <Text className="mb-1.5 mt-6 text-sm font-semibold text-ink-900">Email</Text>
                <TextInput
                  value={email}
                  onChangeText={setEmail}
                  autoCapitalize="none"
                  autoCorrect={false}
                  autoComplete="email"
                  keyboardType="email-address"
                  textContentType="emailAddress"
                  placeholder="you@example.com"
                  placeholderTextColor={colors.mutedLight}
                  className="rounded-2xl border border-ink-200 px-4 py-3.5 text-base text-ink-900"
                />

                <Text className="mb-1.5 mt-4 text-sm font-semibold text-ink-900">Password</Text>
                <View className="flex-row items-center rounded-2xl border border-ink-200 pr-2">
                  <TextInput
                    value={password}
                    onChangeText={setPassword}
                    secureTextEntry={!showPassword}
                    autoCapitalize="none"
                    autoComplete={signup ? 'new-password' : 'current-password'}
                    textContentType={signup ? 'newPassword' : 'password'}
                    placeholder={
                      signup ? `At least ${MIN_PASSWORD} characters` : 'Your password'
                    }
                    placeholderTextColor={colors.mutedLight}
                    className="flex-1 px-4 py-3.5 text-base text-ink-900"
                    onSubmitEditing={signup ? undefined : () => void submit()}
                  />
                  <Pressable
                    accessibilityRole="button"
                    accessibilityLabel={showPassword ? 'Hide password' : 'Show password'}
                    onPress={() => setShowPassword((v) => !v)}
                    hitSlop={8}
                    className="p-2"
                  >
                    <Ionicons
                      name={showPassword ? 'eye-off-outline' : 'eye-outline'}
                      size={20}
                      color={colors.muted}
                    />
                  </Pressable>
                </View>

                {signup ? (
                  <>
                    <Text className="mb-1.5 mt-4 text-sm font-semibold text-ink-900">
                      Confirm password
                    </Text>
                    <TextInput
                      value={confirm}
                      onChangeText={setConfirm}
                      secureTextEntry={!showPassword}
                      autoCapitalize="none"
                      autoComplete="new-password"
                      textContentType="newPassword"
                      placeholder="Once more"
                      onSubmitEditing={() => void submit()}
                      placeholderTextColor={colors.mutedLight}
                      className="rounded-2xl border border-ink-200 px-4 py-3.5 text-base text-ink-900"
                    />
                  </>
                ) : (
                  <Pressable
                    accessibilityRole="button"
                    onPress={() => void forgot()}
                    disabled={busy}
                    className="mt-2 self-end"
                    hitSlop={8}
                  >
                    <Text className="text-sm font-semibold text-brand-700">
                      Forgot password?
                    </Text>
                  </Pressable>
                )}

                {error ? (
                  <View className="mt-4 flex-row items-start rounded-2xl bg-red-50 px-4 py-3">
                    <Ionicons name="alert-circle" size={18} color={colors.danger} />
                    <Text className="ml-2 flex-1 text-sm text-red-700">{error}</Text>
                  </View>
                ) : null}

                <Pressable
                  accessibilityRole="button"
                  disabled={busy}
                  onPress={() => void submit()}
                  className={`mt-6 h-14 items-center justify-center rounded-2xl bg-brand-400 ${
                    busy ? 'opacity-60' : ''
                  }`}
                >
                  {busy ? (
                    <ActivityIndicator color={colors.ink} />
                  ) : (
                    <Text className="text-base font-bold text-ink-900">
                      {signup ? 'Create account' : 'Log in'}
                    </Text>
                  )}
                </Pressable>

                <Pressable
                  accessibilityRole="button"
                  onPress={() => {
                    setMode(signup ? 'login' : 'signup');
                    setError(null);
                    setConfirming(false);
                  }}
                  className="mt-4 items-center"
                  hitSlop={8}
                >
                  <Text className="text-sm text-ink-500">
                    {signup ? 'Already have an account? ' : 'New to Roamsquad? '}
                    <Text className="font-semibold text-brand-700">
                      {signup ? 'Log in' : 'Create an account'}
                    </Text>
                  </Text>
                </Pressable>
              </>
            )}
          </ScrollView>
        </View>
      </KeyboardAvoidingView>
    </Modal>
  );
}

/**
 * Supabase's messages are written for developers. These are for the person
 * holding the phone, and they never say whether an address is registered.
 */
function friendlyAuthError(caught: unknown, signup: boolean): string {
  /*
    Read every field Supabase might put the reason in. `message` is what
    supabase-js normally normalises to, but the API's own body uses `msg` and
    carries a machine-readable `error_code` — and it is the code, not the
    prose, that separates a user typing too fast from a project-wide quota.
  */
  const shape = (caught ?? {}) as {
    message?: unknown;
    msg?: unknown;
    error_code?: unknown;
    code?: unknown;
  };
  const raw = [shape.message, shape.msg]
    .filter((v): v is string => typeof v === 'string')
    .join(' ');
  const code = [shape.error_code, shape.code]
    .filter((v): v is string => typeof v === 'string')
    .join(' ')
    .toLowerCase();
  const m = raw.toLowerCase();

  // The same code also covers asking twice within a minute, which does pass.
  const wait = /after (\d+) seconds?/.exec(m);
  if (wait) return `Give it ${wait[1]} seconds, then try again.`;

  /*
    The project has run out of outbound email, not the person. Supabase's
    built-in SMTP allows only a couple of messages an hour, so this fires for
    somebody who has done nothing wrong — and telling them to "try again in a
    minute" would be a lie they would act on and be failed by twice.
  */
  if (code.includes('over_email_send_rate_limit') || m.includes('email rate limit')) {
    return 'We cannot send email right now. Please try again a little later, or use Apple or Google to sign in.';
  }

  if (m.includes('invalid login credentials')) {
    return 'That email and password do not match.';
  }
  if (m.includes('email not confirmed')) {
    return 'Confirm your email first — the link is in your inbox.';
  }
  if (m.includes('already registered') || m.includes('already exists')) {
    return 'There is already an account for that email. Try logging in.';
  }
  if (m.includes('password') && m.includes('weak')) {
    return 'That password is too easy to guess. Try something longer.';
  }
  if (m.includes('rate limit') || m.includes('too many')) {
    return 'Too many attempts. Give it a minute and try again.';
  }
  if (m.includes('network') || m.includes('fetch')) {
    return 'Could not reach Roamsquad. Check your connection and try again.';
  }
  return signup
    ? 'Could not create your account. Please try again.'
    : 'Could not log you in. Please try again.';
}
