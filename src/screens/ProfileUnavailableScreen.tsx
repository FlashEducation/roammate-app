import { Ionicons } from '@expo/vector-icons';
import React from 'react';
import { Text, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { Button } from '@/components/ui/Button';
import { colors } from '@/constants/theme';
import { useAuth } from '@/context/AuthContext';

/**
 * Signed in, but the profile could not be loaded.
 *
 * Shown instead of onboarding: a traveler who already has a profile would
 * otherwise be asked to fill it in again, and finishing would overwrite it.
 */
export function ProfileUnavailableScreen() {
  const { refreshProfile, profileLoading, signOut } = useAuth();

  return (
    <SafeAreaView className="flex-1 bg-white">
      <View className="flex-1 items-center justify-center px-10">
        <View className="mb-5 h-20 w-20 items-center justify-center rounded-full bg-brand-50">
          <Ionicons name="cloud-offline-outline" size={36} color={colors.brand} />
        </View>
        <Text className="text-center text-xl font-bold text-ink-900">
          We could not load your profile
        </Text>
        <Text className="mt-2 text-center text-sm leading-5 text-ink-500">
          Your profile is safe. Check your connection and try again.
        </Text>
        <View className="mt-6 w-full">
          <Button
            label="Try again"
            loading={profileLoading}
            onPress={() => void refreshProfile()}
          />
          <Button label="Sign out" variant="ghost" onPress={() => void signOut()} />
        </View>
      </View>
    </SafeAreaView>
  );
}
