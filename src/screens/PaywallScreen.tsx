import { Ionicons } from '@expo/vector-icons';
import { useNavigation, useRoute } from '@react-navigation/native';
import type { RouteProp } from '@react-navigation/native';
import { LinearGradient } from 'expo-linear-gradient';
import React, { useEffect, useState } from 'react';
import { Alert, Pressable, ScrollView, Text, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { Button } from '@/components/ui/Button';
import { SUPPORT_EMAIL } from '@/constants/config';
import { colors } from '@/constants/theme';
import type { RootStackParamList } from '@/navigation/types';
import { EVENTS, track } from '@/services/analytics';
import { likesWaitingCount } from '@/services/billing';

type PaywallRoute = RouteProp<RootStackParamList, 'Paywall'>;

const BENEFITS: { icon: keyof typeof Ionicons.glyphMap; title: string; detail: string }[] = [
  {
    icon: 'infinite',
    title: 'Unlimited likes',
    detail: 'Swipe as much as you want, every day.',
  },
  {
    icon: 'eye',
    title: 'See who liked you',
    detail: 'Skip the guessing and match straight back.',
  },
  {
    icon: 'arrow-undo',
    title: 'Rewind a swipe',
    detail: 'Take back the pass you regretted.',
  },
  {
    icon: 'options',
    title: 'Filter by dates and budget',
    detail: 'Only see trips that fit when and how you travel.',
  },
];

/**
 * The upsell.
 *
 * Everything here is convenience. Blocking, reporting, verification and
 * account deletion stay free for everyone — gating safety would be wrong, and
 * App Review rejects it.
 */
export function PaywallScreen() {
  const navigation = useNavigation();
  const { params } = useRoute<PaywallRoute>();
  const [waiting, setWaiting] = useState<number | null>(null);

  useEffect(() => {
    track(EVENTS.paywallShown, { reason: params?.reason ?? 'profile' });
    void likesWaitingCount()
      .then(setWaiting)
      .catch(() => setWaiting(null));
  }, [params?.reason]);

  const purchase = () => {
    // The entitlement itself is granted server-side from a verified store
    // receipt. Wiring the native purchase needs products configured in App
    // Store Connect and Play Console, which cannot be stubbed here.
    Alert.alert(
      'Not connected yet',
      `In-app purchase needs the RoamSquad+ product set up in App Store Connect and a receipt-validation endpoint. Until then, entitlements are granted server-side.\n\nQuestions: ${SUPPORT_EMAIL}`,
    );
  };

  return (
    <LinearGradient colors={['#0B1220', '#12263F', '#0E7490']} className="flex-1">
      <SafeAreaView className="flex-1" edges={['top', 'bottom']}>
        <View className="flex-row justify-end px-5 pt-2">
          <Pressable
            accessibilityRole="button"
            accessibilityLabel="Close"
            onPress={() => navigation.goBack()}
          >
            <Ionicons name="close" size={26} color="rgba(255,255,255,0.7)" />
          </Pressable>
        </View>

        <ScrollView contentContainerStyle={{ paddingHorizontal: 28, paddingBottom: 16 }}>
          <Text className="mt-2 text-4xl font-extrabold text-white">RoamSquad+</Text>
          <Text className="mt-2 text-base leading-6 text-white/70">
            {params?.reason === 'likes'
              ? "You're out of likes for today. RoamSquad+ removes the limit."
              : 'Travel further, match faster.'}
          </Text>

          {waiting !== null && waiting > 0 ? (
            <View className="mt-5 flex-row items-center rounded-2xl bg-white/10 px-4 py-3">
              <Ionicons name="heart" size={18} color={colors.brandLight} />
              <Text className="ml-2 text-sm text-white">
                {waiting === 1
                  ? '1 traveler already liked you'
                  : `${waiting} travelers already liked you`}
              </Text>
            </View>
          ) : null}

          <View className="mt-7">
            {BENEFITS.map((benefit) => (
              <View key={benefit.title} className="mb-5 flex-row items-start">
                <View className="h-10 w-10 items-center justify-center rounded-full bg-white/15">
                  <Ionicons name={benefit.icon} size={19} color="#FFFFFF" />
                </View>
                <View className="ml-3 flex-1">
                  <Text className="text-base font-semibold text-white">{benefit.title}</Text>
                  <Text className="mt-0.5 text-sm text-white/60">{benefit.detail}</Text>
                </View>
              </View>
            ))}
          </View>

          <View className="mt-1 rounded-2xl border border-white/15 px-4 py-3">
            <Text className="text-xs leading-5 text-white/60">
              Blocking, reporting, verification and deleting your account are free and always
              will be.
            </Text>
          </View>
        </ScrollView>

        <View className="px-7 pb-3">
          <Button label="Continue" onPress={purchase} icon="sparkles" />
          <Pressable
            accessibilityRole="button"
            onPress={() => navigation.goBack()}
            className="mt-3 py-2"
          >
            <Text className="text-center text-sm font-semibold text-white/60">Not now</Text>
          </Pressable>
        </View>
      </SafeAreaView>
    </LinearGradient>
  );
}
