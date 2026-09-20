import { Ionicons } from '@expo/vector-icons';
import React, { useState } from 'react';
import {
  ActivityIndicator,
  Alert,
  KeyboardAvoidingView,
  Platform,
  Pressable,
  ScrollView,
  Text,
  TextInput,
  View,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { colors } from '@/constants/theme';
import { useAuth } from '@/context/AuthContext';
import { setNewPassword } from '@/services/auth';

const MIN_PASSWORD = 8;

/**
 * The other half of a reset link.
 *
 * Opening the link signs the person in — the token in it is a real session —
 * so this stands between that session and the rest of the app. Without it
 * they would land on the deck having never set the password they came to set,
 * and the next time they were signed out they would be locked out again.
 */
export function SetNewPasswordScreen() {
  const { endRecovery, signOut } = useAuth();
  const [password, setPassword] = useState('');
  const [confirm, setConfirm] = useState('');
  const [show, setShow] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const save = async () => {
    if (password.length < MIN_PASSWORD) {
      setError(`Use at least ${MIN_PASSWORD} characters.`);
      return;
    }
    if (password !== confirm) {
      setError('Those passwords do not match.');
      return;
    }

    setError(null);
    setBusy(true);
    try {
      await setNewPassword(password);
      // Only now is the session an ordinary one; the guard takes over.
      endRecovery();
      Alert.alert('Password changed', 'You are signed in with your new password.');
    } catch (caught) {
      setError(
        caught instanceof Error ? caught.message : 'Could not change your password.',
      );
    } finally {
      setBusy(false);
    }
  };

  /* Leaving without setting one ends the recovery session, rather than
     quietly handing over an account the link just unlocked. */
  const leave = () => {
    Alert.alert(
      'Leave without changing it?',
      'Your password stays as it was, and this link cannot be used again.',
      [
        { text: 'Stay', style: 'cancel' },
        {
          text: 'Leave',
          style: 'destructive',
          onPress: () => {
            endRecovery();
            void signOut();
          },
        },
      ],
    );
  };

  return (
    <SafeAreaView className="flex-1 bg-white" edges={['top', 'bottom']}>
      <KeyboardAvoidingView
        className="flex-1"
        behavior={Platform.OS === 'ios' ? 'padding' : undefined}
      >
        <View className="flex-row items-center px-3 pb-2 pt-2">
          <Pressable
            accessibilityRole="button"
            accessibilityLabel="Leave without changing your password"
            onPress={leave}
            hitSlop={8}
            className="flex-row items-center py-1 pr-3"
          >
            <Ionicons name="chevron-back" size={26} color={colors.brand} />
            <Text className="text-base font-semibold text-brand-700">Back</Text>
          </Pressable>
        </View>

        <ScrollView
          className="flex-1 px-6"
          contentContainerStyle={{ paddingTop: 16, paddingBottom: 24 }}
          keyboardShouldPersistTaps="handled"
        >
          <View className="h-14 w-14 items-center justify-center rounded-2xl bg-brand-50">
            <Ionicons name="key-outline" size={26} color={colors.brand} />
          </View>

          <Text className="mt-5 text-3xl font-extrabold text-ink-900">
            Set a new password
          </Text>
          <Text className="mt-2 text-base leading-6 text-ink-500">
            Pick something you have not used before. You will stay signed in on this
            phone.
          </Text>

          <Text className="mb-1.5 mt-7 text-sm font-semibold text-ink-900">
            New password
          </Text>
          <View className="flex-row items-center rounded-2xl border border-ink-200 pr-2">
            <TextInput
              value={password}
              onChangeText={setPassword}
              secureTextEntry={!show}
              autoCapitalize="none"
              autoComplete="new-password"
              textContentType="newPassword"
              placeholder={`At least ${MIN_PASSWORD} characters`}
              placeholderTextColor={colors.mutedLight}
              className="flex-1 px-4 py-3.5 text-base text-ink-900"
            />
            <Pressable
              accessibilityRole="button"
              accessibilityLabel={show ? 'Hide password' : 'Show password'}
              onPress={() => setShow((v) => !v)}
              hitSlop={8}
              className="p-2"
            >
              <Ionicons
                name={show ? 'eye-off-outline' : 'eye-outline'}
                size={20}
                color={colors.muted}
              />
            </Pressable>
          </View>

          <Text className="mb-1.5 mt-4 text-sm font-semibold text-ink-900">
            Confirm password
          </Text>
          <TextInput
            value={confirm}
            onChangeText={setConfirm}
            secureTextEntry={!show}
            autoCapitalize="none"
            autoComplete="new-password"
            textContentType="newPassword"
            placeholder="Once more"
            placeholderTextColor={colors.mutedLight}
            className="rounded-2xl border border-ink-200 px-4 py-3.5 text-base text-ink-900"
          />

          {error ? (
            <View className="mt-4 flex-row items-start rounded-2xl bg-red-50 px-4 py-3">
              <Ionicons name="alert-circle" size={18} color={colors.danger} />
              <Text className="ml-2 flex-1 text-sm text-red-700">{error}</Text>
            </View>
          ) : null}
        </ScrollView>

        <View className="border-t border-ink-100 px-6 pb-2 pt-3">
          <Pressable
            accessibilityRole="button"
            disabled={busy}
            onPress={() => void save()}
            className={`h-14 items-center justify-center rounded-2xl bg-brand-400 ${
              busy ? 'opacity-60' : ''
            }`}
          >
            {busy ? (
              <ActivityIndicator color={colors.ink} />
            ) : (
              <Text className="text-base font-bold text-ink-900">Save new password</Text>
            )}
          </Pressable>
        </View>
      </KeyboardAvoidingView>
    </SafeAreaView>
  );
}
