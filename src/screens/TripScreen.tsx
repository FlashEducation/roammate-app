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

import { BlockModal } from '@/components/BlockModal';
import { ChatInput } from '@/components/chat/ChatInput';
import { MessageBubble } from '@/components/chat/MessageBubble';
import { ReportModal } from '@/components/ReportModal';
import { TripCosts } from '@/components/trip/TripCosts';
import { TripInviteManager } from '@/components/trip/TripInviteManager';
import { Avatar } from '@/components/ui/Avatar';
import { VerifiedBadge } from '@/components/ui/VerifiedBadge';
import { colors } from '@/constants/theme';
import { useAuth } from '@/context/AuthContext';
import { useChat } from '@/hooks/useChat';
import type { RootStackParamList } from '@/navigation/types';
import { EVENTS, track } from '@/services/analytics';
import { retractMessage, type Thread } from '@/services/messages';
import { blockUser, reportAndBlock, reportUser } from '@/services/moderation';
import { getTripDetail, leaveTrip, listTripMembers, removeTripMember } from '@/services/trips';
import type { MessageRow, ReportReason, TripDetailRow, TripMemberRow } from '@/types/database';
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

  const [trip, setTrip] = useState<TripDetailRow | null>(null);
  const [members, setMembers] = useState<TripMemberRow[]>([]);
  const [loadingTrip, setLoadingTrip] = useState(true);
  const [showRoster, setShowRoster] = useState(false);
  const [tab, setTab] = useState<'chat' | 'costs'>('chat');
  const listRef = useRef<FlatList>(null);

  const thread = useMemo<Thread>(
    () => ({ kind: 'trip', groupId: params.groupId }),
    [params.groupId],
  );
  const {
    messages,
    loading,
    sending,
    error,
    send,
    hasMore,
    loadingMore,
    loadOlder,
    retract,
    hideSender,
  } = useChat(thread, userId);

  /** Who a report or block is about, and the message that prompted it. */
  const [reporting, setReporting] = useState<{
    id: string;
    name: string;
    message: MessageRow | null;
  } | null>(null);
  const [blocking, setBlocking] = useState<{ id: string; name: string } | null>(null);

  useEffect(() => {
    let active = true;

    void (async () => {
      try {
        const [tripRow, roster] = await Promise.all([
          getTripDetail(params.groupId),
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

  const dates = formatTripDates(trip?.start_date ?? null, trip?.end_date ?? null);

  // The trip says who runs it. For a legacy trip that is the GROUP profile
  // itself, so this still reduces to the old comparison there; for a trip a
  // traveler organized, it is their own id, which the roster also flags.
  const isOrganizer = trip
    ? trip.organizer_id === userId
    : members.some((member) => member.id === userId && member.is_organizer);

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

  /** The database has already applied the block; bring the screen in line. */
  const afterBlock = async (blockedId: string) => {
    track(EVENTS.blockCreated, { from: 'trip' }, userId);
    // Blocking the organizer takes you off their trip.
    if (trip?.organizer_id === blockedId) {
      navigation.goBack();
      return;
    }
    hideSender(blockedId);
    try {
      setMembers(await listTripMembers(params.groupId));
    } catch {
      // The block itself went through; the roster catches up next time.
    }
  };

  const handleReport = async (reason: ReportReason, details: string, alsoBlock: boolean) => {
    if (!userId || !reporting) return;
    const payload = {
      reporterId: userId,
      reportedId: reporting.id,
      tripId: params.groupId,
      reason,
      details,
      messageId: reporting.message?.id ?? null,
      reportedText: reporting.message?.content ?? null,
    };

    if (alsoBlock) await reportAndBlock(payload);
    else await reportUser(payload);

    track(
      EVENTS.reportFiled,
      { reason, about_message: Boolean(reporting.message), blocked: alsoBlock },
      userId,
    );
    if (alsoBlock) await afterBlock(reporting.id);
  };

  /** Report, block and, for the organizer, remove. */
  const openSafetyMenu = (id: string, message: MessageRow | null) => {
    const member = members.find((entry) => entry.id === id);
    const name = member?.full_name ?? 'this traveler';

    Alert.alert(name, undefined, [
      {
        text: message ? 'Report message' : 'Report',
        onPress: () => setReporting({ id, name, message }),
      },
      { text: 'Block', style: 'destructive', onPress: () => setBlocking({ id, name }) },
      ...(!message && member && isOrganizer
        ? [
            {
              text: 'Remove from trip',
              style: 'destructive' as const,
              onPress: () => confirmRemove(member),
            },
          ]
        : []),
      { text: 'Cancel', style: 'cancel' },
    ]);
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

        <Avatar uri={trip?.avatar_url ?? null} name={trip?.title ?? params.title} size={42} />

        <Pressable
          accessibilityRole="button"
          accessibilityLabel="Show who is on this trip"
          onPress={() => setShowRoster((value) => !value)}
          className="ml-3 flex-1"
        >
          <Text className="text-base font-bold text-ink-900" numberOfLines={1}>
            {trip?.title ?? params.title}
          </Text>
          <Text className="text-xs text-brand-600">
            {pluralize(members.length, 'traveler')} ·{' '}
            {showRoster ? 'tap someone for options' : 'tap to see who'}
          </Text>
        </Pressable>

        <Pressable
          accessibilityRole="button"
          accessibilityLabel="Leave trip"
          onPress={confirmLeave}
          className="h-10 w-10 items-center justify-center"
        >
          <Ionicons name="exit-outline" size={20} color={colors.muted} />
        </Pressable>
      </View>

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
                // Your own face offers leaving; anyone else's, report and block.
                const actionable = !self || !member.is_organizer;

                return (
                  <Pressable
                    key={member.id}
                    accessibilityRole={actionable ? 'button' : 'none'}
                    accessibilityLabel={
                      actionable
                        ? self
                          ? 'Leave this trip'
                          : `Options for ${member.full_name ?? 'traveler'}`
                        : undefined
                    }
                    onPress={() => {
                      if (!actionable) return;
                      if (self) confirmRemove(member);
                      else openSafetyMenu(member.id, null);
                    }}
                    className="mr-4 w-16 items-center"
                  >
                    <Avatar uri={member.avatar_url} name={member.full_name} size={44} />
                    <Text
                      className="mt-1 text-center text-[11px] text-ink-700"
                      numberOfLines={1}
                    >
                      {member.is_organizer
                        ? 'Organizer'
                        : self
                          ? 'You'
                          : (member.full_name ?? 'Traveler')}
                    </Text>
                    {member.phone_verified ? (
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

      {/* The organizer's invitation desk: personal invites and links. */}
      {!loadingTrip && isOrganizer ? (
        <TripInviteManager
          tripId={params.groupId}
          tripTitle={trip?.title ?? params.title}
          startOpen={members.length === 1}
        />
      ) : null}

      {!loadingTrip && isOrganizer && trip && !trip.is_legacy ? (
        <Pressable
          accessibilityRole="button"
          accessibilityLabel="Edit trip details"
          onPress={() => navigation.navigate('CreateTrip', { tripId: params.groupId })}
          className="flex-row items-center border-b border-ink-100 px-5 py-3"
        >
          <Ionicons name="create-outline" size={18} color={colors.brand} />
          <Text className="ml-2 text-sm font-bold text-ink-900">Edit trip details</Text>
        </Pressable>
      ) : null}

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
                const mine = item.sender_id === userId;
                return (
                  <View>
                    {/* In a group thread you need to know who is talking. */}
                    {mine ? null : (
                      <Pressable
                        accessibilityRole="button"
                        accessibilityLabel={`Report or block ${nameFor(item.sender_id)}`}
                        onPress={() => openSafetyMenu(item.sender_id, item)}
                        hitSlop={8}
                        className="mb-0.5 ml-2 flex-row items-center self-start"
                      >
                        <Text className="mr-1 text-[11px] font-semibold text-ink-400">
                          {nameFor(item.sender_id)}
                        </Text>
                        <Ionicons name="ellipsis-horizontal" size={14} color={colors.muted} />
                      </Pressable>
                    )}
                    <Pressable
                      onLongPress={() => {
                        if (item.deleted_at) return;
                        if (mine) confirmRetract(item.id);
                        else openSafetyMenu(item.sender_id, item);
                      }}
                      delayLongPress={350}
                      accessibilityRole="text"
                      accessibilityHint={
                        mine
                          ? 'Long press to take this message back'
                          : 'Long press to report this message or block its sender'
                      }
                    >
                      <MessageBubble message={item} mine={mine} />
                    </Pressable>
                  </View>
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
                    This is the group thread for {trip?.title ?? params.title}. Everyone who joined sees it —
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

      <ReportModal
        visible={reporting !== null}
        subjectName={reporting?.name ?? 'this traveler'}
        quotedMessage={reporting?.message?.content ?? null}
        onClose={() => setReporting(null)}
        onSubmit={handleReport}
      />
      <BlockModal
        visible={blocking !== null}
        subjectName={blocking?.name ?? 'this traveler'}
        onClose={() => setBlocking(null)}
        onConfirm={async () => {
          if (!userId || !blocking) return;
          await blockUser(userId, blocking.id);
          await afterBlock(blocking.id);
        }}
      />
    </SafeAreaView>
  );
}
