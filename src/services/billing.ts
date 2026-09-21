import { supabase } from '@/lib/supabase';
import type { ProfileType } from '@/types/database';

/**
 * RoamSquad+ entitlement.
 *
 * Whether someone is subscribed is decided by the database from a verified
 * store receipt, never by the app. The client only asks. `subscriptions` is
 * readable by its owner and writable only by the service role, so the answer
 * cannot be forged by a patched build.
 *
 * Deliberately never gated: blocking, reporting, verification and account
 * deletion. Charging for safety is wrong, and it fails App Review.
 */

export interface LikeAllowance {
  isPlus: boolean;
  used: number;
  allowance: number;
  remaining: number;
}

/** Postgres raises this when a free traveler is out of likes for the day. */
export const DAILY_LIKE_LIMIT_CODE = 'DAILY_LIKE_LIMIT';

export function isDailyLikeLimit(error: unknown): boolean {
  if (!error) return false;

  // supabase-js rejects with a plain PostgrestError object, not an Error, so
  // `String(error)` is "[object Object]" and instanceof does not apply. The
  // raised message can surface in any of these fields depending on the path it
  // took back, so check them rather than guessing one.
  if (typeof error === 'string') return error.includes(DAILY_LIKE_LIMIT_CODE);

  const candidate = error as {
    message?: unknown;
    details?: unknown;
    hint?: unknown;
    code?: unknown;
  };

  return [candidate.message, candidate.details, candidate.hint, candidate.code].some(
    (field) => typeof field === 'string' && field.includes(DAILY_LIKE_LIMIT_CODE),
  );
}

export async function isPlus(): Promise<boolean> {
  const { data, error } = await supabase.rpc('is_plus');
  if (error) throw error;
  return Boolean(data);
}

export async function getLikeAllowance(): Promise<LikeAllowance> {
  const [plus, used, allowance] = await Promise.all([
    supabase.rpc('is_plus'),
    supabase.rpc('likes_used_today'),
    supabase.rpc('daily_like_allowance'),
  ]);

  if (plus.error) throw plus.error;
  if (used.error) throw used.error;
  if (allowance.error) throw allowance.error;

  const isPlusNow = Boolean(plus.data);
  const usedCount = Number(used.data ?? 0);
  const limit = Number(allowance.data ?? 0);

  return {
    isPlus: isPlusNow,
    used: usedCount,
    allowance: limit,
    remaining: isPlusNow ? Number.POSITIVE_INFINITY : Math.max(limit - usedCount, 0),
  };
}

export interface Admirer {
  id: string;
  full_name: string | null;
  avatar_url: string | null;
  profile_type: ProfileType;
  trip_title: string | null;
  phone_verified: boolean;
  /** Null unless an identity provider confirmed them. Drives the badge. */
  id_verified_at: string | null;
  liked_at: string;
}

/** Empty for the free tier — the database decides, not the screen. */
export async function whoLikedMe(): Promise<Admirer[]> {
  const { data, error } = await supabase.rpc('who_liked_me');
  if (error) throw error;
  return (data ?? []) as Admirer[];
}

/** The count is free; the names are not. That gap is the upsell. */
export async function likesWaitingCount(): Promise<number> {
  const { data, error } = await supabase.rpc('likes_waiting_count');
  if (error) throw error;
  return Number(data ?? 0);
}
