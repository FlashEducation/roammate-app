import type { ConversationRow, MessageRow, ProfileRow, ProfileType } from './database';

/** A profile as the UI consumes it. */
export type Profile = ProfileRow;

export type DeckProfile = ProfileRow;

export type Conversation = ConversationRow;

export type Message = MessageRow;

/** What the swipe deck is currently showing. */
export type DeckFilter = ProfileType;

export interface OnboardingDraft {
  fullName: string;
  age: string;
  bio: string;
  avatarUri: string | null;
  profileType: ProfileType;
  groupSize: string;
  tripTitle: string;
  tripStartDate: string;
  tripEndDate: string;
  spotsAvailable: string;
  travelStyles: string[];
  budgetRange: string | null;
  destinations: string[];
}

export interface SwipeResult {
  matched: boolean;
  matchId: string | null;
  target: Profile;
}
