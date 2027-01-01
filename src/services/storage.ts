import { decode } from 'base64-arraybuffer';
import * as FileSystem from 'expo-file-system';
import * as ImageManipulator from 'expo-image-manipulator';
import * as ImagePicker from 'expo-image-picker';

import { AVATAR_BUCKET } from '@/constants/config';
import { supabase } from '@/lib/supabase';
import { isWeb } from '@/lib/webUrl';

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
  /** Pixel dimensions, used to decide which edge the resize should cap. */
  width: number;
  height: number;
}

/**
 * The biggest single photo we will try to open at all.
 *
 * A file past this is refused with a sentence the user can act on, rather
 * than being read into memory and taking the app down with it.
 */
const MAX_PHOTO_BYTES = 12 * 1024 * 1024;

/**
 * Longest edge of an uploaded photo, in pixels.
 *
 * The picker hands back whatever the camera shot — 4032x3024 and 3.6 MB was
 * typical in testing — and `quality` does nothing to it, because iOS only
 * re-encodes when the image is cropped. Uploading that is a slow, expensive
 * way to fill a 400pt card: a profile with six of them was 20 MB of storage
 * and, on a phone connection, a wait long enough to look broken. 1600px is
 * more than a full-screen photo viewer can show on any current handset.
 */
const MAX_PHOTO_EDGE = 1600;

/** JPEG quality after the resize. High enough that the resize is invisible. */
const PHOTO_QUALITY = 0.82;

function toPicked(asset: ImagePicker.ImagePickerAsset): PickedImage {
  return {
    uri: asset.uri,
    mimeType: asset.mimeType ?? 'image/jpeg',
    width: asset.width,
    height: asset.height,
  };
}

/** Opens the system picker for the single card photo. */
export async function pickAvatar(): Promise<PickedImage | null> {
  const permission = await ImagePicker.requestMediaLibraryPermissionsAsync();
  if (!permission.granted) {
    throw new Error('Roamsquad needs photo access to set your profile picture.');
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
    throw new Error('Roamsquad needs photo access to add pictures to your profile.');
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

/** How big the picked file is. A browser hands over a blob, not a path. */
async function photoBytes(uri: string): Promise<number> {
  if (isWeb) return (await (await fetch(uri)).blob()).size;
  const info = await FileSystem.getInfoAsync(uri, { size: true });
  if (!info.exists) throw new Error('That photo is no longer available on this device.');
  return info.size;
}

/**
 * Uploads to `avatars/<user-id>/<timestamp>.<ext>`.
 *
 * The leading folder is the user id because the storage RLS policies key off
 * it — a user can only write inside their own folder.
 */
export async function uploadAvatar(userId: string, image: PickedImage): Promise<string> {
  if ((await photoBytes(image.uri)) > MAX_PHOTO_BYTES) {
    throw new Error('That photo is too large. Please pick one under 12 MB.');
  }

  /*
    Resize natively before any of it reaches JavaScript. The resized copy is a
    few hundred kilobytes, so the base64 that crosses the bridge is small
    enough to stop being the constraint it was.
  */
  // Cap the LONGER edge: resizing by width alone would leave a portrait photo
  // 1600 wide and well over 2000 tall, which is most of the size back again.
  // Passing one dimension keeps the aspect ratio.
  const portrait = image.height > image.width;
  const resize = portrait
    ? { height: Math.min(image.height, MAX_PHOTO_EDGE) }
    : { width: Math.min(image.width, MAX_PHOTO_EDGE) };

  const resized = await ImageManipulator.manipulateAsync(
    image.uri,
    [{ resize }],
    {
      compress: PHOTO_QUALITY,
      format: ImageManipulator.SaveFormat.JPEG,
      base64: true,
    },
  );

  if (!resized.base64) {
    throw new Error('Could not read that photo.');
  }

  // A suffix as well as the timestamp: two uploads inside the same
  // millisecond would collide, and `upsert` would make the second silently
  // replace the first, leaving both URLs pointing at one object.
  const path = `${userId}/${Date.now()}-${Math.round(Math.random() * 1e6)}.jpg`;

  const { error } = await supabase.storage
    .from(AVATAR_BUCKET)
    .upload(path, decode(resized.base64), {
      contentType: 'image/jpeg',
      upsert: true,
    });

  // The resized copy is a temporary file; the original in the photo library is
  // untouched either way.
  if (!isWeb) {
    void FileSystem.deleteAsync(resized.uri, { idempotent: true }).catch(() => undefined);
  }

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
