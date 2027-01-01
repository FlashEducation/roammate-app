import { NavigationContainer, useNavigation } from '@react-navigation/native';
import { createNativeStackNavigator } from '@react-navigation/native-stack';
import * as Notifications from 'expo-notifications';
import React, { useEffect, useRef } from 'react';
import { ActivityIndicator, Alert, View } from 'react-native';

import { colors } from '@/constants/theme';
import { useAuth } from '@/context/AuthContext';
import { openInviteCode, subscribeInviteLinks } from '@/lib/inviteLinks';
import { subscribeOpenLinks } from '@/lib/openLinks';
import { isWeb } from '@/lib/webUrl';
import { BrowserBack } from '@/navigation/BrowserBack';
import { MainTabNavigator } from '@/navigation/MainTabNavigator';
import { SiteFrame } from '@/navigation/SiteFrame';
import type { RootStackParamList } from '@/navigation/types';
import { BlockedUsersScreen } from '@/screens/BlockedUsersScreen';
import { ChatScreen } from '@/screens/ChatScreen';
import { CreateTripScreen } from '@/screens/CreateTripScreen';
import { CreditsScreen } from '@/screens/CreditsScreen';
import { EditProfileScreen } from '@/screens/EditProfileScreen';
import { EmailSettingsScreen } from '@/screens/EmailSettingsScreen';
import { LoginScreen } from '@/screens/LoginScreen';
import { OnboardingScreen } from '@/screens/onboarding/OnboardingScreen';
import { PaywallScreen } from '@/screens/PaywallScreen';
import { PhoneVerificationScreen } from '@/screens/PhoneVerificationScreen';
import { PHONE_VERIFICATION_REQUIRED } from '@/services/phone';
import { ProfileUnavailableScreen } from '@/screens/ProfileUnavailableScreen';
import { SetNewPasswordScreen } from '@/screens/SetNewPasswordScreen';
import { TripScreen } from '@/screens/TripScreen';
import { TripVotesScreen } from '@/screens/TripVotesScreen';
import { VerificationScreen } from '@/screens/VerificationScreen';
import { WhoLikedYouScreen } from '@/screens/WhoLikedYouScreen';
import { conversationName, listConversations } from '@/services/matches';
import { type NotificationTarget, targetFromNotification } from '@/services/notifications';
import { previewTripInviteLink, redeemTripInviteLink } from '@/services/trips';
import { formatTripDates } from '@/utils/format';

const Stack = createNativeStackNavigator<RootStackParamList>();

/**
 * Sends a tapped notification, or a link in an email, to what it is about.
 *
 * Mounted inside the navigator so it can navigate, and only once there is a
 * finished profile — before that, the screens it opens do not exist.
 */
function NotificationRouter() {
  const navigation = useNavigation<any>();

  useEffect(() => {
    let active = true;

    const openConversation = async (matchId: string) => {
      const rows = await listConversations().catch(() => []);
      const conversation = rows.find((row) => row.match_id === matchId);
      if (!active || !conversation) return;
      navigation.navigate('Chat', {
        matchId,
        partnerId: conversation.other_id,
        partnerName: conversationName(conversation),
        partnerAvatar: conversation.other_avatar_url,
      });
    };

    const goTo = (target: NotificationTarget | null, title?: string | null) => {
      if (!target) return;

      if (target.screen === 'Chat') {
        // The list first, so it is what "back" returns to and what is left if
        // the conversation cannot be opened (unmatched since, or offline).
        navigation.navigate('Main', { screen: 'Messages' });
        void openConversation(target.matchId);
        return;
      }
      if (target.screen === 'Trip') {
        // A trip message is titled with the trip's name.
        navigation.navigate('Main', { screen: 'Trips' });
        navigation.navigate('Trip', { groupId: target.groupId, title: title || 'Your trip' });
        return;
      }
      if (target.screen === 'TripVotes') {
        navigation.navigate('TripVotes');
        return;
      }
      if (target.screen === 'Trips') {
        navigation.navigate('Main', { screen: 'Trips' });
        return;
      }
      if (target.screen === 'EmailSettings') {
        navigation.navigate('EmailSettings');
        return;
      }
      navigation.navigate('Main', { screen: 'Messages' });
    };

    const stopLinks = subscribeOpenLinks(goTo);
    // A browser has no notifications to tap.
    if (isWeb) {
      return () => {
        active = false;
        stopLinks();
      };
    }
    const follow = ({ data, title }: Notifications.NotificationContent) =>
      goTo(targetFromNotification(data), title);

    // Tapped while the app was running.
    const subscription = Notifications.addNotificationResponseReceivedListener((response) => {
      follow(response.notification.request.content);
    });

    // Tapped while the app was closed: the response is waiting at launch.
    void Notifications.getLastNotificationResponseAsync().then((response) => {
      if (active && response) follow(response.notification.request.content);
    });

    return () => {
      active = false;
      stopLinks();
      subscription.remove();
    };
  }, [navigation]);

  return null;
}

