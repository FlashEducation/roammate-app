import type { RealtimeChannel } from '@supabase/supabase-js';
import { useCallback, useEffect, useRef, useState } from 'react';

import { EVENTS, track } from '@/services/analytics';
import {
  fetchMessages,
  MESSAGE_PAGE_SIZE,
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
 * Works for both kinds of thread: a match between two travelers and a trip's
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
  const [hasMore, setHasMore] = useState(false);
  const [loadingMore, setLoadingMore] = useState(false);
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
        const page = await fetchMessages(thread, { limit: MESSAGE_PAGE_SIZE });
        if (active) {
          setMessages(page.messages);
          setHasMore(page.hasMore);
        }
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

  /**
   * Walks backwards into the thread.
   *
   * Paged from the oldest message currently held, so it never depends on an
   * offset that shifts when somebody sends while you are reading.
   */
  const loadOlder = useCallback(async () => {
    const oldest = messages[0];
    if (!oldest || !hasMore || loadingMore) return;

    setLoadingMore(true);
    try {
      const page = await fetchMessages(thread, {
        limit: MESSAGE_PAGE_SIZE,
        before: oldest.created_at,
      });
      setMessages((prev) => [...page.messages, ...prev]);
      setHasMore(page.hasMore);
    } catch (err) {
      if (__DEV__) console.info('[chat] could not load older messages', err);
    } finally {
      setLoadingMore(false);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [key, messages, hasMore, loadingMore]);

  /** Empties a retracted message in place rather than removing the bubble. */
  const retract = useCallback((messageId: string) => {
    setMessages((prev) =>
      prev.map((message) =>
        message.id === messageId
          ? { ...message, content: '', deleted_at: new Date().toISOString() }
          : message,
      ),
    );
  }, []);

  return { messages, loading, sending, error, send, hasMore, loadingMore, loadOlder, retract };
}
