import React from 'react';

import { MatchesScreen } from '@/screens/MatchesScreen';

/**
 * The Messages tab: every conversation, unfiltered.
 *
 * `MatchesScreen` takes props, which a navigator cannot supply, so each tab
 * mounts its own thin wrapper instead (see also TripsScreen).
 */
export function MessagesScreen() {
  return <MatchesScreen />;
}
