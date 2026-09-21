import { Ionicons } from '@expo/vector-icons';
import React from 'react';
import { Image, Pressable, Text, TextInput, View } from 'react-native';

import { colors } from '@/constants/theme';
import { MAX_BIO_LENGTH, MIN_AGE } from '@/constants/travel';
import type { OnboardingDraft } from '@/types/models';

interface StepBasicsProps {
  draft: OnboardingDraft;
  update: (patch: Partial<OnboardingDraft>) => void;
  onPickPhoto: () => void;
  uploading: boolean;
}

export function StepBasics({ draft, update, onPickPhoto, uploading }: StepBasicsProps) {
  return (
    <View>
      <Text className="text-2xl font-extrabold text-ink-900">Let's meet you</Text>
      <Text className="mt-1 text-sm text-ink-500">
        A photo and a couple of lines is all it takes to get swipes.
      </Text>

      <Pressable
        accessibilityRole="button"
        accessibilityLabel="Add a profile photo"
        onPress={onPickPhoto}
        disabled={uploading}
        className="mt-7 self-center"
      >
        <View className="h-32 w-32 items-center justify-center overflow-hidden rounded-full border-2 border-dashed border-brand-300 bg-brand-50">
          {draft.avatarUri ? (
            <Image
              accessibilityIgnoresInvertColors
              source={{ uri: draft.avatarUri }}
              className="h-full w-full"
            />
          ) : (
            <Ionicons name="camera-outline" size={34} color={colors.brand} />
          )}
        </View>
        <View className="absolute bottom-0 right-0 h-10 w-10 items-center justify-center rounded-full bg-brand-400">
          <Ionicons name={uploading ? 'cloud-upload' : 'add'} size={20} color={colors.ink} />
        </View>
      </Pressable>

      <Text className="mt-3 text-center text-xs text-ink-400">
        {uploading ? 'Uploading…' : 'Tap to add a profile photo'}
      </Text>

      <Text className="mb-2 mt-7 text-sm font-semibold text-ink-900">Name</Text>
      <TextInput
        value={draft.fullName}
        onChangeText={(value) => update({ fullName: value })}
        placeholder="Your name or your crew's name"
        placeholderTextColor={colors.mutedLight}
        maxLength={60}
        className="rounded-2xl border border-ink-200 px-4 py-3.5 text-base text-ink-900"
      />

      <Text className="mb-2 mt-4 text-sm font-semibold text-ink-900">Age</Text>
      <TextInput
        value={draft.age}
        onChangeText={(value) => update({ age: value.replace(/[^0-9]/g, '').slice(0, 2) })}
        placeholder={`${MIN_AGE}+`}
        placeholderTextColor={colors.mutedLight}
        keyboardType="number-pad"
        className="rounded-2xl border border-ink-200 px-4 py-3.5 text-base text-ink-900"
      />
      <Text className="mt-1 text-xs text-ink-400">RoamSquad is for travelers 18 and over.</Text>

      <Text className="mb-2 mt-4 text-sm font-semibold text-ink-900">Bio</Text>
      <TextInput
        value={draft.bio}
        onChangeText={(value) => update({ bio: value.slice(0, MAX_BIO_LENGTH) })}
        placeholder="Where you've been, where you're going, what you're after."
        placeholderTextColor={colors.mutedLight}
        multiline
        className="min-h-[110px] rounded-2xl border border-ink-200 px-4 py-3 text-base text-ink-900"
        textAlignVertical="top"
      />
      <Text className="mt-1 text-right text-xs text-ink-400">
        {draft.bio.length}/{MAX_BIO_LENGTH}
      </Text>
    </View>
  );
}
