import React from 'react';
import { Text, View } from 'react-native';

import { Pill } from '@/components/ui/Pill';
import { TRAVEL_STYLES } from '@/constants/travel';
import type { OnboardingDraft } from '@/types/models';

export function StepStyles({
  draft,
  update,
}: {
  draft: OnboardingDraft;
  update: (patch: Partial<OnboardingDraft>) => void;
}) {
  const toggle = (style: string) => {
    const selected = draft.travelStyles.includes(style);
    update({
      travelStyles: selected
        ? draft.travelStyles.filter((item) => item !== style)
        : [...draft.travelStyles, style],
    });
  };

  return (
    <View>
      <Text className="text-2xl font-extrabold text-ink-900">What's your travel style?</Text>
      <Text className="mt-1 text-sm text-ink-500">
        Pick at least one. These show as tags on your card.
      </Text>

      <View className="mt-6 flex-row flex-wrap">
        {TRAVEL_STYLES.map((style) => (
          <Pill
            key={style}
            label={style}
            selected={draft.travelStyles.includes(style)}
            onPress={() => toggle(style)}
          />
        ))}
      </View>

      <Text className="mt-4 text-xs text-ink-400">{draft.travelStyles.length} selected</Text>
    </View>
  );
}
