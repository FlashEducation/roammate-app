import { useFocusEffect, useNavigation } from '@react-navigation/native';
import type { NativeStackNavigationProp } from '@react-navigation/native-stack';
import React, { useCallback, useState } from 'react';
import { ActivityIndicator, Alert, Pressable, Text, View } from 'react-native';

import { Avatar } from '@/components/ui/Avatar';
import { colors } from '@/constants/theme';
import type { RootStackParamList } from '@/navigation/types';
import { myTripInvites, respondToTripInvite } from '@/services/trips';
import type { MyTripInviteRow } from '@/types/database';
import { formatTripDates, pluralize } from '@/utils/format';

type Navigation = NativeStackNavigationProp<RootStackParamList>;

/**
 * Invitations addressed to this traveler (migration 27).
 *
 * An organizer can invite a specific person now, and that invitation has to
 * land somewhere the person actually looks, with the trip's details attached
 * and a real answer to give. Accepting is consent, not a seat: on a trip
 * that vets joiners the travelers still vote, and the answer here says so.
 *
 * Renders nothing when there is nothing pending.
 */
export function TripInviteInbox() {
  const navigation = useNavigation<Navigation>();
  const [invites, setInvites] = useState<MyTripInviteRow[]>([]);
  const [busyId, setBusyId] = useState<string | null>(null);

  const load = useCallback(async () => {
    try {
      const rows = await myTripInvites();
      setInvites(rows.filter((row) => row.status === 'PENDING'));
    } catch {
      setInvites([]);
    }
  }, []);

  useFocusEffect(
    useCallback(() => {
      void load();
    }, [load]),
  );

  if (invites.length === 0) return null;

  const respond = (invite: MyTripInviteRow, accept: boolean) => {
    const title = invite.trip_title ?? 'this trip';

    const run = async () => {
      setBusyId(invite.invite_id);
      try {
        const status = await respondToTripInvite(invite.invite_id, accept);
        setInvites((prev) => prev.filter((row) => row.invite_id !== invite.invite_id));

        if (accept && status === 'JOINED') {
          navigation.navigate('Trip', { groupId: invite.trip_id, title });
        } else if (accept && status === 'PENDING_VOTE') {
          Alert.alert(
            'You are in the vote',
            `Everyone already on ${title} has to agree before you join. It will show up here when they do.`,
          );
        } else if (accept && status === 'NOT_JOINED') {
          Alert.alert('That trip said no', 'It happens. There are other trips.');
        }
      } catch (error) {
        Alert.alert(
          'Could not answer the invitation',
          error instanceof Error ? error.message : 'Please try again.',
        );
        void load();
      } finally {
        setBusyId(null);
      }
    };

    if (!accept) {
      Alert.alert('Decline this invitation?', `You can still find ${title} and ask to join later.`, [
        { text: 'Keep it', style: 'cancel' },
        { text: 'Decline', style: 'destructive', onPress: () => void run() },
      ]);
      return;
    }

    void run();
  };

  return (
    <View className="mb-4">
      <Text className="mb-2 text-xs font-bold uppercase tracking-wider text-ink-400">
        Invitations for you
      </Text>

      {invites.map((invite) => {
        const title = invite.trip_title ?? 'Group trip';
        const busy = busyId === invite.invite_id;
        const dates = formatTripDates(invite.start_date, invite.end_date);

        return (
          <View key={invite.invite_id} className="mb-2 rounded-card bg-white px-4 py-3">
            <View className="flex-row items-center">
              <Avatar uri={invite.avatar_url} name={title} size={44} />
              <View className="ml-3 flex-1">
                <Text className="text-sm font-semibold text-ink-900" numberOfLines={1}>
                  {title}
                </Text>
                <Text className="mt-0.5 text-xs text-ink-500" numberOfLines={2}>
                  {invite.organizer_name ? `Organized by ${invite.organizer_name}` : 'A trip'}
                  {invite.group_size ? ` · ${pluralize(invite.group_size, 'traveler')}` : ''}
                  {dates ? ` · ${dates}` : ''}
                </Text>
                {invite.destinations.length ? (
                  <Text className="mt-0.5 text-xs text-ink-500" numberOfLines={1}>
                    {invite.destinations.join(', ')}
                  </Text>
                ) : null}
              </View>
            </View>

            {invite.message ? (
              <Text className="mt-2 text-sm italic text-ink-700">
                &ldquo;{invite.message}&rdquo;
              </Text>
            ) : null}
            {invite.vet_new_joiners ? (
              <Text className="mt-2 text-xs text-ink-500">
                This trip approves new travelers, so accepting starts a vote among the
                travelers already aboard.
              </Text>
            ) : null}

            <View className="mt-3 flex-row">
              <Pressable
                accessibilityRole="button"
                accessibilityLabel={`Accept the invitation to ${title}`}
                disabled={busy}
                onPress={() => respond(invite, true)}
                className="flex-1 rounded-full bg-brand-400 py-2.5"
              >
                {busy ? (
                  <ActivityIndicator color={colors.ink} size="small" />
                ) : (
                  <Text className="text-center text-sm font-bold text-ink-900">Accept</Text>
                )}
              </Pressable>
              <Pressable
                accessibilityRole="button"
                accessibilityLabel={`Decline the invitation to ${title}`}
                disabled={busy}
                onPress={() => respond(invite, false)}
                className="ml-2 flex-1 rounded-full border border-ink-200 py-2.5"
              >
                <Text className="text-center text-sm font-semibold text-ink-700">Decline</Text>
              </Pressable>
            </View>
          </View>
        );
      })}
    </View>
  );
}
