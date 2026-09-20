import { Ionicons } from '@expo/vector-icons';
import { useNavigation } from '@react-navigation/native';
import type { NativeStackNavigationProp } from '@react-navigation/native-stack';
import React, { useMemo } from 'react';
import { ActivityIndicator, FlatList, Pressable, Text, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { Avatar } from '@/components/ui/Avatar';
import { EmptyState } from '@/components/ui/EmptyState';
import { colors } from '@/constants/theme';
import { useAuth } from '@/context/AuthContext';
import { useConversations } from '@/hooks/useConversations';
import type { RootStackParamList } from '@/navigation/types';
import type { ConversationRow, ProfileType } from '@/types/database';
import { formatRelativeTime } from '@/utils/format';

type Navigation = NativeStackNavigationProp<RootStackParamList>;

interface MatchesScreenProps {
  /** Restricts the list to group trips (Trips tab) or solos. */
  filter?: ProfileType;
  title?: string;
  subtitle?: string;
}

function displayName(conversation: ConversationRow): string {
  if (conversation.other_profile_type === 'GROUP') {
    return conversation.other_trip_title ?? conversation.other_full_name ?? 'Group trip';
  }
  return conversation.other_full_name ?? 'Traveller';
}

export function MatchesScreen({
  filter,
  title = 'Messages',
  subtitle = 'Your matches and conversations',
}: MatchesScreenProps) {
  const navigation = useNavigation<Navigation>();
  const { userId } = useAuth();
  const { conversations, loading, error, reload } = useConversations();

  const visible = useMemo(
    () =>
      filter ? conversations.filter((row) => row.other_profile_type === filter) : conversations,
    [conversations, filter],
  );

  const fresh = useMemo(() => visible.filter((row) => !row.last_message), [visible]);
  const talking = useMemo(() => visible.filter((row) => row.last_message), [visible]);

  const openChat = (conversation: ConversationRow) => {
    navigation.navigate('Chat', {
      matchId: conversation.match_id,
      partnerId: conversation.other_id,
      partnerName: displayName(conversation),
      partnerAvatar: conversation.other_avatar_url,
    });
  };

  if (loading) {
    return (
      <SafeAreaView className="flex-1 items-center justify-center bg-white" edges={['top']}>
        <ActivityIndicator color={colors.brand} size="large" />
      </SafeAreaView>
    );
  }

  return (
    <SafeAreaView className="flex-1 bg-white" edges={['top']}>
      <View className="px-5 pb-2 pt-2">
        <Text className="text-3xl font-extrabold text-ink-900">{title}</Text>
        <Text className="mt-1 text-sm text-ink-500">{subtitle}</Text>
      </View>

      {error ? (
        <EmptyState
          icon="cloud-offline-outline"
          title="Could not load your matches"
          description={error}
          actionLabel="Try again"
          onAction={() => void reload()}
        />
      ) : visible.length === 0 ? (
        <EmptyState
          icon="heart-outline"
          title={filter === 'GROUP' ? 'No trips joined yet' : 'No matches yet'}
          description="Swipe right on a trip or a traveller in Discover — matches show up here."
          actionLabel="Start swiping"
          onAction={() => navigation.navigate('Main', { screen: 'Discover' })}
        />
      ) : (
        <FlatList
          data={talking}
          keyExtractor={(item) => item.match_id}
          contentContainerStyle={{ paddingBottom: 24 }}
          ListHeaderComponent={
            fresh.length > 0 ? (
              <View className="pb-2 pt-3">
                <Text className="px-5 pb-3 text-xs font-bold uppercase tracking-wider text-ink-400">
                  New matches
                </Text>
                <FlatList
                  horizontal
                  showsHorizontalScrollIndicator={false}
                  data={fresh}
                  keyExtractor={(item) => item.match_id}
                  contentContainerStyle={{ paddingHorizontal: 20 }}
                  renderItem={({ item }) => (
                    <Pressable
                      accessibilityRole="button"
                      onPress={() => openChat(item)}
                      className="mr-4 w-20 items-center"
                    >
                      <View className="rounded-full border-2 border-brand-400 p-0.5">
                        <Avatar
                          uri={item.other_avatar_url}
                          name={displayName(item)}
                          size={62}
                        />
                      </View>
                      <Text
                        className="mt-1.5 text-center text-xs text-ink-700"
                        numberOfLines={1}
                      >
                        {displayName(item)}
                      </Text>
                    </Pressable>
                  )}
                />
                {talking.length > 0 ? (
                  <Text className="px-5 pb-1 pt-5 text-xs font-bold uppercase tracking-wider text-ink-400">
                    Conversations
                  </Text>
                ) : null}
              </View>
            ) : null
          }
          renderItem={({ item }) => {
            const mine = item.last_message_sender === userId;
            return (
              <Pressable
                accessibilityRole="button"
                onPress={() => openChat(item)}
                className="flex-row items-center px-5 py-3"
              >
                <Avatar uri={item.other_avatar_url} name={displayName(item)} size={56} />

                <View className="ml-3 flex-1">
                  <View className="flex-row items-center">
                    <Text className="flex-1 text-base font-bold text-ink-900" numberOfLines={1}>
                      {displayName(item)}
                    </Text>
                    <Text className="ml-2 text-xs text-ink-400">
                      {formatRelativeTime(item.last_message_at ?? item.matched_at)}
                    </Text>
                  </View>

                  <View className="mt-0.5 flex-row items-center">
                    {item.other_profile_type === 'GROUP' ? (
                      <Ionicons
                        name="people"
                        size={13}
                        color={colors.brand}
                        style={{ marginRight: 4 }}
                      />
                    ) : null}
                    <Text className="flex-1 text-sm text-ink-500" numberOfLines={1}>
                      {mine ? 'You: ' : ''}
                      {item.last_message}
                    </Text>
                  </View>
                </View>
              </Pressable>
            );
          }}
        />
      )}
    </SafeAreaView>
  );
}
