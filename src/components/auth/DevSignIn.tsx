import { Ionicons } from '@expo/vector-icons';
import React, { useState } from 'react';
import { Alert, Modal, Pressable, ScrollView, Text, TextInput, View } from 'react-native';

import { Button } from '@/components/ui/Button';
import { colors } from '@/constants/theme';
import { signInWithEmailForDev, signUpWithEmailForDev } from '@/services/auth';

const SEED_PASSWORD = 'password123';
const SEED_ACCOUNTS = [
  // seed1..seed12 are the group trips, seed13..seed30 the solo travellers.
  { email: 'seed1@roammate.test', label: 'Greek Islands Crew', kind: 'Group trip' },
  { email: 'seed4@roammate.test', label: 'Iceland Ring Road', kind: 'Group trip' },
  { email: 'seed10@roammate.test', label: 'Thailand Island Hop', kind: 'Group trip' },
  { email: 'seed13@roammate.test', label: 'Alex', kind: 'Solo traveller' },
  { email: 'seed14@roammate.test', label: 'Maya', kind: 'Solo traveller' },
  { email: 'seed15@roammate.test', label: 'Sam', kind: 'Solo traveller' },
  { email: 'seed16@roammate.test', label: 'Priya', kind: 'Solo traveller' },
  { email: 'seed17@roammate.test', label: 'Tom', kind: 'Solo traveller' },
];

/**
 * Development-only way into the app.
 *
 * Apple and Google sign-in need real OAuth clients, so neither works against a
 * local Supabase stack or in a fresh simulator. This sheet signs in with email
 * instead — the same door the App Review demo account uses. `LoginScreen`
 * renders it only when `__DEV__` is true, and the services behind it refuse to
 * run in a release build.
 */
export function DevSignIn() {
  const [visible, setVisible] = useState(false);
  const [email, setEmail] = useState('seed13@roammate.test');
  const [password, setPassword] = useState(SEED_PASSWORD);
  const [busy, setBusy] = useState(false);

  const run = async (action: 'in' | 'up') => {
    setBusy(true);
    try {
      if (action === 'in') {
        await signInWithEmailForDev(email, password);
      } else {
        await signUpWithEmailForDev(email, password);
      }
      setVisible(false);
    } catch (error) {
      Alert.alert(
        action === 'in' ? 'Could not sign in' : 'Could not create the account',
        error instanceof Error ? error.message : 'Please try again.',
      );
    } finally {
      setBusy(false);
    }
  };

  const newAccount = () => {
    const stamp = Date.now().toString().slice(-8);
    setEmail(`tester${stamp}@roammate.test`);
    setPassword(SEED_PASSWORD);
  };

  return (
    <>
      <Pressable
        accessibilityRole="button"
        accessibilityLabel="Developer sign-in"
        onPress={() => setVisible(true)}
        className="mt-2 flex-row items-center justify-center py-2"
      >
        <Ionicons name="construct-outline" size={14} color="rgba(255,255,255,0.6)" />
        <Text className="ml-2 text-xs font-semibold text-white/60">Dev sign-in</Text>
      </Pressable>

      <Modal
        visible={visible}
        transparent
        animationType="slide"
        onRequestClose={() => setVisible(false)}
      >
        <View className="flex-1 justify-end bg-ink-900/60">
          <View className="max-h-[88%] rounded-t-3xl bg-white px-6 pb-8 pt-5">
            <View className="mb-3 flex-row items-center justify-between">
              <Text className="text-xl font-bold text-ink-900">Dev sign-in</Text>
              <Pressable
                accessibilityRole="button"
                accessibilityLabel="Close"
                onPress={() => setVisible(false)}
              >
                <Ionicons name="close" size={24} color={colors.muted} />
              </Pressable>
            </View>

            <Text className="mb-4 text-sm text-ink-500">
              Development builds only. Seeded accounts are already onboarded; a new account
              walks the full phone-verification and onboarding flow.
            </Text>

            <ScrollView keyboardShouldPersistTaps="handled">
              <Text className="mb-2 text-xs font-bold uppercase tracking-wider text-ink-400">
                Seeded travellers
              </Text>
              {SEED_ACCOUNTS.map((account) => {
                const active = email === account.email;
                return (
                  <Pressable
                    key={account.email}
                    accessibilityRole="button"
                    onPress={() => {
                      setEmail(account.email);
                      setPassword(SEED_PASSWORD);
                    }}
                    className={`mb-2 flex-row items-center rounded-2xl border px-4 py-3 ${
                      active ? 'border-brand-400 bg-brand-50' : 'border-ink-200 bg-white'
                    }`}
                  >
                    <Ionicons
                      name={account.kind === 'Group trip' ? 'people' : 'person'}
                      size={16}
                      color={active ? colors.brand : colors.mutedLight}
                    />
                    <Text className="ml-3 flex-1 text-sm text-ink-900">{account.label}</Text>
                    <Text className="text-xs text-ink-400">{account.kind}</Text>
                  </Pressable>
                );
              })}

              <Text className="mb-2 mt-4 text-xs font-bold uppercase tracking-wider text-ink-400">
                Credentials
              </Text>
              <TextInput
                value={email}
                onChangeText={setEmail}
                autoCapitalize="none"
                autoCorrect={false}
                keyboardType="email-address"
                className="mb-2 rounded-2xl border border-ink-200 px-4 py-3 text-base text-ink-900"
              />
              <TextInput
                value={password}
                onChangeText={setPassword}
                autoCapitalize="none"
                autoCorrect={false}
                className="rounded-2xl border border-ink-200 px-4 py-3 text-base text-ink-900"
              />

              <View className="mt-5">
                <Button label="Sign in" onPress={() => void run('in')} loading={busy} />
                <View className="h-2" />
                <Button
                  label="Create this account"
                  onPress={() => void run('up')}
                  variant="secondary"
                  disabled={busy}
                />
                <View className="h-2" />
                <Button
                  label="Generate a new tester address"
                  onPress={newAccount}
                  variant="ghost"
                  disabled={busy}
                />
              </View>
            </ScrollView>
          </View>
        </View>
      </Modal>
    </>
  );
}
