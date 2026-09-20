import AsyncStorage from '@react-native-async-storage/async-storage';
import * as SecureStore from 'expo-secure-store';
import { Platform } from 'react-native';

/**
 * Session storage for the Supabase client.
 *
 * Tokens go into the device keychain/keystore via expo-secure-store. SecureStore
 * rejects values larger than 2048 bytes and a Supabase session (access token +
 * refresh token + user metadata) regularly exceeds that, so values are split
 * into chunks with a small header recording how many there are.
 *
 * On web SecureStore does not exist, so AsyncStorage is used instead.
 *
 * SecureStore can also be unavailable on a native build: the keychain needs the
 * app to carry a keychain access group, which an ad-hoc simulator build without
 * a team identity does not have, and a device keychain can be locked. Letting
 * those errors propagate takes the whole auth layer down with an unhandled
 * rejection, so they are caught and AsyncStorage is used instead.
 *
 * That fallback stores tokens unencrypted, which is a real downgrade — it is
 * loud in development and should never be reached in a properly signed release
 * build. If it ever is, the entitlement is missing and that is the bug to fix.
 */

const CHUNK_SIZE = 1800;
const isWeb = Platform.OS === 'web';

/** Flips the moment SecureStore proves unusable, so it is tried only once. */
let secureStoreUnavailable = false;

function noteSecureStoreFailure(error: unknown): void {
  if (secureStoreUnavailable) return;
  secureStoreUnavailable = true;
  console.warn(
    '[auth] SecureStore is unavailable — falling back to AsyncStorage, which ' +
      'does not encrypt the session. Check the app has a keychain entitlement. ' +
      'Cause:',
    error,
  );
}

/** True when the keychain is usable; false once it has failed. */
async function secureStoreUsable(): Promise<boolean> {
  if (isWeb || secureStoreUnavailable) return false;
  try {
    await SecureStore.getItemAsync('roammate.probe');
    return true;
  } catch (error) {
    noteSecureStoreFailure(error);
    return false;
  }
}

/** SecureStore keys must be alphanumeric plus `.`, `-` and `_`. */
function normalise(key: string): string {
  return key.replace(/[^A-Za-z0-9._-]/g, '_');
}

const countKey = (key: string) => `${normalise(key)}.chunks`;
const chunkKey = (key: string, index: number) => `${normalise(key)}.${index}`;

async function readChunkCount(key: string): Promise<number | null> {
  const raw = await SecureStore.getItemAsync(countKey(key));
  if (!raw) return null;
  const parsed = Number.parseInt(raw, 10);
  return Number.isFinite(parsed) && parsed > 0 ? parsed : null;
}

async function clearChunks(key: string): Promise<void> {
  const count = await readChunkCount(key);
  if (count === null) {
    // Value may predate chunking, or may never have existed.
    await SecureStore.deleteItemAsync(normalise(key)).catch(() => undefined);
    return;
  }
  const deletions: Promise<void>[] = [];
  for (let index = 0; index < count; index += 1) {
    deletions.push(SecureStore.deleteItemAsync(chunkKey(key, index)).catch(() => undefined));
  }
  deletions.push(SecureStore.deleteItemAsync(countKey(key)).catch(() => undefined));
  await Promise.all(deletions);
}

export const sessionStorage = {
  async getItem(key: string): Promise<string | null> {
    if (!(await secureStoreUsable())) {
      return AsyncStorage.getItem(key);
    }

    try {
      const count = await readChunkCount(key);
      if (count === null) {
        // Fall back to a single unchunked value written by an older build.
        return SecureStore.getItemAsync(normalise(key));
      }

      const parts: string[] = [];
      for (let index = 0; index < count; index += 1) {
        const part = await SecureStore.getItemAsync(chunkKey(key, index));
        if (part === null) {
          // A partially written value is unusable — drop it and sign the user out.
          await clearChunks(key);
          return null;
        }
        parts.push(part);
      }
      return parts.join('');
    } catch (error) {
      noteSecureStoreFailure(error);
      return AsyncStorage.getItem(key);
    }
  },

  async setItem(key: string, value: string): Promise<void> {
    if (!(await secureStoreUsable())) {
      await AsyncStorage.setItem(key, value);
      return;
    }

    try {
      await clearChunks(key);

      const chunks: string[] = [];
      for (let offset = 0; offset < value.length; offset += CHUNK_SIZE) {
        chunks.push(value.slice(offset, offset + CHUNK_SIZE));
      }
      if (chunks.length === 0) chunks.push('');

      for (let index = 0; index < chunks.length; index += 1) {
        await SecureStore.setItemAsync(chunkKey(key, index), chunks[index] as string);
      }
      await SecureStore.setItemAsync(countKey(key), String(chunks.length));
    } catch (error) {
      noteSecureStoreFailure(error);
      await AsyncStorage.setItem(key, value);
    }
  },

  async removeItem(key: string): Promise<void> {
    if (!(await secureStoreUsable())) {
      await AsyncStorage.removeItem(key);
      return;
    }
    try {
      await clearChunks(key);
    } catch (error) {
      noteSecureStoreFailure(error);
      await AsyncStorage.removeItem(key);
    }
  },
};
