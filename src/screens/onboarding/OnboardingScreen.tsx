import { Ionicons } from '@expo/vector-icons';
import React, { useMemo, useState } from 'react';
import {
  Alert,
  KeyboardAvoidingView,
  Platform,
  Pressable,
  ScrollView,
  Text,
  View,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { Button } from '@/components/ui/Button';
import { colors } from '@/constants/theme';
import { MAX_AGE, MIN_AGE } from '@/constants/travel';
import { useAuth } from '@/context/AuthContext';
import { countSiteSignup, landingDestinations } from '@/lib/siteCount';
import { StepBasics } from '@/screens/onboarding/steps/StepBasics';
import { StepPreferences } from '@/screens/onboarding/steps/StepPreferences';
import { StepProfileType } from '@/screens/onboarding/steps/StepProfileType';
import { StepStyles } from '@/screens/onboarding/steps/StepStyles';
import { EVENTS, track } from '@/services/analytics';
import { completeOnboarding } from '@/services/profiles';
import { pickAvatar, uploadAvatar } from '@/services/storage';
import type { ProfileUpdate } from '@/types/database';
import type { OnboardingDraft } from '@/types/models';

const TOTAL_STEPS = 4;
const DATE_PATTERN = /^\d{4}-\d{2}-\d{2}$/;

function emptyDraft(fullName: string | null, avatarUrl: string | null): OnboardingDraft {
  return {
    fullName: fullName ?? '',
    age: '',
    bio: '',
    avatarUri: avatarUrl,
    profileType: 'SOLO',
    tripCapacity: '',
    availableFrom: '',
    availableTo: '',
    tripTitle: '',
    tripStartDate: '',
    tripEndDate: '',
    travelStyles: [],
    budgetRange: null,
    destinations: landingDestinations(),
  };
}

/** Validates one step and returns the first problem, or null when it passes. */
function validateStep(step: number, draft: OnboardingDraft): string | null {
  if (step === 0) {
    if (draft.fullName.trim().length < 2) return 'Add the name other travelers will see.';
    const age = Number.parseInt(draft.age, 10);
    if (!Number.isFinite(age) || age < MIN_AGE || age > MAX_AGE) {
      return `Enter an age between ${MIN_AGE} and ${MAX_AGE}.`;
    }
    return null;
  }

  if (step === 1) {
    if (draft.profileType !== 'GROUP') {
      for (const [label, value] of [
        ['start of your window', draft.availableFrom],
        ['end of your window', draft.availableTo],
      ] as const) {
        if (value && !DATE_PATTERN.test(value)) return `Use YYYY-MM-DD for the ${label}.`;
      }
      if (draft.availableFrom && draft.availableTo && draft.availableTo < draft.availableFrom) {
        return 'Your window cannot end before it starts.';
      }
      return null;
    }
    const size = Number.parseInt(draft.tripCapacity, 10);
    if (!Number.isFinite(size) || size < 2) return 'A group trip needs at least 2 travelers.';
    if (!draft.tripTitle.trim()) return 'Give your trip a name.';
    for (const [label, value] of [
      ['start date', draft.tripStartDate],
      ['end date', draft.tripEndDate],
    ] as const) {
      if (value && !DATE_PATTERN.test(value)) return `Use YYYY-MM-DD for the ${label}.`;
    }
    if (draft.tripStartDate && draft.tripEndDate && draft.tripEndDate < draft.tripStartDate) {
      return 'The end date cannot be before the start date.';
    }
    return null;
  }

  if (step === 2) {
    if (draft.travelStyles.length === 0) return 'Pick at least one travel style.';
    return null;
  }

  if (step === 3) {
    if (!draft.budgetRange) return 'Choose a budget range.';
    if (draft.destinations.length === 0) return 'Pick at least one destination.';
    return null;
  }

  return null;
}

function toProfilePatch(draft: OnboardingDraft): ProfileUpdate {
  const isGroup = draft.profileType === 'GROUP';
  const capacity = Number.parseInt(draft.tripCapacity, 10);

  return {
    full_name: draft.fullName.trim(),
    age: Number.parseInt(draft.age, 10),
    bio: draft.bio.trim() || null,
    avatar_url: draft.avatarUri,
    profile_type: draft.profileType,
    // group_size and spots_available are counted from the roster against this
    // capacity, in the database. Sending them would be sending a guess.
    trip_capacity: isGroup && Number.isFinite(capacity) ? capacity : null,
    travel_styles: draft.travelStyles,
    destinations: draft.destinations,
    budget_range: draft.budgetRange,
    trip_title: isGroup ? draft.tripTitle.trim() || null : null,
    trip_start_date: isGroup && draft.tripStartDate ? draft.tripStartDate : null,
    trip_end_date: isGroup && draft.tripEndDate ? draft.tripEndDate : null,
    // A traveler's own window. Optional: leaving it blank costs them ranking,
    // never visibility.
    available_from: !isGroup && draft.availableFrom ? draft.availableFrom : null,
    available_to: !isGroup && draft.availableTo ? draft.availableTo : null,
  };
}

export function OnboardingScreen() {
  const { userId, profile, setProfile, signOut } = useAuth();
  const [step, setStep] = useState(0);
  const [draft, setDraft] = useState<OnboardingDraft>(() =>
    emptyDraft(profile?.full_name ?? null, profile?.avatar_url ?? null),
  );
  const [uploading, setUploading] = useState(false);
  const [saving, setSaving] = useState(false);

  const update = (patch: Partial<OnboardingDraft>) =>
    setDraft((previous) => ({ ...previous, ...patch }));

  const progress = useMemo(() => ((step + 1) / TOTAL_STEPS) * 100, [step]);

  const handlePickPhoto = async () => {
    if (!userId) return;

    try {
      const picked = await pickAvatar();
      if (!picked) return;

      // Show the local file straight away, then swap in the hosted URL.
      update({ avatarUri: picked.uri });
      setUploading(true);
      const publicUrl = await uploadAvatar(userId, picked);
      update({ avatarUri: publicUrl });
    } catch (error) {
      update({ avatarUri: null });
      Alert.alert(
        'Could not upload the photo',
        error instanceof Error ? error.message : 'Please try again.',
      );
    } finally {
      setUploading(false);
    }
  };

  const next = () => {
    const problem = validateStep(step, draft);
    if (problem) {
      Alert.alert('Almost there', problem);
      return;
    }
    if (step < TOTAL_STEPS - 1) {
      track(EVENTS.onboardingStep, { step: step + 1, profile_type: draft.profileType }, userId);
      setStep((value) => value + 1);
      return;
    }
    void finish();
  };

  const back = () => {
    if (step === 0) return;
    setStep((value) => value - 1);
  };

  const finish = async () => {
    if (!userId) return;
    if (uploading) {
      Alert.alert('Hang on', 'Your photo is still uploading.');
      return;
    }

    setSaving(true);
    try {
      const saved = await completeOnboarding(userId, toProfilePatch(draft));
      track(
        EVENTS.onboardingCompleted,
        {
          profile_type: draft.profileType,
          styles: draft.travelStyles.length,
          destinations: draft.destinations.length,
          has_photo: Boolean(draft.avatarUri),
        },
        userId,
      );
      countSiteSignup();
      // Flipping is_onboarded is what moves the navigator to the main tabs.
      setProfile(saved);
    } catch (error) {
      // Some failures are not retryable — an account deleted server-side can
      // never satisfy the foreign key on profiles.id — so say what happened and
      // leave signing out as the way out.
      Alert.alert(
        'Could not save your profile',
        error instanceof Error ? error.message : 'Please try again.',
        [
          { text: 'Try again', style: 'cancel' },
          { text: 'Sign out', style: 'destructive', onPress: () => void signOut() },
        ],
      );
    } finally {
      setSaving(false);
    }
  };

  return (
    <SafeAreaView className="flex-1 bg-white" edges={['top', 'bottom']}>
      <KeyboardAvoidingView
        className="flex-1"
        behavior={Platform.OS === 'ios' ? 'padding' : undefined}
      >
        <View className="flex-row items-center px-5 pb-3 pt-2">
          <Pressable
            accessibilityRole="button"
            accessibilityLabel="Back"
            onPress={back}
            disabled={step === 0}
            className={step === 0 ? 'opacity-0' : ''}
          >
            <Ionicons name="chevron-back" size={24} color={colors.ink} />
          </Pressable>
          <Text className="ml-3 text-sm font-semibold text-ink-500">
            Step {step + 1} of {TOTAL_STEPS}
          </Text>

          <View className="flex-1" />

          {/* Without this the only way out of a profile that will not save is
              to delete the app. */}
          <Pressable
            accessibilityRole="button"
            onPress={() =>
              Alert.alert('Sign out?', 'Your progress here will not be saved.', [
                { text: 'Keep going', style: 'cancel' },
                { text: 'Sign out', style: 'destructive', onPress: () => void signOut() },
              ])
            }
          >
            <Text className="text-sm font-semibold text-ink-400">Sign out</Text>
          </Pressable>
        </View>

        <View className="mx-5 h-1.5 overflow-hidden rounded-full bg-ink-100">
          <View
            style={{ width: `${progress}%` }}
            className="h-full rounded-full bg-brand-400"
          />
        </View>

        <ScrollView
          className="flex-1 px-5"
          contentContainerStyle={{ paddingTop: 24, paddingBottom: 32 }}
          keyboardShouldPersistTaps="handled"
        >
          {step === 0 ? (
            <StepBasics
              draft={draft}
              update={update}
              onPickPhoto={handlePickPhoto}
              uploading={uploading}
            />
          ) : null}
          {step === 1 ? <StepProfileType draft={draft} update={update} /> : null}
          {step === 2 ? <StepStyles draft={draft} update={update} /> : null}
          {step === 3 ? <StepPreferences draft={draft} update={update} /> : null}
        </ScrollView>

        <View className="border-t border-ink-100 px-5 pb-2 pt-4">
          <Button
            label={step === TOTAL_STEPS - 1 ? 'Start swiping' : 'Continue'}
            onPress={next}
            loading={saving}
            icon={step === TOTAL_STEPS - 1 ? 'arrow-forward' : undefined}
          />
        </View>
      </KeyboardAvoidingView>
    </SafeAreaView>
  );
}
