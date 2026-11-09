import type { ProfileType } from '@/types/database';

export const TRAVEL_STYLES = [
  'Budget',
  'Backpacking',
  'Luxury',
  'Foodie',
  'Nightlife',
  'Adventure',
  'Hiking',
  'Beaches',
  'Island Hopping',
  'Local Culture',
  'Nature',
  'Social Vibes',
] as const;

export type TravelStyle = (typeof TRAVEL_STYLES)[number];

export const BUDGET_RANGES = [
  { value: '$', label: '$ · Budget', hint: 'Hostels, street food, buses' },
  { value: '$$', label: '$$ · Mid-range', hint: 'Private rooms, the odd nice dinner' },
  { value: '$$$', label: '$$$ · Comfort', hint: 'Hotels, tours, restaurants' },
  { value: '$$$$', label: '$$$$ · Luxury', hint: 'No compromises' },
] as const;

export const POPULAR_DESTINATIONS = [
  'Greece',
  'Croatia',
  'Portugal',
  'Italy',
  'Spain',
  'Morocco',
  'Japan',
  'Vietnam',
  'Thailand',
  'Indonesia',
  'Peru',
  'Colombia',
  'Mexico',
  'Iceland',
  'Norway',
  'Kenya',
] as const;

export const PROFILE_TYPE_COPY: Record<
  ProfileType,
  { title: string; subtitle: string; deckLabel: string; emptyLabel: string }
> = {
  // A side of the marketplace, not a relationship status. "Solo traveler" vs
  // "Group trip" read as a description of the person; a reviewer skimming the
  // first screen filed that under dating. These say what you came to do.
  SOLO: {
    title: 'I want to join a trip',
    subtitle: 'Browse squads with spots open and ask to come along.',
    // deckLabel/emptyLabel describe a deck OF this type, not the viewer.
    deckLabel: 'Travelers',
    emptyLabel: 'No travelers left to consider right now',
  },
  GROUP: {
    title: "I'm organising a trip",
    subtitle: 'Post your trip and let your squad vote on who joins.',
    deckLabel: 'Trips',
    emptyLabel: 'No trips with spots left nearby',
  },
};

export const MAX_BIO_LENGTH = 300;
export const MIN_AGE = 18;
export const MAX_AGE = 99;
