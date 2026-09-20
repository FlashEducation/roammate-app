import { Ionicons } from '@expo/vector-icons';
import React from 'react';
import { Pressable, ScrollView, Text, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { SUPPORT_EMAIL } from '@/constants/config';
import { colors } from '@/constants/theme';

interface Props {
  children: React.ReactNode;
}

interface State {
  error: Error | null;
}

/**
 * Catches a render error instead of letting it blank the app.
 *
 * Without this, one bad row — a profile with an unexpected shape, a message
 * that fails to render — takes the whole screen to white in a release build,
 * with no way back. A boundary cannot recover the broken subtree on its own,
 * so it offers the one action that reliably works: try again, which remounts
 * the tree.
 */
export class ErrorBoundary extends React.Component<Props, State> {
  state: State = { error: null };

  static getDerivedStateFromError(error: Error): State {
    return { error };
  }

  componentDidCatch(error: Error, info: React.ErrorInfo) {
    // Somewhere to hook a crash reporter up later; for now at least the
    // component stack reaches the developer rather than vanishing.
    if (__DEV__) console.error('[boundary]', error, info.componentStack);
  }

  render() {
    const { error } = this.state;
    if (!error) return this.props.children;

    return (
      <SafeAreaView className="flex-1 bg-white" edges={['top', 'bottom']}>
        <View className="flex-1 items-center justify-center px-8">
          <View className="h-16 w-16 items-center justify-center rounded-full bg-red-50">
            <Ionicons name="warning-outline" size={30} color={colors.danger} />
          </View>

          <Text className="mt-5 text-center text-2xl font-extrabold text-ink-900">
            Something broke
          </Text>
          <Text className="mt-2 text-center text-sm leading-5 text-ink-500">
            That is on us, not you. Try again — if it keeps happening, let us know at{' '}
            {SUPPORT_EMAIL}.
          </Text>

          <Pressable
            accessibilityRole="button"
            onPress={() => this.setState({ error: null })}
            className="mt-7 w-full items-center rounded-2xl bg-brand-400 px-5 py-4"
          >
            <Text className="text-base font-semibold text-ink-900">Try again</Text>
          </Pressable>

          {__DEV__ ? (
            <ScrollView className="mt-6 max-h-40 w-full rounded-2xl bg-ink-100 p-3">
              <Text className="text-[11px] text-ink-500">{error.message}</Text>
            </ScrollView>
          ) : null}
        </View>
      </SafeAreaView>
    );
  }
}
