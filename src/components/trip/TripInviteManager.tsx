import { Ionicons } from '@expo/vector-icons';
import React, { useCallback, useEffect, useState } from 'react';
import {
  ActivityIndicator,
  Alert,
  FlatList,
  Modal,
  Pressable,
  Share,
  Text,
  View,
} from 'react-native';

import { Avatar } from '@/components/ui/Avatar';
import { colors } from '@/constants/theme';
import { inviteShareUrl } from '@/lib/inviteLinks';
import { listConversations } from '@/services/matches';
import {
  createTripInviteLink,
  inviteToTrip,
  listTripInviteLinks,
  listTripPersonalInvites,
  revokeTripInvite,
  revokeTripInviteLink,
} from '@/services/trips';
import type {
  ConversationRow,
  TripInviteLinkRow,
  TripPersonalInviteRow,
} from '@/types/database';
import { formatRelativeTime } from '@/utils/format';

/**
 * How an organizer fills a trip (migration 27).
 *
 * Two ways in, both revocable and both expiring: invite a specific traveler
 * (they get the invitation in their Trips tab and answer it), or create an
 * invite link whose code is the credential. Only the code's hash is stored,
 * so a link's code is shown exactly once, at creation; after that the
 * organizer can see that a link exists, how much it has been used, and kill
 * it, but never read it back.
 */
