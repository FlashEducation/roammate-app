import { useCallback, useEffect, useRef, useState } from 'react';

import type { DeckFilterValues } from '@/components/deck/DeckFilters';
import { DECK_PAGE_SIZE } from '@/constants/config';
import { fetchDeck } from '@/services/profiles';
import type { ProfileRow, ProfileType } from '@/types/database';

interface DeckState {
  cards: ProfileRow[];
  loading: boolean;
  refreshing: boolean;
  error: string | null;
  exhausted: boolean;
}

/**
 * Keeps a queue of swipeable profiles topped up.
 *
 * Cards are removed locally as they are swiped; the next page is requested once
 * the queue runs low, using an offset that discounts already-swiped rows (the
 * RPC filters them out server-side, so the offset only advances by what we keep).
 */
export function useDeck(profileType: ProfileType, filters?: DeckFilterValues) {
  // A primitive key, so a fresh object literal from the screen does not
  // refetch on every render.
  const filterKey = JSON.stringify(filters ?? null);
  const [state, setState] = useState<DeckState>({
    cards: [],
    loading: true,
    refreshing: false,
    error: null,
    exhausted: false,
  });

  const requestId = useRef(0);
  const loadingMore = useRef(false);

  const load = useCallback(
    async (mode: 'initial' | 'refresh' | 'append') => {
      const id = ++requestId.current;

      setState((prev) => ({
        ...prev,
        loading: mode === 'initial' ? true : prev.loading,
        refreshing: mode === 'refresh',
        error: null,
      }));

      try {
        // Swiped profiles stop coming back from the RPC, so the offset for an
        // append is simply what is still in hand.
        const offset = mode === 'append' ? state.cards.length : 0;

        const rows = await fetchDeck({
          profileType,
          limit: DECK_PAGE_SIZE,
          offset,
          destination: filters?.destination ?? null,
          startAfter: filters?.startAfter ?? null,
          endBefore: filters?.endBefore ?? null,
          budgets: filters?.budgets ?? null,
        });

        if (id !== requestId.current) return;

        setState((prev) => {
          const base = mode === 'append' ? prev.cards : [];
          const seen = new Set(base.map((card) => card.id));
          const merged = [...base, ...rows.filter((row) => !seen.has(row.id))];

          return {
            cards: merged,
            loading: false,
            refreshing: false,
            error: null,
            exhausted: rows.length < DECK_PAGE_SIZE,
          };
        });
      } catch (error) {
        if (id !== requestId.current) return;
        setState((prev) => ({
          ...prev,
          loading: false,
          refreshing: false,
          error: error instanceof Error ? error.message : 'Could not load profiles.',
        }));
      } finally {
        loadingMore.current = false;
      }
    },
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [profileType, filterKey, state.cards.length],
  );

  useEffect(() => {
    void load('initial');
    // Re-run only when the feed itself changes, not on every card removal.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [profileType, filterKey]);

  /** Drops the top card once it has been swiped away. */
  const consumeTop = useCallback((profileId: string) => {
    setState((prev) => ({
      ...prev,
      cards: prev.cards.filter((card) => card.id !== profileId),
    }));
  }, []);

  /**
   * Puts a card back on top.
   *
   * The deck removes a card the moment it is swiped so the gesture never waits
   * on the network. When the write then fails there is nothing recorded
   * server-side, so without this the traveller simply never sees that profile
   * again — it is gone from the local queue while the RPC still considers it
   * unswiped.
   */
  const restoreTop = useCallback((card: ProfileRow) => {
    setState((prev) =>
      prev.cards.some((existing) => existing.id === card.id)
        ? prev
        : { ...prev, cards: [card, ...prev.cards] },
    );
  }, []);

  const maybeLoadMore = useCallback(() => {
    if (loadingMore.current || state.exhausted || state.loading) return;
    loadingMore.current = true;
    void load('append');
  }, [load, state.exhausted, state.loading]);

  const refresh = useCallback(() => load('refresh'), [load]);

  return {
    cards: state.cards,
    loading: state.loading,
    refreshing: state.refreshing,
    error: state.error,
    exhausted: state.exhausted,
    consumeTop,
    restoreTop,
    maybeLoadMore,
    refresh,
  };
}
