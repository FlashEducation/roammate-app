import Constants from 'expo-constants';
import * as Notifications from 'expo-notifications';
import { Platform } from 'react-native';

import { supabase } from '@/lib/supabase';

/**
 * Push registration.
 *
 * A match or a message arriving while the app is closed was invisible, which
 * in a matching app is most of the retention problem.
 *
 * The token is stored in `push_tokens`, not on `profiles`: profiles is
 * readable by every signed-in user, and a push token is both personal and
 * abusable. RLS restricts each row to its owner.
 */

/**
 * The EAS project a push token belongs to.
 *
 * getExpoPushTokenAsync infers this from the manifest in Expo Go, but a
 * standalone build has to pass it, and inferring it is deprecated. Reading it
 * from the config keeps development and release builds on the same path.
 */
function easProjectId(): string | undefined {
  const fromConfig =
    Constants.expoConfig?.extra?.eas?.projectId ?? Constants.easConfig?.projectId;
  return typeof fromConfig === 'string' && !fromConfig.startsWith('REPLACE_')
    ? fromConfig
    : undefined;
}

/** Foreground behavior: show it, the user is not necessarily on that screen. */
if (Platform.OS !== 'web') Notifications.setNotificationHandler({
  handleNotification: async () => ({
    shouldShowAlert: true,
    shouldPlaySound: true,
    shouldSetBadge: true,
    shouldShowBanner: true,
    shouldShowList: true,
  }),
});

export async function configureAndroidChannel(): Promise<void> {
  if (Platform.OS !== 'android') return;
  await Notifications.setNotificationChannelAsync('default', {
    name: 'Matches and messages',
    importance: Notifications.AndroidImportance.DEFAULT,
    vibrationPattern: [0, 250, 250, 250],
  });
}

/**
 * Asks for permission and registers the device.
 *
 * Returns null whenever a token cannot be obtained — no permission, a
 * simulator, a missing project id — and never throws: failing to register for
 * push is not a reason to break signing in.
 */
export async function registerForPush(): Promise<string | null> {
  if (Platform.OS === 'web') return null;
  try {
    await configureAndroidChannel();

    const existing = await Notifications.getPermissionsAsync();
    let status = existing.status;

    if (status !== 'granted') {
      // Only ask once per install; iOS refuses to re-prompt anyway.
      const requested = await Notifications.requestPermissionsAsync();
      status = requested.status;
    }
    if (status !== 'granted') return null;

    const projectId = easProjectId();
    if (!projectId) {
      // Nothing to register against yet; say so once rather than throwing an
      // inferred-projectId deprecation on every sign-in, and name the
      // feature: push is off until the placeholder in app.json is replaced.
      if (__DEV__)
        console.warn(
          '[push] Push notifications are disabled: no EAS projectId configured (app.json still holds a placeholder), skipping registration',
        );
      return null;
    }

    // Push needs real hardware; on a simulator this throws and the catch below
    // turns it into "not registered", which is the correct outcome. That is
    // also why there is no expo-device dependency here — the attempt is the
    // check, and one fewer native module is one fewer thing to break.
    const token = (await Notifications.getExpoPushTokenAsync({ projectId })).data;
    if (!token) return null;

    // Not a plain upsert: if the last person to use this phone never signed out
    // properly the row is still theirs, and RLS will not let us move it.
    const { error } = await supabase.rpc('claim_push_token', {
      p_token: token,
      p_platform: Platform.OS === 'ios' ? 'ios' : 'android',
    });
    if (error) throw error;

    return token;
  } catch (error) {
    if (__DEV__) console.warn('[push] registration skipped', error);
    return null;
  }
}

/**
 * Drops this device's token.
 *
 * Called on sign-out: the next person to sign in on this device must not
 * receive the previous traveler's matches.
 */
export async function unregisterPush(): Promise<void> {
  if (Platform.OS === 'web') return;
  try {
    const projectId = easProjectId();
    if (!projectId) return;

    const token = (await Notifications.getExpoPushTokenAsync({ projectId })).data;
    if (!token) return;
    await supabase.from('push_tokens').delete().eq('token', token);
  } catch (error) {
    if (__DEV__) console.warn('[push] unregister skipped', error);
  }
}

export type NotificationTarget =
  | { screen: 'Chat'; matchId: string }
  | { screen: 'Trip'; groupId: string }
  | { screen: 'TripVotes' }
  | { screen: 'Trips' }
  | { screen: 'Matches' }
  | { screen: 'EmailSettings' };

/** Reads where a tapped notification wants to go, ignoring anything malformed. */
export function targetFromNotification(data: unknown): NotificationTarget | null {
  if (!data || typeof data !== 'object') return null;
  const payload = data as Record<string, unknown>;

  if (payload.screen === 'Chat' && typeof payload.matchId === 'string') {
    return { screen: 'Chat', matchId: payload.matchId };
  }
  if (payload.screen === 'Trip' && typeof payload.groupId === 'string') {
    return { screen: 'Trip', groupId: payload.groupId };
  }
  // A vote does not need its id to be useful: the screen lists everything
  // waiting, and by the time somebody taps, another may have arrived too.
  if (payload.screen === 'TripVotes') return { screen: 'TripVotes' };
  // A personal invitation lands on the Trips tab, where the invite inbox is.
  if (payload.screen === 'Trips') return { screen: 'Trips' };
  if (payload.screen === 'Matches') return { screen: 'Matches' };
  return null;
}
