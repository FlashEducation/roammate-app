import { Ionicons } from '@expo/vector-icons';
import * as WebBrowser from 'expo-web-browser';
import React, { useCallback, useEffect, useRef, useState } from 'react';
import {
  ActivityIndicator,
  Alert,
  AppState,
  Pressable,
  ScrollView,
  Text,
  View,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { Button } from '@/components/ui/Button';
import { EmptyState } from '@/components/ui/EmptyState';
import { PRIVACY_POLICY_URL, SUPPORT_EMAIL } from '@/constants/config';
import { colors } from '@/constants/theme';
import { useAuth } from '@/context/AuthContext';
import { isWeb } from '@/lib/webUrl';
import {
  explainRetry,
  getVerificationStatus,
  isRegistryCheckCurrent,
  startVerification,
  type VerificationStatus,
} from '@/services/verification';

const POLL_MS = 3_000;
/** A minute. Most results take seconds; the rest are there on the next visit. */
const MAX_POLLS = 20;

function Check({
  checked,
  onToggle,
  children,
}: {
  checked: boolean;
  onToggle: () => void;
  children: React.ReactNode;
}) {
  return (
    <Pressable
      accessibilityRole="checkbox"
      accessibilityState={{ checked }}
      onPress={onToggle}
      className="mt-4 flex-row items-start"
    >
      <Ionicons
        name={checked ? 'checkbox' : 'square-outline'}
        size={22}
        color={checked ? colors.brand : colors.mutedLight}
      />
      <Text className="ml-3 flex-1 text-sm leading-5 text-ink-900">{children}</Text>
    </Pressable>
  );
}

function Outcome({
  icon,
  tone,
  title,
  body,
}: {
  icon: keyof typeof Ionicons.glyphMap;
  tone: string;
  title: string;
  body: string;
}) {
  return (
    <View className="mt-3 flex-row rounded-2xl bg-white p-4">
      <Ionicons name={icon} size={22} color={tone} />
      <View className="ml-3 flex-1">
        <Text className="text-base font-semibold text-ink-900">{title}</Text>
        <Text className="mt-1 text-sm leading-5 text-ink-500">{body}</Text>
      </View>
    </View>
  );
}

/**
 * Earning the badges.
 *
 * The ID and selfie are taken on Stripe's own page, so neither ever passes
 * through this app. What comes back is a status, set by the server.
 */
export function VerificationScreen() {
  const { profile, refreshProfile } = useAuth();
  const [status, setStatus] = useState<VerificationStatus | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [starting, setStarting] = useState(false);
  const [waiting, setWaiting] = useState(false);
  const [withRegistry, setWithRegistry] = useState(false);
  const [agreedIdentity, setAgreedIdentity] = useState(false);
  const [agreedRegistry, setAgreedRegistry] = useState(false);
  const mounted = useRef(true);
  const polling = useRef(false);
  /** In a browser, Stripe is open in another tab and we are waiting for a return. */
  const away = useRef(false);

  useEffect(() => {
    mounted.current = true;
    return () => {
      mounted.current = false;
    };
  }, []);

  const load = useCallback(async () => {
    try {
      const next = await getVerificationStatus();
      if (mounted.current) {
        setStatus(next);
        setError(null);
      }
      return next;
    } catch (loadError) {
      if (mounted.current) {
        setError(loadError instanceof Error ? loadError.message : 'Please try again.');
      }
      return null;
    }
  }, []);

  /** The result comes through the server, a few seconds behind the browser. */
  const waitForResult = useCallback(async () => {
    if (polling.current) return;
    polling.current = true;
    setWaiting(true);
    for (let i = 0; i < MAX_POLLS && mounted.current; i += 1) {
      const next = await load();
      // Still 'started' after a few looks means they closed the page unfinished.
      const undecided =
        !next || next.status === 'processing' || (next.status === 'started' && i < 4);
      if (!undecided) break;
      await new Promise((resolve) => setTimeout(resolve, POLL_MS));
    }
    polling.current = false;
    if (!mounted.current) return;
    await refreshProfile();
    if (mounted.current) setWaiting(false);
  }, [load, refreshProfile]);

  useEffect(() => {
    void load().then((first) => {
      if (first?.status === 'processing') void waitForResult();
    });
  }, [load, waitForResult]);

  // A browser tab cannot say when it was closed, as the in-app browser does.
  // Coming back to this one is the sign.
  useEffect(() => {
    if (!isWeb) return undefined;
    const subscription = AppState.addEventListener('change', (state) => {
      if (state !== 'active' || !away.current) return;
      away.current = false;
      void waitForResult();
    });
    return () => subscription.remove();
  }, [waitForResult]);

  const verified = Boolean(profile?.id_verified_at);
  const registryCurrent = isRegistryCheckCurrent(profile?.registry_checked_at);
  const registryWithUs = status?.registry === 'review' || status?.registry === 'declined';
  const canAddRegistry =
    Boolean(status?.registryAvailable) && !registryCurrent && !registryWithUs;

  // Somebody already verified is only ever here for the registry check.
  const registry = canAddRegistry && (verified || withRegistry);
  const canStart =
    Boolean(status?.identityAvailable) &&
    status?.status !== 'processing' &&
    status?.status !== 'refused' &&
    (!verified || canAddRegistry);

  const start = async () => {
    setStarting(true);
    // Opened before asking the server: a browser blocks a tab that does not
    // open at the moment of the tap.
    const tab = isWeb ? window.open('', '_blank') : null;
    try {
      const url = await startVerification(registry);
      // Agreed to for this check alone. Another one has to ask again.
      if (mounted.current) {
        setAgreedIdentity(false);
        setAgreedRegistry(false);
      }
      if (isWeb) {
        away.current = true;
        if (tab) tab.location.href = url;
        else window.location.assign(url);
      } else {
        await WebBrowser.openBrowserAsync(url);
        await waitForResult();
      }
    } catch (startError) {
      tab?.close();
      Alert.alert(
        'Could not start the check',
        startError instanceof Error ? startError.message : 'Please try again.',
      );
    } finally {
      if (mounted.current) setStarting(false);
    }
  };

  if (!status) {
    return (
      <SafeAreaView className="flex-1 items-center justify-center bg-white" edges={['bottom']}>
        {error ? (
          <EmptyState
            icon="cloud-offline-outline"
            title="Could not load verification"
            description={error}
            actionLabel="Try again"
            onAction={() => void load()}
          />
        ) : (
          <ActivityIndicator color={colors.brand} />
        )}
      </SafeAreaView>
    );
  }

  return (
    <SafeAreaView className="flex-1 bg-ink-100" edges={['bottom']}>
      <ScrollView contentContainerStyle={{ padding: 20, paddingBottom: 40 }}>
        {verified ? (
          <Outcome
            icon="shield-checkmark"
            tone={colors.success}
            title="Your ID is verified"
            body="Other travelers see the ID verified badge on your profile."
          />
        ) : null}

        {waiting || status.status === 'processing' ? (
          <Outcome
            icon="time-outline"
            tone={colors.brand}
            title="Checking"
            body="This usually takes under a minute. You can leave this screen and come back."
          />
        ) : status.status === 'retry' ? (
          <Outcome
            icon="alert-circle-outline"
            tone={colors.danger}
            title="That did not go through"
            body={explainRetry(status.reason)}
          />
        ) : status.status === 'refused' ? (
          <Outcome
            icon="close-circle-outline"
            tone={colors.danger}
            title="We could not verify this account"
            body={`Roamsquad is for people aged 18 and over. If you think this is a mistake, write to ${SUPPORT_EMAIL}.`}
          />
        ) : null}

        {registryCurrent ? (
          <Outcome
            icon="document-text"
            tone={colors.success}
            title="Registry check clear"
            body="It shows on your profile for a year, then you can run it again."
          />
        ) : registryWithUs ? (
          <Outcome
            icon="person-circle-outline"
            tone={colors.muted}
            title={
              status.registry === 'review'
                ? 'Registry check in review'
                : 'Registry check not added'
            }
            body={`The search found a record with similar details, which may not be yours. Other travelers cannot see this. To ask about it or correct it, write to ${SUPPORT_EMAIL}.`}
          />
        ) : status.registry === 'unsupported' ? (
          <Outcome
            icon="earth-outline"
            tone={colors.muted}
            title="Registry check not available"
            body="It searches US registries only, so it needs a US ID."
          />
        ) : status.registry === 'failed' ? (
          <Outcome
            icon="alert-circle-outline"
            tone={colors.muted}
            title="Registry check did not finish"
            body="Something went wrong on our side. You can run it again."
          />
        ) : null}

        {canStart && !waiting ? (
          <View className="mt-3 rounded-2xl bg-white p-5">
            <Text className="text-lg font-bold text-ink-900">
              {verified ? 'Add a registry check' : 'Verify your ID'}
            </Text>
            <Text className="mt-2 text-sm leading-5 text-ink-500">
              {verified
                ? 'You will take a photo of your ID and a selfie again, because we did not keep the first ones.'
                : 'Take a photo of your passport, driving license or ID card, then a selfie to match it. It is optional, and adds a badge to your profile.'}
            </Text>

            {canAddRegistry && !verified ? (
              <Check checked={withRegistry} onToggle={() => setWithRegistry((on) => !on)}>
                Also check US sex offender registries (optional, needs a US ID)
              </Check>
            ) : null}

            <View className="mt-4 border-t border-ink-100" />

            <Check checked={agreedIdentity} onToggle={() => setAgreedIdentity((on) => !on)}>
              I agree that Stripe may collect my ID and selfie and use face recognition to
              compare them for Roamsquad. Roamsquad asks Stripe to delete them once I am
              verified, once any registry match has been reviewed, or when I delete my account.
            </Check>

            {registry ? (
              <Check checked={agreedRegistry} onToggle={() => setAgreedRegistry((on) => !on)}>
                I authorize Roamsquad to send the name and date of birth on my ID to
                Offenders.io to search US sex offender registries. A clear result shows on my
                profile. Anything else is reviewed by Roamsquad and is not shown to other
                travelers.
              </Check>
            ) : null}

            <View className="mt-5">
              <Button
                label="Continue"
                onPress={() => void start()}
                loading={starting}
                disabled={!agreedIdentity || (registry && !agreedRegistry)}
                fullWidth
              />
            </View>
            <Text className="mt-3 text-center text-xs leading-4 text-ink-400">
              Opens Stripe. Close the page when it says you are done.
            </Text>
          </View>
        ) : null}

        {!status.identityAvailable && !verified ? (
          <Outcome
            icon="time-outline"
            tone={colors.muted}
            title="Not open yet"
            body="ID verification is not available right now."
          />
        ) : null}

        <Text className="mt-5 text-xs leading-5 text-ink-500">
          A badge is not a promise about how someone will behave. ID verification shows that a
          person matched a real ID, not that every detail on their profile is true. Registry
          checks cover US sex offender registries only, not other criminal records, and can miss
          things. Meet in public first and trust your judgement.
        </Text>
        <Pressable
          accessibilityRole="link"
          onPress={() => void WebBrowser.openBrowserAsync(PRIVACY_POLICY_URL)}
          className="mt-2"
        >
          <Text className="text-xs font-semibold text-brand-700">Privacy Policy</Text>
        </Pressable>
      </ScrollView>
    </SafeAreaView>
  );
}
