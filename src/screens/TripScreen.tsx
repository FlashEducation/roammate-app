import { Ionicons } from '@expo/vector-icons';
import type { RouteProp } from '@react-navigation/native';
import { useNavigation, useRoute } from '@react-navigation/native';
import React, { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import {
  ActivityIndicator,
  Alert,
  FlatList,
  KeyboardAvoidingView,
  Platform,
  Pressable,
  ScrollView,
  Text,
  View,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { ChatInput } from '@/components/chat/ChatInput';
import { JoinPollCard } from '@/components/chat/JoinPollCard';
import { MessageBubble } from '@/components/chat/MessageBubble';
import { TripCosts } from '@/components/trip/TripCosts';
import { TripInviteSheet } from '@/components/trip/TripInviteSheet';
import { Avatar } from '@/components/ui/Avatar';
import { VerifiedBadge } from '@/components/ui/VerifiedBadge';
import { colors } from '@/constants/theme';
import { useAuth } from '@/context/AuthContext';
import { useChat } from '@/hooks/useChat';
import type { RootStackParamList } from '@/navigation/types';
import { EVENTS, track } from '@/services/analytics';
import { retractMessage, type Thread } from '@/services/messages';
import { getTrip, leaveTrip, listTripMembers, removeTripMember } from '@/services/trips';
import type { ProfileRow, TripMemberRow } from '@/types/database';
import { formatTripDates, pluralize } from '@/utils/format';

type TripRoute = RouteProp<RootStackParamList, 'Trip'>;

/**
 * A matched trip, as a place rather than a conversation.
 *
 * Matching is pairwise, so before this screen a traveler who joined a
 * six-person trip only ever saw a 1:1 thread with the organizer — the other
 * five were invisible. Here the whole roster is visible and everyone shares one
 * thread.
 */
export function TripScreen() {
  const navigation = useNavigation();
  const { params } = useRoute<TripRoute>();
  const { userId } = useAuth();

  const [trip, setTrip] = useState<ProfileRow | null>(null);
  const [members, setMembers] = useState<TripMemberRow[]>([]);
  const [loadingTrip, setLoadingTrip] = useState(true);
  const [showRoster, setShowRoster] = useState(false);
  const [showInvite, setShowInvite] = useState(false);
  const [tab, setTab] = useState<'chat' | 'costs'>('chat');
  const listRef = useRef<FlatList>(null);

  const thread = useMemo<Thread>(
    () => ({ kind: 'trip', groupId: params.groupId }),
    [params.groupId],
  );
  const { messages, loading, sending, error, send, hasMore, loadingMore, loadOlder, retract } =
    useChat(thread, userId);

  useEffect(() => {
    let active = true;

    void (async () => {
      try {
        const [tripRow, roster] = await Promise.all([
          getTrip(params.groupId),
          listTripMembers(params.groupId),
        ]);
        if (!active) return;
        setTrip(tripRow);
        setMembers(roster);
      } finally {
        if (active) setLoadingTrip(false);
      }
    })();

    return () => {
      active = false;
    };
  }, [params.groupId]);

  /** Long-press your own message in the group thread to take it back. */
  const confirmRetract = useCallback(
    (messageId: string) => {
      Alert.alert('Take this message back?', 'It stays in the thread marked as withdrawn.', [
        { text: 'Cancel', style: 'cancel' },
        {
          text: 'Take back',
          style: 'destructive',
          onPress: () => {
            void (async () => {
              try {
                await retractMessage(messageId);
                retract(messageId);
              } catch (retractError) {
                Alert.alert(
                  'Could not take it back',
                  retractError instanceof Error ? retractError.message : 'Please try again.',
                );
              }
            })();
          },
        },
      ]);
    },
    [retract],
  );

  const nameFor = useCallback(
    (senderId: string) =>
      members.find((member) => member.id === senderId)?.full_name ?? 'Traveler',
    [members],
  );

  const confirmLeave = () => {
    if (!userId) return;

    Alert.alert(
      'Leave this trip?',
      'You will stop seeing the group thread. Your match with the organizer stays.',
      [
        { text: 'Stay', style: 'cancel' },
        {
          text: 'Leave',
          style: 'destructive',
          onPress: () => {
            void (async () => {
              try {
                await leaveTrip(params.groupId, userId);
                navigation.goBack();
              } catch (leaveError) {
                Alert.alert(
                  'Could not leave the trip',
                  leaveError instanceof Error ? leaveError.message : 'Please try again.',
                );
              }
            })();
          },
        },
      ],
    );
  };

  const dates = formatTripDates(trip?.trip_start_date ?? null, trip?.trip_end_date ?? null);

  // A trip is not an account: it belongs to the traveler who runs it. Asking
  // whether you *are* the trip was the old model, and since that changed it
  // was false for every trip made with create_trip() — so the person who
  // started the trip got a traveler's view of it.
  const isOrganizer = Boolean(userId && trip?.organizer_id === userId);

  /**
   * Remove a traveler from the roster.
   *
   * The same call whether you are leaving or the organizer is removing
   * somebody; the database decides who may.
   */
  const confirmRemove = (member: TripMemberRow) => {
    if (!userId) return;
    const self = member.id === userId;

    Alert.alert(
      self ? 'Leave this trip?' : `Remove ${member.full_name ?? 'this traveler'}?`,
      self
        ? 'You will stop seeing the group thread. Your match with the organizer stays.'
        : 'They lose access to the group thread. Their match with you stays, and you can still block them.',
      [
        { text: 'Cancel', style: 'cancel' },
        {
          text: self ? 'Leave' : 'Remove',
          style: 'destructive',
          onPress: () => {
            void (async () => {
              try {
                await removeTripMember(params.groupId, member.id);
                track(
                  self ? EVENTS.tripLeft : EVENTS.tripMemberRemoved,
                  { group_id: params.groupId },
                  userId,
                );
                if (self) {
                  navigation.goBack();
                  return;
                }
                setMembers((prev) => prev.filter((m) => m.id !== member.id));
              } catch (removeError) {
                Alert.alert(
                  'Could not do that',
                  removeError instanceof Error ? removeError.message : 'Please try again.',
                );
              }
            })();
          },
        },
      ],
    );
  };

  return (
    <SafeAreaView className="flex-1 bg-white" edges={['top', 'bottom']}>
      <View className="flex-row items-center border-b border-ink-100 px-4 pb-3 pt-1">
        <Pressable
          accessibilityRole="button"
          accessibilityLabel="Back"
          onPress={() => navigation.goBack()}
          className="pr-2"
        >
          <Ionicons name="chevron-back" size={26} color={colors.ink} />
        </Pressable>

        <Avatar uri={trip?.avatar_url ?? null} name={params.title} size={42} />

        <Pressable
          accessibilityRole="button"
          accessibilityLabel="Show who is on this trip"
          onPress={() => setShowRoster((value) => !value)}
          className="ml-3 flex-1"
        >
          <Text className="text-base font-bold text-ink-900" numberOfLines={1}>
            {params.title}
          </Text>
          <Text className="text-xs text-brand-600">
            {pluralize(members.length, 'traveler')} · tap to see who
            {showRoster && (isOrganizer || members.some((m) => m.id === userId))
              ? ' · hold to remove'
              : ''}
          </Text>
        </Pressable>

        {/* The organizer has no roster row to delete, so "leave" would do
            nothing to them. Inviting is the thing they actually came here to
            do, and it was reachable from nowhere at all. */}
        {isOrganizer ? (
          <Pressable
            accessibilityRole="button"
            accessibilityLabel="Invite a traveler to this trip"
            onPress={() => setShowInvite(true)}
            className="h-10 flex-row items-center justify-center rounded-full bg-brand-50 px-3"
          >
            <Ionicons name="person-add-outline" size={16} color={colors.brand} />
            <Text className="ml-1 text-[13px] font-semibold text-brand-700">Invite</Text>
          </Pressable>
        ) : (
          <Pressable
            accessibilityRole="button"
            accessibilityLabel="Leave trip"
            onPress={confirmLeave}
            className="h-10 w-10 items-center justify-center"
          >
            <Ionicons name="exit-outline" size={20} color={colors.muted} />
          </Pressable>
        )}
      </View>

      <TripInviteSheet
        groupId={params.groupId}
        tripTitle={params.title}
        visible={showInvite}
        onClose={() => setShowInvite(false)}
        onInvited={() => {
          void listTripMembers(params.groupId).then(setMembers).catch(() => {});
        }}
      />

      {/* Trip detail, and the roster on demand. */}
      {loadingTrip ? (
        <View className="py-4">
          <ActivityIndicator color={colors.brand} />
        </View>
      ) : (
        <View className="border-b border-ink-100 bg-ink-100/50 px-5 py-3">
          <View className="flex-row flex-wrap items-center">
            {trip?.destinations?.length ? (
              <View className="mr-4 flex-row items-center">
                <Ionicons name="location-outline" size={14} color={colors.muted} />
                <Text className="ml-1.5 text-xs text-ink-500">
                  {trip.destinations.join(' · ')}
                </Text>
              </View>
            ) : null}
            {dates ? (
              <View className="flex-row items-center">
                <Ionicons name="calendar-outline" size={14} color={colors.muted} />
                <Text className="ml-1.5 text-xs text-ink-500">{dates}</Text>
              </View>
            ) : null}
          </View>

          {showRoster ? (
            <ScrollView horizontal showsHorizontalScrollIndicator={false} className="mt-3">
              {members.map((member) => {
                const self = member.id === userId;
                // You can always leave; an organizer can also remove others.
                const removable = !member.is_organizer && (self || isOrganizer);

                return (
                  <Pressable
                    key={member.id}
                    accessibilityRole={removable ? 'button' : 'none'}
                    accessibilityLabel={
                      removable
                        ? self
                          ? 'Leave this trip'
                          : `Remove ${member.full_name ?? 'traveler'} from the trip`
                        : undefined
                    }
                    onLongPress={() => removable && confirmRemove(member)}
                    delayLongPress={350}
                    className="mr-4 w-16 items-center"
                  >
                    <Avatar uri={member.avatar_url} name={member.full_name} size={44} />
                    {/* The organizer used to be the trip's own row, so it had
                        no name worth showing and this said "Organizer". It is
                        a traveler now, and who they are matters more than what
                        they are — the role goes underneath. Navigators are
                        named here too, or appointing one is invisible in the
                        one place the crew actually looks at each other. */}
                    <Text
                      className="mt-1 text-center text-[11px] text-ink-700"
                      numberOfLines={1}
                    >
                      {self ? 'You' : (member.full_name ?? 'Traveler')}
                    </Text>
                    {member.is_organizer || member.is_navigator ? (
                      <Text className="text-center text-[10px] text-brand-600" numberOfLines={1}>
                        {member.is_organizer ? 'Organizer' : 'Navigator'}
                      </Text>
                    ) : null}
                    {member.id_verified_at ? (
                      <View className="mt-0.5">
                        <VerifiedBadge verified size="sm" />
                      </View>
                    ) : null}
                  </Pressable>
                );
              })}
            </ScrollView>
          ) : null}
        </View>
      )}

      {/* Chat is where the trip gets planned; Costs is where it gets settled. */}
      <View className="flex-row border-b border-ink-100 px-5">
        {(['chat', 'costs'] as const).map((value) => {
          const active = tab === value;
          return (
            <Pressable
              key={value}
              accessibilityRole="tab"
              accessibilityState={{ selected: active }}
              onPress={() => setTab(value)}
              className={`mr-6 border-b-2 py-3 ${
                active ? 'border-brand-400' : 'border-transparent'
              }`}
            >
              <Text
                className={`text-sm font-semibold ${active ? 'text-ink-900' : 'text-ink-400'}`}
              >
                {value === 'chat' ? 'Chat' : 'Costs'}
              </Text>
            </Pressable>
          );
        })}
      </View>

      {tab === 'costs' ? (
        <TripCosts groupId={params.groupId} members={members} userId={userId} />
      ) : (
        <KeyboardAvoidingView
          className="flex-1"
          behavior={Platform.OS === 'ios' ? 'padding' : undefined}
          keyboardVerticalOffset={Platform.OS === 'ios' ? 8 : 0}
        >
          {loading ? (
            <View className="flex-1 items-center justify-center">
              <ActivityIndicator color={colors.brand} />
            </View>
          ) : (
            <FlatList
              ref={listRef}
              data={messages}
              keyExtractor={(item) => item.id}
              contentContainerStyle={{ padding: 16, paddingBottom: 8 }}
              renderItem={({ item }) => {
                // A join request posts itself into this thread. Nobody wrote
                // it, so it is not a bubble, has no author line, and cannot be
                // retracted.
                if (item.invite_id) {
                  return <JoinPollCard inviteId={item.invite_id} />;
                }

                const mine = item.sender_id === userId;
                return (
                  <Pressable
                    onLongPress={() => mine && !item.deleted_at && confirmRetract(item.id)}
                    delayLongPress={350}
                    accessibilityRole="text"
                    accessibilityHint={
                      mine ? 'Long press to take this message back' : undefined
                    }
                  >
                    {/* In a group thread you need to know who is talking. */}
                    {mine ? null : (
                      <Text className="mb-0.5 ml-2 text-[11px] font-semibold text-ink-400">
                        {nameFor(item.sender_id)}
                      </Text>
                    )}
                    <MessageBubble message={item} mine={mine} />
                  </Pressable>
                );
              }}
              onContentSizeChange={() => listRef.current?.scrollToEnd({ animated: true })}
              onStartReached={() => void loadOlder()}
              onStartReachedThreshold={0.3}
              ListHeaderComponent={
                hasMore ? (
                  <View className="items-center py-3">
                    {loadingMore ? (
                      <ActivityIndicator color={colors.brand} />
                    ) : (
                      <Pressable accessibilityRole="button" onPress={() => void loadOlder()}>
                        <Text className="text-xs font-semibold text-brand-600">
                          Load earlier messages
                        </Text>
                      </Pressable>
                    )}
                  </View>
                ) : null
              }
              ListEmptyComponent={
                <View className="mt-16 items-center px-10">
                  <Ionicons name="people-outline" size={40} color={colors.mutedLight} />
                  <Text className="mt-3 text-center text-sm text-ink-500">
                    This is the group thread for {params.title}. Everyone who joined sees it —
                    sort out dates, budget and who books what.
                  </Text>
                </View>
              }
            />
          )}

          {error ? (
            <Text className="px-5 pb-1 text-center text-xs text-red-500">{error}</Text>
          ) : null}

          <ChatInput onSend={(content) => void send(content)} sending={sending} />
        </KeyboardAvoidingView>
      )}
    </SafeAreaView>
  );
}
