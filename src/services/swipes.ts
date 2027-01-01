import { supabase } from '@/lib/supabase';
import type { ProfileRow, RewindResult, SwipeDirection } from '@/types/database';
import type { SwipeResult } from '@/types/models';

/**
 * Records a swipe and reports whether it produced a match.
 *
 * The match itself is created by the `handle_swipe` trigger:
 *   • solo → group  : a request; the match comes when the group likes back
 *   • solo → solo   : match only when the like is reciprocated
 *
 * So the client writes the swipe and then reads back the pair's match row.
 */
export async function recordSwipe(params: {
  swiperId: string;
  target: ProfileRow;
  direction: SwipeDirection;
}): Promise<SwipeResult> {
  const { swiperId, target, direction } = params;

  const { error } = await supabase.from('swipes').insert({
    swiper_id: swiperId,
    target_id: target.id,
    direction,
  });

  // A duplicate swipe is harmless — the deck may simply be showing a stale card.
  if (error && error.code !== '23505') throw error;

  if (direction === 'PASS') {
    return { matched: false, matchId: null, target };
  }

  const [user1, user2] = [swiperId, target.id].sort();

  const { data: match, error: matchError } = await supabase
    .from('matches')
    .select('id')
    .eq('user1_id', user1 as string)
    .eq('user2_id', user2 as string)
    .maybeSingle();

  if (matchError) throw matchError;

  return {
    matched: Boolean(match),
    matchId: match?.id ?? null,
    target,
  };
}

/**
 * Takes back the last swipe (migration 28), a Roamsquad+ benefit.
 *
 * The database deletes the swipe and undoes what it caused: a match it made
 * is removed, a trip seat it took is given back, a vote it opened is
 * withdrawn. Because decks are dealt from "not yet swiped", the card returns
 * on the next fetch. Throws with the database's message, including the
 * not-Plus refusal the paywall keys off.
 */
export async function rewindLastSwipe(): Promise<RewindResult> {
  const { data, error } = await supabase.rpc('rewind_last_swipe');
  if (error) throw error;
  const row = data?.[0];
  if (!row) throw new Error('There is no swipe to rewind');
  return row;
}

export async function hasSwiped(swiperId: string, targetId: string): Promise<boolean> {
  const { data, error } = await supabase
    .from('swipes')
    .select('id')
    .eq('swiper_id', swiperId)
    .eq('target_id', targetId)
    .maybeSingle();

  if (error) throw error;
  return Boolean(data);
}
