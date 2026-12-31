import type { RealtimeChannel } from '@supabase/supabase-js';
import { useCallback, useEffect, useRef, useState } from 'react';
import { AppState } from 'react-native';

import { EVENTS, track } from '@/services/analytics';
import { markThreadSeen } from '@/services/emails';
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

  const threadId = thread.kind === 'match' ? thread.matchId : thread.groupId;
  const newest = messages[messages.length - 1]?.id;
  // Whenever something new is on screen, and again on coming back to it: a
  // message that lands in a hidden tab has not been seen.
  useEffect(() => {
    if (!newest) return undefined;
    const seen = () => {
      if (AppState.currentState === 'active') markThreadSeen(threadId);
    };
    seen();
    const returning = AppState.addEventListener('change', seen);
    return () => returning.remove();
  }, [threadId, newest]);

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

    // Fetches what arrived while the connection was down or the app was in the
    // background; realtime does not replay it.
    const catchUp = async () => {
      try {
        const page = await fetchMessages(thread, { limit: MESSAGE_PAGE_SIZE });
        if (!active) return;
        setError(null);
        setMessages((prev) => {
          const fresh = new Map(page.messages.map((message) => [message.id, message]));
          const overlaps = prev.some((message) => fresh.has(message.id));
          // More than a page behind: start again from the newest page rather
          // than leave a silent hole in the middle of the thread.
          if (!overlaps && page.hasMore) return page.messages;
          const kept = prev.filter((message) => !fresh.has(message.id));
          return [...kept, ...page.messages].sort(
            (a, b) => Date.parse(a.created_at) - Date.parse(b.created_at),
          );
        });
        // Only ever turns on. If the start of the thread was already reached,
        // the cost is one more request for an empty page.
        setHasMore((prev) => prev || page.hasMore);
      } catch (err) {
        if (__DEV__) console.info('[chat] could not catch up', err);
      }
    };

    channelRef.current = subscribeToMessages(thread, appendUnique, () => void catchUp());
    const appState = AppState.addEventListener('change', (state) => {
      if (state === 'active') void catchUp();
    });

    return () => {
      active = false;
      appState.remove();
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

  /** Drops one traveler's messages, after they have been blocked. */
  const hideSender = useCallback((hiddenId: string) => {
    setMessages((prev) => prev.filter((message) => message.sender_id !== hiddenId));
  }, []);

  return {
    messages,
    loading,
    sending,
    error,
    send,
    hasMore,
    loadingMore,
    loadOlder,
    retract,
    hideSender,
  };
}
