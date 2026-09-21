import { Ionicons } from '@expo/vector-icons';
import React, { useCallback, useEffect, useRef, useState } from 'react';
import {
  Alert,
  KeyboardAvoidingView,
  Platform,
  Pressable,
  ScrollView,
  Text,
  TextInput,
  View,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { CountryCodePicker } from '@/components/auth/CountryCodePicker';
import { OtpInput } from '@/components/auth/OtpInput';
import { Button } from '@/components/ui/Button';
import { DEFAULT_COUNTRY, type Country } from '@/constants/countries';
import { colors } from '@/constants/theme';
import { useAuth } from '@/context/AuthContext';
import { EVENTS, track } from '@/services/analytics';
import {
  confirmVerificationCode,
  resendVerificationCode,
  sendVerificationCode,
} from '@/services/phone';
import { formatForDisplay, looksLikePhoneNumber, toE164 } from '@/utils/phone';

const CODE_LENGTH = 6;
const RESEND_COOLDOWN_SECONDS = 60;

type Stage = 'number' | 'code';

/**
 * The gate between signing in and using the app.
 *
 * Every traveler verifies a phone number: it is the one signal that makes a
 * report actionable and a banned account expensive to replace, which matters in
 * an app where strangers agree to travel together.
 */
export function PhoneVerificationScreen() {
  const { refreshSession, signOut } = useAuth();

  const [stage, setStage] = useState<Stage>('number');
  const [country, setCountry] = useState<Country>(DEFAULT_COUNTRY);
  const [pickerVisible, setPickerVisible] = useState(false);
  const [nationalNumber, setNationalNumber] = useState('');
  const [code, setCode] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [cooldown, setCooldown] = useState(0);

  const e164 = toE164(country.dial, nationalNumber);
  const canSend = looksLikePhoneNumber(country.dial, nationalNumber) && !busy;

  // Resend cooldown, mostly so people stop hammering a button that is rate
  // limited server-side anyway.
  useEffect(() => {
    if (cooldown <= 0) return;
    const timer = setTimeout(() => setCooldown((value) => value - 1), 1000);
    return () => clearTimeout(timer);
  }, [cooldown]);

  const send = useCallback(async () => {
    if (!canSend) return;

    setBusy(true);
    setError(null);
    try {
      await sendVerificationCode(e164);
      track(EVENTS.phoneCodeSent, { country: country.code });
      setStage('code');
      setCode('');
      setCooldown(RESEND_COOLDOWN_SECONDS);
    } catch (sendError) {
      setError(sendError instanceof Error ? sendError.message : 'Could not send the code.');
    } finally {
      setBusy(false);
    }
  }, [canSend, e164, country.code]);

  const resend = useCallback(async () => {
    if (cooldown > 0 || busy) return;

    setBusy(true);
    setError(null);
    try {
      await resendVerificationCode(e164);
      setCooldown(RESEND_COOLDOWN_SECONDS);
    } catch (resendError) {
      setError(
        resendError instanceof Error ? resendError.message : 'Could not resend the code.',
      );
    } finally {
      setBusy(false);
    }
  }, [cooldown, busy, e164]);

  // Guards against the auto-submit firing while a submit is already in flight.
  const submitting = useRef(false);

  const confirm = useCallback(
    async (value: string) => {
      if (value.length !== CODE_LENGTH || submitting.current) return;

      submitting.current = true;
      setBusy(true);
      setError(null);
      try {
        await confirmVerificationCode(e164, value);
        track(EVENTS.phoneVerified, { country: country.code });
        // The navigator watches the session, so a refresh is what moves the
        // traveler on to onboarding.
        await refreshSession();
      } catch (confirmError) {
        setCode('');
        setError(
          confirmError instanceof Error ? confirmError.message : 'Could not check that code.',
        );
      } finally {
        submitting.current = false;
        setBusy(false);
      }
    },
    [e164, refreshSession, country.code],
  );

  /*
    "Back" from the first stage is back to the sign-in screen, and the only
    way there is to end the session. Under a chevron that costs something the
    person would not expect a back button to cost, so it asks — in terms of
    where they will end up, not the mechanism.
  */
  const leave = () => {
    Alert.alert(
      'Go back to sign in?',
      'Your account is saved. Sign in again any time to pick up where you left off.',
      [
        { text: 'Stay', style: 'cancel' },
        { text: 'Back to sign in', onPress: () => void signOut() },
      ],
    );
  };

  return (
    <SafeAreaView className="flex-1 bg-white" edges={['top', 'bottom']}>
      <KeyboardAvoidingView
        className="flex-1"
        behavior={Platform.OS === 'ios' ? 'padding' : undefined}
      >
        <View className="flex-row items-center px-3 pb-2 pt-2">
          {stage === 'code' ? (
            <Pressable
              accessibilityRole="button"
              accessibilityLabel="Change number"
              onPress={() => {
                setStage('number');
                setCode('');
                setError(null);
              }}
              hitSlop={8}
              className="flex-row items-center py-1 pr-3"
            >
              <Ionicons name="chevron-back" size={26} color={colors.brand} />
              <Text className="text-base font-semibold text-brand-700">Change number</Text>
            </Pressable>
          ) : (
            <Pressable
              accessibilityRole="button"
              accessibilityLabel="Back to sign in"
              onPress={leave}
              hitSlop={8}
              className="flex-row items-center py-1 pr-3"
            >
              <Ionicons name="chevron-back" size={26} color={colors.brand} />
              <Text className="text-base font-semibold text-brand-700">Back</Text>
            </Pressable>
          )}
        </View>

        <ScrollView
          className="flex-1 px-6"
          contentContainerStyle={{ paddingTop: 16, paddingBottom: 24 }}
          keyboardShouldPersistTaps="handled"
        >
          <View className="h-14 w-14 items-center justify-center rounded-2xl bg-brand-50">
            <Ionicons
              name={
                stage === 'number' ? 'phone-portrait-outline' : 'chatbubble-ellipses-outline'
              }
              size={26}
              color={colors.brand}
            />
          </View>

          {stage === 'number' ? (
            <>
              <Text className="mt-5 text-3xl font-extrabold text-ink-900">
                Verify your number
              </Text>
              <Text className="mt-2 text-base leading-6 text-ink-500">
                Every traveler on RoamSquad verifies a phone number. It keeps fake profiles out
                of the deck — your number is never shown to anyone you match with.
              </Text>

              <Text className="mb-2 mt-8 text-sm font-semibold text-ink-900">Phone number</Text>
              <View className="flex-row">
                <Pressable
                  accessibilityRole="button"
                  accessibilityLabel={`Country code, currently ${country.dial}`}
                  onPress={() => setPickerVisible(true)}
                  className="mr-2 flex-row items-center rounded-2xl border border-ink-200 px-3 py-3.5"
                >
                  <Text className="text-lg">{country.flag}</Text>
                  <Text className="ml-2 text-base text-ink-900">{country.dial}</Text>
                  <Ionicons
                    name="chevron-down"
                    size={16}
                    color={colors.muted}
                    style={{ marginLeft: 4 }}
                  />
                </Pressable>

                <TextInput
                  value={nationalNumber}
                  onChangeText={(value) => {
                    setNationalNumber(value.replace(/[^0-9]/g, '').slice(0, 14));
                    setError(null);
                  }}
                  placeholder="555 123 4567"
                  placeholderTextColor={colors.mutedLight}
                  keyboardType="phone-pad"
                  textContentType="telephoneNumber"
                  autoComplete="tel"
                  autoFocus
                  className="flex-1 rounded-2xl border border-ink-200 px-4 py-3.5 text-base text-ink-900"
                />
              </View>

              {/* Ties consent to the tap, which is what an A2P 10DLC reviewer
                  looks for when they ask how end users opt in. */}
              <Text className="mt-2 text-xs text-ink-400">
                By tapping Send code you agree to receive a {CODE_LENGTH}-digit verification code
                by SMS. Standard message rates apply.
              </Text>
            </>
          ) : (
            <>
              <Text className="mt-5 text-3xl font-extrabold text-ink-900">Enter the code</Text>
              <Text className="mt-2 text-base leading-6 text-ink-500">
                We sent a {CODE_LENGTH}-digit code to{' '}
                <Text className="font-semibold text-ink-900">{formatForDisplay(e164)}</Text>.
              </Text>

              <View className="mt-8">
                <OtpInput
                  value={code}
                  onChange={(value) => {
                    setCode(value);
                    setError(null);
                  }}
                  length={CODE_LENGTH}
                  editable={!busy}
                  onComplete={(value) => void confirm(value)}
                />
              </View>

              <Pressable
                accessibilityRole="button"
                disabled={cooldown > 0 || busy}
                onPress={() => void resend()}
                className="mt-6 self-center"
              >
                <Text
                  className={`text-sm font-semibold ${
                    cooldown > 0 ? 'text-ink-400' : 'text-brand-600'
                  }`}
                >
                  {cooldown > 0 ? `Resend code in ${cooldown}s` : 'Resend code'}
                </Text>
              </Pressable>
            </>
          )}

          {error ? (
            <View className="mt-5 flex-row items-start rounded-2xl bg-red-50 px-4 py-3">
              <Ionicons name="alert-circle" size={18} color={colors.danger} />
              <Text className="ml-2 flex-1 text-sm text-red-600">{error}</Text>
            </View>
          ) : null}
        </ScrollView>

        <View className="border-t border-ink-100 px-6 pb-2 pt-4">
          {stage === 'number' ? (
            <Button
              label="Send code"
              onPress={() => void send()}
              loading={busy}
              disabled={!canSend}
              icon="arrow-forward"
            />
          ) : (
            <Button
              label="Verify"
              onPress={() => void confirm(code)}
              loading={busy}
              disabled={code.length !== CODE_LENGTH}
            />
          )}
        </View>
      </KeyboardAvoidingView>

      <CountryCodePicker
        visible={pickerVisible}
        selected={country}
        onSelect={(next) => {
          setCountry(next);
          setPickerVisible(false);
        }}
        onClose={() => setPickerVisible(false)}
      />
    </SafeAreaView>
  );
}
