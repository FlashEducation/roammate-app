import React from 'react';

import { MatchesScreen } from '@/screens/MatchesScreen';

/** The Trips tab is the matches list narrowed to group trips you have joined. */
export function TripsScreen() {
  return (
    <MatchesScreen
      filter="GROUP"
      title="Your trips"
      subtitle="Group trips you've been matched with"
    />
  );
}
