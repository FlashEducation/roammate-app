import { Ionicons } from '@expo/vector-icons';
import * as Haptics from 'expo-haptics';
import React, { useCallback, useEffect, useImperativeHandle, useMemo } from 'react';
import { Dimensions, Platform, Pressable, StyleSheet, Text, View } from 'react-native';
import { Gesture, GestureDetector } from 'react-native-gesture-handler';
import Animated, {
  Extrapolation,
  interpolate,
  runOnJS,
  useAnimatedStyle,
  useSharedValue,
  withSpring,
  withTiming,
} from 'react-native-reanimated';

import { ProfileCard } from '@/components/swipe/ProfileCard';
import { SWIPE_THRESHOLD_RATIO } from '@/constants/theme';
import type { ProfileRow, SwipeDirection } from '@/types/database';

const { width: SCREEN_WIDTH } = Dimensions.get('window');
const SWIPE_THRESHOLD = SCREEN_WIDTH * SWIPE_THRESHOLD_RATIO;
const FLING_VELOCITY = 800;

const STAMP_BASE = { position: 'absolute', top: 80 } as const;

/**
 * Registered styles rather than object literals.
 *
 * Every card in the deck used to be handed the *same* literal as the first
 * entry of its style array. Reanimated writes into the styles it is given, so
 * one shared object serving several Animated.Views ends up with the cards
 * fighting over it — the card lays out 0pt tall and the deck looks empty while
 * it still holds cards. A StyleSheet entry is stable and is not mutated.
 */
const styles = StyleSheet.create({
  fill: {
    position: 'absolute',
    top: 0,
    left: 0,
    right: 0,
    bottom: 0,
  },
  /** Always above every back card, whatever order React mounts them in. */
  topCard: {
    zIndex: 10,
  },
});

export interface SwipeDeckHandle {
  /** Drives a swipe from the Like / Pass buttons. */
  swipe: (direction: SwipeDirection) => void;
}

interface SwipeDeckProps {
  cards: ProfileRow[];
  onSwipe: (profile: ProfileRow, direction: SwipeDirection) => void;
  /** Called when the queue is running low so the next page can load. */
  onLowOnCards?: () => void;
  /** Opens the safety sheet for the card on top. */
  onReport?: (profile: ProfileRow) => void;
  /** Opens the roster for the card on top. */
  onViewRoster?: (profile: ProfileRow) => void;
}

/**
 * Gesture-driven card deck.
 *
 * Right = Like (a request to join for group trips), left = Pass. Only the top
 * card responds to gestures; the two behind it scale up as it leaves.
 */
