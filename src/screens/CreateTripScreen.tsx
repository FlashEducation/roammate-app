import { Ionicons } from '@expo/vector-icons';
import { useNavigation, useRoute } from '@react-navigation/native';
import type { NativeStackNavigationProp, NativeStackScreenProps } from '@react-navigation/native-stack';
import React, { useEffect, useState } from 'react';
import {
  ActivityIndicator,
  Alert,
  Pressable,
  ScrollView,
  Switch,
  Text,
  TextInput,
  View,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { Button } from '@/components/ui/Button';
import { DateField } from '@/components/ui/DateField';
import { colors } from '@/constants/theme';
import { BUDGET_RANGES, POPULAR_DESTINATIONS, TRAVEL_STYLES } from '@/constants/travel';
import { useAuth } from '@/context/AuthContext';
import type { RootStackParamList } from '@/navigation/types';
import { createTrip, getTripDetail, updateTrip, type TripFormValues } from '@/services/trips';

type Props = NativeStackScreenProps<RootStackParamList, 'CreateTrip'>;
type Navigation = NativeStackNavigationProp<RootStackParamList>;

function FieldLabel({ children }: { children: string }) {
  return <Text className="mb-2 text-sm font-semibold text-ink-900">{children}</Text>;
}

function Chips({
  options,
  selected,
  onToggle,
}: {
  options: readonly string[];
  selected: string[];
  onToggle: (value: string) => void;
}) {
  return (
    <View className="flex-row flex-wrap">
      {options.map((option) => {
        const active = selected.includes(option);
        return (
          <Pressable
            key={option}
            accessibilityRole="checkbox"
            accessibilityState={{ checked: active }}
            onPress={() => onToggle(option)}
            className={`mb-2 mr-2 rounded-full border px-3.5 py-2 ${
              active ? 'border-brand-400 bg-brand-50' : 'border-ink-200 bg-white'
            }`}
          >
            <Text className={`text-sm ${active ? 'font-semibold text-ink-900' : 'text-ink-500'}`}>
              {option}
            </Text>
          </Pressable>
        );
      })}
    </View>
  );
}

/**
 * Organize a trip, from anywhere.
 *
 * Until migration 26 the only way to run a trip was to be one: a GROUP
 * profile made in onboarding. This is the same trip, created by any traveler
 * from the Trips tab, as many times as they like, without touching their own
 * profile. With a tripId param it edits that trip instead.
 */
export function CreateTripScreen() {
  const navigation = useNavigation<Navigation>();
  const { params } = useRoute<Props['route']>();
  const { profile } = useAuth();
  const editingId = params?.tripId ?? null;

  const [loading, setLoading] = useState(Boolean(editingId));
  const [saving, setSaving] = useState(false);
  const [title, setTitle] = useState('');
  const [destinations, setDestinations] = useState<string[]>([]);
  const [customDestination, setCustomDestination] = useState('');
  const [styles, setStyles] = useState<string[]>([]);
  const [budget, setBudget] = useState<string | null>(null);
  const [startDate, setStartDate] = useState('');
  const [endDate, setEndDate] = useState('');
  const [capacity, setCapacity] = useState('');
  const [vetNewJoiners, setVetNewJoiners] = useState(false);

  useEffect(() => {
    if (!editingId) return;
    let active = true;

    void (async () => {
      try {
        const trip = await getTripDetail(editingId);
        if (!active || !trip) return;
        setTitle(trip.title ?? '');
        setDestinations(trip.destinations ?? []);
        setStyles(trip.travel_styles ?? []);
        setBudget(trip.budget_range);
        setStartDate(trip.start_date ?? '');
        setEndDate(trip.end_date ?? '');
        setCapacity(trip.capacity ? String(trip.capacity) : '');
        setVetNewJoiners(trip.vet_new_joiners);
      } catch {
        if (active) Alert.alert('Could not load the trip', 'Please try again.');
      } finally {
        if (active) setLoading(false);
      }
    })();

    return () => {
      active = false;
    };
  }, [editingId]);

  const toggle = (list: string[], value: string, set: (next: string[]) => void) =>
    set(list.includes(value) ? list.filter((item) => item !== value) : [...list, value]);

  const addCustomDestination = () => {
    const value = customDestination.trim();
    if (!value) return;
    if (!destinations.includes(value)) setDestinations([...destinations, value]);
    setCustomDestination('');
  };

  const save = async () => {
    const name = title.trim();
    if (!name) {
      Alert.alert('Give your trip a name', 'Travelers find trips by their name first.');
      return;
    }

    const capacityNumber = Number.parseInt(capacity, 10);
    const values: TripFormValues = {
      title: name,
      destinations,
      travelStyles: styles,
      budgetRange: budget,
      startDate: startDate || null,
      endDate: endDate || null,
      capacity: Number.isFinite(capacityNumber) ? capacityNumber : null,
      vetNewJoiners,
      avatarUrl: profile?.avatar_url ?? null,
    };

    setSaving(true);
    try {
      if (editingId) {
        await updateTrip(editingId, values);
        navigation.goBack();
      } else {
        const tripId = await createTrip(values);
        navigation.replace('Trip', { groupId: tripId, title: name });
      }
    } catch (saveError) {
      Alert.alert(
        'Could not save the trip',
        saveError instanceof Error ? saveError.message : 'Please try again.',
      );
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return (
      <SafeAreaView className="flex-1 items-center justify-center bg-white" edges={['top']}>
        <ActivityIndicator color={colors.brand} size="large" />
      </SafeAreaView>
    );
  }

  return (
    <SafeAreaView className="flex-1 bg-white" edges={['top', 'bottom']}>
      <View className="flex-row items-center px-5 pb-2 pt-2">
        <Pressable
          accessibilityRole="button"
          accessibilityLabel="Back"
          onPress={() => navigation.goBack()}
          className="pr-3"
        >
          <Ionicons name="chevron-back" size={26} color={colors.ink} />
        </Pressable>
        <View className="flex-1">
          <Text className="text-2xl font-extrabold text-ink-900">
            {editingId ? 'Edit trip' : 'Organize a trip'}
          </Text>
          <Text className="mt-0.5 text-sm text-ink-500">
            You can run more than one, and keep traveling solo alongside.
          </Text>
        </View>
      </View>

      <ScrollView contentContainerStyle={{ paddingHorizontal: 20, paddingBottom: 24 }}>
        <View className="mt-3">
          <FieldLabel>Trip name</FieldLabel>
          <TextInput
            value={title}
            onChangeText={setTitle}
            placeholder="Greek Islands Adventure"
            placeholderTextColor={colors.mutedLight}
            className="rounded-2xl border border-ink-200 px-4 py-3.5 text-base text-ink-900"
          />
        </View>

        <View className="mt-5">
          <FieldLabel>Where to</FieldLabel>
          <Chips
            options={POPULAR_DESTINATIONS}
            selected={destinations}
            onToggle={(value) => toggle(destinations, value, setDestinations)}
          />
          <View className="flex-row items-center">
            <TextInput
              value={customDestination}
              onChangeText={setCustomDestination}
              placeholder="Somewhere else"
              placeholderTextColor={colors.mutedLight}
              onSubmitEditing={addCustomDestination}
              className="flex-1 rounded-2xl border border-ink-200 px-4 py-3 text-base text-ink-900"
            />
            <Pressable
              accessibilityRole="button"
              accessibilityLabel="Add destination"
              onPress={addCustomDestination}
              className="ml-2 rounded-full bg-brand-400 px-4 py-3"
            >
              <Text className="text-sm font-bold text-ink-900">Add</Text>
            </Pressable>
          </View>
        </View>

        <View className="mt-5">
          <FieldLabel>Travel styles</FieldLabel>
          <Chips
            options={TRAVEL_STYLES}
            selected={styles}
            onToggle={(value) => toggle(styles, value, setStyles)}
          />
        </View>

        <View className="mt-5">
          <FieldLabel>Budget</FieldLabel>
          <View className="flex-row flex-wrap">
            {BUDGET_RANGES.map((range) => {
              const active = budget === range.value;
              return (
                <Pressable
                  key={range.value}
                  accessibilityRole="radio"
                  accessibilityState={{ selected: active }}
                  onPress={() => setBudget(active ? null : range.value)}
                  className={`mb-2 mr-2 rounded-full border px-3.5 py-2 ${
                    active ? 'border-brand-400 bg-brand-50' : 'border-ink-200 bg-white'
                  }`}
                >
                  <Text
                    className={`text-sm ${active ? 'font-semibold text-ink-900' : 'text-ink-500'}`}
                  >
                    {range.label}
                  </Text>
                </Pressable>
              );
            })}
          </View>
        </View>

        <View className="mt-3 flex-row">
          <View className="mr-3 flex-1">
            <DateField label="Starts" value={startDate} onChange={setStartDate} />
          </View>
          <View className="flex-1">
            <DateField label="Ends" value={endDate} onChange={setEndDate} />
          </View>
        </View>

        <View className="mt-5">
          <FieldLabel>How many travelers, including you</FieldLabel>
          <TextInput
            value={capacity}
            onChangeText={(value) => setCapacity(value.replace(/[^0-9]/g, '').slice(0, 2))}
            placeholder="6"
            placeholderTextColor={colors.mutedLight}
            keyboardType="number-pad"
            className="rounded-2xl border border-ink-200 px-4 py-3.5 text-base text-ink-900"
          />
          <Text className="mt-1.5 text-xs text-ink-500">
            Leave it empty for no fixed size. You can change it later; it never drops below
            how many travelers are already on the trip.
          </Text>
        </View>

        <View className="mt-5 flex-row items-center rounded-3xl bg-ink-100 p-4">
          <View className="flex-1 pr-3">
            <Text className="text-sm font-bold text-ink-900">Approve new travelers</Text>
            <Text className="mt-0.5 text-xs leading-4 text-ink-500">
              When this is on, everyone already on the trip votes before a new traveler
              joins. When it is off, only you need to like them back.
            </Text>
          </View>
          <Switch
            value={vetNewJoiners}
            onValueChange={setVetNewJoiners}
            trackColor={{ true: colors.brand }}
          />
        </View>

        <View className="mt-6">
          <Button
            label={editingId ? 'Save changes' : 'Create trip'}
            icon="compass"
            loading={saving}
            onPress={() => void save()}
          />
        </View>
      </ScrollView>
    </SafeAreaView>
  );
}
