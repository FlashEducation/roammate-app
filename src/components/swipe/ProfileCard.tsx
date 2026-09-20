import { Ionicons } from '@expo/vector-icons';
import { LinearGradient } from 'expo-linear-gradient';
import React from 'react';
import { Image, Pressable, Text, View } from 'react-native';

import { AvatarStack } from '@/components/ui/Avatar';
import { Pill } from '@/components/ui/Pill';
import { VerifiedBadge } from '@/components/ui/VerifiedBadge';
import { colors } from '@/constants/theme';
import type { ProfileRow } from '@/types/database';
import { formatTripDates, pluralize } from '@/utils/format';

interface ProfileCardProps {
  profile: ProfileRow;
  /** Opens the roster. Absent on the cards stacked behind the top one. */
  onViewRoster?: (profile: ProfileRow) => void;
  /** Stamps and gestures are layered on top by the deck. */
  children?: React.ReactNode;
}

function MetaRow({
  icon,
  children,
}: {
  icon: keyof typeof Ionicons.glyphMap;
  children: React.ReactNode;
}) {
  return (
    <View className="mt-1.5 flex-row items-center">
      <Ionicons name={icon} size={15} color={colors.muted} />
      <Text className="ml-2 flex-1 text-sm text-ink-500" numberOfLines={1}>
        {children}
      </Text>
    </View>
  );
}

export function ProfileCard({ profile, onViewRoster, children }: ProfileCardProps) {
  const isGroup = profile.profile_type === 'GROUP';
  const title = isGroup
    ? (profile.trip_title ?? profile.full_name ?? 'Group trip')
    : (profile.full_name ?? 'Traveller');
  const tripDates = formatTripDates(profile.trip_start_date, profile.trip_end_date);
  const destinations = profile.destinations.filter(Boolean);
  const tags = profile.travel_styles.slice(0, 5);

  const memberAvatars = profile.member_avatars.slice(0, 4);
  const memberOverflow = Math.max(
    (profile.group_size ?? profile.member_avatars.length) - memberAvatars.length,
    0,
  );

  return (
    <View className="flex-1 overflow-hidden rounded-card bg-white shadow-lg shadow-ink-900/20">
      <View className="relative flex-[1.35]">
        {profile.avatar_url ? (
          <Image
            accessibilityIgnoresInvertColors
            source={{ uri: profile.avatar_url }}
            className="h-full w-full"
            resizeMode="cover"
          />
        ) : (
          <LinearGradient colors={['#22D3EE', '#0891B2']} className="h-full w-full" />
        )}

        <LinearGradient
          colors={['rgba(11,18,32,0.55)', 'transparent', 'rgba(11,18,32,0.25)']}
          className="absolute inset-0"
        />

        {/* Type + availability badges */}
        <View className="absolute left-4 right-4 top-4 flex-row items-center justify-between">
          <View className="flex-row items-center">
            <View className="flex-row items-center rounded-full bg-ink-900/70 px-3 py-1.5">
              <Ionicons name={isGroup ? 'people' : 'person'} size={14} color="#FFFFFF" />
              <Text className="ml-1.5 text-xs font-semibold text-white">
                {isGroup ? 'Group Trip' : 'Solo Traveller'}
              </Text>
            </View>

            {profile.phone_verified ? (
              <View className="ml-2">
                <VerifiedBadge verified size="sm" tone="dark" />
              </View>
            ) : null}
          </View>

          {isGroup && profile.spots_available !== null ? (
            <View className="rounded-full bg-white/95 px-3 py-1.5">
              <Text className="text-xs font-semibold text-ink-900">
                {profile.spots_available === 0
                  ? 'Trip full'
                  : `${pluralize(profile.spots_available, 'spot')} left`}
              </Text>
            </View>
          ) : !isGroup && profile.age ? (
            <View className="rounded-full bg-white/95 px-3 py-1.5">
              <Text className="text-xs font-semibold text-ink-900">{profile.age}</Text>
            </View>
          ) : null}
        </View>

        {children}
      </View>

      <View className="flex-1 px-5 pb-4 pt-4">
        <Text className="text-2xl font-extrabold text-ink-900" numberOfLines={1}>
          {title}
        </Text>

        {destinations.length ? (
          <MetaRow icon="location-outline">{destinations.join(', ')}</MetaRow>
        ) : null}
        {tripDates ? <MetaRow icon="calendar-outline">{tripDates}</MetaRow> : null}
        {!isGroup && profile.budget_range ? (
          <MetaRow icon="wallet-outline">{profile.budget_range} budget</MetaRow>
        ) : null}

        {/* The trip's people, and the way in to their profiles. Deciding to
            join a trip is deciding to travel with these particular people, so
            the stack is a control rather than decoration. */}
        {isGroup ? (
          <Pressable
            accessibilityRole="button"
            accessibilityLabel={`See who is going on ${title}`}
            onPress={() => onViewRoster?.(profile)}
            disabled={!onViewRoster}
            hitSlop={6}
            className="mt-3 flex-row items-center self-start rounded-full bg-ink-100 py-1 pl-1 pr-3"
          >
            <AvatarStack uris={memberAvatars} extraCount={memberOverflow} size={26} />
            <Text className="ml-2 text-xs font-semibold text-ink-700">See who's going</Text>
            <Ionicons
              name="chevron-forward"
              size={13}
              color={colors.muted}
              style={{ marginLeft: 2 }}
            />
          </Pressable>
        ) : null}

        {profile.bio ? (
          <Text className="mt-3 text-sm leading-5 text-ink-500" numberOfLines={2}>
            {profile.bio}
          </Text>
        ) : null}

        {tags.length ? (
          <View className="mt-3 flex-row flex-wrap">
            {tags.map((tag) => (
              <Pill key={tag} label={tag} size="sm" />
            ))}
          </View>
        ) : null}
      </View>
    </View>
  );
}
