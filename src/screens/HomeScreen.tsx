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
import {
  countActiveFilters,
  DeckFilters,
  type DeckFilterValues,
  EMPTY_FILTERS,
} from '@/components/deck/DeckFilters';
import { ReportModal } from '@/components/ReportModal';
import { MatchOverlay } from '@/components/swipe/MatchOverlay';
import { SwipeActions } from '@/components/swipe/SwipeActions';
import { SwipeDeck, type SwipeDeckHandle } from '@/components/swipe/SwipeDeck';
import { OrganizerHome } from '@/components/trip/OrganizerHome';
import { TripRosterSheet } from '@/components/trip/TripRosterSheet';
import { VoteRuleExplainer } from '@/components/trip/VoteRuleExplainer';
import { EmptyState } from '@/components/ui/EmptyState';
import { Logo } from '@/components/ui/Logo';
import { BUDDY_MATCHING_ENABLED, PLUS_ENABLED } from '@/constants/config';
import { colors } from '@/constants/theme';
import { useAuth } from '@/context/AuthContext';
import { useDeck } from '@/hooks/useDeck';
import type { RootStackParamList } from '@/navigation/types';
import { EVENTS, track } from '@/services/analytics';
import { isDailyLikeLimit } from '@/services/billing';
import { blockUser, reportAndBlock, reportUser } from '@/services/moderation';
import { recordSwipe } from '@/services/swipes';
import type { ProfileRow, ProfileType, ReportReason, SwipeDirection } from '@/types/database';

type Navigation = NativeStackNavigationProp<RootStackParamList>;

const FILTERS: { value: ProfileType; label: string; icon: keyof typeof Ionicons.glyphMap }[] = [
  { value: 'GROUP', label: 'Trips', icon: 'people' },
  // Withdrawn for the first release — see constants/config.ts.
  ...(BUDDY_MATCHING_ENABLED
    ? [{ value: 'SOLO' as ProfileType, label: 'Travelers', icon: 'person' as keyof typeof Ionicons.glyphMap }]
    : []),
];

/** The same two slots, meaning something else when the viewer is the trip. */
const ORGANIZER_TABS: typeof FILTERS = [
  { value: 'GROUP', label: 'Your trip', icon: 'people' },
  { value: 'SOLO', label: 'Find travelers', icon: 'person' },
];

/**
 * Supabase rejects with a plain object rather than an Error, so an
 * `instanceof Error` test falls through to whatever the fallback says. The old
 * fallback blamed the connection, which turned every permanent rule into
 * "check your connection and try again" — an organizer swiping on a deck they
 * were never allowed to swipe on got that message forever.
 */
function swipeMessage(error: unknown): string {
  if (error instanceof Error && error.message) return error.message;
  if (error && typeof error === 'object') {
    const shape = error as { message?: unknown; details?: unknown; hint?: unknown };
    for (const field of [shape.message, shape.details, shape.hint]) {
      if (typeof field === 'string' && field.trim()) return field;
    }
  }
  return 'Check your connection and try again.';
}

interface MatchState {
  profile: ProfileRow;
  /** Null while the crew has not swiped back yet, so there is no chat to open. */
  matchId: string | null;
  pending: boolean;
}

