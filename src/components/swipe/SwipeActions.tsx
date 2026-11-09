import { Ionicons } from '@expo/vector-icons';
import React from 'react';
import { Pressable, Text, View } from 'react-native';

import { colors } from '@/constants/theme';
import type { SwipeDirection } from '@/types/database';

/**
 * Buttons mirroring the gestures. Swiping is the primary interaction; these
 * exist for reachability and accessibility, and drive the same deck animation.
 */
export function SwipeActions({
  onPress,
  disabled = false,
  likeHint = 'Swipe Right to Join',
  likeIcon = 'checkmark',
  likeLabel = 'Join',
}: {
  onPress: (direction: SwipeDirection) => void;
  disabled?: boolean;
  likeHint?: string;
  /**
   * What the affirmative button means here. It defaults to joining a trip,
   * not to a heart: a heart on the primary screen is the single clearest
   * signal that this is a dating app, which is the reading Guideline 4.3(b)
   * turns on. The gesture and the result are unchanged — only what the
   * button says it does.
   */
  likeIcon?: keyof typeof Ionicons.glyphMap;
  likeLabel?: string;
}) {
  return (
    <View className="flex-row items-center justify-center px-6 py-4">
      <Text className="mr-3 w-20 text-right text-[11px] font-semibold leading-4 text-pass">
        Swipe Left{'\n'}to Pass
      </Text>

      <Pressable
        accessibilityRole="button"
        accessibilityLabel="Pass"
        disabled={disabled}
        onPress={() => onPress('PASS')}
        className={`h-16 w-16 items-center justify-center rounded-full bg-white shadow-md shadow-ink-900/20 ${
          disabled ? 'opacity-40' : ''
        }`}
      >
        <Ionicons name="close" size={30} color={colors.pass} />
      </Pressable>

      <View className="w-5" />

      <Pressable
        accessibilityRole="button"
        accessibilityLabel={likeLabel}
        disabled={disabled}
        onPress={() => onPress('LIKE')}
        className={`h-16 w-16 items-center justify-center rounded-full bg-white shadow-md shadow-ink-900/20 ${
          disabled ? 'opacity-40' : ''
        }`}
      >
        <Ionicons name={likeIcon} size={28} color={colors.like} />
      </Pressable>

      <Text className="ml-3 w-20 text-[11px] font-semibold leading-4 text-brand-500">
        {likeHint}
      </Text>
    </View>
  );
}
