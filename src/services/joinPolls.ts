import { supabase } from '@/lib/supabase';
import type { JoinPollRow } from '@/types/database';

/**
 * Join polls.
 *
 * When a traveler asks to join a trip, the database posts a poll into that
 * trip's chat. The row carries nothing but a pointer to the request, so the
 * tally is read here at render time rather than frozen into the message when
 * it was posted — by the time somebody scrolls back, the vote has usually
 * moved on.
 */
export async function fetchJoinPoll(inviteId: string): Promise<JoinPollRow | null> {
  const { data, error } = await supabase.rpc('join_poll', { p_invite_id: inviteId });
  if (error) throw error;
  // Invisible to anyone not aboard the trip, which reads as an empty result.
  return data?.[0] ?? null;
}

/**
 * Answer a poll. Right is a yes toward the trip's bar, left is a no —
 * the same gesture the deck uses.
 *
 * Returns the request's status afterwards, so the caller can tell the
 * difference between "counted, still waiting" and "that settled it".
 */
export async function answerJoinPoll(
  inviteId: string,
  approve: boolean,
): Promise<JoinPollRow['status']> {
  const { data, error } = await supabase.rpc('swipe_join_poll', {
    p_invite_id: inviteId,
    p_right: approve,
  });
  if (error) throw error;
  return data as JoinPollRow['status'];
}
