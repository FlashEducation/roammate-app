import { Ionicons } from '@expo/vector-icons';
import React from 'react';
import { Pressable, ScrollView, Text, View } from 'react-native';

import { PendingVotesBanner } from '@/components/trip/PendingVotesBanner';
import { AvatarStack } from '@/components/ui/Avatar';
import { Pill } from '@/components/ui/Pill';
import { colors } from '@/constants/theme';
import type { ProfileRow } from '@/types/database';
import { formatTripDates, pluralize } from '@/utils/format';

/**
 * What a trip organizer sees where a solo traveler sees the deck.
 *
 * Groups never swipe — the database raises on the attempt — but Discover was
 * rendering the deck for everybody, so an organizer got a stack of cards, an X
 * and a heart that could not work. Every tap came back "That swipe did not
 * save. Check your connection and try again.", blaming the network for a
 * permanent rule, forever.
 *
 * The organizer's side of this app is not finding people; it is watching
 * people arrive. So that is what this shows.
 */
export function OrganizerHome({
  profile,
  onViewRoster,
  onEditTrip,
  onOpenMessages,
}: {
  profile: ProfileRow;
  onViewRoster: () => void;
  onEditTrip: () => void;
  onOpenMessages: () => void;
}) {
  const title = profile.trip_title ?? profile.full_name ?? 'Your trip';
  const dates = formatTripDates(profile.trip_start_date, profile.trip_end_date);
  // Everyone on the trip, organizer included. This used to subtract the
  // organizer and call the rest "travelers joined", which read as a group of
  // nobody on a trip that plainly had someone on it — and the two tiles then
  // failed to add up to the trip's capacity, because the missing person was
  // the one reading the screen.
  const aboard = profile.group_size ?? 1;
  const joined = Math.max(aboard - 1, 0);
  const spots = profile.spots_available;
  const full = spots === 0;
  const avatars = profile.member_avatars.slice(0, 5);

  return (
    <ScrollView
      contentContainerStyle={{ paddingBottom: 32 }}
      showsVerticalScrollIndicator={false}
    >
      <PendingVotesBanner />

      <View className="rounded-card bg-white p-5 shadow-sm shadow-ink-900/10">
        <Text className="text-xs font-bold uppercase tracking-wider text-brand-700">
          Your trip
        </Text>
        <Text className="mt-1.5 text-2xl font-extrabold text-ink-900">{title}</Text>

        {profile.destinations.length ? (
          <View className="mt-2 flex-row items-center">
            <Ionicons name="location-outline" size={15} color={colors.muted} />
            <Text className="ml-2 flex-1 text-sm text-ink-500" numberOfLines={1}>
              {profile.destinations.join(' · ')}
            </Text>
          </View>
        ) : null}
        {dates ? (
          <View className="mt-1.5 flex-row items-center">
            <Ionicons name="calendar-outline" size={15} color={colors.muted} />
            <Text className="ml-2 text-sm text-ink-500">{dates}</Text>
          </View>
        ) : null}

        {/* The two numbers an organizer actually checks. */}
        <View className="mt-5 flex-row">
          <View className="flex-1 rounded-2xl bg-brand-50 px-4 py-3">
            <Text className="text-2xl font-extrabold text-brand-700">{aboard}</Text>
            <Text className="mt-0.5 text-xs font-semibold text-ink-500">
              {aboard === 1 ? 'traveler aboard' : 'travelers aboard'}
            </Text>
          </View>
          <View className="ml-3 flex-1 rounded-2xl bg-ink-100 px-4 py-3">
            <Text className="text-2xl font-extrabold text-ink-900">
              {spots === null ? '—' : spots}
            </Text>
            <Text className="mt-0.5 text-xs font-semibold text-ink-500">
              {full ? 'trip is full' : 'spots left'}
            </Text>
          </View>
        </View>

        {joined > 0 ? (
          <Pressable
            accessibilityRole="button"
            accessibilityLabel={`See the ${pluralize(aboard, 'traveler')} on this trip`}
            onPress={onViewRoster}
            className="mt-4 flex-row items-center self-start rounded-full bg-ink-100 py-1 pl-1 pr-3"
          >
            <AvatarStack
              uris={avatars}
              extraCount={Math.max(joined - avatars.length, 0)}
              size={26}
            />
            <Text className="ml-2 text-xs font-semibold text-ink-700">Who's going</Text>
            <Ionicons
              name="chevron-forward"
              size={13}
              color={colors.muted}
              style={{ marginLeft: 2 }}
            />
          </Pressable>
        ) : null}

        {profile.travel_styles.length ? (
          <View className="mt-4 flex-row flex-wrap">
            {profile.travel_styles.slice(0, 5).map((style) => (
              <Pill key={style} label={style} size="sm" />
            ))}
          </View>
        ) : null}
      </View>

      {/*
        Says plainly why there is no deck here, so its absence reads as the
        design rather than something that failed to load.
      */}
      <View className="mt-4 flex-row rounded-card bg-white p-5 shadow-sm shadow-ink-900/10">
        <Ionicons name="information-circle-outline" size={20} color={colors.brand} />
        <View className="ml-3 flex-1">
          <Text className="text-sm font-semibold text-ink-900">
            Nobody joins without a vote
          </Text>
          <Text className="mt-1 text-sm leading-5 text-ink-500">
            {full
              ? 'Your trip is full, so it has stopped appearing in the deck. Free a spot and it comes straight back.'
              : 'Solo travelers swipe on your trip and ask to join, and you can propose travelers yourself from Find travelers. Either way the crew votes before anyone comes aboard.'}
          </Text>
        </View>
      </View>

      <View className="mt-4 overflow-hidden rounded-card bg-white shadow-sm shadow-ink-900/10">
        <Pressable
          accessibilityRole="button"
          onPress={onOpenMessages}
          className="flex-row items-center border-b border-ink-100 px-5 py-4"
        >
          <Ionicons name="chatbubbles-outline" size={20} color={colors.muted} />
          <Text className="ml-4 flex-1 text-base text-ink-900">Message your travelers</Text>
          <Ionicons name="chevron-forward" size={18} color={colors.mutedLight} />
        </Pressable>
        <Pressable
          accessibilityRole="button"
          onPress={onEditTrip}
          className="flex-row items-center px-5 py-4"
        >
          <Ionicons name="create-outline" size={20} color={colors.muted} />
          <Text className="ml-4 flex-1 text-base text-ink-900">
            Edit trip, dates and spots
          </Text>
          <Ionicons name="chevron-forward" size={18} color={colors.mutedLight} />
        </Pressable>
      </View>
    </ScrollView>
  );
}
