import { Ionicons } from '@expo/vector-icons';
import { useFocusEffect, useNavigation } from '@react-navigation/native';
import type { NativeStackNavigationProp } from '@react-navigation/native-stack';
import * as WebBrowser from 'expo-web-browser';
import React, { useCallback, useState } from 'react';
import { Alert, Linking, Pressable, ScrollView, Text, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { Avatar } from '@/components/ui/Avatar';
import { galleryFor, PhotoGallery } from '@/components/ui/PhotoGallery';
import { Pill } from '@/components/ui/Pill';
import { CheckBadges, VerifiedBadge } from '@/components/ui/VerifiedBadge';
import {
  MAX_PROFILE_PHOTOS,
  PRIVACY_POLICY_URL,
  SUPPORT_EMAIL,
  TERMS_URL,
} from '@/constants/config';
import { colors } from '@/constants/theme';
import { useAuth } from '@/context/AuthContext';
import type { RootStackParamList } from '@/navigation/types';
import { getVerificationStatus } from '@/services/verification';
import { formatTripDates, pluralize } from '@/utils/format';

type Navigation = NativeStackNavigationProp<RootStackParamList>;

function Row({
  icon,
  label,
  onPress,
  tone = 'default',
  trailing,
}: {
  icon: keyof typeof Ionicons.glyphMap;
  label: string;
  onPress: () => void;
  tone?: 'default' | 'danger';
  trailing?: string;
}) {
  const danger = tone === 'danger';
  return (
    <Pressable
      accessibilityRole="button"
      onPress={onPress}
      className="flex-row items-center border-b border-ink-100 px-5 py-4"
    >
      <Ionicons name={icon} size={20} color={danger ? colors.danger : colors.muted} />
      <Text className={`ml-4 flex-1 text-base ${danger ? 'text-red-600' : 'text-ink-900'}`}>
        {label}
      </Text>
      {trailing ? <Text className="mr-2 text-sm text-ink-400">{trailing}</Text> : null}
      <Ionicons name="chevron-forward" size={18} color={colors.mutedLight} />
    </Pressable>
  );
}

function Section({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <View className="mt-6">
      <Text className="px-5 pb-2 text-xs font-bold uppercase tracking-wider text-ink-400">
        {title}
      </Text>
      <View className="border-t border-ink-100 bg-white">{children}</View>
    </View>
  );
}

export function ProfileScreen() {
  const navigation = useNavigation<Navigation>();
  const { profile, signOut, deleteAccount } = useAuth();
  const [busy, setBusy] = useState(false);
  const [canVerify, setCanVerify] = useState(false);

  // Offered only once the server has a provider to send people to. A row that
  // opens onto "not available" is worse than no row.
  useFocusEffect(
    useCallback(() => {
      let active = true;
      getVerificationStatus()
        .then((status) => {
          if (active) setCanVerify(status.identityAvailable);
        })
        .catch(() => undefined);
      return () => {
        active = false;
      };
    }, []),
  );

  const isGroup = profile?.profile_type === 'GROUP';
  const gallery = galleryFor(profile?.avatar_url, profile?.photos);
  const tripDates = formatTripDates(
    profile?.trip_start_date ?? null,
    profile?.trip_end_date ?? null,
  );

  const openLink = (url: string) => void WebBrowser.openBrowserAsync(url);

  const confirmSignOut = () => {
    Alert.alert('Sign out?', 'You can sign back in any time.', [
      { text: 'Cancel', style: 'cancel' },
      {
        text: 'Sign out',
        style: 'destructive',
        onPress: () => {
          void (async () => {
            try {
              await signOut();
            } catch (error) {
              Alert.alert(
                'Could not sign out',
                error instanceof Error ? error.message : 'Please try again.',
              );
            }
          })();
        },
      },
    ]);
  };

  /**
   * Account deletion (App Store Guideline 5.1.1). Two confirmations, because
   * this wipes the profile, matches, messages and the login itself.
   */
  const confirmDelete = () => {
    Alert.alert(
      'Delete your account?',
      'This permanently deletes your profile, matches, messages and photos. It cannot be undone.',
      [
        { text: 'Cancel', style: 'cancel' },
        {
          text: 'Continue',
          style: 'destructive',
          onPress: () =>
            Alert.alert('Last check', 'Delete everything and sign out for good?', [
              { text: 'Keep my account', style: 'cancel' },
              {
                text: 'Delete forever',
                style: 'destructive',
                onPress: () => {
                  void (async () => {
                    setBusy(true);
                    try {
                      await deleteAccount();
                    } catch (error) {
                      Alert.alert(
                        'Could not delete the account',
                        error instanceof Error
                          ? error.message
                          : `Please contact ${SUPPORT_EMAIL}.`,
                      );
                    } finally {
                      setBusy(false);
                    }
                  })();
                },
              },
            ]),
        },
      ],
    );
  };

  return (
    <SafeAreaView className="flex-1 bg-ink-100" edges={['top']}>
      <ScrollView contentContainerStyle={{ paddingBottom: 40 }}>
        <View className="items-center bg-white px-5 pb-6 pt-4">
          <Avatar
            uri={profile?.avatar_url ?? null}
            name={profile?.full_name ?? null}
            size={104}
          />

          <Text className="mt-3 text-2xl font-extrabold text-ink-900">
            {profile?.full_name ?? 'Your profile'}
            {profile?.age ? `, ${profile.age}` : ''}
          </Text>

          {profile?.phone_verified ? (
            <View className="mt-2">
              <VerifiedBadge verified />
            </View>
          ) : null}
          <CheckBadges
            idVerifiedAt={profile?.id_verified_at}
            registryCheckedAt={profile?.registry_checked_at}
          />

          <View className="mt-2 flex-row items-center rounded-full bg-brand-50 px-3 py-1.5">
            <Ionicons name={isGroup ? 'people' : 'person'} size={14} color={colors.brand} />
            <Text className="ml-1.5 text-xs font-semibold text-brand-700">
              {isGroup
                ? `Group trip${profile?.group_size ? ` · ${pluralize(profile.group_size, 'traveler')}` : ''}`
                : 'Solo traveler'}
            </Text>
          </View>

          {isGroup && profile?.trip_title ? (
            <Text className="mt-3 text-center text-base font-semibold text-ink-900">
              {profile.trip_title}
            </Text>
          ) : null}
          {tripDates ? <Text className="text-xs text-ink-500">{tripDates}</Text> : null}

          {profile?.bio ? (
            <Text className="mt-3 text-center text-sm leading-5 text-ink-500">
              {profile.bio}
            </Text>
          ) : null}

          {profile?.travel_styles.length ? (
            <View className="mt-4 flex-row flex-wrap justify-center">
              {profile.travel_styles.map((style) => (
                <Pill key={style} label={style} size="sm" />
              ))}
            </View>
          ) : null}

          {profile?.destinations.length ? (
            <View className="mt-1 flex-row items-center">
              <Ionicons name="location-outline" size={14} color={colors.muted} />
              <Text className="ml-1.5 text-xs text-ink-500">
                {profile.destinations.join(' · ')}
              </Text>
            </View>
          ) : null}

          {profile?.budget_range ? (
            <View className="mt-1 flex-row items-center">
              <Ionicons name="wallet-outline" size={14} color={colors.muted} />
              <Text className="ml-1.5 text-xs text-ink-500">{profile.budget_range} budget</Text>
            </View>
          ) : null}
        </View>

        {/*
          Your photos, the way other people see them. Uploading several and
          then finding only the circular avatar on your own profile reads as
          though the rest were lost.
        */}
        {gallery.length > 0 ? (
          <View className="mt-3 bg-white py-4">
            <View className="flex-row items-center justify-between px-5 pb-3">
              <Text className="text-sm font-semibold text-ink-900">Your photos</Text>
              <Text className="text-xs text-ink-400">
                {gallery.length} of {MAX_PROFILE_PHOTOS}
              </Text>
            </View>
            <PhotoGallery photos={gallery} label="Your photos" />
          </View>
        ) : null}

        <Section title="Roamsquad+">
          <Row
            icon="heart-outline"
            label="See who liked you"
            onPress={() => navigation.navigate('WhoLikedYou')}
          />
          <Row
            icon="sparkles-outline"
            label="Upgrade to Roamsquad+"
            onPress={() => navigation.navigate('Paywall', undefined)}
          />
        </Section>

        <Section title="Your profile">
          <Row
            icon="create-outline"
            label="Edit profile & preferences"
            onPress={() => navigation.navigate('EditProfile')}
          />
          {!isGroup && (canVerify || profile?.id_verified_at) ? (
            <Row
              icon="id-card-outline"
              label="ID verification"
              trailing={profile?.id_verified_at ? 'Verified' : undefined}
              onPress={() => navigation.navigate('Verification')}
            />
          ) : null}
          <Row
            icon="notifications-outline"
            label="Email notifications"
            onPress={() => navigation.navigate('EmailSettings')}
          />
          <Row
            icon="hand-left-outline"
            label="Blocked travelers"
            onPress={() => navigation.navigate('BlockedUsers')}
          />
        </Section>

        <Section title="Safety & legal">
          <Row
            icon="shield-checkmark-outline"
            label="Privacy Policy"
            onPress={() => openLink(PRIVACY_POLICY_URL)}
          />
          <Row
            icon="document-text-outline"
            label="Terms of Service"
            onPress={() => openLink(TERMS_URL)}
          />
          <Row
            icon="ribbon-outline"
            label="Licenses & credits"
            onPress={() => navigation.navigate('Credits')}
          />
          <Row
            icon="mail-outline"
            label="Contact support"
            trailing={SUPPORT_EMAIL}
            onPress={() => void Linking.openURL(`mailto:${SUPPORT_EMAIL}`)}
          />
        </Section>

        <Section title="Account">
          <Row icon="log-out-outline" label="Sign out" onPress={confirmSignOut} />
          <Row
            icon="trash-outline"
            label={busy ? 'Deleting…' : 'Delete account'}
            tone="danger"
            onPress={busy ? () => undefined : confirmDelete}
          />
        </Section>

        <Text className="mt-8 text-center text-xs text-ink-400">
          Roamsquad · Travel Better, Together
        </Text>
      </ScrollView>
    </SafeAreaView>
  );
}
