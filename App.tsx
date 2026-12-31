// First: in a browser this changes what the screens below read as they load.
import '@/lib/platformSetup';

import { StatusBar } from 'expo-status-bar';
import React from 'react';
import { LogBox } from 'react-native';
import { GestureHandlerRootView } from 'react-native-gesture-handler';
import { SafeAreaProvider } from 'react-native-safe-area-context';

import './global.css';

// Registers className support for LinearGradient, SafeAreaView and Animated.*
import '@/lib/nativewind';

import { ErrorBoundary } from '@/components/ErrorBoundary';
import { warnOnPlaceholderConfig } from '@/constants/config';
import { AuthProvider } from '@/context/AuthContext';
import { AppNavigator } from '@/navigation/AppNavigator';

/**
 * Expected development notices, muted so the LogBox overlay does not sit on
 * top of the app during testing. These are states the app handles on purpose;
 * genuine warnings and every error still surface.
 */
if (__DEV__) {
  // Placeholder config gets named once at launch (push, Google Sign-In),
  // instead of failing silently inside those features later.
  warnOnPlaceholderConfig();

  LogBox.ignoreLogs([
    '[push] Push notifications are disabled',
    '[push] unregister skipped',
    '[auth] session belongs to a deleted account',
    /*
      expo-notifications reads its stored registration from the keychain the
      moment it is imported. An ad-hoc-signed simulator build has no keychain
      entitlement, so that read rejects before any of our code runs. A properly
      signed build does not do this; here it only steals the first two taps.
    */
    'Could not fetch registration information from keychain',
    'SecureStore is unavailable',
  ]);
}

export default function App() {
  return (
    <GestureHandlerRootView style={{ flex: 1 }}>
      <SafeAreaProvider>
        {/* Inside SafeAreaProvider so the fallback can use insets, and outside
            everything else so a failure anywhere still lands here. */}
        <ErrorBoundary>
          <AuthProvider>
            <StatusBar style="dark" />
            <AppNavigator />
          </AuthProvider>
        </ErrorBoundary>
      </SafeAreaProvider>
    </GestureHandlerRootView>
  );
}
