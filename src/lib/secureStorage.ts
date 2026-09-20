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
 */

const CHUNK_SIZE = 1800;
const isWeb = Platform.OS === 'web';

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
    if (isWeb) {
      return AsyncStorage.getItem(key);
    }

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
  },

  async setItem(key: string, value: string): Promise<void> {
    if (isWeb) {
      await AsyncStorage.setItem(key, value);
      return;
    }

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
  },

  async removeItem(key: string): Promise<void> {
    if (isWeb) {
      await AsyncStorage.removeItem(key);
      return;
    }
    await clearChunks(key);
  },
};
