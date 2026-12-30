import { useCallback, useEffect, useState } from 'react';
import { AppState } from 'react-native';

import { useAuth } from '@/context/AuthContext';
import { supabase } from '@/lib/supabase';
import { listConversations } from '@/services/matches';
import { subscribeToMatches, unsubscribe, whenRejoined } from '@/services/messages';
import type { ConversationRow } from '@/types/database';

/** The Matches tab: every match with its most recent message, kept live. */
export function useConversations() {
  const { userId } = useAuth();
  const [conversations, setConversations] = useState<ConversationRow[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    if (!userId) {
      setConversations([]);
      setLoading(false);
      return;
    }

    try {
      const rows = await listConversations();
      setConversations(rows);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Could not load matches.');
    } finally {
      setLoading(false);
    }
  }, [userId]);

  useEffect(() => {
    void load();
  }, [load]);

  useEffect(() => {
    if (!userId) return;

    const matchChannel = subscribeToMatches(userId, () => void load());

    // Any new message reorders the list and updates its preview.
    const messageChannel = supabase
      .channel(`conversation-previews:${userId}`)
      .on(
        'postgres_changes',
        { event: 'INSERT', schema: 'public', table: 'messages' },
        () => void load(),
      )
      .subscribe(whenRejoined(() => void load()));

    // Realtime does not replay what happened while the app was in the background.
    const appState = AppState.addEventListener('change', (state) => {
      if (state === 'active') void load();
    });

    return () => {
      appState.remove();
      void unsubscribe(matchChannel);
      void unsubscribe(messageChannel);
    };
  }, [userId, load]);

  return { conversations, loading, error, reload: load };
}
