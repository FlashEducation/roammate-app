import { Ionicons } from '@expo/vector-icons';
import { useNavigation } from '@react-navigation/native';
import type { NativeStackNavigationProp } from '@react-navigation/native-stack';
import React, { useCallback, useRef, useState } from 'react';
import {
  ActionSheetIOS,
  ActivityIndicator,
  Alert,
  Platform,
  Pressable,
  Text,
  View,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { BlockModal } from '@/components/BlockModal';
import { ReportModal } from '@/components/ReportModal';
import { MatchOverlay } from '@/components/swipe/MatchOverlay';
import { SwipeActions } from '@/components/swipe/SwipeActions';
import { SwipeDeck, type SwipeDeckHandle } from '@/components/swipe/SwipeDeck';
import { TripRosterSheet } from '@/components/trip/TripRosterSheet';
import { EmptyState } from '@/components/ui/EmptyState';
import { Logo } from '@/components/ui/Logo';
import { colors } from '@/constants/theme';
import { useAuth } from '@/context/AuthContext';
import { useDeck } from '@/hooks/useDeck';
import type { RootStackParamList } from '@/navigation/types';
import { isDailyLikeLimit } from '@/services/billing';
import { blockUser, reportAndBlock, reportUser } from '@/services/moderation';
import { recordSwipe } from '@/services/swipes';
import type { ProfileRow, ProfileType, ReportReason, SwipeDirection } from '@/types/database';

type Navigation = NativeStackNavigationProp<RootStackParamList>;

const FILTERS: { value: ProfileType; label: string; icon: keyof typeof Ionicons.glyphMap }[] = [
  { value: 'GROUP', label: 'Group Trips', icon: 'people' },
  { value: 'SOLO', label: 'Travel Buddies', icon: 'person' },
];

interface MatchState {
  profile: ProfileRow;
  matchId: string;
}

export function HomeScreen() {
  const navigation = useNavigation<Navigation>();
  const { userId, profile } = useAuth();

  const [filter, setFilter] = useState<ProfileType>('GROUP');
  const [match, setMatch] = useState<MatchState | null>(null);
  const [reportTarget, setReportTarget] = useState<ProfileRow | null>(null);
  const [blockTarget, setBlockTarget] = useState<ProfileRow | null>(null);
  const [rosterTrip, setRosterTrip] = useState<ProfileRow | null>(null);
  const deckRef = useRef<SwipeDeckHandle>(null);

  const { cards, loading, error, consumeTop, restoreTop, maybeLoadMore, refresh } =
    useDeck(filter);

  const handleSwipe = useCallback(
    async (target: ProfileRow, direction: SwipeDirection) => {
      // Remove the card straight away — the deck should never feel like it is
      // waiting on the network.
      consumeTop(target.id);

      if (!userId) return;

      try {
        const result = await recordSwipe({ swiperId: userId, target, direction });
        if (result.matched && result.matchId) {
          setMatch({ profile: target, matchId: result.matchId });
        }
      } catch (swipeError) {
        // The card was removed optimistically and the write did not land, so
        // put it back rather than quietly dropping the profile from the deck.
        restoreTop(target);

        // Running out of likes is not a failure to apologise for — it is the
        // moment the upgrade is worth something.
        if (isDailyLikeLimit(swipeError)) {
          navigation.navigate('Paywall', { reason: 'likes' });
          return;
        }

        Alert.alert(
          'That swipe did not save',
          swipeError instanceof Error
            ? swipeError.message
            : 'Check your connection and try again.',
        );
      }
    },
    [userId, consumeTop, restoreTop, navigation],
  );

  /**
   * Safety actions taken straight from the deck. Whatever the outcome, the card
   * leaves the deck — nobody wants to keep looking at a profile they just
   * reported.
   */
  const handleReport = useCallback(
    async (reason: ReportReason, details: string, alsoBlock: boolean) => {
      if (!userId || !reportTarget) return;

      const payload = {
        reporterId: userId,
        reportedId: reportTarget.id,
        reason,
        details,
      };

      if (alsoBlock) {
        await reportAndBlock(payload);
      } else {
        await reportUser(payload);
      }

      consumeTop(reportTarget.id);
      setReportTarget(null);
    },
    [userId, reportTarget, consumeTop],
  );

  const handleBlock = useCallback(async () => {
    if (!userId || !blockTarget) return;
    await blockUser(userId, blockTarget.id);
    consumeTop(blockTarget.id);
    setBlockTarget(null);
  }, [userId, blockTarget, consumeTop]);

  /** Report / block menu for the card on top, mirroring the one in Chat. */
  const openSafetySheet = useCallback((profile: ProfileRow) => {
    const name =
      (profile.profile_type === 'GROUP' ? profile.trip_title : profile.full_name) ??
      profile.full_name ??
      'this traveller';

    const choose = (index: number) => {
      if (index === 0) setReportTarget(profile);
      if (index === 1) setBlockTarget(profile);
    };

    if (Platform.OS === 'ios') {
      ActionSheetIOS.showActionSheetWithOptions(
        {
          title: name,
          options: ['Report', 'Block', 'Cancel'],
          destructiveButtonIndex: 1,
          cancelButtonIndex: 2,
        },
        choose,
      );
      return;
    }

    Alert.alert(name, 'Safety options', [
      { text: 'Report', onPress: () => choose(0) },
      { text: 'Block', style: 'destructive', onPress: () => choose(1) },
      { text: 'Cancel', style: 'cancel' },
    ]);
  }, []);

  const openChat = () => {
    if (!match) return;
    const { profile: matched, matchId } = match;
    setMatch(null);
    navigation.navigate('Chat', {
      matchId,
      partnerId: matched.id,
      partnerName:
        (matched.profile_type === 'GROUP' ? matched.trip_title : matched.full_name) ??
        matched.full_name ??
        'Traveller',
      partnerAvatar: matched.avatar_url,
    });
  };

  return (
    <SafeAreaView className="flex-1 bg-ink-100" edges={['top']}>
      <View className="flex-row items-center justify-between px-5 pb-3 pt-1">
        <Logo size="md" />
        <Pressable
          accessibilityRole="button"
          accessibilityLabel="Refresh deck"
          onPress={refresh}
          className="h-10 w-10 items-center justify-center rounded-full bg-white"
        >
          <Ionicons name="refresh" size={20} color={colors.ink} />
        </Pressable>
      </View>

      {/* Group trips vs travel buddies */}
      <View className="mx-5 mb-3 flex-row rounded-full bg-white p-1">
        {FILTERS.map((option) => {
          const active = filter === option.value;
          return (
            <Pressable
              key={option.value}
              accessibilityRole="tab"
              accessibilityState={{ selected: active }}
              onPress={() => setFilter(option.value)}
              className={`flex-1 flex-row items-center justify-center rounded-full py-2.5 ${
                active ? 'bg-brand-400' : ''
              }`}
            >
              <Ionicons
                name={option.icon}
                size={15}
                color={active ? colors.ink : colors.muted}
              />
              <Text
                className={`ml-2 text-sm font-semibold ${active ? 'text-ink-900' : 'text-ink-500'}`}
              >
                {option.label}
              </Text>
            </Pressable>
          );
        })}
      </View>

      <View className="flex-1 px-5">
        {loading ? (
          <View className="flex-1 items-center justify-center">
            <ActivityIndicator color={colors.brand} size="large" />
          </View>
        ) : error ? (
          <EmptyState
            icon="cloud-offline-outline"
            title="Could not load the deck"
            description={error}
            actionLabel="Try again"
            onAction={refresh}
          />
        ) : cards.length === 0 ? (
          <EmptyState
            icon={filter === 'GROUP' ? 'people-outline' : 'person-outline'}
            title={
              filter === 'GROUP' ? 'No group trips left right now' : 'No travel buddies left'
            }
            description="You've seen everyone for now. Check back soon — new trips are added every day."
            actionLabel="Refresh"
            onAction={refresh}
          />
        ) : (
          <SwipeDeck
            ref={deckRef}
            cards={cards}
            onSwipe={(target, direction) => void handleSwipe(target, direction)}
            onLowOnCards={maybeLoadMore}
            onReport={openSafetySheet}
            onViewRoster={setRosterTrip}
          />
        )}
      </View>

      {!loading && cards.length > 0 ? (
        <SwipeActions
          onPress={(direction) => deckRef.current?.swipe(direction)}
          likeHint={filter === 'GROUP' ? 'Swipe Right to Join' : 'Swipe Right to Like'}
        />
      ) : (
        <View className="h-24" />
      )}

      <TripRosterSheet trip={rosterTrip} onClose={() => setRosterTrip(null)} />

      <ReportModal
        visible={reportTarget !== null}
        subjectName={
          (reportTarget?.profile_type === 'GROUP'
            ? reportTarget?.trip_title
            : reportTarget?.full_name) ??
          reportTarget?.full_name ??
          'this traveller'
        }
        onClose={() => setReportTarget(null)}
        onSubmit={handleReport}
      />

      <BlockModal
        visible={blockTarget !== null}
        subjectName={
          (blockTarget?.profile_type === 'GROUP'
            ? blockTarget?.trip_title
            : blockTarget?.full_name) ??
          blockTarget?.full_name ??
          'this traveller'
        }
        onClose={() => setBlockTarget(null)}
        onConfirm={handleBlock}
      />

      <MatchOverlay
        visible={match !== null}
        me={profile}
        match={match?.profile ?? null}
        onOpenChat={openChat}
        onKeepExploring={() => setMatch(null)}
      />
    </SafeAreaView>
  );
}
