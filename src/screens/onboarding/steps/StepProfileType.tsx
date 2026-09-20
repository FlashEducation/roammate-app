import { Ionicons } from '@expo/vector-icons';
import React from 'react';
import { Pressable, Text, TextInput, View } from 'react-native';

import { DateField } from '@/components/ui/DateField';
import { colors } from '@/constants/theme';
import { PROFILE_TYPE_COPY } from '@/constants/travel';
import type { ProfileType } from '@/types/database';
import type { OnboardingDraft } from '@/types/models';

interface StepProfileTypeProps {
  draft: OnboardingDraft;
  update: (patch: Partial<OnboardingDraft>) => void;
}

const OPTIONS: { value: ProfileType; icon: keyof typeof Ionicons.glyphMap }[] = [
  { value: 'SOLO', icon: 'person' },
  { value: 'GROUP', icon: 'people' },
];

function Field({
  label,
  value,
  onChangeText,
  placeholder,
  keyboardType = 'default',
}: {
  label: string;
  value: string;
  onChangeText: (value: string) => void;
  placeholder: string;
  keyboardType?: 'default' | 'number-pad';
}) {
  return (
    <View className="mt-4">
      <Text className="mb-2 text-sm font-semibold text-ink-900">{label}</Text>
      <TextInput
        value={value}
        onChangeText={onChangeText}
        placeholder={placeholder}
        placeholderTextColor={colors.mutedLight}
        keyboardType={keyboardType}
        className="rounded-2xl border border-ink-200 px-4 py-3.5 text-base text-ink-900"
      />
    </View>
  );
}

export function StepProfileType({ draft, update }: StepProfileTypeProps) {
  return (
    <View>
      <Text className="text-2xl font-extrabold text-ink-900">How are you travelling?</Text>
      <Text className="mt-1 text-sm text-ink-500">
        Solo travelers do the swiping — groups get discovered by travelers looking to join.
      </Text>

      <View className="mt-6">
        {OPTIONS.map(({ value, icon }) => {
          const selected = draft.profileType === value;
          const copy = PROFILE_TYPE_COPY[value];

          return (
            <Pressable
              key={value}
              accessibilityRole="radio"
              accessibilityState={{ selected }}
              onPress={() => update({ profileType: value })}
              className={`mb-3 flex-row items-center rounded-3xl border-2 px-5 py-5 ${
                selected ? 'border-brand-400 bg-brand-50' : 'border-ink-200 bg-white'
              }`}
            >
              <View
                className={`h-12 w-12 items-center justify-center rounded-2xl ${
                  selected ? 'bg-brand-400' : 'bg-ink-100'
                }`}
              >
                <Ionicons name={icon} size={22} color={selected ? colors.ink : colors.muted} />
              </View>
              <View className="ml-4 flex-1">
                <Text className="text-base font-bold text-ink-900">{copy.title}</Text>
                <Text className="mt-0.5 text-xs leading-4 text-ink-500">{copy.subtitle}</Text>
              </View>
              <Ionicons
                name={selected ? 'checkmark-circle' : 'ellipse-outline'}
                size={22}
                color={selected ? colors.brand : colors.mutedLight}
              />
            </Pressable>
          );
        })}
      </View>

      {draft.profileType === 'SOLO' ? (
        <View className="mt-2 rounded-3xl bg-ink-100 p-5">
          <Text className="text-base font-bold text-ink-900">When are you free?</Text>
          <Text className="mt-1 text-xs text-ink-500">
            Optional, and it only helps you: trips happening while you are free
            come first in your deck, and organisers see you first too.
          </Text>
          <View className="mt-4">
            <DateField
              label="From"
              value={draft.availableFrom}
              onChange={(value) => update({ availableFrom: value })}
            />
          </View>
          <View className="mt-4">
            <DateField
              label="Until"
              value={draft.availableTo}
              onChange={(value) => update({ availableTo: value })}
            />
          </View>
        </View>
      ) : null}

      {draft.profileType === 'GROUP' ? (
        <View className="mt-2 rounded-3xl bg-ink-100 p-5">
          <Text className="text-base font-bold text-ink-900">About your trip</Text>
          <Text className="mt-1 text-xs text-ink-500">
            This is what solo travelers see on your card.
          </Text>

          <Field
            label="Trip name"
            value={draft.tripTitle}
            onChangeText={(value) => update({ tripTitle: value })}
            placeholder="Greek Islands Adventure"
          />
          {/*
            One number, not two. Asking for a group size AND spots still open
            invited them to disagree, and nothing moved either as people
            joined. Spots left is now counted from the roster against this.
          */}
          <Field
            label="How many travelers, including you"
            value={draft.tripCapacity}
            onChangeText={(value) =>
              update({ tripCapacity: value.replace(/[^0-9]/g, '').slice(0, 2) })
            }
            placeholder="6"
            keyboardType="number-pad"
          />
          <View className="mt-4">
            <DateField
              label="Start date"
              value={draft.tripStartDate}
              onChange={(tripStartDate) => update({ tripStartDate })}
            />
          </View>
          <View className="mt-4">
            <DateField
              label="End date"
              value={draft.tripEndDate}
              onChange={(tripEndDate) => update({ tripEndDate })}
              hint="Leave both blank if the dates are not fixed yet."
            />
          </View>
        </View>
      ) : null}
    </View>
  );
}
