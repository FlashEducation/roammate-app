import * as WebBrowser from 'expo-web-browser';
import React from 'react';
import { Pressable, ScrollView, Text, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

/**
 * What RoamMate ships that it did not make.
 *
 * Not decoration: the world map behind the sign-in header is CC BY 4.0, and
 * that licence requires the credit to reach the people who see the map. This
 * is where it reaches them. docs/CREDITS.md is the fuller ledger for us.
 */
const CREDITS: { what: string; who: string; licence: string; url: string }[] = [
  {
    what: 'World map outlines',
    who: 'svg-maps by Victor Cazanave',
    licence: 'Creative Commons Attribution 4.0',
    url: 'https://github.com/VictorCazanave/svg-maps',
  },
  {
    what: 'Caveat typeface',
    who: 'The Caveat Project Authors',
    licence: 'SIL Open Font License 1.1',
    url: 'https://github.com/googlefonts/caveat',
  },
  {
    what: 'Ionicons',
    who: 'Ionic',
    licence: 'MIT',
    url: 'https://ionic.io/ionicons',
  },
];

export function CreditsScreen() {
  return (
    <SafeAreaView className="flex-1 bg-white" edges={['bottom']}>
      <ScrollView contentContainerStyle={{ padding: 20, paddingBottom: 40 }}>
        <Text className="text-sm leading-5 text-ink-500">
          RoamMate is built on work by other people. This is theirs.
        </Text>

        {CREDITS.map((c) => (
          <Pressable
            key={c.what}
            accessibilityRole="link"
            accessibilityLabel={`${c.what} by ${c.who}, ${c.licence}`}
            onPress={() => void WebBrowser.openBrowserAsync(c.url)}
            className="mt-4 rounded-2xl border border-ink-100 px-4 py-3"
          >
            <Text className="text-base font-semibold text-ink-900">{c.what}</Text>
            <Text className="mt-0.5 text-sm text-ink-700">{c.who}</Text>
            <Text className="mt-0.5 text-xs text-ink-400">{c.licence}</Text>
          </Pressable>
        ))}

        <View className="mt-6">
          <Text className="text-xs leading-4 text-ink-400">
            Seeded demo accounts in development builds use portraits from pravatar.cc
            and landscapes from picsum.photos. They are not part of the app.
          </Text>
        </View>
      </ScrollView>
    </SafeAreaView>
  );
}
