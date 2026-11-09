import { Ionicons } from '@expo/vector-icons';
import { useNavigation } from '@react-navigation/native';
import type { NativeStackNavigationProp } from '@react-navigation/native-stack';
import React, { useCallback, useEffect, useState } from 'react';
import { ActivityIndicator, FlatList, Pressable, Text, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { Avatar } from '@/components/ui/Avatar';
import { Button } from '@/components/ui/Button';
import { EmptyState } from '@/components/ui/EmptyState';
import { VerifiedBadge } from '@/components/ui/VerifiedBadge';
import { PLUS_ENABLED } from '@/constants/config';
import { colors } from '@/constants/theme';
import type { RootStackParamList } from '@/navigation/types';
import { type Admirer, isPlus, likesWaitingCount, whoLikedMe } from '@/services/billing';
import { formatRelativeTime } from '@/utils/format';

type Navigation = NativeStackNavigationProp<RootStackParamList>;

/**
 * Who liked you.
 *
 * The count is free — that is the hook. The names are the paid answer, and the
 * gating lives in the database, so this screen simply shows what it is given.
 */
export function WhoLikedYouScreen() {
  const navigation = useNavigation<Navigation>();
  const [admirers, setAdmirers] = useState<Admirer[]>([]);
  const [waiting, setWaiting] = useState(0);
  const [plus, setPlus] = useState(false);
  const [loading, setLoading] = useState(true);

  const load = useCallback(async () => {
    try {
      const [entitled, count, rows] = await Promise.all([
        isPlus(),
        likesWaitingCount(),
        whoLikedMe(),
      ]);
      // Migration 47 makes who_liked_me() answer everybody, so the screen
      // has rows to show and no tier to check.
      setPlus(PLUS_ENABLED ? entitled : true);
      setWaiting(count);
      setAdmirers(rows);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void load();
  }, [load]);

  if (loading) {
    return (
      <SafeAreaView className="flex-1 items-center justify-center bg-white" edges={['bottom']}>
        <ActivityIndicator color={colors.brand} />
      </SafeAreaView>
    );
  }

  if (!plus) {
    return (
      <SafeAreaView className="flex-1 bg-white" edges={['bottom']}>
        <View className="flex-1 items-center justify-center px-8">
          <View className="h-20 w-20 items-center justify-center rounded-full bg-brand-50">
            <Ionicons name="heart" size={36} color={colors.brand} />
          </View>

          <Text className="mt-5 text-center text-2xl font-extrabold text-ink-900">
            {waiting === 0
              ? 'Nobody yet'
              : waiting === 1
                ? '1 traveler likes you'
                : `${waiting} travelers like you`}
          </Text>
          <Text className="mt-2 text-center text-sm leading-5 text-ink-500">
            {waiting === 0
              ? 'Keep swiping — likes show up here as they arrive.'
              : 'RoamSquad+ shows you who they are, so you can match straight back.'}
          </Text>

          {waiting > 0 ? (
            <View className="mt-7 w-full">
              <Button
                label="See who liked you"
                onPress={() => navigation.navigate('Paywall', { reason: 'who-liked-you' })}
                icon="sparkles"
              />
            </View>
          ) : null}
        </View>
      </SafeAreaView>
    );
  }

  return (
    <SafeAreaView className="flex-1 bg-white" edges={['bottom']}>
      {admirers.length === 0 ? (
        <EmptyState
          icon="heart-outline"
          title="Nobody yet"
          description="Likes show up here as they arrive. Keep swiping."
        />
      ) : (
        <FlatList
          data={admirers}
          keyExtractor={(item) => item.id}
          renderItem={({ item }) => {
            const name =
              (item.profile_type === 'GROUP' ? item.trip_title : item.full_name) ??
              item.full_name ??
              'Traveler';

            return (
              <Pressable
                accessibilityRole="button"
                onPress={() => navigation.navigate('Main', { screen: 'Discover' })}
                className="flex-row items-center border-b border-ink-100 px-5 py-3.5"
              >
                <Avatar uri={item.avatar_url} name={name} size={52} />
                <View className="ml-3 flex-1">
                  <View className="flex-row items-center">
                    <Text className="text-base font-bold text-ink-900" numberOfLines={1}>
                      {name}
                    </Text>
                    {item.id_verified_at ? (
                      <View className="ml-2">
                        <VerifiedBadge verified size="sm" />
                      </View>
                    ) : null}
                  </View>
                  <Text className="mt-0.5 text-xs text-ink-400">
                    Liked you {formatRelativeTime(item.liked_at)}
                  </Text>
                </View>
                <Ionicons name="chevron-forward" size={18} color={colors.mutedLight} />
              </Pressable>
            );
          }}
        />
      )}
    </SafeAreaView>
  );
}
