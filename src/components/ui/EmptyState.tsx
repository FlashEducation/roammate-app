import { Ionicons } from '@expo/vector-icons';
import React from 'react';
import { Text, View } from 'react-native';

import { Button } from '@/components/ui/Button';
import { colors } from '@/constants/theme';

interface EmptyStateProps {
  icon?: keyof typeof Ionicons.glyphMap;
  title: string;
  description?: string;
  actionLabel?: string;
  onAction?: () => void;
  /** A second, quieter way forward. */
  secondaryLabel?: string;
  onSecondary?: () => void;
}

export function EmptyState({
  icon = 'compass-outline',
  title,
  description,
  actionLabel,
  onAction,
  secondaryLabel,
  onSecondary,
}: EmptyStateProps) {
  return (
    <View className="flex-1 items-center justify-center px-10">
      <View className="mb-5 h-20 w-20 items-center justify-center rounded-full bg-brand-50">
        <Ionicons name={icon} size={36} color={colors.brand} />
      </View>
      <Text className="text-center text-xl font-bold text-ink-900">{title}</Text>
      {description ? (
        <Text className="mt-2 text-center text-sm leading-5 text-ink-500">{description}</Text>
      ) : null}
      {actionLabel && onAction ? (
        <View className="mt-6 w-full">
          <Button label={actionLabel} onPress={onAction} />
          {secondaryLabel && onSecondary ? (
            <View className="mt-3">
              <Button label={secondaryLabel} variant="secondary" onPress={onSecondary} />
            </View>
          ) : null}
        </View>
      ) : null}
    </View>
  );
}