export function TripInviteManager({
  tripId,
  tripTitle,
  startOpen,
}: {
  tripId: string;
  tripTitle: string;
  /** Nobody else is on the trip yet, so inviting people is the next thing to do. */
  startOpen: boolean;
}) {
  const [open, setOpen] = useState(startOpen);
  const [invites, setInvites] = useState<TripPersonalInviteRow[]>([]);
  const [links, setLinks] = useState<TripInviteLinkRow[]>([]);
  const [busy, setBusy] = useState(false);
  const [pickerOpen, setPickerOpen] = useState(false);
  const [people, setPeople] = useState<ConversationRow[]>([]);

  const load = useCallback(async () => {
    try {
      const [inviteRows, linkRows] = await Promise.all([
        listTripPersonalInvites(tripId),
        listTripInviteLinks(tripId),
      ]);
      setInvites(inviteRows);
      setLinks(linkRows);
    } catch {
      // The section is an organizer extra; a failed load should not break
      // the trip screen itself.
    }
  }, [tripId]);

  useEffect(() => {
    if (open) void load();
  }, [open, load]);

  const pendingCount = invites.filter((invite) => invite.status === 'PENDING').length;
  const liveLinks = links.filter((link) => link.is_live).length;

  const openPicker = async () => {
    try {
      const conversations = await listConversations();
      setPeople(conversations.filter((row) => row.other_profile_type === 'SOLO'));
      setPickerOpen(true);
    } catch (error) {
      Alert.alert(
        'Could not load your matches',
        error instanceof Error ? error.message : 'Please try again.',
      );
    }
  };

  const invitePerson = async (person: ConversationRow) => {
    setPickerOpen(false);
    setBusy(true);
    try {
      await inviteToTrip(tripId, person.other_id);
      Alert.alert(
        'Invitation sent',
        `${person.other_full_name ?? 'That traveler'} can accept or decline it from their Trips tab.`,
      );
      void load();
    } catch (error) {
      Alert.alert(
        'Could not send the invitation',
        error instanceof Error ? error.message : 'Please try again.',
      );
    } finally {
      setBusy(false);
    }
  };

  const createLink = async () => {
    setBusy(true);
    try {
      const { code, expiresAt } = await createTripInviteLink(tripId);
      const url = inviteShareUrl(code);
      void load();
      Alert.alert(
        'Invite link created',
        `Anyone with this link can ask to join ${tripTitle}. It expires ${new Date(
          expiresAt,
        ).toLocaleDateString()}. The code is shown only now, so share it before you close this.`,
        [
          { text: 'Done', style: 'cancel' },
          {
            text: 'Share link',
            onPress: () => {
              void Share.share({ message: `Join my trip on Roamsquad: ${url}` });
            },
          },
        ],
      );
    } catch (error) {
      Alert.alert(
        'Could not create a link',
        error instanceof Error ? error.message : 'Please try again.',
      );
    } finally {
      setBusy(false);
    }
  };

  const confirmRevokeInvite = (invite: TripPersonalInviteRow) => {
    Alert.alert(
      'Revoke this invitation?',
      `${invite.full_name ?? 'That traveler'} will no longer be able to accept it.`,
      [
        { text: 'Keep it', style: 'cancel' },
        {
          text: 'Revoke',
          style: 'destructive',
          onPress: () => {
            void (async () => {
              try {
                await revokeTripInvite(invite.invite_id);
                void load();
              } catch (error) {
                Alert.alert(
                  'Could not revoke it',
                  error instanceof Error ? error.message : 'Please try again.',
                );
              }
            })();
          },
        },
      ],
    );
  };

  const confirmRevokeLink = (link: TripInviteLinkRow) => {
    Alert.alert('Revoke this link?', 'Anyone holding it will no longer be able to use it.', [
      { text: 'Keep it', style: 'cancel' },
      {
        text: 'Revoke',
        style: 'destructive',
        onPress: () => {
          void (async () => {
            try {
              await revokeTripInviteLink(link.link_id);
              void load();
            } catch (error) {
              Alert.alert(
                'Could not revoke it',
                error instanceof Error ? error.message : 'Please try again.',
              );
            }
          })();
        },
      },
    ]);
  };

  return (
    <View className="border-b border-ink-100 px-5 py-3">
      <Pressable
        accessibilityRole="button"
        accessibilityLabel="Manage invitations"
        onPress={() => setOpen((value) => !value)}
        className="flex-row items-center"
      >
        <Ionicons name="mail-open-outline" size={18} color={colors.brand} />
        <Text className="ml-2 flex-1 text-sm font-bold text-ink-900">Invitations</Text>
        <Text className="mr-2 text-xs text-ink-500">
          {pendingCount > 0 ? `${pendingCount} waiting` : ''}
          {liveLinks > 0 ? `${pendingCount > 0 ? ' · ' : ''}${liveLinks} live link${liveLinks === 1 ? '' : 's'}` : ''}
        </Text>
        <Ionicons name={open ? 'chevron-up' : 'chevron-down'} size={18} color={colors.muted} />
      </Pressable>

      {open ? (
        <View className="mt-3">
          <View className="flex-row">
            <Pressable
              accessibilityRole="button"
              onPress={() => void openPicker()}
              className="flex-1 rounded-full bg-brand-400 py-2.5"
            >
              <Text className="text-center text-sm font-bold text-ink-900">Invite a traveler</Text>
            </Pressable>
            <Pressable
              accessibilityRole="button"
              onPress={() => void createLink()}
              className="ml-2 flex-1 rounded-full border border-ink-200 py-2.5"
            >
              <Text className="text-center text-sm font-semibold text-ink-700">
                Create invite link
              </Text>
            </Pressable>
          </View>

          {busy ? (
            <View className="mt-3 items-center">
              <ActivityIndicator color={colors.brand} size="small" />
            </View>
          ) : null}

          {invites.length > 0 ? (
            <View className="mt-4">
              <Text className="mb-1.5 text-xs font-bold uppercase tracking-wider text-ink-400">
                Sent invitations
              </Text>
              {invites.map((invite) => (
                <View key={invite.invite_id} className="flex-row items-center py-1.5">
                  <Avatar uri={invite.avatar_url} name={invite.full_name} size={32} />
                  <View className="ml-2.5 flex-1">
                    <Text className="text-sm font-semibold text-ink-900" numberOfLines={1}>
                      {invite.full_name ?? 'Traveler'}
                    </Text>
                    <Text className="text-xs text-ink-500">
                      {invite.status === 'PENDING'
                        ? `Waiting · expires ${new Date(invite.expires_at).toLocaleDateString()}`
                        : invite.status.charAt(0) + invite.status.slice(1).toLowerCase()}
                    </Text>
                  </View>
                  {invite.status === 'PENDING' ? (
                    <Pressable
                      accessibilityRole="button"
                      accessibilityLabel={`Revoke the invitation to ${invite.full_name ?? 'this traveler'}`}
                      onPress={() => confirmRevokeInvite(invite)}
                      hitSlop={8}
                    >
                      <Text className="text-xs font-semibold text-red-600">Revoke</Text>
                    </Pressable>
                  ) : null}
                </View>
              ))}
            </View>
          ) : null}

          {links.length > 0 ? (
            <View className="mt-4">
              <Text className="mb-1.5 text-xs font-bold uppercase tracking-wider text-ink-400">
                Invite links
              </Text>
              {links.map((link) => (
                <View key={link.link_id} className="flex-row items-center py-1.5">
                  <Ionicons name="link-outline" size={18} color={colors.muted} />
                  <View className="ml-2.5 flex-1">
                    <Text className="text-sm font-semibold text-ink-900">
                      {link.is_live
                        ? 'Live link'
                        : link.revoked_at
                          ? 'Revoked link'
                          : 'Expired link'}
                    </Text>
                    <Text className="text-xs text-ink-500">
                      Used {link.uses}
                      {link.max_uses ? ` of ${link.max_uses}` : ''} · created{' '}
                      {formatRelativeTime(link.created_at)} · expires{' '}
                      {new Date(link.expires_at).toLocaleDateString()}
                    </Text>
                  </View>
                  {link.is_live ? (
                    <Pressable
                      accessibilityRole="button"
                      accessibilityLabel="Revoke this invite link"
                      onPress={() => confirmRevokeLink(link)}
                      hitSlop={8}
                    >
                      <Text className="text-xs font-semibold text-red-600">Revoke</Text>
                    </Pressable>
                  ) : null}
                </View>
              ))}
            </View>
          ) : null}

          {invites.length === 0 && links.length === 0 && !busy ? (
            <Text className="mt-3 text-sm text-ink-500">
              No invitations yet. Invite someone you have matched with, or share a link.
            </Text>
          ) : null}
        </View>
      ) : null}

      <Modal
        visible={pickerOpen}
        animationType="slide"
        onRequestClose={() => setPickerOpen(false)}
      >
        <View className="flex-1 bg-white px-5 pt-14">
          <View className="flex-row items-center justify-between">
            <Text className="text-xl font-extrabold text-ink-900">Invite a traveler</Text>
            <Pressable
              accessibilityRole="button"
              accessibilityLabel="Close"
              onPress={() => setPickerOpen(false)}
            >
              <Ionicons name="close" size={26} color={colors.ink} />
            </Pressable>
          </View>
          <Text className="mt-1 text-sm text-ink-500">
            Pick someone you have matched with. They see the trip and choose.
          </Text>

          <FlatList
            data={people}
            keyExtractor={(item) => item.match_id}
            contentContainerStyle={{ paddingTop: 16, paddingBottom: 24 }}
            renderItem={({ item }) => (
              <Pressable
                accessibilityRole="button"
                onPress={() => void invitePerson(item)}
                className="flex-row items-center py-2.5"
              >
                <Avatar uri={item.other_avatar_url} name={item.other_full_name} size={44} />
                <Text className="ml-3 flex-1 text-base font-semibold text-ink-900" numberOfLines={1}>
                  {item.other_full_name ?? 'Traveler'}
                </Text>
                <Ionicons name="send-outline" size={19} color={colors.brand} />
              </Pressable>
            )}
            ListEmptyComponent={
              <Text className="mt-10 text-center text-sm text-ink-500">
                No matches to invite yet. Match with a traveler first, or share an invite
                link instead.
              </Text>
            }
          />
        </View>
      </Modal>
    </View>
  );
}
