import React, { useCallback, useEffect, useRef, useState } from 'react';
import { ActivityIndicator, Pressable, ScrollView, Switch, Text, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { colors } from '@/constants/theme';
import { useAuth } from '@/context/AuthContext';
import { isWeb } from '@/lib/webUrl';
import {
  type EmailPreferences,
  getEmailPreferences,
  setEmailPreferences,
} from '@/services/emails';

const CHOICES: { key: keyof EmailPreferences; label: string; detail: string }[] = [
  {
    key: 'messages',
    label: 'Messages',
    detail: 'When you have not opened a new message after a few minutes.',
  },
  {
    key: 'activity',
    label: 'Matches and trips',
    detail: 'New matches, invitations, and people asking to join your trip.',
  },
];

export function EmailSettingsScreen() {
  const { session } = useAuth();
  const [saved, setSaved] = useState<EmailPreferences | null>(null);
  const [problem, setProblem] = useState<string | null>(null);
  // One save at a time, in the order they were made.
  const saving = useRef<Promise<void>>(Promise.resolve());

  const load = useCallback(async () => {
    setProblem(null);
    try {
      setSaved(await getEmailPreferences());
    } catch {
      setProblem('Your email settings could not be loaded.');
    }
  }, []);

  useEffect(() => {
    void load();
  }, [load]);

  const change = (key: keyof EmailPreferences, value: boolean) => {
    if (!saved) return;
    const next = { ...saved, [key]: value };
    setSaved(next);
    setProblem(null);
    saving.current = saving.current.then(async () => {
      try {
        await setEmailPreferences(next);
      } catch {
        await load();
        setProblem('That change was not saved. Please try again.');
      }
    });
  };

  return (
    <SafeAreaView className="flex-1 bg-white" edges={['bottom']}>
      <ScrollView contentContainerStyle={{ padding: 20, paddingBottom: 40 }}>
        <Text className="text-sm leading-5 text-ink-500">
          Sent to {session?.user.email ?? 'the address you signed up with'}.
        </Text>

        {saved
          ? CHOICES.map(({ key, label, detail }) => (
              <View
                key={key}
                className="mt-4 flex-row items-center rounded-2xl border border-ink-100 px-4 py-4"
              >
                <View className="mr-4 flex-1">
                  <Text className="text-base font-semibold text-ink-900">{label}</Text>
                  <Text className="mt-0.5 text-sm leading-5 text-ink-500">{detail}</Text>
                </View>
                <Switch
                  accessibilityLabel={`Email me about ${label.toLowerCase()}`}
                  value={saved[key]}
                  onValueChange={(value) => change(key, value)}
                  trackColor={{ true: colors.brand, false: '#CBD5E1' }}
                  thumbColor="#FFFFFF"
                  // The browser's version has a second color for "on".
                  {...(isWeb ? { activeThumbColor: '#FFFFFF' } : {})}
                />
              </View>
            ))
          : null}
        {!saved && !problem ? (
          <ActivityIndicator className="mt-10" color={colors.brand} />
        ) : null}

        {problem ? (
          <Text accessibilityRole="alert" className="mt-4 text-sm text-red-600">
            {problem}
          </Text>
        ) : null}
        {!saved && problem ? (
          <Pressable accessibilityRole="button" onPress={() => void load()} className="mt-3">
            <Text className="text-base font-semibold text-ink-900 underline">Try again</Text>
          </Pressable>
        ) : null}

        <Text className="mt-6 text-xs leading-4 text-ink-400">
          Emails about signing in and your password are always sent.
        </Text>
      </ScrollView>
    </SafeAreaView>
  );
}
