import React from 'react';
import { View, type ViewProps } from 'react-native';

/**
 * Stands in for react-native-safe-area-context in screens (see metro.config.js).
 *
 * The page never runs under a notch, so there is nothing to inset, and the
 * library's own browser version writes zero padding over the className's.
 */
export { SafeAreaProvider, useSafeAreaInsets } from 'react-native-safe-area-context';

export function SafeAreaView({ edges: _edges, ...props }: ViewProps & { edges?: string[] }) {
  return <View {...props} />;
}
