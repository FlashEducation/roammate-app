import type { RealtimeChannel } from '@supabase/supabase-js';
import { useCallback, useEffect, useRef, useState } from 'react';

import {
  fetchMessages,
  sendMessage as sendMessageRequest,
  subscribeToMessages,
  unsubscribe,
} from '@/services/messages';
import type { MessageRow } from '@/types/database';

/** One conversation's messages, backed by a Supabase Realtime channel. */
export function useChat(matchId: string, senderId: string | null) {
  const [messages, setMessages] = useState<MessageRow[]>([]);
  const [loading, setLoading] = useState(true);
  const [sending, setSending] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const channelRef = useRef<RealtimeChannel | null>(null);

  const appendUnique = useCallback((incoming: MessageRow) => {
    setMessages((prev) =>
      prev.some((message) => message.id === incoming.id) ? prev : [...prev, incoming],
    );
  }, []);

  useEffect(() => {
    let active = true;

    void (async () => {
      try {
        const rows = await fetchMessages(matchId);
        if (active) setMessages(rows);
      } catch (err) {
        if (active) setError(err instanceof Error ? err.message : 'Could not load messages.');
      } finally {
        if (active) setLoading(false);
      }
    })();

    channelRef.current = subscribeToMessages(matchId, appendUnique);

    return () => {
      active = false;
      void unsubscribe(channelRef.current);
      channelRef.current = null;
    };
  }, [matchId, appendUnique]);

  const send = useCallback(
    async (content: string) => {
      if (!senderId || !content.trim() || sending) return;

      setSending(true);
      try {
        // Append immediately; the realtime echo is de-duplicated by id.
        const message = await sendMessageRequest({ matchId, senderId, content });
        appendUnique(message);
        setError(null);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Could not send the message.');
      } finally {
        setSending(false);
      }
    },
    [matchId, senderId, sending, appendUnique],
  );

  return { messages, loading, sending, error, send };
}