export function HomeScreen() {
  const navigation = useNavigation<Navigation>();
  const { userId, profile } = useAuth();

  /*
    A trip organizer is not shopping for trips: their first tab is their own
    trip, and the only deck that means anything to them is travelers. Groups
    used to get the same two decks as everybody else, including a Group Trips
    deck whose every swipe the database refused.
  */
  const viewerIsGroup = profile?.profile_type === 'GROUP';
  const [filter, setFilter] = useState<ProfileType>(viewerIsGroup ? 'SOLO' : 'GROUP');
  const [match, setMatch] = useState<MatchState | null>(null);
  const [reportTarget, setReportTarget] = useState<ProfileRow | null>(null);
  const [blockTarget, setBlockTarget] = useState<ProfileRow | null>(null);
  const [rosterTrip, setRosterTrip] = useState<ProfileRow | null>(null);
  const [filters, setFilters] = useState<DeckFilterValues>(EMPTY_FILTERS);
  const [filtersOpen, setFiltersOpen] = useState(false);
  const deckRef = useRef<SwipeDeckHandle>(null);

  const { cards, loading, error, consumeTop, restoreTop, maybeLoadMore, refresh } = useDeck(
    filter,
    filters,
  );

  const activeFilters = countActiveFilters(filters);

  const handleSwipe = useCallback(
    async (target: ProfileRow, direction: SwipeDirection) => {
      // Remove the card straight away — the deck should never feel like it is
      // waiting on the network.
      consumeTop(target.id);

      if (!userId) return;

      try {
        const result = await recordSwipe({ swiperId: userId, target, direction });

        track(
          EVENTS.swipe,
          { direction, target_type: target.profile_type, matched: result.matched },
          userId,
        );

        // A trip's like is a proposal until the crew agrees, so the deck must
        // not imply it landed. This used to be an Alert.alert while the solo
        // side got the designed overlay — the weaker treatment sitting on the
        // one moment that makes this app not a dating app. Same component now.
        if (viewerIsGroup && direction === 'LIKE' && !result.matched) {
          track(EVENTS.tripInviteProposed, { solo_id: target.id }, userId);
          setMatch({ profile: target, matchId: null, pending: true });
        }

        // Swiping right on a trip no longer matches on the spot: the crew has
        // to swipe back. Without this the card simply vanished and nothing
        // told the traveler anything had happened at all.
        if (!viewerIsGroup && direction === 'LIKE' && !result.matched
            && target.profile_type === 'GROUP') {
          setMatch({ profile: target, matchId: null, pending: true });
        }

        if (result.matched && result.matchId) {
          track(
            EVENTS.matched,
            { target_type: target.profile_type, instant: false },
            userId,
          );
          if (target.profile_type === 'GROUP') {
            track(EVENTS.tripJoined, { group_id: target.id }, userId);
          }
          setMatch({ profile: target, matchId: result.matchId, pending: false });
        }
      } catch (swipeError) {
        // The card was removed optimistically and the write did not land, so
        // put it back rather than quietly dropping the profile from the deck.
        restoreTop(target);

        // Running out of likes is not a failure to apologize for — it is the
        // moment the upgrade is worth something.
        if (isDailyLikeLimit(swipeError)) {
          // Migration 47 put this bar out of reach, so reaching it means a
          // script, not a traveler. There is nothing to upsell either way.
          if (PLUS_ENABLED) {
            track(EVENTS.paywallShown, { reason: 'likes' }, userId);
            navigation.navigate('Paywall', { reason: 'likes' });
            return;
          }
          Alert.alert(
            "That's a lot of swiping",
            'You have hit the daily limit. It resets tomorrow.',
          );
          return;
        }

        Alert.alert('That swipe did not save', swipeMessage(swipeError));
      }
    },
    [userId, consumeTop, restoreTop, navigation, viewerIsGroup],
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
      'this traveler';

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
    // Nothing to open while the crew has not swiped back; the overlay offers
    // no chat button in that state, so this is belt and braces.
    if (!match?.matchId) return;
    const { profile: matched, matchId } = match;
    setMatch(null);
    navigation.navigate('Chat', {
      matchId,
      partnerId: matched.id,
      partnerName:
        (matched.profile_type === 'GROUP' ? matched.trip_title : matched.full_name) ??
        matched.full_name ??
        'Traveler',
      partnerAvatar: matched.avatar_url,
    });
  };

  return (
    <SafeAreaView className="flex-1 bg-ink-100" edges={['top']}>
      <View className="flex-row items-center justify-between px-5 pb-3 pt-1">
        <Logo size="md" />
        <View className="flex-row items-center">
          <Pressable
            accessibilityRole="button"
            accessibilityLabel="Refresh deck"
            onPress={refresh}
            className="mr-2 h-10 w-10 items-center justify-center rounded-full bg-white"
          >
            <Ionicons name="refresh" size={20} color={colors.ink} />
          </Pressable>

          <Pressable
            accessibilityRole="button"
            accessibilityLabel={
              activeFilters > 0 ? `Filters, ${activeFilters} active` : 'Filters'
            }
            onPress={() => setFiltersOpen(true)}
            className={`h-10 flex-row items-center justify-center rounded-full px-3 ${
              activeFilters > 0 ? 'bg-brand-400' : 'bg-white'
            }`}
          >
            <Ionicons name="options-outline" size={19} color={colors.ink} />
            {activeFilters > 0 ? (
              <Text className="ml-1.5 text-sm font-bold text-ink-900">{activeFilters}</Text>
            ) : null}
          </Pressable>
        </View>
      </View>

      {/* Group trips vs travel buddies — or, for a trip, its own trip vs people.
          With buddy matching withdrawn a solo traveler has one option, and a
          switcher with one tab reads as a broken control. */}
      <View
        className="mx-5 mb-3 flex-row rounded-full bg-white p-1"
        style={(viewerIsGroup ? ORGANIZER_TABS : FILTERS).length < 2 ? { display: 'none' } : undefined}
      >
        {(viewerIsGroup ? ORGANIZER_TABS : FILTERS).map((option) => {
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
        {/* A reviewer — and a first-time traveler — meets the deck before
            they meet a trip. Without this the crew vote is invisible until
            somebody has already joined something. */}
        {!viewerIsGroup && filter === 'GROUP' && !loading && !error && cards.length > 0 ? (
          <VoteRuleExplainer dismissible variant="joiner" />
        ) : null}
        {viewerIsGroup && filter === 'GROUP' && profile ? (
          <OrganizerHome
            profile={profile}
            onViewRoster={() => setRosterTrip(profile)}
            onEditTrip={() => navigation.navigate('EditProfile')}
            onOpenMessages={() => navigation.navigate('Main', { screen: 'Messages' })}
          />
        ) : loading ? (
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
            onViewRoster={(trip) => {
              track(EVENTS.rosterOpened, { group_id: trip.id }, userId);
              setRosterTrip(trip);
            }}
          />
        )}
      </View>

      {/* No deck under the organizer's trip pane, so no buttons for it either. */}
      {!loading && cards.length > 0 && !(viewerIsGroup && filter === 'GROUP') ? (
        <SwipeActions
          onPress={(direction) => deckRef.current?.swipe(direction)}
          likeHint={filter === 'GROUP' ? 'Swipe Right to Join' : 'Swipe Right to Propose'}
          likeIcon={filter === 'GROUP' ? 'checkmark' : 'person-add'}
          likeLabel={filter === 'GROUP' ? 'Join this trip' : 'Propose this traveler'}
        />
      ) : (
        <View className="h-24" />
      )}

      <DeckFilters
        visible={filtersOpen}
        value={filters}
        applyLabel={filter === 'GROUP' ? 'Show trips' : 'Show travelers'}
        onApply={(next) => {
          setFilters(next);
          setFiltersOpen(false);
          track(
            EVENTS.filtersApplied,
            {
              has_destination: Boolean(next.destination.trim()),
              has_dates: Boolean(next.startAfter),
              budgets: next.budgets.length,
            },
            userId,
          );
        }}
        onClose={() => setFiltersOpen(false)}
        onUpgrade={() => {
          setFiltersOpen(false);
          track(EVENTS.paywallShown, { reason: 'filters' }, userId);
          navigation.navigate('Paywall', { reason: 'filters' });
        }}
      />

      <TripRosterSheet trip={rosterTrip} onClose={() => setRosterTrip(null)} />

      <ReportModal
        visible={reportTarget !== null}
        subjectName={
          (reportTarget?.profile_type === 'GROUP'
            ? reportTarget?.trip_title
            : reportTarget?.full_name) ??
          reportTarget?.full_name ??
          'this traveler'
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
          'this traveler'
        }
        onClose={() => setBlockTarget(null)}
        onConfirm={handleBlock}
      />

      <MatchOverlay
        visible={match !== null}
        me={profile}
        match={match?.profile ?? null}
        pending={match?.pending ?? false}
        onOpenChat={openChat}
        onKeepExploring={() => setMatch(null)}
      />
    </SafeAreaView>
  );
}
