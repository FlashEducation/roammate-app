import { Ionicons } from '@expo/vector-icons';
import { useNavigation } from '@react-navigation/native';
import React, { useState } from 'react';
import {
  ActivityIndicator,
  Alert,
  Image,
  KeyboardAvoidingView,
  Platform,
  Pressable,
  ScrollView,
  Text,
  TextInput,
  View,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { Button } from '@/components/ui/Button';
import { DateField } from '@/components/ui/DateField';
import { Pill } from '@/components/ui/Pill';
import { MAX_PROFILE_PHOTOS } from '@/constants/config';
import { colors } from '@/constants/theme';
import {
  BUDGET_RANGES,
  MAX_BIO_LENGTH,
  POPULAR_DESTINATIONS,
  TRAVEL_STYLES,
} from '@/constants/travel';
import { useAuth } from '@/context/AuthContext';
import { upsertProfile } from '@/services/profiles';
import { pickAvatar, pickPhotos, uploadAvatar, uploadPhotos } from '@/services/storage';
import { pluralize } from '@/utils/format';

const APPROVAL_CHOICES = [
  { value: 1, label: '1' },
  { value: 2, label: '2' },
  { value: 3, label: '3' },
  { value: 50, label: 'Everyone' },
];

export function EditProfileScreen() {
  const navigation = useNavigation();
  const { userId, profile, setProfile } = useAuth();

  const [fullName, setFullName] = useState(profile?.full_name ?? '');
  const [bio, setBio] = useState(profile?.bio ?? '');
  const [avatarUrl, setAvatarUrl] = useState(profile?.avatar_url ?? null);
  const [styles, setStyles] = useState<string[]>(profile?.travel_styles ?? []);
  const [destinations, setDestinations] = useState<string[]>(profile?.destinations ?? []);
  const [budget, setBudget] = useState<string | null>(profile?.budget_range ?? null);
  const [tripTitle, setTripTitle] = useState(profile?.trip_title ?? '');
  const [tripStart, setTripStart] = useState(profile?.trip_start_date ?? '');
  const [tripEnd, setTripEnd] = useState(profile?.trip_end_date ?? '');
  // 50 stands for "everyone": the database clamps the bar to the number of
  // people who could answer, so any number past the roster means all of them.
  const [approvalsRequired, setApprovalsRequired] = useState(profile?.approvals_required ?? 1);
  const [availableFrom, setAvailableFrom] = useState(profile?.available_from ?? '');
  const [availableTo, setAvailableTo] = useState(profile?.available_to ?? '');
  const [capacity, setCapacity] = useState(
    profile?.trip_capacity !== null && profile?.trip_capacity !== undefined
      ? String(profile.trip_capacity)
      : '',
  );
  const [photos, setPhotos] = useState<string[]>(profile?.photos ?? []);
  const [uploading, setUploading] = useState(false);
  const [addingPhotos, setAddingPhotos] = useState(false);
  const [saving, setSaving] = useState(false);

  const isGroup = profile?.profile_type === 'GROUP';

  const toggle = (value: string, list: string[], setList: (next: string[]) => void) => {
    setList(list.includes(value) ? list.filter((item) => item !== value) : [...list, value]);
  };

  const changePhoto = async () => {
    if (!userId) return;
    try {
      const picked = await pickAvatar();
      if (!picked) return;
      setUploading(true);
      setAvatarUrl(picked.uri);
      setAvatarUrl(await uploadAvatar(userId, picked));
    } catch (error) {
      Alert.alert(
        'Could not upload the photo',
        error instanceof Error ? error.message : 'Please try again.',
      );
      setAvatarUrl(profile?.avatar_url ?? null);
    } finally {
      setUploading(false);
    }
  };

  /**
   * Extra photos beyond the card's primary one.
   *
   * A swipe app with a single picture gives people almost nothing to decide
   * on, and the trip roster made faces matter more still.
   */
  const addPhotos = async () => {
    if (!userId) return;
    const room = MAX_PROFILE_PHOTOS - 1 - photos.length;
    if (room <= 0) {
      Alert.alert('That is the lot', `You can have ${MAX_PROFILE_PHOTOS} photos in total.`);
      return;
    }

    try {
      const picked = await pickPhotos(room);
      if (picked.length === 0) return;

      setAddingPhotos(true);
      const urls = await uploadPhotos(userId, picked);
      setPhotos((prev) => [...prev, ...urls].slice(0, MAX_PROFILE_PHOTOS - 1));
    } catch (error) {
      Alert.alert(
        'Could not add those photos',
        error instanceof Error ? error.message : 'Please try again.',
      );
    } finally {
      setAddingPhotos(false);
    }
  };

  const removePhoto = (url: string) => setPhotos((prev) => prev.filter((p) => p !== url));

  const save = async () => {
    if (!userId) return;
    if (fullName.trim().length < 2) {
      Alert.alert('Add a name', 'Other travelers need something to call you.');
      return;
    }
    if (uploading || addingPhotos) {
      Alert.alert('Hang on', 'Your photos are still uploading.');
      return;
    }

    setSaving(true);
    try {
      const parsedCapacity = Number.parseInt(capacity, 10);
      const saved = await upsertProfile(userId, {
        full_name: fullName.trim(),
        bio: bio.trim() || null,
        avatar_url: avatarUrl,
        photos,
        travel_styles: styles,
        destinations,
        budget_range: budget,
        ...(isGroup
          ? {
              trip_title: tripTitle.trim() || null,
              // Spots left and the traveler count are counted from the roster
              // against this, in the database — never sent from here.
              trip_capacity: Number.isFinite(parsedCapacity) ? parsedCapacity : null,
              approvals_required: approvalsRequired,
              // Only write a complete date; a half-typed one is not a change.
              trip_start_date: /^\d{4}-\d{2}-\d{2}$/.test(tripStart) ? tripStart : null,
              trip_end_date: /^\d{4}-\d{2}-\d{2}$/.test(tripEnd) ? tripEnd : null,
            }
          : {
              // A traveler's own window, same rule: only a complete date.
              available_from: /^\d{4}-\d{2}-\d{2}$/.test(availableFrom)
                ? availableFrom
                : null,
              available_to: /^\d{4}-\d{2}-\d{2}$/.test(availableTo) ? availableTo : null,
            }),
      });
      setProfile(saved);
      navigation.goBack();
    } catch (error) {
      Alert.alert(
        'Could not save',
        error instanceof Error ? error.message : 'Please try again.',
      );
    } finally {
      setSaving(false);
    }
  };

  return (
    <SafeAreaView className="flex-1 bg-white" edges={['bottom']}>
      <KeyboardAvoidingView
        className="flex-1"
        behavior={Platform.OS === 'ios' ? 'padding' : undefined}
      >
        <ScrollView
          className="flex-1 px-5"
          contentContainerStyle={{ paddingVertical: 20 }}
          keyboardShouldPersistTaps="handled"
        >
          <Pressable
            accessibilityRole="button"
            accessibilityLabel="Change profile photo"
            onPress={changePhoto}
            className="self-center"
          >
            <View className="h-28 w-28 items-center justify-center overflow-hidden rounded-full bg-brand-50">
              {avatarUrl ? (
                <Image
                  accessibilityIgnoresInvertColors
                  source={{ uri: avatarUrl }}
                  className="h-full w-full"
                />
              ) : (
                <Ionicons name="camera-outline" size={30} color={colors.brand} />
              )}
            </View>
            <Text className="mt-2 text-center text-xs font-semibold text-brand-600">
              {uploading ? 'Uploading…' : 'Change photo'}
            </Text>
          </Pressable>

          <Text className="mb-2 mt-6 text-sm font-semibold text-ink-900">More photos</Text>
          <Text className="mb-3 text-xs text-ink-400">
            Up to {MAX_PROFILE_PHOTOS} in total. People swipe on faces and places, not bios.
          </Text>

          <View className="flex-row flex-wrap">
            {photos.map((url) => (
              <View key={url} className="mb-2 mr-2">
                <Image
                  accessibilityIgnoresInvertColors
                  source={{ uri: url }}
                  className="h-20 w-20 rounded-2xl"
                />
                <Pressable
                  accessibilityRole="button"
                  accessibilityLabel="Remove this photo"
                  onPress={() => removePhoto(url)}
                  hitSlop={8}
                  className="absolute -right-1.5 -top-1.5 h-6 w-6 items-center justify-center rounded-full bg-ink-900"
                >
                  <Ionicons name="close" size={13} color="#FFFFFF" />
                </Pressable>
              </View>
            ))}

            {photos.length < MAX_PROFILE_PHOTOS - 1 ? (
              <Pressable
                accessibilityRole="button"
                accessibilityLabel="Add photos"
                onPress={() => void addPhotos()}
                disabled={addingPhotos}
                className="mb-2 h-20 w-20 items-center justify-center rounded-2xl border border-dashed border-ink-200 bg-ink-100"
              >
                {addingPhotos ? (
                  <ActivityIndicator color={colors.brand} />
                ) : (
                  <Ionicons name="add" size={22} color={colors.muted} />
                )}
              </Pressable>
            ) : null}
          </View>

          <Text className="mb-2 mt-6 text-sm font-semibold text-ink-900">Name</Text>
          <TextInput
            value={fullName}
            onChangeText={setFullName}
            maxLength={60}
            className="rounded-2xl border border-ink-200 px-4 py-3.5 text-base text-ink-900"
          />

          {isGroup ? (
            <>
              <Text className="mb-2 mt-4 text-sm font-semibold text-ink-900">Trip name</Text>
              <TextInput
                value={tripTitle}
                onChangeText={setTripTitle}
                maxLength={80}
                className="rounded-2xl border border-ink-200 px-4 py-3.5 text-base text-ink-900"
              />

              <Text className="mb-2 mt-4 text-sm font-semibold text-ink-900">
                How many travelers, including you
              </Text>
              <TextInput
                value={capacity}
                onChangeText={(value) => setCapacity(value.replace(/[^0-9]/g, '').slice(0, 2))}
                keyboardType="number-pad"
                className="rounded-2xl border border-ink-200 px-4 py-3.5 text-base text-ink-900"
              />
              <Text className="mt-1.5 text-xs text-ink-400">
                {profile?.spots_available === null || profile?.spots_available === undefined
                  ? 'Spots left are counted as people join.'
                  : `${pluralize(profile.spots_available, 'spot')} left right now.`}
              </Text>

              {/*
                How many yeses a request needs before somebody is aboard. The
                database clamps this to the people who can actually answer, so
                a bar higher than the roster simply means everyone.
              */}
              <Text className="mb-2 mt-6 text-sm font-semibold text-ink-900">
                Yeses needed to let someone in
              </Text>
              <View className="flex-row">
                {APPROVAL_CHOICES.map((choice) => {
                  const active = approvalsRequired === choice.value;
                  return (
                    <Pressable
                      key={choice.value}
                      accessibilityRole="button"
                      accessibilityState={{ selected: active }}
                      onPress={() => setApprovalsRequired(choice.value)}
                      className={`mr-2 flex-1 items-center rounded-xl border py-3 ${
                        active ? 'border-brand-500 bg-brand-50' : 'border-ink-200'
                      }`}
                    >
                      <Text
                        className={`text-[15px] font-semibold ${
                          active ? 'text-brand-700' : 'text-ink-500'
                        }`}
                      >
                        {choice.label}
                      </Text>
                    </Pressable>
                  );
                })}
              </View>
              <Text className="mt-2 text-xs leading-4 text-ink-500">
                {approvalsRequired >= 50
                  ? 'Everyone aboard has to agree before a traveller joins.'
                  : `${approvalsRequired === 1 ? 'One traveller' : `${approvalsRequired} travellers`} saying yes is enough. A Navigator can settle it alone either way.`}
              </Text>

              <View className="mt-4">
                <DateField label="Start date" value={tripStart} onChange={setTripStart} />
              </View>
              <View className="mt-4">
                <DateField label="End date" value={tripEnd} onChange={setTripEnd} />
              </View>
            </>
          ) : (
            <>
              <Text className="mb-1 mt-6 text-sm font-semibold text-ink-900">
                When are you free?
              </Text>
              <Text className="mb-2 text-xs text-ink-400">
                Optional. Trips running while you are free come first in your
                deck, and organisers see you first too.
              </Text>
              <View className="mt-2">
                <DateField
                  label="From"
                  value={availableFrom}
                  onChange={setAvailableFrom}
                />
              </View>
              <View className="mt-4">
                <DateField label="Until" value={availableTo} onChange={setAvailableTo} />
              </View>
            </>
          )}

          <Text className="mb-2 mt-4 text-sm font-semibold text-ink-900">Bio</Text>
          <TextInput
            value={bio}
            onChangeText={(value) => setBio(value.slice(0, MAX_BIO_LENGTH))}
            multiline
            className="min-h-[110px] rounded-2xl border border-ink-200 px-4 py-3 text-base text-ink-900"
            textAlignVertical="top"
          />

          <Text className="mb-3 mt-6 text-sm font-semibold text-ink-900">Travel styles</Text>
          <View className="flex-row flex-wrap">
            {TRAVEL_STYLES.map((style) => (
              <Pill
                key={style}
                label={style}
                selected={styles.includes(style)}
                onPress={() => toggle(style, styles, setStyles)}
              />
            ))}
          </View>

          <Text className="mb-3 mt-4 text-sm font-semibold text-ink-900">Destinations</Text>
          <View className="flex-row flex-wrap">
            {[
              ...destinations.filter(
                (item) =>
                  !POPULAR_DESTINATIONS.includes(item as (typeof POPULAR_DESTINATIONS)[number]),
              ),
              ...POPULAR_DESTINATIONS,
            ].map((destination) => (
              <Pill
                key={destination}
                label={destination}
                selected={destinations.includes(destination)}
                onPress={() => toggle(destination, destinations, setDestinations)}
              />
            ))}
          </View>

          <Text className="mb-3 mt-4 text-sm font-semibold text-ink-900">Budget range</Text>
          <View className="flex-row flex-wrap">
            {BUDGET_RANGES.map((option) => (
              <Pill
                key={option.value}
                label={option.label}
                selected={budget === option.value}
                onPress={() => setBudget(option.value)}
              />
            ))}
          </View>
        </ScrollView>

        <View className="border-t border-ink-100 px-5 pb-2 pt-4">
          <Button label="Save changes" onPress={() => void save()} loading={saving} />
        </View>
      </KeyboardAvoidingView>
    </SafeAreaView>
  );
}
