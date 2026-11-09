import { Ionicons } from '@expo/vector-icons';
import React, { useEffect, useState } from 'react';
import { Modal, Pressable, ScrollView, Text, TextInput, View } from 'react-native';

import { Button } from '@/components/ui/Button';
import { Pill } from '@/components/ui/Pill';
import { PLUS_ENABLED } from '@/constants/config';
import { colors } from '@/constants/theme';
import { BUDGET_RANGES } from '@/constants/travel';
import { isPlus } from '@/services/billing';

export interface DeckFilterValues {
  destination: string;
  /** ISO dates. Trips overlapping the window, not only ones inside it. */
  startAfter: string | null;
  endBefore: string | null;
  budgets: string[];
}

export const EMPTY_FILTERS: DeckFilterValues = {
  destination: '',
  startAfter: null,
  endBefore: null,
  budgets: [],
};

export function countActiveFilters(value: DeckFilterValues): number {
  return (
    (value.destination.trim() ? 1 : 0) +
    (value.startAfter ? 1 : 0) +
    (value.endBefore ? 1 : 0) +
    (value.budgets.length > 0 ? 1 : 0)
  );
}

const MONTHS = [
  ['Jan', 1],
  ['Feb', 2],
  ['Mar', 3],
  ['Apr', 4],
  ['May', 5],
  ['Jun', 6],
  ['Jul', 7],
  ['Aug', 8],
  ['Sep', 9],
  ['Oct', 10],
  ['Nov', 11],
  ['Dec', 12],
] as const;

/**
 * Deck filters.
 *
 * Destination search is free — it is how anyone finds anything. Dates and
 * budget are the RoamSquad+ filters the paywall advertises, so they are shown
 * to everyone but locked until the traveler has the tier; the database
 * enforces the same rule, and a free client sending them simply gets the
 * unfiltered deck.
 *
 * Months rather than a date picker: people plan trips by month, and a
 * scrolling calendar for "sometime in spring" is the wrong instrument.
 */
export function DeckFilters({
  visible,
  value,
  applyLabel = 'Show trips',
  onApply,
  onClose,
  onUpgrade,
}: {
  visible: boolean;
  value: DeckFilterValues;
  /** The deck being filtered — trips on one tab, travelers on the other. */
  applyLabel?: string;
  onApply: (next: DeckFilterValues) => void;
  onClose: () => void;
  onUpgrade: () => void;
}) {
  const [draft, setDraft] = useState<DeckFilterValues>(value);
  // With the tier withdrawn nobody is locked out, so the entitlement is not
  // worth a round trip: everyone has every filter.
  const [plus, setPlus] = useState(!PLUS_ENABLED);

  useEffect(() => {
    if (!visible) return;
    setDraft(value);
    if (!PLUS_ENABLED) return;
    void isPlus()
      .then(setPlus)
      .catch(() => setPlus(false));
  }, [visible, value]);

  const year = new Date().getFullYear();

  /** First and last day of the chosen month, in the traveler's local year. */
  const pickMonth = (month: number) => {
    if (!plus) {
      onUpgrade();
      return;
    }
    const already = draft.startAfter?.startsWith(`${year}-${String(month).padStart(2, '0')}`);
    if (already) {
      setDraft({ ...draft, startAfter: null, endBefore: null });
      return;
    }
    const start = `${year}-${String(month).padStart(2, '0')}-01`;
    const lastDay = new Date(year, month, 0).getDate();
    const end = `${year}-${String(month).padStart(2, '0')}-${lastDay}`;
    setDraft({ ...draft, startAfter: start, endBefore: end });
  };

  const toggleBudget = (budget: string) => {
    if (!plus) {
      onUpgrade();
      return;
    }
    setDraft({
      ...draft,
      budgets: draft.budgets.includes(budget)
        ? draft.budgets.filter((b) => b !== budget)
        : [...draft.budgets, budget],
    });
  };

  return (
    <Modal visible={visible} transparent animationType="slide" onRequestClose={onClose}>
      <View className="flex-1 justify-end bg-ink-900/60">
        <View className="max-h-[88%] rounded-t-3xl bg-white px-6 pb-8 pt-3">
          <View className="mb-3 h-1 w-10 self-center rounded-full bg-ink-200" />

          <View className="mb-4 flex-row items-center justify-between">
            <Text className="text-xl font-bold text-ink-900">Filters</Text>
            <Pressable accessibilityRole="button" accessibilityLabel="Close" onPress={onClose}>
              <Ionicons name="close" size={24} color={colors.muted} />
            </Pressable>
          </View>

          <ScrollView keyboardShouldPersistTaps="handled">
            <Text className="mb-2 text-sm font-semibold text-ink-900">Where</Text>
            <TextInput
              value={draft.destination}
              onChangeText={(destination) => setDraft({ ...draft, destination })}
              placeholder="Greece, Lisbon, anywhere…"
              placeholderTextColor={colors.mutedLight}
              autoCorrect={false}
              className="rounded-2xl border border-ink-200 px-4 py-3.5 text-base text-ink-900"
            />

            <View className="mb-3 mt-6 flex-row items-center">
              <Text className="text-sm font-semibold text-ink-900">When</Text>
              {!plus ? (
                <Pressable
                  accessibilityRole="button"
                  onPress={onUpgrade}
                  className="ml-2 flex-row items-center rounded-full bg-brand-50 px-2 py-0.5"
                >
                  <Ionicons name="sparkles" size={11} color={colors.brand} />
                  <Text className="ml-1 text-[10px] font-bold uppercase tracking-wider text-brand-700">
                    RoamSquad+
                  </Text>
                </Pressable>
              ) : null}
            </View>

            <View className={`flex-row flex-wrap ${plus ? '' : 'opacity-55'}`}>
              {MONTHS.map(([label, month]) => (
                <Pill
                  key={label}
                  label={label}
                  selected={Boolean(
                    draft.startAfter?.startsWith(`${year}-${String(month).padStart(2, '0')}`),
                  )}
                  onPress={() => pickMonth(month)}
                />
              ))}
            </View>

            <View className="mb-3 mt-6 flex-row items-center">
              <Text className="text-sm font-semibold text-ink-900">Budget</Text>
              {!plus ? (
                <Pressable
                  accessibilityRole="button"
                  onPress={onUpgrade}
                  className="ml-2 flex-row items-center rounded-full bg-brand-50 px-2 py-0.5"
                >
                  <Ionicons name="sparkles" size={11} color={colors.brand} />
                  <Text className="ml-1 text-[10px] font-bold uppercase tracking-wider text-brand-700">
                    RoamSquad+
                  </Text>
                </Pressable>
              ) : null}
            </View>

            <View className={`flex-row flex-wrap ${plus ? '' : 'opacity-55'}`}>
              {BUDGET_RANGES.map((option) => (
                <Pill
                  key={option.value}
                  label={option.label}
                  selected={draft.budgets.includes(option.value)}
                  onPress={() => toggleBudget(option.value)}
                />
              ))}
            </View>
          </ScrollView>

          <View className="mt-5">
            <Button label={applyLabel} onPress={() => onApply(draft)} icon="search" />
            <View className="h-2" />
            <Button
              label="Clear filters"
              onPress={() => onApply(EMPTY_FILTERS)}
              variant="ghost"
            />
          </View>
        </View>
      </View>
    </Modal>
  );
}
