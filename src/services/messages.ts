import type { RealtimeChannel } from '@supabase/supabase-js';

import { supabase } from '@/lib/supabase';
import type { MessageRow } from '@/types/database';

export async function fetchMessages(matchId: string, limit = 100): Promise<MessageRow[]> {
  const { data, error } = await supabase
    .from('messages')
    .select('*')
    .eq('match_id', matchId)
    .order('created_at', { ascending: true })
    .limit(limit);

  if (error) throw error;
  return data ?? [];
}

export async function sendMessage(params: {
  matchId: string;
  senderId: string;
  content: string;
}): Promise<MessageRow> {
  const content = params.content.trim();
  if (!content) throw new Error('Message cannot be empty.');

  const { data, error } = await supabase
    .from('messages')
    .insert({ match_id: params.matchId, sender_id: params.senderId, content })
    .select('*')
    .single();

  if (error) throw error;
  return data;
}

/**
 * Live messages for one conversation.
 *
 * Postgres changes are filtered server-side by match_id, so a subscriber only
 * ever receives rows for the conversation they have open.
 */
export function subscribeToMessages(
  matchId: string,
  onInsert: (message: MessageRow) => void,
): RealtimeChannel {
  const channel = supabase
    .channel(`messages:${matchId}`)
    .on(
      'postgres_changes',
      {
        event: 'INSERT',
        schema: 'public',
        table: 'messages',
        filter: `match_id=eq.${matchId}`,
      },
      (payload) => onInsert(payload.new as MessageRow),
    )
    .subscribe();

  return channel;
}

/** New matches for the signed-in user, so the Matches tab updates live. */
export function subscribeToMatches(userId: string, onChange: () => void): RealtimeChannel {
  return supabase
    .channel(`matches:${userId}`)
    .on(
      'postgres_changes',
      { event: '*', schema: 'public', table: 'matches', filter: `user1_id=eq.${userId}` },
      onChange,
    )
    .on(
      'postgres_changes',
      { event: '*', schema: 'public', table: 'matches', filter: `user2_id=eq.${userId}` },
      onChange,
    )
    .subscribe();
}

export async function unsubscribe(channel: RealtimeChannel | null): Promise<void> {
  if (!channel) return;
  await supabase.removeChannel(channel);
}
