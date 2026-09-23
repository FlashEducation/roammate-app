import { NavigationContainer, useNavigation } from '@react-navigation/native';
import { createNativeStackNavigator } from '@react-navigation/native-stack';
import * as Notifications from 'expo-notifications';
import React, { useEffect } from 'react';
import { ActivityIndicator, View } from 'react-native';

import { colors } from '@/constants/theme';
import { useAuth } from '@/context/AuthContext';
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
import { SetNewPasswordScreen } from '@/screens/SetNewPasswordScreen';
import { TripScreen } from '@/screens/TripScreen';
import { TripVotesScreen } from '@/screens/TripVotesScreen';
import { WhoLikedYouScreen } from '@/screens/WhoLikedYouScreen';
import { targetFromNotification } from '@/services/notifications';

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
        // The whole point of a message notification is to land the reader back
        // in the conversation, so go straight there when the payload carries
        // who it is with. Older notifications without that fall back to the list.
        if (target.partner) {
          navigation.navigate('Chat', {
            matchId: target.matchId,
            partnerId: target.partner.id,
            partnerName: target.partner.name,
            partnerAvatar: target.partner.avatar,
          });
        } else {
          navigation.navigate('Main', { screen: 'Messages' });
        }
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

    // A message for the chat already on screen is redundant: useChat renders
    // it live, so the banner would cover the very thread it points at.
    const activeMatchId = (): string | null => {
      let route: any = navigation.getState?.();
      while (route?.routes) route = route.routes[route.index ?? 0];
      return route?.name === 'Chat' ? (route.params?.matchId ?? null) : null;
    };

    const received = Notifications.addNotificationReceivedListener((notification) => {
      const target = targetFromNotification(notification.request.content.data);
      if (target?.screen === 'Chat' && target.matchId === activeMatchId()) {
        void Notifications.dismissNotificationAsync(notification.request.identifier);
      }
    });

    return () => {
      subscription.remove();
      received.remove();
    };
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
      <Stack.Navigator screenOptions={{ headerShown: false }}>
        {signedIn && recovering ? (
          // Ahead of the phone gate: the link's whole purpose is the password,
          // and an unverified traveler can arrive here just as easily.
          <Stack.Screen name="SetNewPassword" component={SetNewPasswordScreen} />
        ) : !signedIn ? (
          <Stack.Screen name="Login" component={LoginScreen} />
        ) : !phoneVerified ? (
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
                // Without this the back button reads "Main", which is the
                // route's name in the navigator and nothing a traveler knows.
                headerBackTitle: 'Back',
                animation: 'slide_from_right',
              }}
            />
            <Stack.Screen
              name="Paywall"
              component={PaywallScreen}
              // Not `presentation: 'modal'`. On react-native-screens 3.31 the
              // modally presented controller comes up with no size: the screen
              // mounts and renders, and the traveler sees nothing happen at
              // all — which is what every route to RoamSquad+ did. A pushed
              // screen sliding up from the bottom reads the same and works.
              options={{ animation: 'slide_from_bottom' }}
            />
            <Stack.Screen name="CreateTrip" component={CreateTripScreen} options={{ animation: 'slide_from_right' }} />
            <Stack.Screen
              name="Trip"
              component={TripScreen}
              options={{ animation: 'slide_from_right' }}
            />
            <Stack.Screen
              name="EditProfile"
              component={EditProfileScreen}
              options={{
                headerShown: true,
                title: 'Edit profile',
                headerBackTitle: 'Back',
                animation: 'slide_from_right',
              }}
            />
            <Stack.Screen
              name="TripVotes"
              component={TripVotesScreen}
              options={{
                headerShown: true,
                title: 'Who joins the trip',
                headerBackTitle: 'Back',
                animation: 'slide_from_right',
              }}
            />
            <Stack.Screen
              name="Credits"
              component={CreditsScreen}
              options={{
                headerShown: true,
                title: 'Licenses & credits',
                headerBackTitle: 'Back',
                animation: 'slide_from_right',
              }}
            />
            <Stack.Screen
              name="BlockedUsers"
              component={BlockedUsersScreen}
              options={{
                headerShown: true,
                title: 'Blocked travelers',
                headerBackTitle: 'Back',
                animation: 'slide_from_right',
              }}
            />
          </>
        )}
      </Stack.Navigator>
    </NavigationContainer>
  );
}
