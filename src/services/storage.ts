import { decode } from 'base64-arraybuffer';
import * as FileSystem from 'expo-file-system';
import * as ImagePicker from 'expo-image-picker';

import { AVATAR_BUCKET } from '@/constants/config';
import { supabase } from '@/lib/supabase';

/**
 * A photo the user chose, held only as a file reference.
 *
 * Deliberately NOT the bytes. Asking the picker for `base64: true` makes it
 * decode every selected image and hand the whole set across the bridge as
 * base64 strings at once — a couple of 12-megapixel photos is enough for iOS
 * to kill the app mid-pick, which it did: the picker's promise simply never
 * settled and the process died a moment later. The bytes are read one file at
 * a time instead, immediately before that file's upload.
 */
export interface PickedImage {
  uri: string;
  mimeType: string;
}

/**
 * The biggest single photo we will try to upload.
 *
 * A file past this is refused with a sentence the user can act on, rather
 * than being read into memory and taking the app down with it.
 */
const MAX_PHOTO_BYTES = 12 * 1024 * 1024;

function toPicked(asset: ImagePicker.ImagePickerAsset): PickedImage {
  return { uri: asset.uri, mimeType: asset.mimeType ?? 'image/jpeg' };
}

/** Opens the system picker for the single card photo. */
export async function pickAvatar(): Promise<PickedImage | null> {
  const permission = await ImagePicker.requestMediaLibraryPermissionsAsync();
  if (!permission.granted) {
    throw new Error('RoamMate needs photo access to set your profile picture.');
  }

  const result = await ImagePicker.launchImageLibraryAsync({
    mediaTypes: ImagePicker.MediaTypeOptions.Images,
    allowsEditing: true,
    aspect: [1, 1],
    quality: 0.7,
  });

  if (result.canceled || !result.assets?.length) return null;

  const asset = result.assets[0];
  if (!asset?.uri) {
    throw new Error('Could not read the selected image.');
  }

  return toPicked(asset);
}

/** Opens the picker for several photos at once. */
export async function pickPhotos(limit: number): Promise<PickedImage[]> {
  const permission = await ImagePicker.requestMediaLibraryPermissionsAsync();
  if (!permission.granted) {
    throw new Error('RoamMate needs photo access to add pictures to your profile.');
  }

  const result = await ImagePicker.launchImageLibraryAsync({
    mediaTypes: ImagePicker.MediaTypeOptions.Images,
    allowsMultipleSelection: true,
    selectionLimit: limit,
    quality: 0.7,
  });

  if (result.canceled || !result.assets?.length) return [];

  return result.assets.filter((asset) => Boolean(asset.uri)).map(toPicked);
}

/**
 * Uploads to `avatars/<user-id>/<timestamp>.<ext>`.
 *
 * The leading folder is the user id because the storage RLS policies key off
 * it — a user can only write inside their own folder.
 */
export async function uploadAvatar(userId: string, image: PickedImage): Promise<string> {
  const info = await FileSystem.getInfoAsync(image.uri, { size: true });
  if (!info.exists) {
    throw new Error('That photo is no longer available on this device.');
  }
  if (info.size > MAX_PHOTO_BYTES) {
    throw new Error('That photo is too large. Please pick one under 12 MB.');
  }

  const base64 = await FileSystem.readAsStringAsync(image.uri, {
    encoding: FileSystem.EncodingType.Base64,
  });

  const extension = image.mimeType.split('/')[1] ?? 'jpg';
  const path = `${userId}/${Date.now()}-${Math.round(Math.random() * 1e6)}.${extension}`;

  const { error } = await supabase.storage
    .from(AVATAR_BUCKET)
    .upload(path, decode(base64), {
      contentType: image.mimeType,
      upsert: true,
    });

  if (error) throw error;

  const { data } = supabase.storage.from(AVATAR_BUCKET).getPublicUrl(path);
  return data.publicUrl;
}

/**
 * Uploads several images and returns their public URLs in the order picked.
 *
 * Sequential rather than parallel, for two reasons: only one image's bytes are
 * ever resident, and a handful of photos over a phone connection is exactly
 * where firing every request at once causes the last few to time out.
 */
export async function uploadPhotos(userId: string, images: PickedImage[]): Promise<string[]> {
  const urls: string[] = [];
  for (const image of images) {
    urls.push(await uploadAvatar(userId, image));
  }
  return urls;
}

/** Removes every avatar this user has uploaded. Used by account deletion. */
export async function removeAvatars(userId: string): Promise<void> {
  const { data, error } = await supabase.storage.from(AVATAR_BUCKET).list(userId);
  if (error || !data?.length) return;

  await supabase.storage
    .from(AVATAR_BUCKET)
    .remove(data.map((file) => `${userId}/${file.name}`));
}