/**
 * Invite links (roammate://invite/<code>) land here.
 *
 * The code is shown before it is spent: the traveler sees which trip it
 * points at and confirms, because a link can be forwarded to anyone and
 * redeeming it is asking to join. Mounted only once there is a finished profile
 * to join with; a link opened before that (signed out, onboarding, or at launch)
 * waits in inviteLinks.ts until this subscribes.
 */
function InviteLinkRouter() {
  const navigation = useNavigation<any>();
  const asking = useRef<string | null>(null);

  useEffect(() => {
    const unsubscribe = subscribeInviteLinks((code) => {
      if (asking.current === code) return;
      asking.current = code;

      void (async () => {
        try {
          const preview = await previewTripInviteLink(code);
          if (!preview) {
            Alert.alert(
              'That invite link is not valid anymore',
              'It may have expired, been revoked, or already been used up.',
            );
            return;
          }

          const dates = formatTripDates(preview.start_date, preview.end_date);
          const where = preview.destinations.length
            ? preview.destinations.join(', ')
            : 'Somewhere';
          Alert.alert(
            `Join ${preview.trip_title ?? 'this trip'}?`,
            `${where}${dates ? `\n${dates}` : ''}\nOrganized by ${preview.organizer_name ?? 'a traveler'}${
              preview.vet_new_joiners
                ? '\nThis trip approves new travelers, so joining may wait on a vote.'
                : ''
            }`,
            [
              { text: 'Not now', style: 'cancel' },
              {
                text: 'Join trip',
                onPress: () => {
                  void (async () => {
                    try {
                      const result = await redeemTripInviteLink(code);
                      if (result.status === 'JOINED' || result.status === 'ALREADY_MEMBER') {
                        navigation.navigate('Trip', {
                          groupId: result.tripId,
                          title: preview.trip_title ?? 'Your trip',
                        });
                      } else if (result.status === 'PENDING_VOTE') {
                        Alert.alert(
                          'Request sent',
                          'Everyone already on the trip has to agree. You will find the trip here once they do.',
                        );
                      } else {
                        Alert.alert(
                          'You could not join this trip',
                          'The trip could not take you right now.',
                        );
                      }
                    } catch (redeemError) {
                      Alert.alert(
                        'Could not join',
                        redeemError instanceof Error
                          ? redeemError.message
                          : 'Please try again.',
                      );
                    }
                  })();
                },
              },
            ],
          );
        } catch {
          Alert.alert(
            'Could not open that invite',
            'Please check your connection and try again.',
            [
              { text: 'Not now', style: 'cancel' },
              { text: 'Try again', onPress: () => openInviteCode(code) },
            ],
          );
        } finally {
          asking.current = null;
        }
      })();
    });

    return unsubscribe;
  }, [navigation]);

  return null;
}

function SplashScreen() {
  return (
    <View className="flex-1 items-center justify-center bg-ink-900">
      <ActivityIndicator size="large" color={colors.brandLight} />
    </View>
  );
}

/**
 * Auth guard.
 *
 *   recovery link opened             -> SetNewPassword
 *   no session                       -> Login
 *   session, profile not loadable    -> ProfileUnavailable (try again)
 *   session + phone unverified       -> PhoneVerification
 *   session + verified + !onboarded  -> Onboarding
 *   session + verified + onboarded   -> Main tabs
 *
 * Only one branch is registered at a time, so there is no back gesture from the
 * app into the login screen (or out of onboarding into a half-built profile),
 * and no way around the phone gate short of signing out.
 */
