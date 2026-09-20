import { Ionicons } from '@expo/vector-icons';
import React from 'react';
import { Text, View } from 'react-native';

import { colors } from '@/constants/theme';

/** RoamMate wordmark: travel tile plus the name. */
export function Logo({
  size = 'md',
  tone = 'dark',
  showTagline = false,
}: {
  size?: 'sm' | 'md' | 'lg';
  tone?: 'dark' | 'light';
  showTagline?: boolean;
}) {
  const tile = size === 'lg' ? 56 : size === 'md' ? 36 : 28;
  const title = size === 'lg' ? 'text-4xl' : size === 'md' ? 'text-xl' : 'text-base';
  const titleColor = tone === 'dark' ? 'text-ink-900' : 'text-white';
  const taglineColor = tone === 'dark' ? 'text-ink-500' : 'text-brand-100';

  return (
    <View className="flex-row items-center">
      <View
        style={{ width: tile, height: tile, borderRadius: tile * 0.28 }}
        className="items-center justify-center bg-brand-400"
      >
        <Ionicons name="airplane" size={tile * 0.55} color={colors.ink} />
      </View>
      <View className="ml-3">
        <Text className={`${title} font-extrabold tracking-tight ${titleColor}`}>RoamMate</Text>
        {showTagline ? (
          <Text className={`text-xs font-medium ${taglineColor}`}>Travel Better, Together</Text>
        ) : null}
      </View>
    </View>
  );
}
