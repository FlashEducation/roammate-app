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
  SOLO: {
    title: 'Solo traveller',
    subtitle: "I'm travelling on my own and want to join trips or meet buddies.",
    deckLabel: 'Travel Buddies',
    emptyLabel: 'No travel buddies left nearby',
  },
  GROUP: {
    title: 'Group trip',
    subtitle: "We're a crew with a trip planned and spots to fill.",
    deckLabel: 'Group Trips',
    emptyLabel: 'No group trips left right now',
  },
};

export const MAX_BIO_LENGTH = 300;
export const MIN_AGE = 18;
export const MAX_AGE = 99;
