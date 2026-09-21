import { supabase } from '@/lib/supabase';
import type { ProfileRow, ProfileType, ProfileUpdate } from '@/types/database';

export async function getProfile(userId: string): Promise<ProfileRow | null> {
  const { data, error } = await supabase
    .from('profiles')
    .select('*')
    .eq('id', userId)
    .maybeSingle();

  if (error) throw error;
  return data;
}

/**
 * Onboarding and profile editing both land here. The row itself is created by
 * the `handle_new_user` trigger at sign-up, so this is an upsert on a row that
 * normally already exists.
 */
export async function upsertProfile(userId: string, patch: ProfileUpdate): Promise<ProfileRow> {
  const { data, error } = await supabase
    .from('profiles')
    .upsert({ id: userId, ...patch }, { onConflict: 'id' })
    .select('*')
    .single();

  if (error) throw error;
  return data;
}

export async function completeOnboarding(
  userId: string,
  patch: ProfileUpdate,
): Promise<ProfileRow> {
  return upsertProfile(userId, { ...patch, is_onboarded: true });
}

/**
 * The swipe deck feed. `discover_profiles` filters out yourself, anyone you
 * have already swiped and anyone either side has blocked.
 */
export async function fetchDeck(options: {
  profileType: ProfileType;
  limit?: number;
  offset?: number;
  destination?: string | null;
  startAfter?: string | null;
  endBefore?: string | null;
  budgets?: string[] | null;
}): Promise<ProfileRow[]> {
  const {
    profileType,
    limit = 20,
    offset = 0,
    destination = null,
    startAfter = null,
    endBefore = null,
    budgets = null,
  } = options;

  const { data, error } = await supabase.rpc('discover_profiles', {
    p_profile_type: profileType,
    p_limit: limit,
    p_offset: offset,
    p_destination: destination && destination.trim().length > 0 ? destination.trim() : null,
    p_start_after: startAfter,
    p_end_before: endBefore,
    // The date and budget filters are RoamSquad+; the database ignores them for
    // everyone else rather than erroring, so sending them is always safe.
    p_budgets: budgets && budgets.length > 0 ? budgets : null,
  });

  if (error) throw error;
  return data ?? [];
}
