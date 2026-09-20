import { decode } from 'base64-arraybuffer';
import * as ImagePicker from 'expo-image-picker';

import { AVATAR_BUCKET } from '@/constants/config';
import { supabase } from '@/lib/supabase';

export interface PickedImage {
  uri: string;
  base64: string;
  mimeType: string;
}

/** Opens the system picker and returns a base64 payload ready for upload. */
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
    base64: true,
  });

  if (result.canceled || !result.assets?.length) return null;

  const asset = result.assets[0];
  if (!asset?.base64) {
    throw new Error('Could not read the selected image.');
  }

  return {
    uri: asset.uri,
    base64: asset.base64,
    mimeType: asset.mimeType ?? 'image/jpeg',
  };
}

/**
 * Uploads to `avatars/<user-id>/<timestamp>.<ext>`.
 *
 * The leading folder is the user id because the storage RLS policies key off
 * it — a user can only write inside their own folder.
 */
export async function uploadAvatar(userId: string, image: PickedImage): Promise<string> {
  const extension = image.mimeType.split('/')[1] ?? 'jpg';
  const path = `${userId}/${Date.now()}.${extension}`;

  const { error } = await supabase.storage
    .from(AVATAR_BUCKET)
    .upload(path, decode(image.base64), {
      contentType: image.mimeType,
      upsert: true,
    });

  if (error) throw error;

  const { data } = supabase.storage.from(AVATAR_BUCKET).getPublicUrl(path);
  return data.publicUrl;
}

/** Removes every avatar this user has uploaded. Used by account deletion. */
export async function removeAvatars(userId: string): Promise<void> {
  const { data, error } = await supabase.storage.from(AVATAR_BUCKET).list(userId);
  if (error || !data?.length) return;

  await supabase.storage
    .from(AVATAR_BUCKET)
    .remove(data.map((file) => `${userId}/${file.name}`));
}
