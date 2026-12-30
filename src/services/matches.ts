import { supabase } from '@/lib/supabase';
import type { ConversationRow, MatchRow, ProfileRow } from '@/types/database';

export async function listConversations(): Promise<ConversationRow[]> {
  const { data, error } = await supabase.rpc('list_conversations');
  if (error) throw error;
  return data ?? [];
}

/** What to call the other side of a conversation. */
export function conversationName(conversation: ConversationRow): string {
  if (conversation.other_profile_type === 'GROUP') {
    return conversation.other_trip_title ?? conversation.other_full_name ?? 'Group trip';
  }
  return conversation.other_full_name ?? 'Traveler';
}

export async function getMatch(matchId: string): Promise<MatchRow | null> {
  const { data, error } = await supabase
    .from('matches')
    .select('*')
    .eq('id', matchId)
    .maybeSingle();

  if (error) throw error;
  return data;
}

/** The other participant in a match, whoever that is. */
export async function getMatchPartner(
  matchId: string,
  currentUserId: string,
): Promise<ProfileRow | null> {
  const match = await getMatch(matchId);
  if (!match) return null;

  const partnerId = match.user1_id === currentUserId ? match.user2_id : match.user1_id;

  const { data, error } = await supabase
    .from('profiles')
    .select('*')
    .eq('id', partnerId)
    .maybeSingle();

  if (error) throw error;
  return data;
}

export async function unmatch(matchId: string): Promise<void> {
  const { error } = await supabase.from('matches').delete().eq('id', matchId);
  if (error) throw error;
}
