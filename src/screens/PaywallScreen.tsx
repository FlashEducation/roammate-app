import { Ionicons } from '@expo/vector-icons';
import { useNavigation, useRoute } from '@react-navigation/native';
import type { RouteProp } from '@react-navigation/native';
import { LinearGradient } from 'expo-linear-gradient';
import React, { useEffect, useState } from 'react';
import { Alert, Linking, Pressable, ScrollView, Text, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { Button } from '@/components/ui/Button';
import { PRIVACY_POLICY_URL, SUPPORT_EMAIL, TERMS_URL } from '@/constants/config';
import { colors } from '@/constants/theme';
import { useAuth } from '@/context/AuthContext';
import { isWeb } from '@/lib/webUrl';
import type { RootStackParamList } from '@/navigation/types';
import { EVENTS, track } from '@/services/analytics';
import { likesWaitingCount } from '@/services/billing';
import {
  getPlusProducts,
  purchasePlus,
  restorePurchases,
  type PlusPlan,
  type PlusProduct,
} from '@/services/purchases';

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
  const { refreshProfile } = useAuth();
  const [waiting, setWaiting] = useState<number | null>(null);
  const [products, setProducts] = useState<PlusProduct[]>([]);
  const [plan, setPlan] = useState<PlusPlan>('yearly');
  const [buying, setBuying] = useState(false);
  const [restoring, setRestoring] = useState(false);

  useEffect(() => {
    track(EVENTS.paywallShown, { reason: params?.reason ?? 'profile' });
    void likesWaitingCount()
      .then(setWaiting)
      .catch(() => setWaiting(null));
    // Products come from the store itself; if the store has none configured
    // yet the screen still explains Plus, and Continue explains the gap.
    void getPlusProducts()
      .then(setProducts)
      .catch(() => setProducts([]));
  }, [params?.reason]);

  const purchase = () => {
    if (products.length === 0) {
      Alert.alert(
        isWeb ? 'Get Roamsquad+ in the iPhone app' : 'Not available yet',
        isWeb
          ? 'Subscribe there with this account and it works here too.'
          : `Roamsquad+ is not on sale in the store yet. Questions: ${SUPPORT_EMAIL}`,
      );
      return;
    }

    setBuying(true);
    const detach = purchasePlus(plan, (state) => {
      detach();
      setBuying(false);

      if (state.kind === 'verified') {
        void refreshProfile();
        Alert.alert('Welcome to Roamsquad+', 'Your subscription is active.', [
          { text: 'Start exploring', onPress: () => navigation.goBack() },
        ]);
      } else if (state.kind === 'pending') {
        Alert.alert(
          'Purchase pending',
          'The store has your purchase but has not confirmed it yet. Roamsquad+ turns on as soon as it does.',
        );
      } else if (state.kind === 'failed') {
        Alert.alert('Purchase did not go through', state.message);
      }
      // Cancelled is the traveler's own choice; nothing to say about it.
    });
  };

  const restore = () => {
    setRestoring(true);
    void (async () => {
      try {
        const restored = await restorePurchases();
        if (restored > 0) {
          await refreshProfile();
          Alert.alert('Subscription restored', 'Roamsquad+ is active on this account.', [
            { text: 'Done', onPress: () => navigation.goBack() },
          ]);
        } else {
          Alert.alert(
            'Nothing to restore',
            'No active Roamsquad+ subscription was found on this store account.',
          );
        }
      } catch (error) {
        Alert.alert(
          'Restore did not work',
          error instanceof Error ? error.message : 'Please try again.',
        );
      } finally {
        setRestoring(false);
      }
    })();
  };

  const selected = products.find((product) => product.plan === plan);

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
          <Text className="mt-2 text-4xl font-extrabold text-white">Roamsquad+</Text>
          <Text className="mt-2 text-base leading-6 text-white/70">
            {params?.reason === 'likes'
              ? "You're out of likes for today. Roamsquad+ removes the limit."
              : params?.reason === 'rewind'
                ? 'Rewind is a Roamsquad+ benefit. Take back the swipe you regret.'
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

        {products.length > 0 ? (
          <View className="px-7 pb-1">
            <View className="flex-row">
              {(['monthly', 'yearly'] as PlusPlan[]).map((value) => {
                const product = products.find((entry) => entry.plan === value);
                if (!product) return null;
                const active = plan === value;
                return (
                  <Pressable
                    key={value}
                    accessibilityRole="radio"
                    accessibilityState={{ selected: active }}
                    onPress={() => setPlan(value)}
                    className={`flex-1 rounded-2xl border px-4 py-3 ${
                      value === 'yearly' ? 'ml-2' : ''
                    } ${active ? 'border-brand-300 bg-white/15' : 'border-white/15 bg-white/5'}`}
                  >
                    <Text className="text-sm font-bold text-white">
                      {value === 'yearly' ? 'Yearly' : 'Monthly'}
                    </Text>
                    <Text className="mt-0.5 text-lg font-extrabold text-white">
                      {product.price}
                    </Text>
                    <Text className="text-xs text-white/60">
                      {value === 'yearly' ? 'per year' : 'per month'}
                    </Text>
                  </Pressable>
                );
              })}
            </View>
          </View>
        ) : null}

        <View className="px-7 pb-3">
          <Button
            label={
              selected ? `Continue · ${selected.price}` : 'Continue'
            }
            onPress={purchase}
            icon="sparkles"
            loading={buying}
            disabled={buying || restoring}
          />
          <Pressable
            accessibilityRole="button"
            onPress={restore}
            disabled={buying || restoring}
            className="mt-3 py-1"
          >
            <Text className="text-center text-sm font-semibold text-white/70">
              {restoring ? 'Restoring...' : 'Restore purchases'}
            </Text>
          </Pressable>
          <Pressable
            accessibilityRole="button"
            onPress={() => navigation.goBack()}
            className="py-2"
          >
            <Text className="text-center text-sm font-semibold text-white/60">Not now</Text>
          </Pressable>

          {/* Guideline 3.1.2: length, price, renewal and both links, where you buy. */}
          <Text className="mt-1 text-center text-[11px] leading-4 text-white/70">
            {selected
              ? `Roamsquad+ is ${selected.price} per ${plan === 'yearly' ? 'year' : 'month'}. `
              : 'Roamsquad+ is a monthly or yearly subscription. '}
            Payment is charged to your Apple Account. It renews automatically unless you cancel at
            least 24 hours before the period ends, in your App Store account settings.
          </Text>
          <View className="mt-1 flex-row justify-center">
            <Pressable
              accessibilityRole="link"
              onPress={() => void Linking.openURL(TERMS_URL)}
              hitSlop={8}
              className="px-3 py-1"
            >
              <Text className="text-xs font-semibold text-white underline">Terms of Service</Text>
            </Pressable>
            <Pressable
              accessibilityRole="link"
              onPress={() => void Linking.openURL(PRIVACY_POLICY_URL)}
              hitSlop={8}
              className="px-3 py-1"
            >
              <Text className="text-xs font-semibold text-white underline">Privacy Policy</Text>
            </Pressable>
          </View>
        </View>
      </SafeAreaView>
    </LinearGradient>
  );
}
