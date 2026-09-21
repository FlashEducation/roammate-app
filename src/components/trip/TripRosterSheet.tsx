import { Ionicons } from '@expo/vector-icons';
import React, { useEffect, useState } from 'react';
import { ActivityIndicator, Modal, Pressable, ScrollView, Text, View } from 'react-native';

import { Avatar } from '@/components/ui/Avatar';
import { galleryFor, PhotoGallery } from '@/components/ui/PhotoGallery';
import { Pill } from '@/components/ui/Pill';
import { VerifiedBadge } from '@/components/ui/VerifiedBadge';
import { colors } from '@/constants/theme';
import { useAuth } from '@/context/AuthContext';
import { setTripMemberRole, tripRosterPreview } from '@/services/trips';
import type { ProfileRow, RosterMemberRow } from '@/types/database';
import { pluralize } from '@/utils/format';

/**
 * Who you would actually be traveling with.
 *
 * A trip card showed a title, dates and an anonymous "+6". The decision being
 * made is whether to travel with these particular people, so this opens over
 * the deck without leaving it: the card stays exactly where it was, and
 * closing returns to the same swipe.
 */
export function TripRosterSheet({
  trip,
  onClose,
}: {
  trip: ProfileRow | null;
  onClose: () => void;
}) {
  const { userId } = useAuth();
  // Only the traveler who runs the trip appoints. A trip is not an account,
  // so that is its organizer_id — comparing against the trip's own id was the
  // old model and is false for every trip started from Create Trip.
  const iAmOrganizer = Boolean(trip && userId && trip.organizer_id === userId);
  const [busyId, setBusyId] = useState<string | null>(null);
  const [members, setMembers] = useState<RosterMemberRow[]>([]);
  const [loading, setLoading] = useState(true);
  const [openId, setOpenId] = useState<string | null>(null);

  useEffect(() => {
    if (!trip) return;
    let active = true;

    setLoading(true);
    setOpenId(null);

    void (async () => {
      try {
        const rows = await tripRosterPreview(trip.id);
        if (active) setMembers(rows);
      } catch {
        if (active) setMembers([]);
      } finally {
        if (active) setLoading(false);
      }
    })();

    return () => {
      active = false;
    };
  }, [trip]);

  if (!trip) return null;

  const title = trip.trip_title ?? trip.full_name ?? 'This trip';
  const travelers = members.filter((m) => !m.is_organizer).length;

  return (
    <Modal visible transparent animationType="slide" onRequestClose={onClose}>
      <View className="flex-1 justify-end bg-ink-900/60">
        <View className="max-h-[86%] rounded-t-3xl bg-white pb-8 pt-3">
          {/* Grab handle: this is a sheet you pull away, not a screen you left. */}
          <View className="mb-3 h-1 w-10 self-center rounded-full bg-ink-200" />

          <View className="flex-row items-start px-6 pb-3">
            <View className="flex-1 pr-3">
              <Text className="text-xl font-bold text-ink-900">Who's going</Text>
              <Text className="mt-0.5 text-sm text-ink-500" numberOfLines={1}>
                {title}
              </Text>
            </View>
            <Pressable accessibilityRole="button" accessibilityLabel="Close" onPress={onClose}>
              <Ionicons name="close" size={24} color={colors.muted} />
            </Pressable>
          </View>

          {loading ? (
            <View className="items-center py-10">
              <ActivityIndicator color={colors.brand} />
            </View>
          ) : members.length === 0 ? (
            <View className="items-center px-10 py-10">
              <Ionicons name="people-outline" size={34} color={colors.mutedLight} />
              <Text className="mt-3 text-center text-sm text-ink-500">
                Nobody has joined this trip yet. You would be the first.
              </Text>
            </View>
          ) : (
            <ScrollView contentContainerStyle={{ paddingHorizontal: 24, paddingBottom: 8 }}>
              <Text className="mb-3 text-xs font-bold uppercase tracking-wider text-ink-400">
                {travelers === 0
                  ? 'Organizer'
                  : `Organizer + ${pluralize(travelers, 'traveler')}`}
              </Text>

              {members.map((member) => {
                const open = openId === member.id;
                const name = member.full_name ?? 'Traveler';
                const memberGallery = galleryFor(member.avatar_url, member.photos);
                const hasDetail =
                  Boolean(member.bio) ||
                  member.travel_styles.length > 0 ||
                  member.destinations.length > 0 ||
                  memberGallery.length > 1;

                return (
                  <Pressable
                    key={member.id}
                    accessibilityRole="button"
                    accessibilityState={{ expanded: open }}
                    accessibilityLabel={`${name}${hasDetail ? ', tap for details' : ''}`}
                    onPress={() => hasDetail && setOpenId(open ? null : member.id)}
                    className={`mb-2 rounded-2xl border px-4 py-3 ${
                      open ? 'border-brand-300 bg-brand-50' : 'border-ink-100 bg-white'
                    }`}
                  >
                    <View className="flex-row items-center">
                      <Avatar uri={member.avatar_url} name={name} size={46} />

                      <View className="ml-3 flex-1">
                        <View className="flex-row items-center">
                          <Text
                            className="text-base font-semibold text-ink-900"
                            numberOfLines={1}
                          >
                            {name}
                            {member.age ? `, ${member.age}` : ''}
                          </Text>
                          {member.id_verified_at ? (
                            <View className="ml-2">
                              <VerifiedBadge verified size="sm" />
                            </View>
                          ) : null}
                        </View>

                        <Text className="mt-0.5 text-xs text-ink-400">
                          {member.is_organizer
                            ? 'Organizing this trip'
                            : member.is_navigator
                              ? 'Navigator · can admit travelers'
                              : 'Joined'}
                        </Text>
                      </View>

                      {hasDetail ? (
                        <Ionicons
                          name={open ? 'chevron-up' : 'chevron-down'}
                          size={18}
                          color={colors.mutedLight}
                        />
                      ) : null}
                    </View>

                    {open ? (
                      <View className="mt-3 border-t border-brand-200 pt-3">
                        {iAmOrganizer && !member.is_organizer ? (
                          <Pressable
                            accessibilityRole="button"
                            disabled={busyId === member.id}
                            onPress={() => {
                              setBusyId(member.id);
                              void setTripMemberRole(trip!.id, member.id, !member.is_navigator)
                                .then(() =>
                                  setMembers((rows) =>
                                    rows.map((r) =>
                                      r.id === member.id
                                        ? { ...r, is_navigator: !r.is_navigator }
                                        : r,
                                    ),
                                  ),
                                )
                                .finally(() => setBusyId(null));
                            }}
                            className="mb-3 flex-row items-center justify-center rounded-xl border border-brand-300 py-2.5"
                          >
                            <Ionicons
                              name={member.is_navigator ? 'remove-circle-outline' : 'compass-outline'}
                              size={16}
                              color={colors.brand}
                            />
                            <Text className="ml-2 text-sm font-semibold text-brand-700">
                              {member.is_navigator ? 'Stand down as Navigator' : 'Make Navigator'}
                            </Text>
                          </Pressable>
                        ) : null}

                        {/*
                          Faces first: the strip is the reason to open the row,
                          and a 46pt circle was never enough to judge by. The
                          negative margin lets it run to the card's edges the
                          way the strip is designed to.
                        */}
                        {memberGallery.length > 1 ? (
                          <View className="-mx-4 mb-3">
                            <PhotoGallery
                              photos={memberGallery}
                              size={96}
                              edgePadding={16}
                              label={`${name}'s photos`}
                            />
                          </View>
                        ) : null}

                        {member.bio ? (
                          <Text className="text-sm leading-5 text-ink-700">{member.bio}</Text>
                        ) : null}

                        {member.travel_styles.length > 0 ? (
                          <View className="mt-2 flex-row flex-wrap">
                            {member.travel_styles.slice(0, 6).map((style) => (
                              <Pill key={style} label={style} size="sm" />
                            ))}
                          </View>
                        ) : null}

                        {member.destinations.length > 0 ? (
                          <View className="mt-2 flex-row items-center">
                            <Ionicons name="location-outline" size={13} color={colors.muted} />
                            <Text className="ml-1.5 flex-1 text-xs text-ink-500">
                              {member.destinations.join(' · ')}
                            </Text>
                          </View>
                        ) : null}
                      </View>
                    ) : null}
                  </Pressable>
                );
              })}
            </ScrollView>
          )}

          <Text className="px-6 pt-3 text-center text-xs text-ink-400">
            Swipe right on the trip to join and meet everyone here.
          </Text>
        </View>
      </View>
    </Modal>
  );
}
