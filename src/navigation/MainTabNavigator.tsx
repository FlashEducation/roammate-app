import { Ionicons } from '@expo/vector-icons';
import { createBottomTabNavigator } from '@react-navigation/bottom-tabs';
import React from 'react';

import { colors } from '@/constants/theme';
import type { MainTabParamList } from '@/navigation/types';
import { HomeScreen } from '@/screens/HomeScreen';
import { MessagesScreen } from '@/screens/MessagesScreen';
import { ProfileScreen } from '@/screens/ProfileScreen';
import { TripsScreen } from '@/screens/TripsScreen';

const Tab = createBottomTabNavigator<MainTabParamList>();

const ICONS: Record<
  keyof MainTabParamList,
  { active: keyof typeof Ionicons.glyphMap; inactive: keyof typeof Ionicons.glyphMap }
> = {
  Discover: { active: 'compass', inactive: 'compass-outline' },
  Trips: { active: 'map', inactive: 'map-outline' },
  Messages: { active: 'chatbubble', inactive: 'chatbubble-outline' },
  Profile: { active: 'person', inactive: 'person-outline' },
};

export function MainTabNavigator() {
  return (
    <Tab.Navigator
      screenOptions={({ route }) => ({
        headerShown: false,
        tabBarActiveTintColor: colors.brand,
        tabBarInactiveTintColor: colors.mutedLight,
        tabBarLabelStyle: { fontSize: 11, fontWeight: '600' },
        tabBarStyle: {
          borderTopColor: colors.border,
          height: 84,
          paddingTop: 8,
          paddingBottom: 26,
        },
        tabBarIcon: ({ focused, color, size }) => {
          const icon = ICONS[route.name];
          return (
            <Ionicons
              name={focused ? icon.active : icon.inactive}
              size={size ?? 22}
              color={color}
            />
          );
        },
      })}
    >
      {/* Route names stay; only the labels change. "Discover" is the deck of
          trips to swipe, "Trips" is the ones you are already on — naming them
          so says what this app is before a reviewer taps anything. */}
      <Tab.Screen name="Discover" component={HomeScreen} options={{ tabBarLabel: 'Find Trips' }} />
      <Tab.Screen name="Trips" component={TripsScreen} options={{ tabBarLabel: 'My Trips' }} />
      <Tab.Screen name="Messages" component={MessagesScreen} />
      <Tab.Screen name="Profile" component={ProfileScreen} />
    </Tab.Navigator>
  );
}
