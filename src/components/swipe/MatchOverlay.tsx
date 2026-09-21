import { Ionicons } from '@expo/vector-icons';
import { LinearGradient } from 'expo-linear-gradient';
import React from 'react';
import { Modal, Text, View } from 'react-native';

import { Avatar, AvatarStack } from '@/components/ui/Avatar';
import { Button } from '@/components/ui/Button';
import { colors } from '@/constants/theme';
import type { ProfileRow } from '@/types/database';
import { pluralize } from '@/utils/format';

interface MatchOverlayProps {
  visible: boolean;
  me: ProfileRow | null;
  match: ProfileRow | null;
  /**
   * A trip's half of the match has not landed yet: the crew still has to swipe
   * back. Shown as the same moment, told honestly, rather than a celebration
   * for something that has not happened.
   */
  pending?: boolean;
  onOpenChat: () => void;
  onKeepExploring: () => void;
}

function CheckRow({ label }: { label: string }) {
  return (
    <View className="mt-3 flex-row items-center">
      <View className="h-6 w-6 items-center justify-center rounded-full bg-brand-400">
        <Ionicons name="checkmark" size={14} color={colors.ink} />
      </View>
      <Text className="ml-3 text-sm text-white">{label}</Text>
    </View>
  );
}

/** The moment a swipe lands, whether it completed a match or started one. */
export function MatchOverlay({
  visible,
  me,
  match,
  pending = false,
  onOpenChat,
  onKeepExploring,
}: MatchOverlayProps) {
  if (!match) return null;

  const isGroup = match.profile_type === 'GROUP';
  const matchName = isGroup
    ? (match.trip_title ?? match.full_name ?? 'Group trip')
    : (match.full_name ?? 'Traveler');
  const memberAvatars = match.member_avatars.slice(0, 4);
  const memberOverflow = Math.max((match.group_size ?? 0) - memberAvatars.length, 0);

  return (
    <Modal visible={visible} transparent animationType="fade" onRequestClose={onKeepExploring}>
      <LinearGradient colors={['#0B1220', '#12263F']} className="flex-1 px-8 py-16">
        <View className="flex-1 items-center justify-center">
          <Text className="text-center text-4xl font-extrabold text-brand-300">
            {pending ? 'Swipe sent' : 'Trip Match!'}
          </Text>
          <Text className="mt-2 text-center text-base text-white/80">
            {pending
              ? 'Now the crew swipes back. You will hear when it is a match.'
              : isGroup
                ? 'You matched with a trip!'
                : 'You matched with a traveler!'}
          </Text>

          <View className="mt-10 flex-row items-center justify-center">
            <Avatar uri={me?.avatar_url ?? null} name={me?.full_name ?? null} size={112} ring />
            <View className="z-10 -mx-5 h-12 w-12 items-center justify-center rounded-full bg-brand-400">
              <Ionicons name="heart" size={22} color={colors.ink} />
            </View>
            <Avatar uri={match.avatar_url} name={matchName} size={112} ring />
          </View>

          <View className="mt-6 flex-row items-start justify-center">
            <View className="w-32 items-center">
              <Text className="text-base font-bold text-white" numberOfLines={1}>
                You
              </Text>
              <Text className="text-xs text-white/60">
                {me?.profile_type === 'GROUP' ? 'Group trip' : 'Solo traveler'}
              </Text>
            </View>
            <View className="w-32 items-center">
              <Text className="text-center text-base font-bold text-white" numberOfLines={2}>
                {matchName}
              </Text>
              {isGroup && match.group_size ? (
                <>
                  <Text className="text-xs text-white/60">
                    {pluralize(match.group_size, 'traveler')}
                  </Text>
                  <View className="mt-2">
                    <AvatarStack uris={memberAvatars} extraCount={memberOverflow} size={26} />
                  </View>
                </>
              ) : null}
            </View>
          </View>

          <View className="mt-8 w-full">
            {pending ? (
              <>
                <CheckRow label="You swiped right" />
                <CheckRow label="The crew decides together" />
                <CheckRow label="Chat opens the moment it is a match" />
              </>
            ) : (
              <>
                <CheckRow
                  label={isGroup ? 'Solo traveler + group trip' : 'You both swiped right'}
                />
                <CheckRow label="Shared travel vibe" />
                <CheckRow label="Ready to plan together" />
              </>
            )}
          </View>
        </View>

        <View>
          {pending ? (
            <Button label="Keep Swiping" onPress={onKeepExploring} />
          ) : (
            <>
              <Button
                label={isGroup ? 'View Trip & Chat' : 'Say Hello'}
                onPress={onOpenChat}
                icon="chatbubble-ellipses"
              />
              <View className="h-3" />
              <Button label="Keep Exploring" onPress={onKeepExploring} variant="ghost" />
            </>
          )}
        </View>
      </LinearGradient>
    </Modal>
  );
}