export function AppNavigator() {
  const { session, profile, phoneVerified, initializing, profileGap, recovering } = useAuth();

  // Onboarding overwrites the profile, so it is only for somebody the server
  // says has none finished. While that is unknown, wait; if it could not be
  // found out, say so and offer another try.
  if (initializing) return <SplashScreen />;
  if (session && !profile && !recovering && profileGap !== 'missing') {
    return profileGap === 'failed' ? <ProfileUnavailableScreen /> : <SplashScreen />;
  }

  const signedIn = Boolean(session);
  const onboarded = Boolean(profile?.is_onboarded);
  // The one screen open to somebody not all the way in, in the order below.
  const gate =
    signedIn && recovering
      ? 'SetNewPassword'
      : !signedIn
        ? 'Login'
        : PHONE_VERIFICATION_REQUIRED && !phoneVerified
          ? 'PhoneVerification'
          : !onboarded
            ? 'Onboarding'
            : null;

  return (
    <NavigationContainer documentTitle={{ enabled: false }}>
      {signedIn && onboarded ? <NotificationRouter /> : null}
      {signedIn && onboarded ? <BrowserBack /> : null}
      {signedIn && onboarded ? <InviteLinkRouter /> : null}
      <SiteFrame gate={gate}>
        <Stack.Navigator screenOptions={{ headerShown: false }}>
          {signedIn && recovering ? (
            // Ahead of the phone gate: the link's whole purpose is the password,
            // and an unverified traveler can arrive here just as easily.
            <Stack.Screen name="SetNewPassword" component={SetNewPasswordScreen} />
          ) : !signedIn ? (
            <Stack.Screen name="Login" component={LoginScreen} />
          ) : PHONE_VERIFICATION_REQUIRED && !phoneVerified ? (
            <Stack.Screen name="PhoneVerification" component={PhoneVerificationScreen} />
          ) : !onboarded ? (
            <Stack.Screen name="Onboarding" component={OnboardingScreen} />
          ) : (
            <>
              <Stack.Screen name="Main" component={MainTabNavigator} />
              <Stack.Screen
                name="Chat"
                component={ChatScreen}
                options={{ animation: 'slide_from_right' }}
              />
              <Stack.Screen
                name="WhoLikedYou"
                component={WhoLikedYouScreen}
                options={{
                  headerShown: true,
                  title: 'Likes you',
                  animation: 'slide_from_right',
                }}
              />
              <Stack.Screen
                name="Paywall"
                component={PaywallScreen}
                options={{ animation: 'slide_from_bottom', presentation: 'modal' }}
              />
              <Stack.Screen
                name="Trip"
                component={TripScreen}
                options={{ animation: 'slide_from_right' }}
              />
              <Stack.Screen
                name="CreateTrip"
                component={CreateTripScreen}
                options={{ animation: 'slide_from_right' }}
              />
              <Stack.Screen
                name="EditProfile"
                component={EditProfileScreen}
                options={{
                  headerShown: true,
                  title: 'Edit profile',
                  animation: 'slide_from_right',
                }}
              />
              <Stack.Screen
                name="TripVotes"
                component={TripVotesScreen}
                options={{
                  headerShown: true,
                  title: 'Who joins the trip',
                  animation: 'slide_from_right',
                }}
              />
              <Stack.Screen
                name="Credits"
                component={CreditsScreen}
                options={{
                  headerShown: true,
                  title: 'Licenses & credits',
                  animation: 'slide_from_right',
                }}
              />
              <Stack.Screen
                name="EmailSettings"
                component={EmailSettingsScreen}
                options={{
                  headerShown: true,
                  title: 'Email notifications',
                  animation: 'slide_from_right',
                }}
              />
              <Stack.Screen
                name="Verification"
                component={VerificationScreen}
                options={{
                  headerShown: true,
                  title: 'Verification',
                  animation: 'slide_from_right',
                }}
              />
              <Stack.Screen
                name="BlockedUsers"
                component={BlockedUsersScreen}
                options={{
                  headerShown: true,
                  title: 'Blocked travelers',
                  animation: 'slide_from_right',
                }}
              />
            </>
          )}
        </Stack.Navigator>
      </SiteFrame>
    </NavigationContainer>
  );
}
