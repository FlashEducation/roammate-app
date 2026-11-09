import { Ionicons } from '@expo/vector-icons';
import { LinearGradient } from 'expo-linear-gradient';
import React, { useMemo, useState } from 'react';
import { Image, Pressable, StyleSheet, Text, View } from 'react-native';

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
  /**
   * The card's images: the primary one first, then the gallery.
   *
   * Tapping the right half advances, the left half goes back — the gesture
   * people already know from every other card deck, and it stays clear of the
   * horizontal swipe because a tap is not a drag.
   */
  const gallery = useMemo(
    () => [profile.avatar_url, ...(profile.photos ?? [])].filter(Boolean) as string[],
    [profile.avatar_url, profile.photos],
  );
  const [index, setIndex] = useState(0);
  const photo = gallery[Math.min(index, Math.max(gallery.length - 1, 0))] ?? null;
  const isGroup = profile.profile_type === 'GROUP';
  const title = isGroup
    ? (profile.trip_title ?? profile.full_name ?? 'Group trip')
    : (profile.full_name ?? 'Traveler');
  const tripDates = formatTripDates(profile.trip_start_date, profile.trip_end_date);
  const destinations = profile.destinations.filter(Boolean);
  const tags = profile.travel_styles.slice(0, 5);

  /*
    The stack is the travelers who have joined; `group_size` counts them plus
    the organizer, so the overflow is whoever the row could not fit. With an
    empty roster that arithmetic yields a lone "+1" chip standing for the
    organizer, which reads as a hidden person rather than an empty trip — so
    an empty roster says so in words instead.
  */
  const memberAvatars = profile.member_avatars.slice(0, 4);
  const memberOverflow = Math.max(
    (profile.group_size ?? profile.member_avatars.length) - memberAvatars.length,
    0,
  );
  const rosterIsEmpty = profile.member_avatars.length === 0;
  /**
   * How many of the people already aboard have to say yes. The database
   * takes least(approvals_required, eligible voters) when it counts, so a
   * threshold of 3 on a trip of 2 is really 2 — mirror that here rather
   * than promising a card a bar the trip cannot reach.
   */
  const crewSize = profile.group_size ?? profile.member_avatars.length;
  const votesNeeded = Math.min(profile.approvals_required ?? 1, crewSize);

  return (
    <View className="flex-1 overflow-hidden rounded-card bg-white shadow-lg shadow-ink-900/20">
      {/* The gradient sits behind the photo rather than only replacing a
          missing one. Remote covers take a second or two, and an <Image/>
          with nothing behind it renders as a white rectangle — so every
          swipe flashed a blank card before the picture arrived. */}
      <View className="relative flex-[1.35]">
        <LinearGradient
          colors={['#22D3EE', '#0891B2']}
          className="absolute h-full w-full"
        />
        {photo ? (
          <Image
            accessibilityIgnoresInvertColors
            source={{ uri: photo }}
            className="h-full w-full"
            resizeMode="cover"
          />
        ) : (
          <LinearGradient colors={['#22D3EE', '#0891B2']} className="h-full w-full" />
        )}

        {/* The scrim comes first so it is underneath the paging halves.
            Ordering rather than pointerEvents: this is a third-party view, and
            a decoration that happens to be drawn last had been swallowing
            every tap meant for the photo gallery — you could not reach a
            traveler's second photo at all. */}
        <LinearGradient
          pointerEvents="none"
          colors={['rgba(11,18,32,0.55)', 'transparent', 'rgba(11,18,32,0.25)']}
          className="absolute inset-0"
        />

        {/* Tap targets for paging, and the bars that say how many there are. */}
        {gallery.length > 1 ? (
          <>
            <View
              style={[StyleSheet.absoluteFill, { flexDirection: 'row' }]}
              // A registered absolute fill rather than utility classes: these
              // two halves are the whole gallery control, and if they lay out
              // with no height there is nothing to tap and nothing to see.
            >
              <Pressable
                accessibilityRole="button"
                accessibilityLabel="Previous photo"
                onPress={() => setIndex((i) => Math.max(i - 1, 0))}
                className="flex-1"
              />
              <Pressable
                accessibilityRole="button"
                accessibilityLabel="Next photo"
                onPress={() => setIndex((i) => Math.min(i + 1, gallery.length - 1))}
                className="flex-1"
              />
            </View>

            {/* White on white is nothing on a bright photo, and these are the
                only sign that there is more than one. The unfilled segments
                carry a dark wash so the row reads on any image. */}
            <View pointerEvents="none" className="absolute left-4 right-4 top-2 flex-row">
              {gallery.map((url, i) => (
                <View
                  key={`${url}-${i}`}
                  className={`mr-1 h-1 flex-1 overflow-hidden rounded-full ${
                    i === index ? 'bg-white' : 'bg-ink-900/45'
                  }`}
                  style={
                    i === index
                      ? {
                          shadowColor: '#0B1220',
                          shadowOpacity: 0.5,
                          shadowRadius: 2,
                          shadowOffset: { width: 0, height: 1 },
                        }
                      : undefined
                  }
                />
              ))}
            </View>
          </>
        ) : null}

        {/* Type + availability badges */}
        <View
          pointerEvents="none"
          className={`absolute left-4 right-4 flex-row items-center justify-between ${
            gallery.length > 1 ? 'top-6' : 'top-4'
          }`}
        >
          <View className="flex-row items-center">
            <View className="flex-row items-center rounded-full bg-ink-900/70 px-3 py-1.5">
              <Ionicons name={isGroup ? 'people' : 'person'} size={14} color="#FFFFFF" />
              <Text className="ml-1.5 text-xs font-semibold text-white">
                {isGroup ? 'Group Trip' : 'Solo Traveler'}
              </Text>
            </View>

            {profile.id_verified_at ? (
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
            accessibilityLabel={
              rosterIsEmpty
                ? `Nobody has joined ${title} yet. See the trip organizer.`
                : `See who is going on ${title}`
            }
            onPress={() => onViewRoster?.(profile)}
            disabled={!onViewRoster}
            hitSlop={6}
            className="mt-3 flex-row items-center self-start rounded-full bg-ink-100 py-1 pl-1 pr-3"
          >
            {rosterIsEmpty ? (
              <View className="ml-2 h-[26px] justify-center">
                <Text className="text-xs font-semibold text-ink-700">
                  Trip organizer
                </Text>
              </View>
            ) : (
              <>
                <AvatarStack uris={memberAvatars} extraCount={memberOverflow} size={26} />
                <Text className="ml-2 text-xs font-semibold text-ink-700">
                  See who's going
                </Text>
              </>
            )}
            <Ionicons
              name="chevron-forward"
              size={13}
              color={colors.muted}
              style={{ marginLeft: 2 }}
            />
          </Pressable>
        ) : null}

        {/* The mechanic that makes this a trip rather than a match: the
            people already aboard decide. It belongs on the card because it
            is what a traveler agrees to by swiping right, and because
            nothing else in the deck ever says it out loud. */}
        {isGroup ? (
          <View className="mt-3 flex-row items-center rounded-card bg-brand-50 px-3 py-2">
            <Ionicons name="people-circle-outline" size={16} color={colors.brand} />
            <Text className="ml-2 flex-1 text-[11px] font-semibold leading-4 text-ink-800">
              {crewSize > 1
                ? `The crew votes you in — ${votesNeeded} of ${crewSize} must approve`
                : 'The organizer approves every request to join'}
            </Text>
          </View>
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
