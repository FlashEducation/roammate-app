import React from 'react';
import { Pressable, Text } from 'react-native';

interface PillProps {
  label: string;
  selected?: boolean;
  onPress?: () => void;
  size?: 'sm' | 'md';
  tone?: 'light' | 'dark';
}

/** The rounded tag used for travel styles, destinations and card metadata. */
export function Pill({
  label,
  selected = false,
  onPress,
  size = 'md',
  tone = 'light',
}: PillProps) {
  const padding = size === 'sm' ? 'px-3 py-1.5' : 'px-4 py-2.5';
  const text = size === 'sm' ? 'text-xs' : 'text-sm';

  const container = selected
    ? 'bg-brand-400 border-brand-400'
    : tone === 'dark'
      ? 'bg-white/20 border-white/30'
      : 'bg-white border-ink-200';

  const labelColor = selected
    ? 'text-ink-900'
    : tone === 'dark'
      ? 'text-white'
      : 'text-ink-700';

  if (!onPress) {
    return (
      <Text
        className={`mr-2 mb-2 rounded-full border ${container} ${padding} ${text} font-medium ${labelColor}`}
      >
        {label}
      </Text>
    );
  }

  return (
    <Pressable
      accessibilityRole="button"
      accessibilityState={{ selected }}
      onPress={onPress}
      className={`mr-2 mb-2 rounded-full border ${container} ${padding}`}
    >
      <Text className={`${text} font-medium ${labelColor}`}>{label}</Text>
    </Pressable>
  );
}
