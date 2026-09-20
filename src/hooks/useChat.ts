import type { RealtimeChannel } from '@supabase/supabase-js';
import { useCallback, useEffect, useRef, useState } from 'react';

import { EVENTS, track } from '@/services/analytics';
import {
  fetchMessages,
  sendMessage as sendMessageRequest,
  subscribeToMessages,
  type Thread,
  threadKey,
  unsubscribe,
} from '@/services/messages';
import type { MessageRow } from '@/types/database';

/**
 * One conversation's messages, backed by a Supabase Realtime channel.
 *
 * Works for both kinds of thread: a match between two travellers and a trip's
 * shared thread.
 */
export function useChat(thread: Thread, senderId: string | null) {
  // A stable primitive to hang effects off, so passing a fresh object literal
  // from a screen does not resubscribe on every render.
  const key = threadKey(thread);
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
        const rows = await fetchMessages(thread);
        if (active) setMessages(rows);
      } catch (err) {
        if (active) setError(err instanceof Error ? err.message : 'Could not load messages.');
      } finally {
        if (active) setLoading(false);
      }
    })();

    channelRef.current = subscribeToMessages(thread, appendUnique);

    return () => {
      active = false;
      void unsubscribe(channelRef.current);
      channelRef.current = null;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [key, appendUnique]);

  const send = useCallback(
    async (content: string) => {
      if (!senderId || !content.trim() || sending) return;

      setSending(true);
      try {
        // Append immediately; the realtime echo is de-duplicated by id.
        const message = await sendMessageRequest({ thread, senderId, content });
        track(
          EVENTS.messageSent,
          { thread: thread.kind, length: content.trim().length },
          senderId,
        );
        appendUnique(message);
        setError(null);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Could not send the message.');
      } finally {
        setSending(false);
      }
    },
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [key, senderId, sending, appendUnique],
  );

  return { messages, loading, sending, error, send };
}
