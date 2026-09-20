import { Ionicons } from '@expo/vector-icons';
import React, { useState } from 'react';
import { Pressable, Text, TextInput, View } from 'react-native';

import { Pill } from '@/components/ui/Pill';
import { colors } from '@/constants/theme';
import { BUDGET_RANGES, POPULAR_DESTINATIONS } from '@/constants/travel';
import type { OnboardingDraft } from '@/types/models';

export function StepPreferences({
  draft,
  update,
}: {
  draft: OnboardingDraft;
  update: (patch: Partial<OnboardingDraft>) => void;
}) {
  const [custom, setCustom] = useState('');

  const toggleDestination = (destination: string) => {
    const selected = draft.destinations.includes(destination);
    update({
      destinations: selected
        ? draft.destinations.filter((item) => item !== destination)
        : [...draft.destinations, destination],
    });
  };

  const addCustom = () => {
    const value = custom.trim();
    if (!value || draft.destinations.includes(value)) {
      setCustom('');
      return;
    }
    update({ destinations: [...draft.destinations, value] });
    setCustom('');
  };

  return (
    <View>
      <Text className="text-2xl font-extrabold text-ink-900">Budget & destinations</Text>
      <Text className="mt-1 text-sm text-ink-500">
        Matching works best when the money talk happens up front.
      </Text>

      <Text className="mb-3 mt-6 text-sm font-semibold text-ink-900">Budget range</Text>
      {BUDGET_RANGES.map((option) => {
        const selected = draft.budgetRange === option.value;
        return (
          <Pressable
            key={option.value}
            accessibilityRole="radio"
            accessibilityState={{ selected }}
            onPress={() => update({ budgetRange: option.value })}
            className={`mb-2 flex-row items-center rounded-2xl border px-4 py-3.5 ${
              selected ? 'border-brand-400 bg-brand-50' : 'border-ink-200 bg-white'
            }`}
          >
            <Ionicons
              name={selected ? 'radio-button-on' : 'radio-button-off'}
              size={20}
              color={selected ? colors.brand : colors.mutedLight}
            />
            <View className="ml-3">
              <Text className="text-base font-semibold text-ink-900">{option.label}</Text>
              <Text className="text-xs text-ink-500">{option.hint}</Text>
            </View>
          </Pressable>
        );
      })}

      <Text className="mb-3 mt-6 text-sm font-semibold text-ink-900">
        Where do you want to go?
      </Text>

      <View className="mb-3 flex-row items-center">
        <TextInput
          value={custom}
          onChangeText={setCustom}
          onSubmitEditing={addCustom}
          placeholder="Add any destination"
          placeholderTextColor={colors.mutedLight}
          returnKeyType="done"
          className="mr-2 flex-1 rounded-2xl border border-ink-200 px-4 py-3 text-base text-ink-900"
        />
        <Pressable
          accessibilityRole="button"
          accessibilityLabel="Add destination"
          onPress={addCustom}
          className="h-12 w-12 items-center justify-center rounded-2xl bg-brand-400"
        >
          <Ionicons name="add" size={22} color={colors.ink} />
        </Pressable>
      </View>

      <View className="flex-row flex-wrap">
        {[
          ...draft.destinations.filter(
            (item) =>
              !POPULAR_DESTINATIONS.includes(item as (typeof POPULAR_DESTINATIONS)[number]),
          ),
          ...POPULAR_DESTINATIONS,
        ].map((destination) => (
          <Pill
            key={destination}
            label={destination}
            selected={draft.destinations.includes(destination)}
            onPress={() => toggleDestination(destination)}
          />
        ))}
      </View>
    </View>
  );
}
