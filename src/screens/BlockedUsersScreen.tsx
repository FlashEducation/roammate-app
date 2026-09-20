import React, { useCallback, useEffect, useState } from 'react';
import { ActivityIndicator, Alert, FlatList, Pressable, Text, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { Avatar } from '@/components/ui/Avatar';
import { EmptyState } from '@/components/ui/EmptyState';
import { colors } from '@/constants/theme';
import { useAuth } from '@/context/AuthContext';
import { listBlockedProfiles, unblockUser } from '@/services/moderation';
import type { BlockedProfileRow } from '@/types/database';
import { formatRelativeTime } from '@/utils/format';

export function BlockedUsersScreen() {
  const { userId } = useAuth();
  const [blocked, setBlocked] = useState<BlockedProfileRow[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    if (!userId) return;

    try {
      setBlocked(await listBlockedProfiles());
      setError(null);
    } catch (loadError) {
      setError(
        loadError instanceof Error ? loadError.message : 'Could not load your blocked list.',
      );
    } finally {
      setLoading(false);
    }
  }, [userId]);

  useEffect(() => {
    void load();
  }, [load]);

  const unblock = (target: BlockedProfileRow) => {
    if (!userId) return;

    Alert.alert(
      'Unblock?',
      `${target.full_name ?? 'This traveller'} will show up in Discover again.`,
      [
        { text: 'Cancel', style: 'cancel' },
        {
          text: 'Unblock',
          onPress: () => {
            void (async () => {
              try {
                await unblockUser(userId, target.id);
                setBlocked((prev) => prev.filter((row) => row.id !== target.id));
              } catch (unblockError) {
                Alert.alert(
                  'Could not unblock',
                  unblockError instanceof Error ? unblockError.message : 'Please try again.',
                );
              }
            })();
          },
        },
      ],
    );
  };

  if (loading) {
    return (
      <SafeAreaView className="flex-1 items-center justify-center bg-white" edges={['bottom']}>
        <ActivityIndicator color={colors.brand} />
      </SafeAreaView>
    );
  }

  return (
    <SafeAreaView className="flex-1 bg-white" edges={['bottom']}>
      {error ? (
        <EmptyState
          icon="cloud-offline-outline"
          title="Could not load your blocked list"
          description={error}
          actionLabel="Try again"
          onAction={() => void load()}
        />
      ) : blocked.length === 0 ? (
        <EmptyState
          icon="hand-left-outline"
          title="Nobody is blocked"
          description="Travellers you block from a chat or a profile show up here."
        />
      ) : (
        <FlatList
          data={blocked}
          keyExtractor={(item) => item.id}
          renderItem={({ item }) => (
            <View className="flex-row items-center border-b border-ink-100 px-5 py-4">
              <Avatar uri={item.avatar_url} name={item.full_name} size={44} />

              <View className="ml-3 flex-1">
                <Text className="text-base text-ink-900" numberOfLines={1}>
                  {item.full_name ?? 'Traveller'}
                </Text>
                <Text className="text-xs text-ink-400">
                  Blocked {formatRelativeTime(item.blocked_at)}
                </Text>
              </View>

              <Pressable
                accessibilityRole="button"
                accessibilityLabel={`Unblock ${item.full_name ?? 'traveller'}`}
                onPress={() => unblock(item)}
                className="rounded-full border border-ink-200 px-4 py-2"
              >
                <Text className="text-sm font-semibold text-ink-900">Unblock</Text>
              </Pressable>
            </View>
          )}
        />
      )}
    </SafeAreaView>
  );
}
