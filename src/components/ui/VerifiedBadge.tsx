import { Ionicons } from '@expo/vector-icons';
import React from 'react';
import { Text, View } from 'react-native';

import { colors } from '@/constants/theme';

/**
 * Shown wherever a traveler is presented to someone else.
 *
 * The badge means ID verification and nothing else. Phone verification is
 * required of everybody, so a badge for it appeared on every profile and told
 * a reader nothing — a mark that cannot be absent carries no information.
 * ID checks are optional, so this one actually distinguishes somebody.
 */
export function VerifiedBadge({
  verified,
  size = 'md',
  tone = 'light',
}: {
  verified: boolean;
  size?: 'sm' | 'md';
  tone?: 'light' | 'dark';
}) {
  if (!verified) return null;

  const small = size === 'sm';
  const onDark = tone === 'dark';

  return (
    <View
      accessibilityLabel="Identity verified"
      className={`flex-row items-center rounded-full ${
        onDark ? 'bg-white/20' : 'bg-brand-50'
      } ${small ? 'px-2 py-0.5' : 'px-2.5 py-1'}`}
    >
      <Ionicons
        name="shield-checkmark"
        size={small ? 11 : 13}
        color={onDark ? '#FFFFFF' : colors.brand}
      />
      <Text
        className={`ml-1 font-semibold ${small ? 'text-[10px]' : 'text-xs'} ${
          onDark ? 'text-white' : 'text-brand-700'
        }`}
      >
        Verified
      </Text>
    </View>
  );
}
