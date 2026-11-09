import { Ionicons } from '@expo/vector-icons';
import { useFocusEffect } from '@react-navigation/native';
import React, { useCallback, useState } from 'react';
import { ActivityIndicator, Alert, Pressable, ScrollView, Text, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { VoteRuleExplainer } from '@/components/trip/VoteRuleExplainer';
import { Avatar } from '@/components/ui/Avatar';
import { EmptyState } from '@/components/ui/EmptyState';
import { galleryFor, PhotoGallery } from '@/components/ui/PhotoGallery';
import { Pill } from '@/components/ui/Pill';
import { VerifiedBadge } from '@/components/ui/VerifiedBadge';
import { colors } from '@/constants/theme';
import { useAuth } from '@/context/AuthContext';
import { EVENTS, track } from '@/services/analytics';
import { cancelTripInvite, listTripInvites, voteOnTripInvite } from '@/services/trips';
import type { TripInviteRow } from '@/types/database';

/**
 * The travelers your trip is deciding on.
 *
 * Nobody joins on one person's say-so: an invite becomes the group's like only
 * when everybody already aboard agrees, and a single no settles it. That makes
 * this a real decision rather than a notification, so it shows what a swipe
 * would have shown — photos, bio, styles, destinations — rather than a name and
 * a thumbnail. You are deciding who you spend a week of your life with.
 */
/** "· 3 days left", so a vote that will lapse says so before it does. */
function expiryNote(expiresAt: string): string {
  const days = Math.ceil((new Date(expiresAt).getTime() - Date.now()) / 86_400_000);
  if (!Number.isFinite(days)) return '';
  if (days <= 0) return ' · closing today';
  return ` · ${days} ${days === 1 ? 'day' : 'days'} left`;
}

export function TripVotesScreen() {
  const { userId, refreshProfile } = useAuth();
  const [invites, setInvites] = useState<TripInviteRow[]>([]);
  const [loading, setLoading] = useState(true);
  const [busyId, setBusyId] = useState<string | null>(null);

  const load = useCallback(async () => {
    try {
      setInvites(await listTripInvites());
    } catch {
      setInvites([]);
    } finally {
      setLoading(false);
    }
  }, []);

  useFocusEffect(
    useCallback(() => {
      void load();
    }, [load]),
  );

  /** The organizer's own control: take back a proposal before it settles. */
  const withdraw = (invite: TripInviteRow) => {
    const name = invite.full_name ?? 'that traveler';
    Alert.alert('Withdraw this proposal?', `Your travelers will stop being asked about ${name}.`, [
      { text: 'Keep it', style: 'cancel' },
      {
        text: 'Withdraw',
        style: 'destructive',
        onPress: () => {
          void (async () => {
            setBusyId(invite.invite_id);
            try {
              await cancelTripInvite(invite.invite_id);
              setInvites((prev) => prev.filter((i) => i.invite_id !== invite.invite_id));
            } catch (error) {
              Alert.alert(
                'Could not withdraw it',
                error instanceof Error ? error.message : 'Please try again.',
              );
            } finally {
              setBusyId(null);
            }
          })();
        },
      },
    ]);
  };

  const vote = async (invite: TripInviteRow, approve: boolean) => {
    setBusyId(invite.invite_id);
    try {
      const status = await voteOnTripInvite(invite.invite_id, approve);
      track(
        EVENTS.tripVoteCast,
        { group_id: invite.group_id, approve, status },
        userId,
      );

      // Drop the card either way: this viewer has had their say.
      setInvites((prev) => prev.filter((i) => i.invite_id !== invite.invite_id));

      // An approval changes group_size and spots_available, and the trip home
      // reads those from the cached profile in AuthContext. Without this the
      // organizer goes back to a roster that still shows the old count until
      // the app is restarted.
      if (status === 'APPROVED') {
        await refreshProfile();
      }

      const name = invite.full_name ?? 'That traveler';
      if (status === 'APPROVED') {
        Alert.alert('Everyone agreed', `${name} can join the trip.`);
      } else if (status === 'DECLINED') {
        Alert.alert('Turned down', `${name} will not be joining.`);
      } else if (approve) {
        const waiting = Math.max(invite.required - invite.approvals - 1, 0);
        Alert.alert(
          'Your vote is in',
          waiting === 0
            ? 'Waiting on the rest of the trip.'
            : `Waiting on ${waiting} more ${waiting === 1 ? 'traveler' : 'travelers'}.`,
        );
      }
    } catch (error) {
      Alert.alert(
        'Could not save your vote',
        error instanceof Error ? error.message : 'Please try again.',
      );
      void load();
    } finally {
      setBusyId(null);
    }
  };

  return (
    <SafeAreaView className="flex-1 bg-ink-100" edges={['bottom']}>
      {loading ? (
        <View className="flex-1 items-center justify-center">
          <ActivityIndicator color={colors.brand} size="large" />
        </View>
      ) : invites.length === 0 ? (
        <EmptyState
          icon="checkmark-done-outline"
          title="Nothing to decide"
          description="When your trip wants to add someone, everyone aboard votes here first."
          actionLabel="Refresh"
          onAction={() => void load()}
        />
      ) : (
        <ScrollView contentContainerStyle={{ padding: 20, paddingBottom: 40 }}>
          <VoteRuleExplainer />

          {invites.map((invite) => {
            const name = invite.full_name ?? 'Traveler';
            const gallery = galleryFor(invite.avatar_url, invite.photos);
            const busy = busyId === invite.invite_id;

            return (
              <View
                key={invite.invite_id}
                className="mb-4 overflow-hidden rounded-card bg-white pb-4 pt-4 shadow-sm shadow-ink-900/10"
              >
                <View className="flex-row items-center px-5">
                  <Avatar uri={invite.avatar_url} name={name} size={52} />
                  <View className="ml-3 flex-1">
                    <View className="flex-row items-center">
                      <Text className="text-lg font-bold text-ink-900" numberOfLines={1}>
                        {name}
                        {invite.age ? `, ${invite.age}` : ''}
                      </Text>
                      {invite.id_verified_at ? (
                        <View className="ml-2">
                          <VerifiedBadge verified size="sm" />
                        </View>
                      ) : null}
                    </View>
                    <Text className="mt-0.5 text-xs text-ink-400" numberOfLines={1}>
                      {invite.initiated_by === 'TRIP' && invite.group_id === userId
                        ? `You proposed them for ${invite.trip_title ?? 'your trip'}`
                        : `Wants to join ${invite.trip_title ?? 'your trip'}`}
                    </Text>
                  </View>
                </View>

                {gallery.length > 0 ? (
                  <View className="mt-4">
                    <PhotoGallery photos={gallery} size={104} label={`${name}'s photos`} />
                  </View>
                ) : null}

                <View className="px-5">
                  {invite.bio ? (
                    <Text className="mt-4 text-sm leading-5 text-ink-700">{invite.bio}</Text>
                  ) : null}

                  {invite.travel_styles.length ? (
                    <View className="mt-3 flex-row flex-wrap">
                      {invite.travel_styles.slice(0, 6).map((style) => (
                        <Pill key={style} label={style} size="sm" />
                      ))}
                    </View>
                  ) : null}

                  {invite.destinations.length ? (
                    <View className="mt-3 flex-row items-center">
                      <Ionicons name="location-outline" size={14} color={colors.muted} />
                      <Text className="ml-1.5 flex-1 text-xs text-ink-500">
                        {invite.destinations.join(' · ')}
                      </Text>
                    </View>
                  ) : null}

                  <Text className="mt-4 text-xs font-semibold text-ink-400">
                    {invite.approvals} of {invite.required} agreed so far
                    {expiryNote(invite.expires_at)}
                  </Text>

                  {/*
                    Only a proposal the organizer made themselves is already
                    their yes — migration 41 records it with the invite, so
                    there is nothing left for them to press but Withdraw.
                    This used to test `group_id === userId`, which is true for
                    the organizer on every invite for their trip, so a
                    traveler who asked to join was shown "You proposed them"
                    and no way to accept them.
                  */}
                  {invite.initiated_by === 'TRIP' && invite.group_id === userId ? (
                    <>
                      <Text className="mt-3 text-sm text-ink-500">
                        Waiting on your travelers. You will see them join the
                        moment everyone has agreed.
                      </Text>
                      <Pressable
                        accessibilityRole="button"
                        accessibilityLabel={`Withdraw the proposal for ${name}`}
                        disabled={busy}
                        onPress={() => void withdraw(invite)}
                        className="mt-3 flex-row items-center justify-center rounded-2xl border border-ink-200 py-3"
                      >
                        <Ionicons name="close" size={18} color={colors.muted} />
                        <Text className="ml-2 text-sm font-semibold text-ink-700">
                          Withdraw this proposal
                        </Text>
                      </Pressable>
                    </>
                  ) : (
                  <View className="mt-3 flex-row">
                    <Pressable
                      accessibilityRole="button"
                      accessibilityLabel={`Not this time for ${name}`}
                      disabled={busy}
                      onPress={() => void vote(invite, false)}
                      className="mr-3 flex-1 flex-row items-center justify-center rounded-2xl border border-ink-200 py-3"
                    >
                      <Ionicons name="close" size={18} color={colors.danger} />
                      <Text className="ml-2 text-sm font-semibold text-ink-700">
                        Not this time
                      </Text>
                    </Pressable>
                    <Pressable
                      accessibilityRole="button"
                      accessibilityLabel={`Approve ${name}`}
                      disabled={busy}
                      onPress={() => void vote(invite, true)}
                      className="flex-1 flex-row items-center justify-center rounded-2xl bg-brand-400 py-3"
                    >
                      {busy ? (
                        <ActivityIndicator color={colors.ink} />
                      ) : (
                        <>
                          <Ionicons name="checkmark" size={18} color={colors.ink} />
                          <Text className="ml-2 text-sm font-bold text-ink-900">
                            Happy to share
                          </Text>
                        </>
                      )}
                    </Pressable>
                  </View>
                  )}
                </View>
              </View>
            );
          })}
        </ScrollView>
      )}
    </SafeAreaView>
  );
}
