import React from 'react';
import { Text, View } from 'react-native';
import Svg, { Circle, Defs, G, LinearGradient, Path, Rect, Stop } from 'react-native-svg';

/**
 * The RoamSquad mark: a cyan suitcase carrying a plane, inside a navy disc.
 *
 * Drawn as vector rather than shipped as a bitmap so it stays sharp at every
 * size the app uses it — a 28pt header tile and a 96pt login lockup come from
 * the same geometry — and so the app icon can be generated from this same
 * source instead of drifting away from it.
 */
export function LogoMark({
  size = 40,
  shape = 'disc',
}: {
  size?: number;
  /**
   * `disc` is the in-app mark. `tile` is the app-icon treatment — a rounded
   * square on a lighter blue — used where the mark stands in for the icon,
   * as on the sign-in screen.
   */
  shape?: 'disc' | 'tile';
}) {
  return (
    <Svg width={size} height={size} viewBox="0 0 100 100">
      <Defs>
        <LinearGradient id="roammateDisc" x1="0" y1="0" x2="1" y2="1">
          <Stop offset="0" stopColor="#16304F" />
          <Stop offset="0.55" stopColor="#24557F" />
          <Stop offset="1" stopColor="#2F6C96" />
        </LinearGradient>
        <LinearGradient id="roammateTile" x1="0" y1="0" x2="1" y2="1">
          <Stop offset="0" stopColor="#2B7FB8" />
          <Stop offset="1" stopColor="#4FC3E6" />
        </LinearGradient>
      </Defs>

      {shape === 'tile' ? (
        <Rect x="0" y="0" width="100" height="100" rx="24" fill="url(#roammateTile)" />
      ) : (
        <Circle cx="50" cy="50" r="50" fill="url(#roammateDisc)" />
      )}

      {/* A grip on top of the case, not a shackle. */}
      <Rect x="44" y="26" width="12" height="9" rx="3" fill="#FFFFFF" />

      <Rect x="33" y="33" width="34" height="37" rx="8" fill="#5FE3F2" />
      <Rect x="37" y="70" width="5.5" height="5.5" rx="2.2" fill="#5FE3F2" />
      <Rect x="57.5" y="70" width="5.5" height="5.5" rx="2.2" fill="#5FE3F2" />

      {/* The plane fills most of the case face — it is the subject, not a stamp. */}
      <G transform="translate(50 51.5) rotate(42) scale(1.18) translate(-12 -12)">
        <Path
          d="M21 16v-2l-8-5V3.5a1.5 1.5 0 0 0-3 0V9l-8 5v2l8-2.5V19l-2 1.5V22l3.5-1 3.5 1v-1.5L13 19v-5.5z"
          fill="#16304F"
        />
      </G>
    </Svg>
  );
}

/** The mark plus the name, as it appears on Login and the Discover header. */
export function Logo({
  size = 'md',
  tone = 'dark',
  showTagline = false,
}: {
  size?: 'sm' | 'md' | 'lg';
  tone?: 'dark' | 'light';
  showTagline?: boolean;
}) {
  const mark = size === 'lg' ? 72 : size === 'md' ? 40 : 30;
  const title = size === 'lg' ? 'text-4xl' : size === 'md' ? 'text-xl' : 'text-base';
  const titleColor = tone === 'dark' ? 'text-ink-900' : 'text-white';
  const taglineColor = tone === 'dark' ? 'text-ink-500' : 'text-brand-100';

  return (
    <View className="flex-row items-center">
      <LogoMark size={mark} />
      <View className="ml-3">
        <Text className={`${title} font-extrabold tracking-tight ${titleColor}`}>RoamSquad</Text>
        {showTagline ? (
          <Text className={`text-xs font-medium ${taglineColor}`}>Travel Better, Together</Text>
        ) : null}
      </View>
    </View>
  );
}
