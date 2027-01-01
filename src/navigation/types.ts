import type { NavigatorScreenParams } from '@react-navigation/native';

export type MainTabParamList = {
  Discover: undefined;
  Trips: undefined;
  Messages: undefined;
  Profile: undefined;
};

export type RootStackParamList = {
  Login: undefined;
  PhoneVerification: undefined;
  Onboarding: undefined;
  Main: NavigatorScreenParams<MainTabParamList>;
  Chat: {
    matchId: string;
    partnerId: string;
    partnerName: string;
    partnerAvatar: string | null;
  };
  Trip: { groupId: string; title: string };
  CreateTrip: { tripId?: string } | undefined;
  WhoLikedYou: undefined;
  Paywall: { reason?: 'likes' | 'who-liked-you' | 'filters' | 'rewind' } | undefined;
  EditProfile: undefined;
  TripVotes: undefined;
  BlockedUsers: undefined;
  Credits: undefined;
  EmailSettings: undefined;
  Verification: undefined;
  SetNewPassword: undefined;
};

declare global {
  // eslint-disable-next-line @typescript-eslint/no-namespace
  namespace ReactNavigation {
    interface RootParamList extends RootStackParamList {}
  }
}
