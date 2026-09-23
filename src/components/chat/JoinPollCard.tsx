import { Ionicons } from '@expo/vector-icons';
import React, { useCallback, useEffect, useState } from 'react';
import { ActivityIndicator, Pressable, Text, View } from 'react-native';

import { Avatar } from '@/components/ui/Avatar';
import { colors } from '@/constants/theme';
import { answerJoinPoll, fetchJoinPoll, subscribeToJoinPoll } from '@/services/joinPolls';
import type { JoinPollRow } from '@/types/database';

/**
 * A traveler who swiped right on this trip, shown in its chat.
 *
 * Nobody is applying to anything: this is the other half of a match, the same
 * as a solo swiping back, except the yes comes from a crew rather than one
 * person. The copy says so, because "request" makes a traveler a supplicant
 * and the trip a committee.
 *
 * It sits in the timeline like any other message because that is where the
 * crew already is; a request parked on a separate screen is a request nobody
 * answers. The tally is fetched rather than carried in the row, so scrolling
 * back to an old poll shows where the vote stands now, not where it stood when
 * somebody asked.
 */
export function JoinPollCard({ inviteId }: { inviteId: string }) {
  const [poll, setPoll] = useState<JoinPollRow | null>(null);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    try {
      setPoll(await fetchJoinPoll(inviteId));
    } catch {
      setError('Could not load this match.');
    } finally {
      setLoading(false);
    }
  }, [inviteId]);

  useEffect(() => {
    void load();
  }, [load]);

  // The crew votes from their own phones, so the tally moves without this
  // viewer touching anything.
  useEffect(() => {
    const channel = subscribeToJoinPoll(inviteId, () => void load());
    return () => {
      void channel.unsubscribe();
    };
  }, [inviteId, load]);

  const answer = useCallback(
    async (approve: boolean) => {
      if (busy) return;
      setBusy(true);
      setError(null);
      try {
        await answerJoinPoll(inviteId, approve);
        await load();
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Could not record that.');
      } finally {
        setBusy(false);
      }
    },
    [busy, inviteId, load],
  );

  if (loading) {
    return (
      <View className="mb-3 items-center py-3">
        <ActivityIndicator color={colors.brand} />
      </View>
    );
  }

  // Not aboard this trip, so there is nothing to show. The database hides it
  // from everyone else, including the traveler being considered.
  if (!poll) return null;

  const settled = poll.status !== 'PENDING';
  const name = poll.solo_name ?? 'A traveler';

  return (
    <View className="mb-3 self-center w-full max-w-[92%] rounded-2xl border border-ink-200 bg-white px-4 py-4">
      <View className="flex-row items-center">
        <Avatar uri={poll.solo_avatar} name={poll.solo_name} size={40} />
        <View className="ml-3 flex-1">
          <Text className="text-[15px] font-semibold text-ink-900">
            {name} swiped right on this trip
          </Text>
          <Text className="mt-0.5 text-[13px] text-ink-500">
            {settled ? outcomeLine(poll) : `${poll.approvals} of ${poll.bar} needed`}
          </Text>
        </View>
      </View>

      {!settled ? (
        <View className="mt-3 h-1.5 overflow-hidden rounded-full bg-ink-100">
          <View
            className="h-full rounded-full bg-brand-500"
            style={{ width: `${Math.min(100, (poll.approvals / Math.max(poll.bar, 1)) * 100)}%` }}
          />
        </View>
      ) : null}

      {poll.can_vote ? (
        <View className="mt-4 flex-row">
          <Pressable
            accessibilityRole="button"
            accessibilityLabel={`Pass on ${name}`}
            disabled={busy}
            onPress={() => void answer(false)}
            className="mr-2 flex-1 flex-row items-center justify-center rounded-xl border border-ink-200 py-3"
          >
            <Ionicons name="close" size={18} color={colors.muted} />
            <Text className="ml-1.5 text-[15px] font-semibold text-ink-500">Pass</Text>
          </Pressable>
          <Pressable
            accessibilityRole="button"
            accessibilityLabel={`Welcome ${name} aboard`}
            disabled={busy}
            onPress={() => void answer(true)}
            className="ml-2 flex-1 flex-row items-center justify-center rounded-xl bg-brand-500 py-3"
          >
            <Ionicons name="heart" size={18} color="#fff" />
            <Text className="ml-1.5 text-[15px] font-semibold text-white">Welcome</Text>
          </Pressable>
        </View>
      ) : null}

      {poll.my_vote !== null && !settled ? (
        <Text className="mt-3 text-center text-[13px] text-ink-400">
          You said {poll.my_vote ? 'yes' : 'no'}. Tap again to change it.
        </Text>
      ) : null}

      {poll.is_navigator && !settled ? (
        <Text className="mt-2 text-center text-[12px] text-ink-400">
          As a Navigator, your answer settles this on its own.
        </Text>
      ) : null}

      {error ? (
        <Text className="mt-3 text-center text-[13px] text-red-600">{error}</Text>
      ) : null}
    </View>
  );
}

function outcomeLine(poll: JoinPollRow): string {
  switch (poll.status) {
    case 'APPROVED':
      return 'Matched · aboard';
    case 'DECLINED':
      return 'Turned down';
    case 'EXPIRED':
      return 'No match · nobody answered in time';
    case 'CANCELLED':
      return 'Withdrawn';
    default:
      return '';
  }
}