export const SwipeDeck = React.forwardRef<SwipeDeckHandle, SwipeDeckProps>(function SwipeDeck(
  { cards, onSwipe, onLowOnCards, onReport, onViewRoster },
  ref,
) {
  const translateX = useSharedValue(0);
  const translateY = useSharedValue(0);

  const visible = useMemo(() => cards.slice(0, 3), [cards]);
  const top = visible[0];

  const reset = useCallback(() => {
    translateX.value = 0;
    translateY.value = 0;
  }, [translateX, translateY]);

  /**
   * Whatever happened to the card that just left, the one arriving starts
   * centred.
   *
   * These offsets are shared values, so they outlive the card they belonged
   * to: the fly-out parks them a screen and a half to the right and only
   * `commit` puts them back. Anything that stops `commit` short leaves every
   * later card rendering off-screen — a deck that looks empty while the deck
   * still holds cards.
   */
  useEffect(() => {
    translateX.value = 0;
    translateY.value = 0;
  }, [top?.id, translateX, translateY]);

  const commit = useCallback(
    (direction: SwipeDirection) => {
      if (!top) return;
      if (Platform.OS !== 'web') {
        void Haptics.impactAsync(
          direction === 'LIKE'
            ? Haptics.ImpactFeedbackStyle.Medium
            : Haptics.ImpactFeedbackStyle.Light,
        );
      }
      onSwipe(top, direction);
      reset();

      if (cards.length <= 4) onLowOnCards?.();
    },
    [top, onSwipe, reset, cards.length, onLowOnCards],
  );

  const flyOut = useCallback(
    (direction: SwipeDirection) => {
      if (!top) return;
      const destination = direction === 'LIKE' ? SCREEN_WIDTH * 1.5 : -SCREEN_WIDTH * 1.5;
      translateX.value = withTiming(destination, { duration: 220 }, (finished) => {
        if (finished) runOnJS(commit)(direction);
      });
    },
    [top, translateX, commit],
  );

  useImperativeHandle(ref, () => ({ swipe: flyOut }), [flyOut]);

  const pan = useMemo(
    () =>
      Gesture.Pan()
        .enabled(Boolean(top))
        .onUpdate((event) => {
          translateX.value = event.translationX;
          translateY.value = event.translationY;
        })
        .onEnd((event) => {
          const shouldSwipe =
            Math.abs(event.translationX) > SWIPE_THRESHOLD ||
            Math.abs(event.velocityX) > FLING_VELOCITY;

          if (!shouldSwipe) {
            translateX.value = withSpring(0, { damping: 18, stiffness: 180 });
            translateY.value = withSpring(0, { damping: 18, stiffness: 180 });
            return;
          }

          const direction: SwipeDirection = event.translationX > 0 ? 'LIKE' : 'PASS';
          const destination = direction === 'LIKE' ? SCREEN_WIDTH * 1.5 : -SCREEN_WIDTH * 1.5;

          translateY.value = withTiming(event.translationY, { duration: 200 });
          translateX.value = withTiming(destination, { duration: 200 }, (finished) => {
            if (finished) runOnJS(commit)(direction);
          });
        }),
    [top, translateX, translateY, commit],
  );

  const topCardStyle = useAnimatedStyle(() => ({
    transform: [
      { translateX: translateX.value },
      { translateY: translateY.value },
      {
        rotate: `${interpolate(
          translateX.value,
          [-SCREEN_WIDTH, 0, SCREEN_WIDTH],
          [-12, 0, 12],
          Extrapolation.CLAMP,
        )}deg`,
      },
    ],
  }));

  const likeStampStyle = useAnimatedStyle(() => ({
    opacity: interpolate(translateX.value, [0, SWIPE_THRESHOLD], [0, 1], Extrapolation.CLAMP),
  }));

  const passStampStyle = useAnimatedStyle(() => ({
    opacity: interpolate(translateX.value, [-SWIPE_THRESHOLD, 0], [1, 0], Extrapolation.CLAMP),
  }));

  const secondCardStyle = useAnimatedStyle(() => {
    const progress = interpolate(
      Math.abs(translateX.value),
      [0, SWIPE_THRESHOLD],
      [0, 1],
      Extrapolation.CLAMP,
    );
    return {
      transform: [{ scale: 0.94 + progress * 0.06 }, { translateY: 14 - progress * 14 }],
      opacity: 0.85 + progress * 0.15,
    };
  });

  if (!top) return null;

  return (
    <View className="flex-1">
      {/*
        Back cards, furthest first.

        Stacking is set with an explicit zIndex rather than left to the order
        the views are declared in. React reuses and reorders these views as
        cards are consumed, and once the native order diverges from the JSX
        order a back card paints over the top card: the traveler sees the
        second profile, swipes land on the first one they cannot see, and
        because back cards render no children the report button vanishes too.
      */}
      {visible
        .slice(1)
        .reverse()
        .map((card, reversedIndex, array) => {
          const isSecond = reversedIndex === array.length - 1;
          return (
            <Animated.View
              key={card.id}
              pointerEvents="none"
              style={[
                styles.fill,
                // Furthest back is drawn first: 1 for the last card, 2 for the second.
                { zIndex: reversedIndex + 1 },
                { transform: [{ scale: 0.88 }, { translateY: 26 }], opacity: 0.7 },
                isSecond ? secondCardStyle : undefined,
              ]}
            >
              <ProfileCard profile={card} />
            </Animated.View>
          );
        })}

      <GestureDetector gesture={pan}>
        <Animated.View
          // Keyed on the card so React mounts a fresh view for each one. The
          // back cards are keyed and this one was not, so React recycled a back
          // card's native view for the top card and it kept that view's place
          // in the native order — the second profile painted over the first.
          key={top.id}
          style={[styles.fill, styles.topCard, topCardStyle]}
        >
          <ProfileCard profile={top} onViewRoster={onViewRoster}>
            {/* Reporting has to be reachable wherever a profile is shown, not
                only once a conversation exists (App Store Guideline 1.2). */}
            {onReport ? (
              <Pressable
                accessibilityRole="button"
                accessibilityLabel={`Report or block ${top.full_name ?? 'this traveler'}`}
                onPress={() => onReport(top)}
                hitSlop={10}
                className="absolute bottom-3 right-4 h-9 w-9 items-center justify-center rounded-full bg-ink-900/55"
              >
                <Ionicons name="flag-outline" size={16} color="#FFFFFF" />
              </Pressable>
            ) : null}

            {/* Stamps keep their visuals on a plain View so Reanimated owns the
                animated `style` prop outright. */}
            <Animated.View
              pointerEvents="none"
              style={[
                STAMP_BASE,
                { left: 20, transform: [{ rotate: '-14deg' }] },
                likeStampStyle,
              ]}
            >
              <View className="rounded-xl border-4 border-brand-400 bg-brand-400/25 px-4 py-2">
                <Text className="text-2xl font-extrabold tracking-widest text-brand-300">
                  LIKE!
                </Text>
              </View>
            </Animated.View>

            <Animated.View
              pointerEvents="none"
              style={[
                STAMP_BASE,
                { right: 20, transform: [{ rotate: '14deg' }] },
                passStampStyle,
              ]}
            >
              <View className="rounded-xl border-4 border-pass bg-pass/25 px-4 py-2">
                <Text className="text-2xl font-extrabold tracking-widest text-pass">PASS</Text>
              </View>
            </Animated.View>
          </ProfileCard>
        </Animated.View>
      </GestureDetector>
    </View>
  );
});
