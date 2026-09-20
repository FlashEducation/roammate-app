import { Ionicons } from '@expo/vector-icons';
import * as AppleAuthentication from 'expo-apple-authentication';
import { LinearGradient } from 'expo-linear-gradient';
import * as WebBrowser from 'expo-web-browser';
import React, { useEffect, useState } from 'react';
import { Alert, Platform, Pressable, Text, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { DevSignIn } from '@/components/auth/DevSignIn';
import { Logo } from '@/components/ui/Logo';
import { PRIVACY_POLICY_URL, TERMS_URL } from '@/constants/config';
import { colors } from '@/constants/theme';
import { AuthCancelledError, signInWithApple, signInWithGoogle } from '@/services/auth';

type Provider = 'google' | 'apple';

function Highlight({
  icon,
  title,
  subtitle,
}: {
  icon: keyof typeof Ionicons.glyphMap;
  title: string;
  subtitle: string;
}) {
  return (
    <View className="flex-1 items-center px-1">
      <View className="h-12 w-12 items-center justify-center rounded-full bg-white/15">
        <Ionicons name={icon} size={22} color="#FFFFFF" />
      </View>
      <Text className="mt-2 text-center text-xs font-semibold text-white">{title}</Text>
      <Text className="text-center text-[11px] text-white/60">{subtitle}</Text>
    </View>
  );
}

function ProviderButton({
  label,
  icon,
  onPress,
  disabled,
  dark = false,
}: {
  label: string;
  icon: keyof typeof Ionicons.glyphMap;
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
      className={`mb-3 h-14 flex-row items-center justify-center rounded-2xl ${
        dark ? 'bg-black' : 'bg-white'
      } ${disabled ? 'opacity-60' : ''}`}
    >
      <Ionicons name={icon} size={20} color={dark ? '#FFFFFF' : colors.ink} />
      <Text className={`ml-3 text-base font-semibold ${dark ? 'text-white' : 'text-ink-900'}`}>
        {label}
      </Text>
    </Pressable>
  );
}

export function LoginScreen() {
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
      if (!(error instanceof AuthCancelledError)) {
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

  return (
    <LinearGradient colors={['#0B1220', '#12263F', '#0E7490']} className="flex-1">
      <SafeAreaView className="flex-1 px-7">
        <View className="flex-1 justify-center">
          <Logo size="lg" tone="light" showTagline />

          <Text className="mt-10 text-4xl font-extrabold leading-[42px] text-white">
            Swipe solo.{'\n'}Join group trips.
          </Text>
          <Text className="mt-3 text-base text-white/70">
            Solo travellers meet groups and buddies — split the costs, keep the freedom.
          </Text>

          <View className="mt-10 flex-row">
            <Highlight icon="people" title="Swipe" subtitle="Group trips" />
            <Highlight icon="person" title="Also find" subtitle="Travel buddies" />
            <Highlight icon="airplane" title="Make real" subtitle="Connections" />
          </View>
        </View>

        <View className="pb-4">
          <ProviderButton
            label="Continue with Google"
            icon="logo-google"
            onPress={() => handle('google')}
            disabled={pending !== null}
          />

          {appleAvailable ? (
            <ProviderButton
              label="Continue with Apple"
              icon="logo-apple"
              onPress={() => handle('apple')}
              disabled={pending !== null}
              dark
            />
          ) : null}

          {__DEV__ ? <DevSignIn /> : null}

          <Text className="mt-3 text-center text-[11px] leading-4 text-white/55">
            By continuing you agree to our{' '}
            <Text className="font-semibold text-brand-200" onPress={() => openLink(TERMS_URL)}>
              Terms of Service
            </Text>{' '}
            and{' '}
            <Text
              className="font-semibold text-brand-200"
              onPress={() => openLink(PRIVACY_POLICY_URL)}
            >
              Privacy Policy
            </Text>
            . RoamMate is 18+.
          </Text>
        </View>
      </SafeAreaView>
    </LinearGradient>
  );
}
