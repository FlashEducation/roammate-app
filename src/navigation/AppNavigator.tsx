import { NavigationContainer, useNavigation } from '@react-navigation/native';
import { createNativeStackNavigator } from '@react-navigation/native-stack';
import * as Notifications from 'expo-notifications';
import React, { useEffect, useRef } from 'react';
import { ActivityIndicator, Alert, View } from 'react-native';

import { colors } from '@/constants/theme';
import { useAuth } from '@/context/AuthContext';
import { subscribeInviteLinks } from '@/lib/inviteLinks';
import { MainTabNavigator } from '@/navigation/MainTabNavigator';
import type { RootStackParamList } from '@/navigation/types';
import { BlockedUsersScreen } from '@/screens/BlockedUsersScreen';
import { ChatScreen } from '@/screens/ChatScreen';
import { CreateTripScreen } from '@/screens/CreateTripScreen';
import { CreditsScreen } from '@/screens/CreditsScreen';
import { EditProfileScreen } from '@/screens/EditProfileScreen';
import { LoginScreen } from '@/screens/LoginScreen';
import { OnboardingScreen } from '@/screens/onboarding/OnboardingScreen';
import { PaywallScreen } from '@/screens/PaywallScreen';
import { PhoneVerificationScreen } from '@/screens/PhoneVerificationScreen';
import { PHONE_VERIFICATION_REQUIRED } from '@/services/phone';
import { SetNewPasswordScreen } from '@/screens/SetNewPasswordScreen';
import { TripScreen } from '@/screens/TripScreen';
import { TripVotesScreen } from '@/screens/TripVotesScreen';
import { WhoLikedYouScreen } from '@/screens/WhoLikedYouScreen';
import { targetFromNotification } from '@/services/notifications';
import { previewTripInviteLink, redeemTripInviteLink } from '@/services/trips';
import { formatTripDates } from '@/utils/format';

const Stack = createNativeStackNavigator<RootStackParamList>();

/**
 * Sends a tapped notification to the thread it is about.
 *
 * Mounted inside the navigator so it can navigate, and only on the signed-in
 * branch — a notification tapped while signed out has nowhere to go.
 */
function NotificationRouter() {
  const navigation = useNavigation<any>();

  useEffect(() => {
    const goTo = (data: unknown) => {
      const target = targetFromNotification(data);
      if (!target) return;

      if (target.screen === 'Chat') {
        navigation.navigate('Main', { screen: 'Messages' });
        return;
      }
      if (target.screen === 'Trip') {
        navigation.navigate('Trip', { groupId: target.groupId, title: 'Your trip' });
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
      navigation.navigate('Main', { screen: 'Messages' });
    };

    // Tapped while the app was running.
    const subscription = Notifications.addNotificationResponseReceivedListener((response) => {
      goTo(response.notification.request.content.data);
    });

    // Tapped while the app was closed: the response is waiting at launch.
    void Notifications.getLastNotificationResponseAsync().then((response) => {
      if (response) goTo(response.notification.request.content.data);
    });

    return () => subscription.remove();
  }, [navigation]);

  return null;
}

/**
 * Invite links (roammate://invite/<code>) land here.
 *
 * The code is shown before it is spent: the traveler sees which trip it
 * points at and confirms, because a link can be forwarded to anyone and
 * redeeming it is asking to join. Mounted only on the signed-in branch, like
 * the notification router; a link opened signed-out is re-read on the next
 * cold start, and the code stays valid until it expires or is revoked.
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
          Alert.alert('Could not open that invite', 'Please check your connection and try again.');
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
 *   session + phone unverified       -> PhoneVerification
 *   session + verified + !onboarded  -> Onboarding
 *   session + verified + onboarded   -> Main tabs
 *
 * Only one branch is registered at a time, so there is no back gesture from the
 * app into the login screen (or out of onboarding into a half-built profile),
 * and no way around the phone gate short of signing out.
 */
export function AppNavigator() {
  const { session, profile, phoneVerified, initializing, profileLoading, recovering } =
    useAuth();

  // Wait for the profile row before deciding between Onboarding and Main,
  // otherwise a signed-in user flashes the onboarding wizard on cold start.
  if (initializing || (session && !profile && profileLoading)) {
    return <SplashScreen />;
  }

  const signedIn = Boolean(session);
  const onboarded = Boolean(profile?.is_onboarded);

  return (
    <NavigationContainer>
      {signedIn ? <NotificationRouter /> : null}
      {signedIn ? <InviteLinkRouter /> : null}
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
              options={{ headerShown: true, title: 'Likes you', animation: 'slide_from_right' }}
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
                title: 'Licences & credits',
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
    </NavigationContainer>
  );
}
