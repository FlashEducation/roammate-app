import { useFocusEffect, useNavigation } from '@react-navigation/native';
import type { NativeStackNavigationProp } from '@react-navigation/native-stack';
import React, { useCallback, useState } from 'react';
import { ActivityIndicator, Alert, Pressable, Text, View } from 'react-native';

import { Avatar } from '@/components/ui/Avatar';
import { colors } from '@/constants/theme';
import type { RootStackParamList } from '@/navigation/types';
import { discoverTrips, joinTrip, passTrip } from '@/services/trips';
import type { DiscoverTripRow } from '@/types/database';
import { formatTripDates, pluralize } from '@/utils/format';

type Navigation = NativeStackNavigationProp<RootStackParamList>;

/**
 * Trips organized by travelers, offered for joining (migration 26).
 *
 * Trips that are not profiles cannot be swiped on, so they are not in the
 * Discover deck; they live here, with the same information a trip card
 * carries and a join that runs the same rules a right swipe runs. Legacy
 * group trips are excluded here on purpose: those are joined from the deck,
 * and listing them twice would offer two ways into the same trip.
 *
 * Renders nothing when there is nothing to offer.
 */
export function DiscoverTrips() {
  const navigation = useNavigation<Navigation>();
  const [trips, setTrips] = useState<DiscoverTripRow[]>([]);
  const [busyId, setBusyId] = useState<string | null>(null);

  const load = useCallback(async () => {
    try {
      const rows = await discoverTrips({ limit: 20 });
      setTrips(rows.filter((row) => !row.is_legacy));
    } catch {
      setTrips([]);
    }
  }, []);

  useFocusEffect(
    useCallback(() => {
      void load();
    }, [load]),
  );

  if (trips.length === 0) return null;

  const join = async (trip: DiscoverTripRow) => {
    const title = trip.title ?? 'this trip';
    setBusyId(trip.trip_id);
    try {
      const result = await joinTrip(trip.trip_id);
      if (result.status === 'JOINED') {
        navigation.navigate('Trip', { groupId: trip.trip_id, title });
      } else if (result.status === 'PENDING_VOTE') {
        Alert.alert(
          'Request sent',
          trip.vet_new_joiners
            ? `Everyone already on ${title} has to agree. It will show up in your trips when they do.`
            : `You will match when ${title} likes you back. It will show up in your trips then.`,
        );
        setTrips((prev) => prev.filter((row) => row.trip_id !== trip.trip_id));
      } else if (result.status === 'ALREADY_MEMBER') {
        navigation.navigate('Trip', { groupId: trip.trip_id, title });
      } else {
        Alert.alert('You could not join this trip', 'The trip could not take you right now.');
        setTrips((prev) => prev.filter((row) => row.trip_id !== trip.trip_id));
      }
    } catch (error) {
      Alert.alert(
        'Could not join',
        error instanceof Error ? error.message : 'Please try again.',
      );
    } finally {
      setBusyId(null);
    }
  };

  const pass = async (trip: DiscoverTripRow) => {
    setTrips((prev) => prev.filter((row) => row.trip_id !== trip.trip_id));
    try {
      await passTrip(trip.trip_id);
    } catch {
      void load();
    }
  };

  return (
    <View className="mb-4 px-5">
      <Text className="mb-2 text-xs font-bold uppercase tracking-wider text-ink-400">
        Trips you could join
      </Text>

      {trips.map((trip) => {
        const title = trip.title ?? 'Group trip';
        const busy = busyId === trip.trip_id;
        const dates = formatTripDates(trip.start_date, trip.end_date);

        return (
          <View key={trip.trip_id} className="mb-2 rounded-card bg-white px-4 py-3">
            <View className="flex-row items-center">
              <Avatar uri={trip.avatar_url} name={title} size={44} />
              <View className="ml-3 flex-1">
                <Text className="text-sm font-semibold text-ink-900" numberOfLines={1}>
                  {title}
                </Text>
                <Text className="mt-0.5 text-xs text-ink-500" numberOfLines={2}>
                  {trip.organizer_name ? `Organized by ${trip.organizer_name}` : 'A trip'}
                  {trip.group_size ? ` · ${pluralize(trip.group_size, 'traveler')}` : ''}
                  {trip.spots_available != null
                    ? ` · ${pluralize(trip.spots_available, 'spot')} left`
                    : ''}
                  {dates ? ` · ${dates}` : ''}
                </Text>
                {trip.destinations.length ? (
                  <Text className="mt-0.5 text-xs text-ink-500" numberOfLines={1}>
                    {trip.destinations.join(', ')}
                  </Text>
                ) : null}
              </View>
            </View>

            <View className="mt-3 flex-row">
              <Pressable
                accessibilityRole="button"
                accessibilityLabel={`Ask to join ${title}`}
                disabled={busy}
                onPress={() => void join(trip)}
                className="flex-1 rounded-full bg-brand-400 py-2.5"
              >
                {busy ? (
                  <ActivityIndicator color={colors.ink} size="small" />
                ) : (
                  <Text className="text-center text-sm font-bold text-ink-900">
                    Ask to join
                  </Text>
                )}
              </Pressable>
              <Pressable
                accessibilityRole="button"
                accessibilityLabel={`Pass on ${title}`}
                disabled={busy}
                onPress={() => void pass(trip)}
                className="ml-2 rounded-full border border-ink-200 px-4 py-2.5"
              >
                <Text className="text-sm font-semibold text-ink-700">Pass</Text>
              </Pressable>
            </View>
          </View>
        );
      })}
    </View>
  );
}
