import { Ionicons } from '@expo/vector-icons';
import React, { useCallback, useEffect, useState } from 'react';
import {
  ActivityIndicator,
  KeyboardAvoidingView,
  Modal,
  Platform,
  Pressable,
  ScrollView,
  Text,
  TextInput,
  View,
} from 'react-native';

import { Avatar } from '@/components/ui/Avatar';
import { colors } from '@/constants/theme';
import { invitableMatches, inviteToTrip, inviteToTripByEmail } from '@/services/trips';
import type { InvitableMatch } from '@/services/trips';

const LOOKS_LIKE_EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

/**
 * Asking somebody to come along.
 *
 * Two ways in, and only two. A traveler already on RoamSquad has to be
 * somebody the organizer matched with — an invitation from a stranger is just
 * a message from a stranger, and "add anyone by id" is how an app becomes a
 * way to pester people. Somebody who is not here yet is reached by email,
 * because there is nothing else to reach them by.
 *
 * Neither one waves anybody aboard. An invitation creates the same proposal a
 * right swipe would, and the crew still votes on it under the trip's own bar,
 * so this sheet says "asked" rather than "added".
 */
export function TripInviteSheet({
  groupId,
  tripTitle,
  visible,
  onClose,
  onInvited,
}: {
  groupId: string;
  tripTitle: string;
  visible: boolean;
  onClose: () => void;
  /** So the screen behind can refresh its roster and pending votes. */
  onInvited?: () => void;
}) {
  const [matches, setMatches] = useState<InvitableMatch[]>([]);
  const [loading, setLoading] = useState(true);
  const [busyId, setBusyId] = useState<string | null>(null);
  const [asked, setAsked] = useState<string[]>([]);
  const [email, setEmail] = useState('');
  const [emailBusy, setEmailBusy] = useState(false);
  const [emailSent, setEmailSent] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    setLoading(true);
    try {
      setMatches(await invitableMatches(groupId));
      setError(null);
    } catch (loadError) {
      setError(loadError instanceof Error ? loadError.message : 'Could not load your matches.');
    } finally {
      setLoading(false);
    }
  }, [groupId]);

  useEffect(() => {
    if (!visible) return;
    setAsked([]);
    setEmailSent(null);
    setError(null);
    void load();
  }, [visible, load]);

  const ask = useCallback(
    async (match: InvitableMatch) => {
      if (busyId) return;
      setBusyId(match.id);
      setError(null);
      try {
        await inviteToTrip(groupId, match.id);
        // Kept in the list, marked, rather than vanishing: an organizer
        // working down their matches needs to see what they just did.
        setAsked((prev) => [...prev, match.id]);
        onInvited?.();
      } catch (askError) {
        setError(askError instanceof Error ? askError.message : 'Could not send that.');
      } finally {
        setBusyId(null);
      }
    },
    [busyId, groupId, onInvited],
  );

  const askByEmail = useCallback(async () => {
    const address = email.trim();
    if (emailBusy || !LOOKS_LIKE_EMAIL.test(address)) return;
    setEmailBusy(true);
    setError(null);
    try {
      await inviteToTripByEmail(groupId, address);
      setEmailSent(address);
      setEmail('');
      onInvited?.();
    } catch (emailError) {
      setError(emailError instanceof Error ? emailError.message : 'Could not send that.');
    } finally {
      setEmailBusy(false);
    }
  }, [email, emailBusy, groupId, onInvited]);

  return (
    <Modal visible={visible} transparent animationType="slide" onRequestClose={onClose}>
      <KeyboardAvoidingView
        className="flex-1 justify-end"
        behavior={Platform.OS === 'ios' ? 'padding' : undefined}
      >
        <View className="flex-1 justify-end bg-ink-900/60">
          <View className="max-h-[88%] rounded-t-3xl bg-white pb-8 pt-3">
            <View className="mb-3 h-1 w-10 self-center rounded-full bg-ink-200" />

            <View className="flex-row items-start px-6 pb-2">
              <View className="flex-1 pr-3">
                <Text className="text-xl font-bold text-ink-900">Invite a traveler</Text>
                <Text className="mt-0.5 text-sm text-ink-500" numberOfLines={1}>
                  {tripTitle}
                </Text>
              </View>
              <Pressable accessibilityRole="button" accessibilityLabel="Close" onPress={onClose}>
                <Ionicons name="close" size={24} color={colors.muted} />
              </Pressable>
            </View>

            <ScrollView
              className="px-6"
              contentContainerStyle={{ paddingBottom: 12 }}
              keyboardShouldPersistTaps="handled"
            >
              <Text className="mb-3 mt-2 text-xs leading-4 text-ink-500">
                An invitation goes to the crew the same way a swipe does — they
                still decide together.
              </Text>

              <Text className="mb-2 mt-2 text-sm font-semibold text-ink-900">
                Travelers you matched with
              </Text>

              {loading ? (
                <View className="py-6">
                  <ActivityIndicator color={colors.brand} />
                </View>
              ) : matches.length === 0 ? (
                <View className="rounded-2xl border border-ink-100 bg-ink-100/40 px-4 py-5">
                  <Text className="text-sm leading-5 text-ink-500">
                    Nobody to invite yet. Match with travelers in Discover and
                    they will show up here — or send an email invitation below.
                  </Text>
                </View>
              ) : (
                matches.map((match) => {
                  const done = asked.includes(match.id);
                  return (
                    <View
                      key={match.id}
                      className="flex-row items-center border-b border-ink-100 py-3"
                    >
                      <Avatar uri={match.avatar_url} name={match.full_name} size={42} />
                      <Text
                        className="ml-3 flex-1 text-[15px] font-semibold text-ink-900"
                        numberOfLines={1}
                      >
                        {match.full_name ?? 'Traveler'}
                      </Text>

                      {done ? (
                        <View className="flex-row items-center rounded-full bg-brand-50 px-3 py-2">
                          <Ionicons name="checkmark" size={15} color={colors.brand} />
                          <Text className="ml-1 text-[13px] font-semibold text-brand-700">
                            Asked
                          </Text>
                        </View>
                      ) : (
                        <Pressable
                          accessibilityRole="button"
                          accessibilityLabel={`Invite ${match.full_name ?? 'this traveler'}`}
                          disabled={busyId !== null}
                          onPress={() => void ask(match)}
                          className="rounded-full bg-brand-500 px-4 py-2"
                        >
                          {busyId === match.id ? (
                            <ActivityIndicator color="#fff" size="small" />
                          ) : (
                            <Text className="text-[13px] font-semibold text-white">Invite</Text>
                          )}
                        </Pressable>
                      )}
                    </View>
                  );
                })
              )}

              <Text className="mb-2 mt-7 text-sm font-semibold text-ink-900">
                Not on RoamSquad yet
              </Text>
              <View className="flex-row items-center">
                <TextInput
                  value={email}
                  onChangeText={(next) => {
                    setEmail(next);
                    setEmailSent(null);
                  }}
                  placeholder="name@example.com"
                  placeholderTextColor={colors.mutedLight}
                  autoCapitalize="none"
                  autoCorrect={false}
                  keyboardType="email-address"
                  className="mr-2 flex-1 rounded-2xl border border-ink-200 px-4 py-3 text-base text-ink-900"
                />
                <Pressable
                  accessibilityRole="button"
                  accessibilityLabel="Send email invitation"
                  disabled={emailBusy || !LOOKS_LIKE_EMAIL.test(email.trim())}
                  onPress={() => void askByEmail()}
                  className={`rounded-2xl px-4 py-3.5 ${
                    LOOKS_LIKE_EMAIL.test(email.trim()) ? 'bg-brand-500' : 'bg-ink-200'
                  }`}
                >
                  {emailBusy ? (
                    <ActivityIndicator color="#fff" size="small" />
                  ) : (
                    <Text className="text-[15px] font-semibold text-white">Send</Text>
                  )}
                </Pressable>
              </View>

              {emailSent ? (
                <Text className="mt-2 text-xs leading-4 text-brand-700">
                  Invitation created for {emailSent}. It is waiting on them to
                  open it.
                </Text>
              ) : (
                <Text className="mt-2 text-xs leading-4 text-ink-400">
                  They get a link that brings them into this trip once they join.
                </Text>
              )}

              {error ? (
                <Text className="mt-4 text-center text-[13px] text-red-600">{error}</Text>
              ) : null}
            </ScrollView>
          </View>
        </View>
      </KeyboardAvoidingView>
    </Modal>
  );
}
