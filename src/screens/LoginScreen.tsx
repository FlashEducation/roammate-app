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
  ScrollView,
  StyleSheet,
  Text,
  useWindowDimensions,
  View,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import Svg, { Circle, Path } from 'react-native-svg';

import { DevSignIn } from '@/components/auth/DevSignIn';
import { EmailAuthSheet, type EmailAuthMode } from '@/components/auth/EmailAuthSheet';
import { LogoMark } from '@/components/ui/Logo';
import { PRIVACY_POLICY_URL, TERMS_URL } from '@/constants/config';
import { useDesktop } from '@/lib/useDesktop';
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
/** 398 rows of photograph under 250 of synthesised sky — see scripts/extend-hero-sky.py. */
const HERO_H = 648;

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

/*
  The flight path is a single quadratic arch, and the plane sits ON it: both
  are computed from the same three points so they cannot drift apart. The arch
  rises from behind the headline, peaks over Europe, and comes back down off
  the right edge — a great circle, the way the design draws it.
*/
const ARCH_T = 0.38; // where along the arch the plane is, 0..1

/*
  Measured off the design: the arch begins just right of "solo.", peaks over
  Europe a little below the wordmark's baseline, and leaves the screen at the
  right edge at about the height it started — a short, high arc, not a sweep
  across the whole header.
*/
function archPoints(width: number) {
  return {
    p0: { x: width * 0.56, y: 152 },
    p1: { x: width * 0.84, y: 18 },
    p2: { x: width * 1.1, y: 150 },
  };
}

/** Position and heading of the plane at ARCH_T along the arch. */
function planeOnArch(width: number) {
  const { p0, p1, p2 } = archPoints(width);
  const t = ARCH_T;
  const u = 1 - t;
  const x = u * u * p0.x + 2 * u * t * p1.x + t * t * p2.x;
  const y = u * u * p0.y + 2 * u * t * p1.y + t * t * p2.y;
  const dx = 2 * u * (p1.x - p0.x) + 2 * t * (p2.x - p1.x);
  const dy = 2 * u * (p1.y - p0.y) + 2 * t * (p2.y - p1.y);
  /*
    The offset is measured, not assumed: Ionicons' airplane glyph does not
    point 45° up-right at rest as its thumbnail suggests. With +45 the plane
    flew the arch backwards, nose up-left on a path rising to the right.
  */
  const heading = (Math.atan2(dy, dx) * 180) / Math.PI;
  return { x, y, rotate: heading + 150 };
}

function FlightPath({ width }: { width: number }) {
  const { p0, p1, p2 } = archPoints(width);
  return (
    <Svg
      width={width}
      height={320}
      viewBox={`0 0 ${width} 320`}
      style={StyleSheet.absoluteFill}
      pointerEvents="none"
    >
      <Path
        d={`M ${p0.x} ${p0.y} Q ${p1.x} ${p1.y} ${p2.x} ${p2.y}`}
        stroke="rgba(160,200,235,0.42)"
        strokeWidth={1.4}
        strokeDasharray="3 6"
        fill="none"
      />
      <Circle cx={p0.x} cy={p0.y} r={3} fill="rgba(160,200,235,0.5)" />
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
        className="h-[58px] w-[58px] items-center justify-center rounded-full"
        style={styles.glass}
      >
        <Ionicons name={icon} size={26} color="#FFFFFF" />
      </View>
      <Text className="mt-2 text-center text-[14px] font-medium leading-[18px] text-white">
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
      className={`mb-2 h-[44px] flex-row items-center justify-center rounded-xl ${
        dark ? 'bg-black' : 'bg-white'
      } ${disabled ? 'opacity-60' : ''}`}
      style={styles.buttonShadow}
    >
      {leading}
      <Text
        className={`ml-3 text-[16px] font-semibold ${dark ? 'text-white' : 'text-ink-900'}`}
      >
        {label}
      </Text>
    </Pressable>
  );
}

