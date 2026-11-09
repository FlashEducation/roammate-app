import { NavigationContainer, useNavigation } from '@react-navigation/native';
import { createNativeStackNavigator } from '@react-navigation/native-stack';
import * as Linking from 'expo-linking';
import * as Notifications from 'expo-notifications';
import React, { useEffect } from 'react';
import { ActivityIndicator, Text, View } from 'react-native';

import { DEMO_BUILD } from '@/constants/config';
import { colors } from '@/constants/theme';
import { useAuth } from '@/context/AuthContext';
import { MainTabNavigator } from '@/navigation/MainTabNavigator';
import type { RootStackParamList } from '@/navigation/types';
import { AcceptInviteScreen } from '@/screens/AcceptInviteScreen';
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
import {
  inviteTokenFromUrl,
  rememberPendingInvite,
  takePendingInvite,
} from '@/services/invites';
import { targetFromNotification } from '@/services/notifications';

const Stack = createNativeStackNavigator<RootStackParamList>();

/**
 * Parks an invitation token until there is somebody to redeem it as.
 *
 * Mounted only while the app has nowhere to send one — signed out, mid
 * sign-up, at the phone gate, half way through onboarding. A traveler who
 * follows an invitation from their inbox usually has no account yet, and the
 * token has to survive that whole detour. `InviteRouter` takes over the
 * moment there is a session, which is also why these two never both act on
 * the same link.
 */
function usePendingInviteCapture(enabled: boolean) {
  useEffect(() => {
    if (!enabled) return;

    const keep = (url: string | null | undefined) => {
      const token = inviteTokenFromUrl(url);
      if (token) void rememberPendingInvite(token);
    };

    void Linking.getInitialURL().then(keep).catch(() => undefined);
    const subscription = Linking.addEventListener('url', (event) => keep(event.url));
    return () => subscription.remove();
  }, [enabled]);
}

/**
 * Opens an invitation once there is an account to accept it with.
 *
 * Handles three arrivals: a link tapped while the app is open, a link that
 * cold-started it, and a token parked earlier by the capture above — which is
 * the one that matters, because it is the traveler who installed the app
 * because of the invitation and only now has somewhere to put it.
 */
function InviteRouter() {
  const navigation = useNavigation<any>();

  useEffect(() => {
    let active = true;

    const open = (token: string | null) => {
      if (active && token) navigation.navigate('AcceptInvite', { token });
    };

    void (async () => {
      const parked = await takePendingInvite();
      if (parked) {
        open(parked);
        return;
      }
      const initial = await Linking.getInitialURL().catch(() => null);
      open(inviteTokenFromUrl(initial));
    })();

    const subscription = Linking.addEventListener('url', (event) => {
      open(inviteTokenFromUrl(event.url));
    });

    return () => {
      active = false;
      subscription.remove();
    };
  }, [navigation]);

  return null;
}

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
 * A demo build wears a badge, permanently.
 *
 * This build skips the phone gate and offers email sign-in, so it must never
 * be mistaken for the App Store one — by a tester, by somebody looking over
 * their shoulder, or by whoever picks the binary up in six months.
 */
function DemoBadge() {
  if (!DEMO_BUILD) return null;
  return (
    <View
      pointerEvents="none"
      className="absolute bottom-0 left-0 right-0 z-50 items-center pb-7"
    >
      <View className="rounded-full bg-amber-400/90 px-3 py-0.5">
        <Text className="text-[10px] font-bold uppercase tracking-widest text-ink-900">
          Demo build
        </Text>
      </View>
    </View>
  );
}

/**
 * Auth guard.
 *
 *   recovery link opened             -> SetNewPassword
 *   no session                       -> Login
 *   session + phone unverified       -> PhoneVerification (skipped in a demo build)
 *   session + verified + !onboarded  -> Onboarding
 *   session + verified + onboarded   -> Main tabs
 *
 * Only one branch is registered at a time, so there is no back gesture from the
 * app into the login screen (or out of onboarding into a half-built profile),
 * and no way around the phone gate short of signing out — except in a demo
 * build, which lifts it deliberately. Nothing in the database ever consulted
 * `phone_verified`, so that gate was only ever a client-side one.
 */
export function AppNavigator() {
  const { session, profile, phoneVerified, initializing, profileLoading, recovering } =
    useAuth();

  const signedIn = Boolean(session);
  const onboarded = Boolean(profile?.is_onboarded);
  // Where an invitation can actually be opened: the only branch that has the
  // navigator routes to show it on.
  const canOpenInvites = signedIn && !recovering && (phoneVerified || DEMO_BUILD) && onboarded;

  // Hold any invitation token arriving before then, so following a link from
  // an inbox survives installing, signing up and onboarding.
  usePendingInviteCapture(!canOpenInvites);

  // Wait for the profile row before deciding between Onboarding and Main,
  // otherwise a signed-in user flashes the onboarding wizard on cold start.
  if (initializing || (session && !profile && profileLoading)) {
    return <SplashScreen />;
  }

  return (
    <NavigationContainer>
      <DemoBadge />
      {signedIn ? <NotificationRouter /> : null}
      {canOpenInvites ? <InviteRouter /> : null}
      <Stack.Navigator screenOptions={{ headerShown: false }}>
        {signedIn && recovering ? (
          // Ahead of the phone gate: the link's whole purpose is the password,
          // and an unverified traveler can arrive here just as easily.
          <Stack.Screen name="SetNewPassword" component={SetNewPasswordScreen} />
        ) : !signedIn ? (
          <Stack.Screen name="Login" component={LoginScreen} />
        ) : !phoneVerified && !DEMO_BUILD ? (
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
              name="AcceptInvite"
              component={AcceptInviteScreen}
              options={{ animation: 'slide_from_bottom' }}
            />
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
