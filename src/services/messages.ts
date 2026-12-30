import type { RealtimeChannel } from '@supabase/supabase-js';

import { supabase } from '@/lib/supabase';
import type { MessageRow } from '@/types/database';

/**
 * A conversation is either a pair (a match) or a trip's shared thread.
 *
 * Both live in `messages`; exactly one of match_id / group_id is set, which the
 * database enforces. Everything below takes the thread rather than an id so a
 * caller cannot accidentally read one kind as the other.
 */
export type Thread = { kind: 'match'; matchId: string } | { kind: 'trip'; groupId: string };

function threadColumn(thread: Thread): 'match_id' | 'group_id' {
  return thread.kind === 'match' ? 'match_id' : 'group_id';
}

function threadValue(thread: Thread): string {
  return thread.kind === 'match' ? thread.matchId : thread.groupId;
}

/** Stable key for a realtime channel name. */
export function threadKey(thread: Thread): string {
  return `${threadColumn(thread)}:${threadValue(thread)}`;
}

export const MESSAGE_PAGE_SIZE = 40;

/**
 * One page of a conversation, newest first from the server and returned
 * oldest-first for display.
 *
 * It used to take the oldest 100 and stop, so an active trip thread reached
 * the ceiling in about a week and then showed only its beginning while every
 * new message fell off the end. Paging from the newest backwards means the
 * thread always opens on what was just said, and `before` walks into history.
 */
export async function fetchMessages(
  thread: Thread,
  options: { limit?: number; before?: string } = {},
): Promise<{ messages: MessageRow[]; hasMore: boolean }> {
  const limit = options.limit ?? MESSAGE_PAGE_SIZE;

  let query = supabase
    .from('messages')
    .select('*')
    .eq(threadColumn(thread), threadValue(thread))
    .order('created_at', { ascending: false })
    .limit(limit + 1);

  if (options.before) query = query.lt('created_at', options.before);

  const { data, error } = await query;
  if (error) throw error;

  const rows = data ?? [];
  const hasMore = rows.length > limit;

  return {
    messages: rows.slice(0, limit).reverse(),
    hasMore,
  };
}

/**
 * Takes a message back.
 *
 * The row survives with its text cleared rather than being deleted, so a
 * message somebody reported cannot be erased from the moderation queue by its
 * author.
 */
export async function retractMessage(messageId: string): Promise<void> {
  const { error } = await supabase.rpc('retract_message', { p_message_id: messageId });
  if (error) throw error;
}

export async function sendMessage(params: {
  thread: Thread;
  senderId: string;
  content: string;
}): Promise<MessageRow> {
  const content = params.content.trim();
  if (!content) throw new Error('Message cannot be empty.');

  const { thread } = params;

  const { data, error } = await supabase
    .from('messages')
    .insert({
      match_id: thread.kind === 'match' ? thread.matchId : null,
      group_id: thread.kind === 'trip' ? thread.groupId : null,
      sender_id: params.senderId,
      content,
    })
    .select('*')
    .single();

  if (error) throw error;
  return data;
}

/**
 * Calls back when a channel comes back after dropping, not when it first joins.
 *
 * Nothing sent while the connection was down is replayed, so the caller has to
 * fetch what it missed.
 */
export function whenRejoined(onRejoin: () => void): (status: string) => void {
  let joined = false;
  return (status) => {
    if (status !== 'SUBSCRIBED') return;
    if (joined) onRejoin();
    joined = true;
  };
}

/**
 * Live messages for one conversation.
 *
 * Postgres changes are filtered server-side by match_id, so a subscriber only
 * ever receives rows for the conversation they have open.
 */
export function subscribeToMessages(
  thread: Thread,
  onInsert: (message: MessageRow) => void,
  onRejoin: () => void,
): RealtimeChannel {
  const channel = supabase
    .channel(`messages:${threadKey(thread)}`)
    .on(
      'postgres_changes',
      {
        event: 'INSERT',
        schema: 'public',
        table: 'messages',
        filter: `${threadColumn(thread)}=eq.${threadValue(thread)}`,
      },
      (payload) => onInsert(payload.new as MessageRow),
    )
    .subscribe(whenRejoined(onRejoin));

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
