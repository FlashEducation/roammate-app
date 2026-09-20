import { Ionicons } from '@expo/vector-icons';
import React from 'react';
import { Text, View } from 'react-native';

import { colors } from '@/constants/theme';

/**
 * Shown wherever a traveller is presented to someone else.
 *
 * Verification is the one thing that separates a real traveller from a throwaway
 * account, and RoamMate requires it of everybody — but until this badge existed
 * the deck gave no sign of it, so the work bought no trust.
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
      accessibilityLabel="Phone verified"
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
