import { useFocusEffect } from '@react-navigation/native';
import React, { useCallback, useState } from 'react';
import { ActivityIndicator, Alert, Pressable, Text, View } from 'react-native';

import { Avatar } from '@/components/ui/Avatar';
import { colors } from '@/constants/theme';
import { myJoinRequests, withdrawJoinRequest } from '@/services/trips';
import type { MyJoinRequestRow } from '@/types/database';

/**
 * Trips this traveler swiped right on and is waiting on a match for, and
 * the way back out.
 *
 * A trip that vets its joiners turns a right swipe into a request its
 * travelers vote on. That left somebody waiting on a group decision with no
 * sign it was happening and no way to change their mind — everywhere else in
 * the app, not sending a like is how you take it back, and here a tap had
 * already put them in front of a vote.
 *
 * Renders nothing when there is nothing outstanding.
 */
export function PendingJoinRequests() {
  const [requests, setRequests] = useState<MyJoinRequestRow[]>([]);
  const [busyId, setBusyId] = useState<string | null>(null);

  const load = useCallback(async () => {
    try {
      setRequests(await myJoinRequests());
    } catch {
      setRequests([]);
    }
  }, []);

  useFocusEffect(
    useCallback(() => {
      void load();
    }, [load]),
  );

  if (requests.length === 0) return null;

  const withdraw = (request: MyJoinRequestRow) => {
    const title = request.trip_title ?? 'this trip';
    Alert.alert('Withdraw your request?', `You can ask to join ${title} again later.`, [
      { text: 'Keep waiting', style: 'cancel' },
      {
        text: 'Withdraw',
        style: 'destructive',
        onPress: () => {
          void (async () => {
            setBusyId(request.invite_id);
            try {
              await withdrawJoinRequest(request.group_id);
              setRequests((prev) => prev.filter((r) => r.invite_id !== request.invite_id));
            } catch (error) {
              Alert.alert(
                'Could not withdraw it',
                error instanceof Error ? error.message : 'Please try again.',
              );
              void load();
            } finally {
              setBusyId(null);
            }
          })();
        },
      },
    ]);
  };

  return (
    <View className="mb-4">
      <Text className="mb-2 text-xs font-bold uppercase tracking-wider text-ink-400">
        Waiting to hear back
      </Text>

      {requests.map((request) => {
        const title = request.trip_title ?? 'Group trip';
        const busy = busyId === request.invite_id;

        return (
          <View
            key={request.invite_id}
            className="mb-2 flex-row items-center rounded-card bg-white px-4 py-3"
          >
            <Avatar uri={request.avatar_url} name={title} size={40} />
            <View className="ml-3 flex-1">
              <Text className="text-sm font-semibold text-ink-900" numberOfLines={1}>
                {title}
              </Text>
              <Text className="mt-0.5 text-xs text-ink-500">
                The travelers aboard are deciding.
              </Text>
            </View>
            <Pressable
              accessibilityRole="button"
              accessibilityLabel={`Withdraw your request to join ${title}`}
              disabled={busy}
              onPress={() => withdraw(request)}
              hitSlop={8}
              className="ml-2 rounded-full border border-ink-200 px-3 py-1.5"
            >
              {busy ? (
                <ActivityIndicator color={colors.muted} size="small" />
              ) : (
                <Text className="text-xs font-semibold text-ink-700">Withdraw</Text>
              )}
            </Pressable>
          </View>
        );
      })}
    </View>
  );
}
