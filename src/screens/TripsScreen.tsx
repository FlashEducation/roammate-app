import { Ionicons } from '@expo/vector-icons';
import { useFocusEffect, useNavigation } from '@react-navigation/native';
import type { NativeStackNavigationProp } from '@react-navigation/native-stack';
import React, { useCallback, useState } from 'react';
import { ActivityIndicator, FlatList, Pressable, Text, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { PendingJoinRequests } from '@/components/trip/PendingJoinRequests';
import { PendingVotesBanner } from '@/components/trip/PendingVotesBanner';
import { VoteRuleExplainer } from '@/components/trip/VoteRuleExplainer';
import { Avatar } from '@/components/ui/Avatar';
import { EmptyState } from '@/components/ui/EmptyState';
import { colors } from '@/constants/theme';
import type { RootStackParamList } from '@/navigation/types';
import { listMyTrips } from '@/services/trips';
import type { MyTripRow } from '@/types/database';
import { formatRelativeTime, formatTripDates, pluralize } from '@/utils/format';

type Navigation = NativeStackNavigationProp<RootStackParamList>;

/**
 * The trips this traveler has joined.
 *
 * Previously this tab was the matches list filtered to groups, which showed a
 * 1:1 thread with each organizer. A joined trip is now a place with a roster
 * and one shared thread, so this lists those.
 */
export function TripsScreen() {
  const navigation = useNavigation<Navigation>();
  const [trips, setTrips] = useState<MyTripRow[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    try {
      setTrips(await listMyTrips());
      setError(null);
    } catch (loadError) {
      setError(loadError instanceof Error ? loadError.message : 'Could not load your trips.');
    } finally {
      setLoading(false);
    }
  }, []);

  // Joining happens on another tab, so refresh whenever this one comes forward.
  useFocusEffect(
    useCallback(() => {
      void load();
    }, [load]),
  );

  if (loading) {
    return (
      <SafeAreaView className="flex-1 items-center justify-center bg-white" edges={['top']}>
        <ActivityIndicator color={colors.brand} size="large" />
      </SafeAreaView>
    );
  }

  return (
    <SafeAreaView className="flex-1 bg-white" edges={['top']}>
      <View className="flex-row items-start px-5 pb-2 pt-2">
        <View className="flex-1 pr-3">
          <Text className="text-3xl font-extrabold text-ink-900">Your trips</Text>
          <Text className="mt-1 text-sm text-ink-500">
            {trips.some((t) => t.is_organizer)
              ? 'Trips you run, and trips you have joined'
              : 'Trips you have joined'}
          </Text>
        </View>

        {/* A trip belongs to you rather than being an account, so starting one
            is an ordinary action here, and you can start more than one. */}
        <Pressable
          accessibilityRole="button"
          accessibilityLabel="Start a trip"
          onPress={() => navigation.navigate('CreateTrip')}
          hitSlop={8}
          className="mt-1 flex-row items-center rounded-full bg-brand-500 px-4 py-2"
        >
          <Ionicons name="add" size={17} color="#fff" />
          <Text className="ml-1 text-sm font-semibold text-white">Start</Text>
        </Pressable>
      </View>

      {/* A vote your trip is waiting on outranks the list itself. */}
      <View className="px-5">
        <PendingVotesBanner />
        <PendingJoinRequests />
        {trips.length > 0 ? <VoteRuleExplainer dismissible /> : null}
      </View>

      {error ? (
        <EmptyState
          icon="cloud-offline-outline"
          title="Could not load your trips"
          description={error}
          actionLabel="Try again"
          onAction={() => void load()}
        />
      ) : trips.length === 0 ? (
        <EmptyState
          icon="map-outline"
          title="No trips joined yet"
          description="Ask to join one in Discover, or start your own and invite the people you are travelling with."
          actionLabel="Start a trip"
          onAction={() => navigation.navigate('CreateTrip')}
        />
      ) : (
        <FlatList
          data={trips}
          keyExtractor={(item) => item.group_id}
          contentContainerStyle={{ paddingBottom: 24 }}
          renderItem={({ item }) => {
            const title = item.trip_title ?? 'Group trip';
            // A trip you run and a trip you joined are both "yours", but only
            // one of them is a thing you can leave.
            const role = item.is_organizer ? 'You organize this' : null;
            const dates = formatTripDates(item.trip_start_date, item.trip_end_date);

            return (
              <Pressable
                accessibilityRole="button"
                onPress={() => navigation.navigate('Trip', { groupId: item.group_id, title })}
                className="flex-row items-center px-5 py-3"
              >
                <Avatar uri={item.avatar_url} name={title} size={56} />

                <View className="ml-3 flex-1">
                  <View className="flex-row items-center">
                    <Text className="flex-1 text-base font-bold text-ink-900" numberOfLines={1}>
                      {title}
                    </Text>
                    <Text className="ml-2 text-xs text-ink-400">
                      {formatRelativeTime(item.last_message_at ?? item.joined_at)}
                    </Text>
                  </View>

                  <View className="mt-0.5 flex-row items-center">
                    <Ionicons name="people" size={13} color={colors.brand} />
                    <Text className="ml-1 flex-1 text-xs text-ink-500" numberOfLines={1}>
                      {role ? `${role} · ` : ''}
                      {pluralize(item.member_count, 'traveler')}
                      {dates ? ` · ${dates}` : ''}
                    </Text>
                  </View>

                  <Text className="mt-0.5 text-sm text-ink-500" numberOfLines={1}>
                    {item.last_message ?? 'No messages yet — say hello to the group.'}
                  </Text>
                </View>
              </Pressable>
            );
          }}
        />
      )}
    </SafeAreaView>
  );
}
