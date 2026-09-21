import { Ionicons } from '@expo/vector-icons';
import { useFocusEffect, useNavigation } from '@react-navigation/native';
import type { NativeStackNavigationProp } from '@react-navigation/native-stack';
import React, { useCallback, useState } from 'react';
import { Pressable, Text, View } from 'react-native';

import { colors } from '@/constants/theme';
import { useAuth } from '@/context/AuthContext';
import type { RootStackParamList } from '@/navigation/types';
import { listTripInvites } from '@/services/trips';
import { pluralize } from '@/utils/format';

/**
 * "Your trip is waiting on you."
 *
 * A vote that nobody is told about is a vote that never completes, and an
 * invite needs every traveler aboard before anyone can join. This is the
 * nudge — it renders nothing at all when there is nothing to decide, so it
 * costs a quiet screen nothing.
 */
export function PendingVotesBanner() {
  const navigation = useNavigation<NativeStackNavigationProp<RootStackParamList>>();
  const { userId } = useAuth();
  const [count, setCount] = useState(0);
  const [mine, setMine] = useState(false);

  useFocusEffect(
    useCallback(() => {
      let active = true;
      void (async () => {
        try {
          const invites = await listTripInvites();
          // Only the ones this viewer has not answered: a vote already cast is
          // not something to keep nagging about.
          if (!active) return;
          const open = invites.filter((i) => i.my_vote === null);
          setCount(open.length);
          // An organizer is shown their own proposals, but has no vote to cast.
          setMine(open.length > 0 && open.every((i) => i.group_id === userId));
        } catch {
          if (active) setCount(0);
        }
      })();
      return () => {
        active = false;
      };
    }, [userId]),
  );

  if (count === 0) return null;

  return (
    <Pressable
      accessibilityRole="button"
      accessibilityLabel={`${pluralize(count, 'traveler')} waiting on your vote`}
      onPress={() => navigation.navigate('TripVotes')}
      className="mb-4 flex-row items-center rounded-card bg-brand-50 px-5 py-4"
    >
      <View className="h-10 w-10 items-center justify-center rounded-full bg-brand-400">
        <Ionicons name="people-outline" size={20} color={colors.ink} />
      </View>
      <View className="ml-3 flex-1">
        <Text className="text-sm font-bold text-ink-900">
          {mine
            ? count === 1
              ? 'A match waiting on your crew'
              : `${count} matches waiting on your crew`
            : count === 1
              ? 'Someone swiped right on your trip'
              : `${count} travelers swiped right on your trip`}
        </Text>
        <Text className="mt-0.5 text-xs text-ink-500">
          {mine
            ? 'It is a match once your trip has enough yeses.'
            : 'Swipe back in the trip chat. Your yes counts toward the match.'}
        </Text>
      </View>
      <Ionicons name="chevron-forward" size={18} color={colors.muted} />
    </Pressable>
  );
}
