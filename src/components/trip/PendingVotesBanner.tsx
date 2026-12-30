import { Ionicons } from '@expo/vector-icons';
import { useFocusEffect, useNavigation } from '@react-navigation/native';
import type { NativeStackNavigationProp } from '@react-navigation/native-stack';
import React, { useCallback, useState } from 'react';
import { Pressable, Text, View } from 'react-native';

import { colors } from '@/constants/theme';
import type { RootStackParamList } from '@/navigation/types';
import { listTripInvites } from '@/services/trips';
import { pluralize } from '@/utils/format';

/**
 * "Your trip is waiting on you."
 *
 * Nobody gets on a trip until it likes them back, and an answer nobody knows
 * they owe is one that never comes. This is the
 * nudge — it renders nothing at all when there is nothing to decide, so it
 * costs a quiet screen nothing.
 */
export function PendingVotesBanner() {
  const navigation = useNavigation<NativeStackNavigationProp<RootStackParamList>>();
  const [count, setCount] = useState(0);

  useFocusEffect(
    useCallback(() => {
      let active = true;
      void (async () => {
        try {
          const invites = await listTripInvites();
          // Only the ones this viewer has not answered: a vote already cast is
          // not something to keep nagging about.
          if (!active) return;
          setCount(invites.filter((i) => i.my_vote === null).length);
        } catch {
          if (active) setCount(0);
        }
      })();
      return () => {
        active = false;
      };
    }, []),
  );

  if (count === 0) return null;

  return (
    <Pressable
      accessibilityRole="button"
      accessibilityLabel={`${pluralize(count, 'traveler')} waiting on your answer`}
      onPress={() => navigation.navigate('TripVotes')}
      className="mb-4 flex-row items-center rounded-card bg-brand-50 px-5 py-4"
    >
      <View className="h-10 w-10 items-center justify-center rounded-full bg-brand-400">
        <Ionicons name="people-outline" size={20} color={colors.ink} />
      </View>
      <View className="ml-3 flex-1">
        <Text className="text-sm font-bold text-ink-900">
          {count === 1 ? 'Someone wants to join' : `${count} travelers want to join`}
        </Text>
        <Text className="mt-0.5 text-xs text-ink-500">
          They are waiting on your answer.
        </Text>
      </View>
      <Ionicons name="chevron-forward" size={18} color={colors.muted} />
    </Pressable>
  );
}
