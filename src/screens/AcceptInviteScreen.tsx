import { Ionicons } from '@expo/vector-icons';
import { useNavigation, useRoute } from '@react-navigation/native';
import type { RouteProp } from '@react-navigation/native';
import type { NativeStackNavigationProp } from '@react-navigation/native-stack';
import React, { useCallback, useEffect, useState } from 'react';
import { ActivityIndicator, Text, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { Button } from '@/components/ui/Button';
import { colors } from '@/constants/theme';
import type { RootStackParamList } from '@/navigation/types';
import { acceptInvite, clearPendingInvite, peekInvite } from '@/services/invites';
import type { InvitePreview } from '@/services/invites';

type Navigation = NativeStackNavigationProp<RootStackParamList>;
type AcceptInviteRoute = RouteProp<RootStackParamList, 'AcceptInvite'>;

/** What each dead end actually means, said plainly. */
const DEAD_END: Record<string, { title: string; detail: string }> = {
  ACCEPTED: {
    title: 'That invitation has been used',
    detail: 'If it was you who used it, the trip is already in My Trips.',
  },
  REVOKED: {
    title: 'That invitation was withdrawn',
    detail: 'Ask whoever invited you to send a new one.',
  },
  EXPIRED: {
    title: 'That invitation has expired',
    detail: 'Invitations last fourteen days. Ask for a fresh one.',
  },
};

/**
 * Accepting an emailed invitation.
 *
 * The traveler arriving here followed a link from their inbox, and may have
 * installed the app, signed up, verified a phone and filled in a profile
 * since tapping it. So this screen states what the invitation is before it
 * asks for anything — being handed "You're in!" for a trip you cannot see
 * the name of is indistinguishable from a scam.
 *
 * Accepting puts them straight aboard rather than opening a crew vote: the
 * organizer asked for this person by name and the token proves they reached
 * the address it was sent to. That is the whole difference between bringing
 * your own squad and meeting one.
 */
export function AcceptInviteScreen() {
  const navigation = useNavigation<Navigation>();
  const { params } = useRoute<AcceptInviteRoute>();
  const token = params?.token ?? '';

  const [preview, setPreview] = useState<InvitePreview | null>(null);
  const [loading, setLoading] = useState(true);
  const [joining, setJoining] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    void (async () => {
      try {
        const found = await peekInvite(token);
        if (active) setPreview(found);
      } catch (peekError) {
        if (active) {
          setError(
            peekError instanceof Error ? peekError.message : 'Could not read that invitation.',
          );
        }
      } finally {
        if (active) setLoading(false);
      }
    })();
    return () => {
      active = false;
    };
  }, [token]);

  const leave = useCallback(() => {
    void clearPendingInvite();
    navigation.navigate('Main', { screen: 'Trips' });
  }, [navigation]);

  const join = useCallback(async () => {
    setJoining(true);
    setError(null);
    try {
      const groupId = await acceptInvite(token);
      navigation.replace('Trip', {
        groupId,
        title: preview?.tripTitle ?? 'Your trip',
      });
    } catch (joinError) {
      setError(joinError instanceof Error ? joinError.message : 'Could not join that trip.');
      setJoining(false);
    }
  }, [token, preview, navigation]);

  if (loading) {
    return (
      <SafeAreaView className="flex-1 items-center justify-center bg-white">
        <ActivityIndicator color={colors.brand} />
      </SafeAreaView>
    );
  }

  const deadEnd = preview && preview.status !== 'PENDING' ? DEAD_END[preview.status] : null;
  const unusable = !preview || deadEnd;

  return (
    <SafeAreaView className="flex-1 bg-white">
      <View className="flex-1 items-center justify-center px-8">
        <View
          className={`h-20 w-20 items-center justify-center rounded-full ${
            unusable ? 'bg-ink-100' : 'bg-brand-50'
          }`}
        >
          <Ionicons
            name={unusable ? 'mail-open-outline' : 'people-circle-outline'}
            size={38}
            color={unusable ? colors.muted : colors.brand}
          />
        </View>

        {!preview ? (
          <>
            <Text className="mt-5 text-center text-2xl font-extrabold text-ink-900">
              That invitation is not valid
            </Text>
            <Text className="mt-2 text-center text-sm leading-5 text-ink-500">
              The link may have been mistyped or cut short by an email app. Ask whoever
              invited you to send it again.
            </Text>
          </>
        ) : deadEnd ? (
          <>
            <Text className="mt-5 text-center text-2xl font-extrabold text-ink-900">
              {deadEnd.title}
            </Text>
            <Text className="mt-2 text-center text-sm leading-5 text-ink-500">
              {deadEnd.detail}
            </Text>
          </>
        ) : (
          <>
            <Text className="mt-5 text-center text-sm font-semibold uppercase tracking-wider text-brand-700">
              {preview.invitedBy} invited you
            </Text>
            <Text className="mt-2 text-center text-3xl font-extrabold leading-9 text-ink-900">
              {preview.tripTitle}
            </Text>
            <Text className="mt-3 text-center text-sm leading-5 text-ink-500">
              You were asked for by name, so there is no vote to wait on — accept and
              you are on the trip, in the group chat, and on the roster.
            </Text>
          </>
        )}

        {error ? (
          <Text className="mt-5 text-center text-sm font-semibold text-pass">{error}</Text>
        ) : null}

        <View className="mt-8 w-full">
          {unusable ? (
            <Button label="Go to my trips" onPress={leave} icon="map-outline" />
          ) : (
            <>
              <Button
                label="Accept and join"
                onPress={() => void join()}
                icon="checkmark"
                loading={joining}
              />
              <View className="mt-3">
                <Button label="Not now" variant="ghost" onPress={leave} />
              </View>
            </>
          )}
        </View>
      </View>
    </SafeAreaView>
  );
}
