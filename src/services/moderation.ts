import { supabase } from '@/lib/supabase';
import type { BlockedProfileRow, ReportReason } from '@/types/database';

export const REPORT_REASONS: { value: ReportReason; label: string }[] = [
  { value: 'HARASSMENT', label: 'Harassment or hate' },
  { value: 'SPAM_OR_SCAM', label: 'Spam or scam' },
  { value: 'INAPPROPRIATE_CONTENT', label: 'Inappropriate content' },
  { value: 'FAKE_PROFILE', label: 'Fake or impersonating profile' },
  { value: 'UNDERAGE', label: 'User appears to be under 18' },
  { value: 'OTHER', label: 'Something else' },
];

/**
 * Blocking hides both profiles from each other and the `handle_block` trigger
 * deletes the match and its messages. On a trip one of them organizes, the
 * other is taken off it; on anybody else's trip they stop getting each other's
 * messages (migration 32).
 */
export async function blockUser(blockerId: string, blockedId: string): Promise<void> {
  const { error } = await supabase
    .from('blocks')
    .insert({ blocker_id: blockerId, blocked_id: blockedId });

  // Already blocked is a success as far as the caller is concerned.
  if (error && error.code !== '23505') throw error;
}

export async function unblockUser(blockerId: string, blockedId: string): Promise<void> {
  const { error } = await supabase
    .from('blocks')
    .delete()
    .eq('blocker_id', blockerId)
    .eq('blocked_id', blockedId);

  if (error) throw error;
}

/**
 * The travelers this user has blocked.
 *
 * Read through an RPC rather than a `profiles` query: the SELECT policy on
 * `profiles` hides anyone in a block relationship with the caller, so a direct
 * query returns nothing at all — which is precisely this list.
 */
export async function listBlockedProfiles(): Promise<BlockedProfileRow[]> {
  const { data, error } = await supabase.rpc('list_blocked_profiles');
  if (error) throw error;
  return data ?? [];
}

export interface ReportParams {
  reporterId: string;
  reportedId: string;
  matchId?: string | null;
  /** Set when the report was made from a trip's group thread. */
  tripId?: string | null;
  reason: ReportReason;
  details?: string;
  /** Set when the report is about one message rather than the person. */
  messageId?: string | null;
  /**
   * The message as it read when reported. Copied onto the report because the
   * sender can delete the original, and a moderator judging a report needs to
   * see what was actually said.
   */
  reportedText?: string | null;
}

export async function reportUser(params: ReportParams): Promise<void> {
  const { error } = await supabase.from('reports').insert({
    reporter_id: params.reporterId,
    reported_id: params.reportedId,
    match_id: params.matchId ?? null,
    // Left out when unset, so filing a report never depends on a newer column.
    ...(params.tripId ? { trip_id: params.tripId } : {}),
    reason: params.reason,
    details: params.details?.trim() || null,
    message_id: params.messageId ?? null,
    reported_text: params.reportedText?.slice(0, 2000) ?? null,
  });

  if (error) throw error;
}

/** Reporting someone should also get them out of your way immediately. */
export async function reportAndBlock(params: ReportParams): Promise<void> {
  await reportUser(params);
  await blockUser(params.reporterId, params.reportedId);
}
