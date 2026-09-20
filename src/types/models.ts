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
  /** Total travelers the trip is for, organizer included. */
  tripCapacity: string;
  /** SOLO: when this traveler is free, used to rank the deck by fit. */
  availableFrom: string;
  availableTo: string;
  tripTitle: string;
  tripStartDate: string;
  tripEndDate: string;
  travelStyles: string[];
  budgetRange: string | null;
  destinations: string[];
}

export interface SwipeResult {
  matched: boolean;
  matchId: string | null;
  target: Profile;
}
