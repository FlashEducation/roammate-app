import { Ionicons } from '@expo/vector-icons';
import AsyncStorage from '@react-native-async-storage/async-storage';
import React, { useEffect, useState } from 'react';
import { Pressable, Text, View } from 'react-native';

import { colors } from '@/constants/theme';

const SEEN_KEY = 'roammate.voteRuleSeen.v1';

/**
 * How joining works, explained to the person it now applies to.
 *
 * The rule was only ever written down in the trip editor, which a traveler who
 * joined a trip never opens — so the first they knew of it was a vote card
 * appearing with buttons on it. This says it once, on the two screens where it
 * is about to matter, and then stays out of the way.
 *
 * `dismissible` is false on the votes screen itself, where the sentence is the
 * instruction for the buttons underneath rather than an announcement.
 */
export function VoteRuleExplainer({
  dismissible = false,
  className = '',
}: {
  dismissible?: boolean;
  className?: string;
}) {
  const [hidden, setHidden] = useState(dismissible);

  useEffect(() => {
    if (!dismissible) return;
    let active = true;
    void (async () => {
      try {
        const seen = await AsyncStorage.getItem(SEEN_KEY);
        if (active) setHidden(seen === '1');
      } catch {
        // Storage can be unavailable; showing it again is the harmless way to
        // be wrong.
        if (active) setHidden(false);
      }
    })();
    return () => {
      active = false;
    };
  }, [dismissible]);

  if (hidden) return null;

  const dismiss = () => {
    setHidden(true);
    void AsyncStorage.setItem(SEEN_KEY, '1').catch(() => undefined);
  };

  return (
    <View className={`mb-4 flex-row rounded-card bg-brand-50 p-4 ${className}`}>
      <Ionicons name="people-circle-outline" size={20} color={colors.brand} />
      <View className="ml-3 flex-1">
        <Text className="text-sm font-semibold text-ink-900">
          You help decide who else joins
        </Text>
        <Text className="mt-1 text-sm leading-5 text-ink-600">
          On trips that approve new travelers, nobody is added unless everyone
          already aboard agrees. One no is enough, and your vote stays private.
        </Text>
        {dismissible ? (
          <Pressable accessibilityRole="button" onPress={dismiss} hitSlop={8}>
            <Text className="mt-2 text-sm font-bold text-brand-700">Got it</Text>
          </Pressable>
        ) : null}
      </View>
    </View>
  );
}