export function LoginScreen() {
  const { width, height } = useWindowDimensions();
  const desktop = useDesktop();
  const plane = planeOnArch(width);
  const [fontsLoaded] = useFonts({ Kalam_700Bold });
  const [pending, setPending] = useState<Provider | null>(null);
  const [appleAvailable, setAppleAvailable] = useState(false);
  const [emailMode, setEmailMode] = useState<EmailAuthMode | null>(null);
  /* Starts at a sensible guess so the first frame is close, then measures. */
  const [stackHeight, setStackHeight] = useState(280);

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
    The photograph is shown whole, fitted to the screen's width. An earlier
    pass zoomed in on the four travelers so they filled the width, which
    pushed the sunset — the sun, the clouds, the light on the water — out of
    the top of the frame and left a dark band of hillside. The design shows
    the sky; the people are two-thirds of the width, not all of it.
  */
  const heroScale = width / HERO_W;
  const heroHeight = Math.round(HERO_H * heroScale);
  const heroWidth = width;
  const heroLeft = 0;
  /*
    The photograph is anchored to the measured height of the stack below it,
    not to a constant. Its bottom edge lands just under the top button, so the
    rock tucks behind it as in the design and everyone stays above it.

    Measured because that stack changes height for reasons the layout cannot
    predict — Apple sign-in missing on a simulator or an Android build, the
    development picker present or absent, larger accessibility type wrapping
    the legal line. Every constant I picked by eye was wrong for one of those,
    and the cost of being wrong is the travelers' legs disappearing behind a
    button.
  */
  /*
    No tuck: the photograph's bottom edge meets the top button rather than
    running behind it. The design can overlap there because its crop keeps
    plenty of rock below the handwritten "Same Routes Brighter Stories";
    ours ends a few points under the swash beneath its last line, so any
    overlap at all eats the wording. It clears the button by 10pt instead.
  */
  const heroBottom = stackHeight + 10;
  /*
    The page behind the photo is a gradient, so a fade that ends in a fixed
    colour meets it with a faint seam wherever the page is not exactly that
    colour. Each fade ends in the page's own colour at that edge instead.
  */
  const heroTopY = height - heroBottom - heroHeight;
  const pageAtTop = mixHex(PAGE_TOP, PAGE_MID, heroTopY / height);
  const pageAtBottom = mixHex(PAGE_TOP, PAGE_MID, (height - heroBottom) / height);

  if (desktop) {
    // The website's sign-in page: what Roamsquad is on one side, the way in on the other.
    return (
      <View className="flex-1 overflow-hidden" style={{ backgroundColor: PAGE_TOP }}>
        <Image
          source={HERO}
          style={[StyleSheet.absoluteFill, { width: '100%', height: '100%' }]}
          resizeMode="cover"
        />
        <LinearGradient
          colors={[withAlpha(PAGE_TOP, 0.88), withAlpha(PAGE_MID, 0.45)]}
          style={StyleSheet.absoluteFill}
        />
        <ScrollView contentContainerStyle={styles.wide}>
          <View className="flex-1 pr-12">
            <Text className="text-[52px] font-extrabold leading-[56px] text-white">
              Swipe solo.{'\n'}Join <Text style={styles.accent}>group trips.</Text>
            </Text>
            <Text className="mt-5 max-w-[440px] text-[19px] leading-[28px] text-white/90">
              Meet travel groups and like-minded travelers, plan it in one chat, and split the
              costs.
            </Text>
          </View>

          <View className="w-[400px] rounded-3xl bg-white p-8">
            <Text className="mb-6 text-2xl font-extrabold text-ink-900">Create your account</Text>
            <Pressable
              accessibilityRole="button"
              accessibilityLabel="Continue with Google"
              disabled={pending !== null}
              onPress={() => void handle('google')}
              className="h-[52px] flex-row items-center justify-center rounded-2xl border border-ink-300 bg-white"
            >
              <GoogleG size={20} />
              <Text className="ml-3 text-[16px] font-semibold text-ink-900">
                Continue with Google
              </Text>
            </Pressable>
            <Pressable
              accessibilityRole="button"
              accessibilityLabel="Sign up with email"
              disabled={pending !== null}
              onPress={() => setEmailMode('signup')}
              className="mt-3 h-[52px] flex-row items-center justify-center rounded-2xl bg-brand-400"
            >
              <Ionicons name="mail-outline" size={20} color="#0B1220" />
              <Text className="ml-3 text-[16px] font-semibold text-ink-900">
                Sign up with email
              </Text>
            </Pressable>
            <Pressable
              accessibilityRole="button"
              accessibilityLabel="Log in"
              onPress={() => setEmailMode('login')}
              className="mt-3 h-11 items-center justify-center"
            >
              <Text className="text-[15px] text-ink-700">
                Already have an account? <Text className="font-bold underline">Log in</Text>
              </Text>
            </Pressable>
            <Text className="mt-3 text-center text-[13px] leading-[19px] text-ink-500">
              By continuing you agree to our{' '}
              <Text className="underline" onPress={() => openLink(TERMS_URL)}>
                Terms of Service
              </Text>{' '}
              and{' '}
              <Text className="underline" onPress={() => openLink(PRIVACY_POLICY_URL)}>
                Privacy Policy
              </Text>
              . Roamsquad is 18+.
            </Text>
          </View>
        </ScrollView>
        <EmailAuthSheet
          mode={emailMode ?? 'signup'}
          visible={emailMode !== null}
          onClose={() => setEmailMode(null)}
        />
      </View>
    );
  }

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
          colors={[pageAtTop, withAlpha(pageAtTop, 0)]}
          locations={[0, 1]}
          style={styles.heroFadeTop}
        />
        <LinearGradient
          colors={[withAlpha(pageAtBottom, 0), withAlpha(pageAtBottom, 0.45), pageAtBottom]}
          locations={[0, 0.65, 1]}
          style={styles.heroFadeBottom}
        />
      </View>

      <View
        style={[
          styles.worldMap,
          /*
            The whole world at about the screen's width — measured off the
            design, where Africa is ~12% of the width. Anchored so Europe and
            Africa sit centre-right under the flight path, with Asia running off
            the right edge and the Americas faint behind the wordmark. A larger
            scale reads as a regional map of wherever happens to be in frame,
            which is not what a world map is for here.
          */
          {
            width: width * 0.96,
            height: (width * 0.96) / WORLD_MAP_ASPECT,
            right: -width * 0.15,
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
        {/* Gone by the subtitle; the headline sits over Africa, as drawn. */}
        <LinearGradient
          colors={['rgba(10,27,46,0)', 'rgba(10,27,46,0)', PAGE_TOP]}
          locations={[0, 0.62, 1]}
          style={StyleSheet.absoluteFill}
        />
      </View>

      <View style={styles.flightPath} pointerEvents="none">
        <FlightPath width={width} />
        <Ionicons
          name="airplane"
          size={30}
          color="rgba(150,195,235,0.88)"
          style={[
            styles.plane,
            {
              left: plane.x - 15,
              top: plane.y - 15,
              transform: [{ rotate: `${plane.rotate}deg` }],
            },
          ]}
        />
      </View>

      <SafeAreaView className="flex-1 px-6" edges={['top', 'bottom']}>
        <View className="mt-2 flex-row items-center">
          <View style={styles.tileShadow}>
            <LogoMark size={64} shape="tile" />
          </View>
          <View className="ml-4">
            <Text className="text-[34px] font-extrabold leading-[38px] text-white">
              Roamsquad
            </Text>
            <Text className="text-[15px] text-white/85">Travel Better, Together</Text>
          </View>
        </View>

        <View className="mt-7">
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

        <Text className="mt-3 pr-2 text-[16px] leading-[22px] text-white/85">
          Meet travel groups and like-minded travelers — split costs, keep the freedom.
        </Text>

        <View className="mt-5 flex-row">
          <Feature icon="people" label={'Swipe\ngroup trips'} />
          <Feature icon="person" label={'Find travel\nbuddies'} />
          <Feature icon="airplane" label={'Make real\nconnections'} />
        </View>

        <View className="flex-1" />

        <View
          className="pb-1"
          onLayout={(event) => setStackHeight(event.nativeEvent.layout.height)}
        >
          <ProviderButton
            label="Continue with Google"
            leading={<GoogleG size={20} />}
            onPress={() => handle('google')}
            disabled={pending !== null}
          />

          {appleAvailable ? (
            <ProviderButton
              label="Continue with Apple"
              leading={<Ionicons name="logo-apple" size={21} color="#FFFFFF" />}
              onPress={() => handle('apple')}
              disabled={pending !== null}
              dark
            />
          ) : null}

          {/* — or — */}
          <View className="mb-2 mt-0.5 flex-row items-center px-1">
            <View className="h-px flex-1 bg-white/35" />
            <Text className="mx-3 text-[13px] text-white/75">or</Text>
            <View className="h-px flex-1 bg-white/35" />
          </View>

          <Pressable
            accessibilityRole="button"
            accessibilityLabel="Sign up with email"
            disabled={pending !== null}
            onPress={() => setEmailMode('signup')}
            className="h-[44px] flex-row items-center justify-center rounded-xl border-[1.5px] border-white/85"
          >
            <Ionicons name="mail-outline" size={20} color="#FFFFFF" />
            <Text className="ml-3 text-[16px] font-semibold text-white">Sign up with email</Text>
          </Pressable>

          <Pressable
            accessibilityRole="button"
            accessibilityLabel="Log in"
            onPress={() => setEmailMode('login')}
            className="mt-2 items-center"
            hitSlop={8}
          >
            <Text className="text-[14px] text-white/85">
              Already have an account?{' '}
              <Text className="font-semibold text-brand-300 underline">Log in</Text>
            </Text>
          </Pressable>

          <Text className="mt-1.5 px-4 text-center text-[11px] leading-[15px] text-white/70">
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
            . Roamsquad is 18+.
          </Text>
        </View>
      </SafeAreaView>

      {/*
        The development picker floats in the corner rather than sitting in the
        stack. In the stack it added about 45pt of height that only exists in a
        development build, and since the photograph is anchored to that stack's
        height, a tool nobody ships was pushing the travelers up behind the
        buttons. Out of flow, what is measured is what release builds have.
      */}
      {__DEV__ ? (
        <SafeAreaView edges={['bottom']} style={styles.devCorner} pointerEvents="box-none">
          <DevSignIn />
        </SafeAreaView>
      ) : null}

      <EmailAuthSheet
        mode={emailMode ?? 'signup'}
        visible={emailMode !== null}
        onClose={() => setEmailMode(null)}
      />
    </View>
  );
}

const styles = StyleSheet.create({
  wide: {
    flexGrow: 1,
    flexDirection: 'row',
    alignItems: 'center',
    width: '100%',
    maxWidth: 1140,
    alignSelf: 'center',
    padding: 24,
  },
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
    height: '14%',
  },
  heroFadeBottom: {
    position: 'absolute',
    left: 0,
    right: 0,
    bottom: 0,
    /*
      Short on purpose. At 26% this reached a quarter of the way up the
      photograph and washed out the handwritten "Same Routes Brighter
      Stories", which sits in its last tenth. The button covers the edge
      itself, so this only has to soften the corners either side of it.
    */
    height: '9%',
  },
  worldMap: {
    position: 'absolute',
    top: -22,
    opacity: 0.12,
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
    height: 320,
  },
  plane: {
    position: 'absolute',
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
  devCorner: {
    position: 'absolute',
    right: 10,
    bottom: 0,
    opacity: 0.75,
  },
  buttonShadow: {
    shadowColor: '#000',
    shadowOpacity: 0.25,
    shadowRadius: 8,
    shadowOffset: { width: 0, height: 3 },
  },
});
