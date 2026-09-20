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
        Solo travellers do the swiping — groups get discovered by travellers looking to join.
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

      {draft.profileType === 'GROUP' ? (
        <View className="mt-2 rounded-3xl bg-ink-100 p-5">
          <Text className="text-base font-bold text-ink-900">About your trip</Text>
          <Text className="mt-1 text-xs text-ink-500">
            This is what solo travellers see on your card.
          </Text>

          <Field
            label="Trip name"
            value={draft.tripTitle}
            onChangeText={(value) => update({ tripTitle: value })}
            placeholder="Greek Islands Adventure"
          />
          <Field
            label="Group size"
            value={draft.groupSize}
            onChangeText={(value) =>
              update({ groupSize: value.replace(/[^0-9]/g, '').slice(0, 2) })
            }
            placeholder="6"
            keyboardType="number-pad"
          />
          <Field
            label="Spots still open"
            value={draft.spotsAvailable}
            onChangeText={(value) =>
              update({ spotsAvailable: value.replace(/[^0-9]/g, '').slice(0, 2) })
            }
            placeholder="2"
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
