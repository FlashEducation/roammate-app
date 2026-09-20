import { Ionicons } from '@expo/vector-icons';
import React from 'react';
import { ActivityIndicator, Pressable, Text, View } from 'react-native';

import { colors } from '@/constants/theme';

type Variant = 'primary' | 'secondary' | 'ghost' | 'danger';

interface ButtonProps {
  label: string;
  onPress: () => void;
  variant?: Variant;
  icon?: keyof typeof Ionicons.glyphMap;
  loading?: boolean;
  disabled?: boolean;
  fullWidth?: boolean;
  className?: string;
}

const CONTAINER: Record<Variant, string> = {
  primary: 'bg-brand-400',
  secondary: 'bg-white border border-ink-200',
  ghost: 'bg-transparent',
  danger: 'bg-white border border-red-200',
};

const LABEL: Record<Variant, string> = {
  primary: 'text-ink-900',
  secondary: 'text-ink-900',
  ghost: 'text-ink-500',
  danger: 'text-red-600',
};

const ICON_COLOR: Record<Variant, string> = {
  primary: colors.ink,
  secondary: colors.ink,
  ghost: colors.muted,
  danger: colors.danger,
};

export function Button({
  label,
  onPress,
  variant = 'primary',
  icon,
  loading = false,
  disabled = false,
  fullWidth = true,
  className = '',
}: ButtonProps) {
  const inactive = disabled || loading;

  return (
    <Pressable
      accessibilityRole="button"
      accessibilityLabel={label}
      accessibilityState={{ disabled: inactive, busy: loading }}
      disabled={inactive}
      onPress={onPress}
      className={[
        'flex-row items-center justify-center rounded-2xl px-5 py-4',
        CONTAINER[variant],
        fullWidth ? 'w-full' : '',
        inactive ? 'opacity-50' : '',
        className,
      ].join(' ')}
    >
      {loading ? (
        <ActivityIndicator color={ICON_COLOR[variant]} />
      ) : (
        <View className="flex-row items-center">
          {icon ? (
            <Ionicons
              name={icon}
              size={20}
              color={ICON_COLOR[variant]}
              style={{ marginRight: 10 }}
            />
          ) : null}
          <Text className={`text-base font-semibold ${LABEL[variant]}`}>{label}</Text>
        </View>
      )}
    </Pressable>
  );
}
