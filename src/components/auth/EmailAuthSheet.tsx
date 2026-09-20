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
import { sendPasswordReset, signInWithEmail, signUpWithEmail } from '@/services/auth';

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

  // Opening from a different entry point picks that mode; the fields survive.
  useEffect(() => {
    if (visible) {
      setMode(initialMode);
      setError(null);
    }
  }, [visible, initialMode]);

  const signup = mode === 'signup';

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
    setBusy(true);
    try {
      if (signup) {
        const result = await signUpWithEmail(email, password);
        if (result.status === 'confirm_email') {
          Alert.alert(
            'Check your email',
            `We sent a link to ${email.trim()}. Open it to finish creating your account.`,
            [{ text: 'OK', onPress: onClose }],
          );
        }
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
                  {signup ? 'Create your account' : 'Welcome back'}
                </Text>
                <Text className="mt-1 text-sm text-ink-500">
                  {signup
                    ? 'You will verify your phone next, so travelers know you are real.'
                    : 'Log in with the email you signed up with.'}
                </Text>
              </View>
              <Pressable accessibilityRole="button" accessibilityLabel="Close" onPress={onClose}>
                <Ionicons name="close" size={24} color={colors.muted} />
              </Pressable>
            </View>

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
                placeholder={signup ? `At least ${MIN_PASSWORD} characters` : 'Your password'}
                placeholderTextColor={colors.mutedLight}
                className="flex-1 px-4 py-3.5 text-base text-ink-900"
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
                <Text className="text-sm font-semibold text-brand-700">Forgot password?</Text>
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
              }}
              className="mt-4 items-center"
              hitSlop={8}
            >
              <Text className="text-sm text-ink-500">
                {signup ? 'Already have an account? ' : 'New to RoamMate? '}
                <Text className="font-semibold text-brand-700">
                  {signup ? 'Log in' : 'Create an account'}
                </Text>
              </Text>
            </Pressable>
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
  const raw =
    caught instanceof Error
      ? caught.message
      : typeof caught === 'object' && caught && 'message' in caught
        ? String((caught as { message: unknown }).message)
        : '';
  const m = raw.toLowerCase();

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
    return 'Could not reach RoamMate. Check your connection and try again.';
  }
  return signup ? 'Could not create your account. Please try again.' : 'Could not log you in. Please try again.';
}
