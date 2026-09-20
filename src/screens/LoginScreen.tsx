import { Ionicons } from '@expo/vector-icons';
import { Kalam_700Bold, useFonts } from '@expo-google-fonts/kalam';
import * as AppleAuthentication from 'expo-apple-authentication';
import { LinearGradient } from 'expo-linear-gradient';
import * as WebBrowser from 'expo-web-browser';
import React, { useEffect, useState } from 'react';
import {
  Alert,
  Image,
  Platform,
  Pressable,
  StyleSheet,
  Text,
  useWindowDimensions,
  View,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import Svg, { Circle, Path } from 'react-native-svg';

import { DevSignIn } from '@/components/auth/DevSignIn';
import { LogoMark } from '@/components/ui/Logo';
import { PRIVACY_POLICY_URL, TERMS_URL } from '@/constants/config';
import { AuthCanceledError, signInWithApple, signInWithGoogle } from '@/services/auth';

type Provider = 'google' | 'apple';

/*
  The photograph. Cropped from the design mockup so the screen could be built
  against the real composition — see the note in the commit: its provenance is
  the mockup tool's, and it should be swapped for a licensed shot before
  release. Nothing else on the screen depends on which photo this is.
*/
const HERO = require('../../assets/hero-sunset.jpg');
/* Country outlines, white on transparent — see scripts/build-world-map.mjs. */
const WORLD_MAP = require('../../assets/world-map.png');
const WORLD_MAP_ASPECT = 1010 / 666;
const HERO_W = 941;
const HERO_H = 398;
/** Where the group of travelers is centred in the source, in source pixels. */
const HERO_FOCUS_X = 375;
/** How wide the four of them are, so the scale can be chosen to fit them all. */
const HERO_GROUP_W = 640;

const PAGE_TOP = '#0A1B2E';
const PAGE_MID = '#123A5C';

/** Linear blend of two hex colours; `t` is 0 at `a`, 1 at `b`. */
function mixHex(a: string, b: string, t: number): string {
  const k = Math.min(1, Math.max(0, t));
  const ch = (i: number) =>
    Math.round(
      parseInt(a.slice(i, i + 2), 16) * (1 - k) + parseInt(b.slice(i, i + 2), 16) * k,
    )
      .toString(16)
      .padStart(2, '0');
  return `#${ch(1)}${ch(3)}${ch(5)}`;
}

function withAlpha(hex: string, alpha: number): string {
  const r = parseInt(hex.slice(1, 3), 16);
  const g = parseInt(hex.slice(3, 5), 16);
  const b = parseInt(hex.slice(5, 7), 16);
  return `rgba(${r},${g},${b},${alpha})`;
}

/** Google's four-colour G, drawn rather than shipped, so it stays crisp. */
function GoogleG({ size = 22 }: { size?: number }) {
  return (
    <Svg width={size} height={size} viewBox="0 0 48 48">
      <Path
        fill="#EA4335"
        d="M24 9.5c3.5 0 6.6 1.2 9 3.6l6.7-6.7C35.6 2.6 30.2 0 24 0 14.6 0 6.5 5.4 2.6 13.3l7.8 6C12.3 13.6 17.7 9.5 24 9.5z"
      />
      <Path
        fill="#4285F4"
        d="M46.5 24.5c0-1.6-.1-3.1-.4-4.5H24v8.5h12.7c-.6 3-2.3 5.5-4.8 7.2l7.5 5.8c4.4-4.1 7.1-10.1 7.1-17z"
      />
      <Path
        fill="#FBBC05"
        d="M10.4 28.7A14.5 14.5 0 0 1 9.5 24c0-1.6.3-3.2.8-4.7l-7.8-6A24 24 0 0 0 0 24c0 3.9.9 7.5 2.6 10.7l7.8-6z"
      />
      <Path
        fill="#34A853"
        d="M24 48c6.5 0 11.9-2.1 15.9-5.8l-7.5-5.8c-2.1 1.4-4.9 2.3-8.4 2.3-6.3 0-11.7-4.1-13.6-9.9l-7.8 6C6.5 42.6 14.6 48 24 48z"
      />
    </Svg>
  );
}

/**
 * A flight path arcing off the top corner, the way the mockup suggests a map
 * without needing one. Faint on purpose: it is texture, not content.
 */
function FlightPath({ width }: { width: number }) {
  return (
    <Svg
      width={width}
      height={260}
      viewBox={`0 0 ${width} 260`}
      style={StyleSheet.absoluteFill}
      pointerEvents="none"
    >
      <Path
        d={`M ${width * 0.66} 150 C ${width * 0.74} 96, ${width * 0.86} 54, ${width + 24} 26`}
        stroke="rgba(255,255,255,0.26)"
        strokeWidth={1.5}
        strokeDasharray="4 7"
        fill="none"
      />
      <Circle cx={width * 0.66} cy={150} r={3} fill="rgba(255,255,255,0.32)" />
    </Svg>
  );
}

function Feature({
  icon,
  label,
}: {
  icon: keyof typeof Ionicons.glyphMap;
  label: string;
}) {
  return (
    <View className="flex-1 items-center px-1">
      <View
        className="h-[62px] w-[62px] items-center justify-center rounded-full"
        style={styles.glass}
      >
        <Ionicons name={icon} size={26} color="#FFFFFF" />
      </View>
      <Text className="mt-2.5 text-center text-[15px] font-medium leading-5 text-white">
        {label}
      </Text>
    </View>
  );
}

function ProviderButton({
  label,
  leading,
  onPress,
  disabled,
  dark = false,
}: {
  label: string;
  leading: React.ReactNode;
  onPress: () => void;
  disabled: boolean;
  dark?: boolean;
}) {
  return (
    <Pressable
      accessibilityRole="button"
      accessibilityLabel={label}
      disabled={disabled}
      onPress={onPress}
      className={`mb-3 h-[58px] flex-row items-center justify-center rounded-2xl ${
        dark ? 'bg-black' : 'bg-white'
      } ${disabled ? 'opacity-60' : ''}`}
      style={styles.buttonShadow}
    >
      {leading}
      <Text
        className={`ml-3.5 text-[17px] font-semibold ${dark ? 'text-white' : 'text-ink-900'}`}
      >
        {label}
      </Text>
    </Pressable>
  );
}

export function LoginScreen() {
  const { width, height } = useWindowDimensions();
  const [fontsLoaded] = useFonts({ Kalam_700Bold });
  const [pending, setPending] = useState<Provider | null>(null);
  const [appleAvailable, setAppleAvailable] = useState(false);

  useEffect(() => {
    if (Platform.OS !== 'ios') return;
    void AppleAuthentication.isAvailableAsync().then(setAppleAvailable);
  }, []);

  // A successful sign-in flips the auth state and the navigator swaps screens,
  // so there is nothing to navigate to here.
  const handle = async (provider: Provider) => {
    setPending(provider);
    try {
      if (provider === 'google') {
        await signInWithGoogle();
      } else {
        await signInWithApple();
      }
    } catch (error) {
      if (!(error instanceof AuthCanceledError)) {
        Alert.alert(
          'Could not sign in',
          error instanceof Error ? error.message : 'Please try again.',
        );
      }
    } finally {
      setPending(null);
    }
  };

  const openLink = (url: string) => {
    void WebBrowser.openBrowserAsync(url);
  };

  // The handwritten accents fall back to an italic until the face arrives;
  // the screen never waits on a font.
  const script = fontsLoaded
    ? { fontFamily: 'Kalam_700Bold' }
    : { fontStyle: 'italic' as const, fontWeight: '600' as const };

  /*
    The photograph is a wide band (941x398) with the four travelers spanning
    roughly x 60-690, so their centre sits at 40% of its width, not 50%.
    `cover` on a portrait container would centre-crop and cut two of them off.
    Instead the height is chosen, the width follows from the aspect, and the
    image is panned so the group lands in the middle of the screen. At the
    default height all four fit inside a 393pt screen with the sunset above
    them; the buttons then overlay their laps and the rock, as in the design.
  */
  const heroScale = (width - 12) / HERO_GROUP_W;
  const heroHeight = Math.round(HERO_H * heroScale);
  const heroWidth = HERO_W * heroScale;
  const heroLeft = width / 2 - HERO_FOCUS_X * heroScale;
  /*
    Anchored above the lower stack rather than to the screen edge, so the
    travelers' heads and shoulders show between the features and the first
    button and the rock runs behind it — the design's split — instead of the
    whole photograph disappearing under the buttons. Below the photo the page
    colour takes over, which is where the second button and the legal line sit.
  */
  const heroBottom = appleAvailable ? 190 : 122;
  /*
    The page behind the photo is a gradient, so a fade that ends in a fixed
    colour meets it with a faint seam wherever the page is not exactly that
    colour. Each fade ends in the page's own colour at that edge instead.
  */
  const heroTopY = height - heroBottom - heroHeight;
  const pageAtTop = mixHex(PAGE_TOP, PAGE_MID, heroTopY / height);
  const pageAtBottom = mixHex(PAGE_TOP, PAGE_MID, (height - heroBottom) / height);

  return (
    <View className="flex-1" style={{ backgroundColor: PAGE_TOP }}>
      <LinearGradient
        colors={[PAGE_TOP, PAGE_MID]}
        style={StyleSheet.absoluteFill}
        pointerEvents="none"
      />

      <View
        style={[styles.hero, { height: heroHeight, bottom: heroBottom }]}
        pointerEvents="none"
        accessibilityElementsHidden
      >
        <Image
          source={HERO}
          style={{ position: 'absolute', left: heroLeft, top: 0, width: heroWidth, height: heroHeight }}
        />
        {/* Sky into page colour at the top; a touch of depth under the buttons. */}
        <LinearGradient
          colors={[pageAtTop, pageAtTop, withAlpha(pageAtTop, 0.7), withAlpha(pageAtTop, 0)]}
          locations={[0, 0.12, 0.5, 1]}
          style={styles.heroFadeTop}
        />
        <LinearGradient
          colors={[withAlpha(pageAtBottom, 0), withAlpha(pageAtBottom, 0.7), pageAtBottom]}
          locations={[0, 0.6, 1]}
          style={styles.heroFadeBottom}
        />
      </View>

      <View
        style={[
          styles.worldMap,
          /*
            Twice the screen width, anchored so Europe (53% across the map)
            lands at 61% of the screen beside the wordmark, which puts Africa
            across the middle-right third at a size you can actually read —
            the design's placement. The western hemisphere is then off to the
            left and fades out before the logo tile.
          */
          {
            width: width * 2,
            height: (width * 2) / WORLD_MAP_ASPECT,
            right: -width * 0.55,
          },
        ]}
        pointerEvents="none"
        accessibilityElementsHidden
      >
        <Image
          source={WORLD_MAP}
          style={styles.worldMapImage}
          resizeMode="stretch"
        />
        {/* Downward: gone by the subtitle. Leftward: gone before the tile. */}
        <LinearGradient
          colors={['rgba(10,27,46,0)', 'rgba(10,27,46,0)', PAGE_TOP]}
          locations={[0, 0.5, 0.82]}
          style={StyleSheet.absoluteFill}
        />
        <LinearGradient
          colors={[PAGE_TOP, 'rgba(10,27,46,0)']}
          start={{ x: 0, y: 0 }}
          end={{ x: 1, y: 0 }}
          locations={[0.3, 0.46]}
          style={StyleSheet.absoluteFill}
        />
      </View>

      <View style={styles.flightPath} pointerEvents="none">
        <FlightPath width={width} />
        <Ionicons
          name="airplane"
          size={28}
          color="rgba(255,255,255,0.32)"
          style={styles.plane}
        />
      </View>

      <SafeAreaView className="flex-1 px-6" edges={['top', 'bottom']}>
        <View className="mt-4 flex-row items-center">
          <View style={styles.tileShadow}>
            <LogoMark size={64} shape="tile" />
          </View>
          <View className="ml-4">
            <Text className="text-[34px] font-extrabold leading-[38px] text-white">
              RoamMate
            </Text>
            <Text className="text-[15px] text-white/85">Travel Better, Together</Text>
          </View>
        </View>

        <View className="mt-9">
          <Text className="text-[40px] font-extrabold leading-[46px] text-white">
            Swipe solo.
          </Text>
          <Text className="text-[40px] font-extrabold leading-[46px] text-white">
            Join <Text style={styles.accent}>group trips.</Text>
          </Text>

          <View style={styles.scriptTopRight} className="absolute -right-1 -top-7 items-end">
            <Text
              style={script}
              className="text-right text-[17px] leading-[19px] text-brand-100"
            >
              Good{'\n'}People{'\n'}Further{'\n'}Places
            </Text>
            <Svg width={40} height={10} viewBox="0 0 40 10" style={styles.swash}>
              <Path
                d="M2 6 C 11 2, 23 9, 38 3"
                stroke="#A5F3FC"
                strokeWidth={1.6}
                strokeLinecap="round"
                fill="none"
              />
            </Svg>
          </View>
        </View>

        <Text className="mt-4 pr-2 text-[17px] leading-6 text-white/85">
          Meet travel groups and like-minded travelers — split costs, keep the freedom.
        </Text>

        <View className="mt-7 flex-row">
          <Feature icon="people" label={'Swipe\ngroup trips'} />
          <Feature icon="person" label={'Find travel\nbuddies'} />
          <Feature icon="airplane" label={'Make real\nconnections'} />
        </View>

        <View className="flex-1" />

        <View className="pb-1">
          <ProviderButton
            label="Continue with Google"
            leading={<GoogleG />}
            onPress={() => handle('google')}
            disabled={pending !== null}
          />

          {appleAvailable ? (
            <ProviderButton
              label="Continue with Apple"
              leading={<Ionicons name="logo-apple" size={24} color="#FFFFFF" />}
              onPress={() => handle('apple')}
              disabled={pending !== null}
              dark
            />
          ) : null}

          {__DEV__ ? <DevSignIn /> : null}

          <Text className="mt-2 px-4 text-center text-[13px] leading-[18px] text-white/70">
            By continuing you agree to our{' '}
            <Text className="font-semibold text-brand-300" onPress={() => openLink(TERMS_URL)}>
              Terms of Service
            </Text>{' '}
            and{' '}
            <Text
              className="font-semibold text-brand-300"
              onPress={() => openLink(PRIVACY_POLICY_URL)}
            >
              Privacy Policy
            </Text>
            . RoamMate is 18+.
          </Text>
        </View>
      </SafeAreaView>
    </View>
  );
}

const styles = StyleSheet.create({
  hero: {
    position: 'absolute',
    left: 0,
    right: 0,
  },
  heroFadeTop: {
    position: 'absolute',
    left: 0,
    right: 0,
    top: 0,
    height: '55%',
  },
  heroFadeBottom: {
    position: 'absolute',
    left: 0,
    right: 0,
    bottom: 0,
    height: '48%',
  },
  worldMap: {
    position: 'absolute',
    top: -104,
    opacity: 0.16,
  },
  worldMapImage: {
    width: '100%',
    height: '100%',
  },
  swash: {
    marginTop: 1,
    marginRight: 2,
  },
  flightPath: {
    position: 'absolute',
    top: 0,
    left: 0,
    right: 0,
    height: 260,
  },
  plane: {
    // On the path, not beside it: the curve passes through roughly (w-58, 78)
    // and climbs at about 35° there, so the plane sits at that point and
    // banks to match.
    position: 'absolute',
    right: 44,
    top: 62,
    transform: [{ rotate: '-35deg' }],
  },
  accent: {
    color: '#7FE7F5',
  },
  scriptTopRight: {
    transform: [{ rotate: '-10deg' }, { skewX: '-12deg' }],
  },
  glass: {
    backgroundColor: 'rgba(255,255,255,0.14)',
    borderWidth: 1.5,
    borderColor: 'rgba(255,255,255,0.32)',
  },
  tileShadow: {
    shadowColor: '#000',
    shadowOpacity: 0.35,
    shadowRadius: 10,
    shadowOffset: { width: 0, height: 4 },
  },
  buttonShadow: {
    shadowColor: '#000',
    shadowOpacity: 0.25,
    shadowRadius: 8,
    shadowOffset: { width: 0, height: 3 },
  },
});
