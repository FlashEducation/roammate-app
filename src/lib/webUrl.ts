import { Platform } from 'react-native';

export const isWeb = Platform.OS === 'web';

/** Where Google and emailed links come back to; undefined in the app itself. */
export function webReturnUrl(): string | undefined {
  return isWeb ? window.location.origin + window.location.pathname : undefined;
}

/** Takes a sign-in token or invite code out of the address bar and history. */
export function clearWebUrl(): void {
  if (isWeb) window.history.replaceState(window.history.state, '', window.location.pathname);
}
