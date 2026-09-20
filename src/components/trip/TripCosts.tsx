import { Ionicons } from '@expo/vector-icons';
import React, { useCallback, useEffect, useState } from 'react';
import {
  ActivityIndicator,
  Alert,
  Modal,
  Pressable,
  ScrollView,
  Text,
  TextInput,
  View,
} from 'react-native';

import { Avatar } from '@/components/ui/Avatar';
import { Button } from '@/components/ui/Button';
import { colors } from '@/constants/theme';
import { EVENTS, track } from '@/services/analytics';
import { addTripExpense, listTripExpenses, tripBalances } from '@/services/trips';
import type { TripBalanceRow, TripExpenseRow, TripMemberRow } from '@/types/database';
import { formatMoney } from '@/utils/format';

/**
 * Shared costs for a trip.
 *
 * "Split the costs" is the promise on the login screen; until this existed the
 * group had to settle up somewhere else, which is usually where the group then
 * stays.
 */
export function TripCosts({
  groupId,
  members,
  userId,
}: {
  groupId: string;
  members: TripMemberRow[];
  userId: string | null;
}) {
  const [expenses, setExpenses] = useState<TripExpenseRow[]>([]);
  const [balances, setBalances] = useState<TripBalanceRow[]>([]);
  const [loading, setLoading] = useState(true);
  const [adding, setAdding] = useState(false);
  const [saving, setSaving] = useState(false);
  const [description, setDescription] = useState('');
  const [amount, setAmount] = useState('');

  const load = useCallback(async () => {
    try {
      const [rows, nets] = await Promise.all([
        listTripExpenses(groupId),
        tripBalances(groupId),
      ]);
      setExpenses(rows);
      setBalances(nets);
    } catch (error) {
      if (__DEV__) console.warn('[costs] load failed', error);
    } finally {
      setLoading(false);
    }
  }, [groupId]);

  useEffect(() => {
    void load();
  }, [load]);

  const nameFor = (id: string) =>
    members.find((member) => member.id === id)?.full_name ?? 'Traveller';

  /** "12.50", "12,50" and "12" all mean the same thing to a traveller. */
  const parseAmountToCents = (raw: string): number | null => {
    const cleaned = raw.replace(',', '.').trim();
    if (!/^\d+(\.\d{0,2})?$/.test(cleaned)) return null;
    const [whole, fraction = ''] = cleaned.split('.');
    const cents = Number(whole) * 100 + Number(fraction.padEnd(2, '0'));
    return Number.isSafeInteger(cents) && cents > 0 ? cents : null;
  };

  const submit = async () => {
    const cents = parseAmountToCents(amount);
    if (!description.trim()) {
      Alert.alert('What was it for?', 'Give the expense a short description.');
      return;
    }
    if (cents === null) {
      Alert.alert('Check the amount', 'Enter an amount like 12.50.');
      return;
    }

    setSaving(true);
    try {
      await addTripExpense({
        groupId,
        description,
        amountCents: cents,
        debtorIds: members.map((member) => member.id),
      });
      track(EVENTS.expenseAdded, { split_between: members.length }, userId);
      setDescription('');
      setAmount('');
      setAdding(false);
      await load();
    } catch (error) {
      Alert.alert(
        'Could not add the expense',
        error instanceof Error ? error.message : 'Please try again.',
      );
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return (
      <View className="flex-1 items-center justify-center">
        <ActivityIndicator color={colors.brand} />
      </View>
    );
  }

  return (
    <View className="flex-1">
      <ScrollView contentContainerStyle={{ padding: 20, paddingBottom: 32 }}>
        <Text className="mb-3 text-xs font-bold uppercase tracking-wider text-ink-400">
          Who owes what
        </Text>

        {balances.length === 0 ? (
          <Text className="text-sm text-ink-500">No costs recorded yet.</Text>
        ) : (
          balances.map((balance) => {
            const settled = balance.net_cents === 0;
            const owed = balance.net_cents > 0;

            return (
              <View
                key={balance.profile_id}
                className="mb-2 flex-row items-center rounded-2xl border border-ink-100 px-4 py-3"
              >
                <Avatar uri={balance.avatar_url} name={balance.full_name} size={36} />
                <View className="ml-3 flex-1">
                  <Text className="text-sm font-semibold text-ink-900">
                    {balance.profile_id === userId ? 'You' : (balance.full_name ?? 'Traveller')}
                  </Text>
                  <Text className="text-xs text-ink-400">
                    paid {formatMoney(balance.paid_cents)} · owes{' '}
                    {formatMoney(balance.owed_cents)}
                  </Text>
                </View>
                <Text
                  className={`text-sm font-bold ${
                    settled ? 'text-ink-400' : owed ? 'text-brand-600' : 'text-pass'
                  }`}
                >
                  {settled
                    ? 'settled'
                    : owed
                      ? `+${formatMoney(balance.net_cents)}`
                      : formatMoney(balance.net_cents)}
                </Text>
              </View>
            );
          })
        )}

        {expenses.length > 0 ? (
          <>
            <Text className="mb-3 mt-6 text-xs font-bold uppercase tracking-wider text-ink-400">
              Expenses
            </Text>
            {expenses.map((expense) => (
              <View
                key={expense.id}
                className="mb-2 flex-row items-center border-b border-ink-100 pb-2"
              >
                <View className="flex-1">
                  <Text className="text-sm text-ink-900">{expense.description}</Text>
                  <Text className="text-xs text-ink-400">
                    {expense.payer_id === userId ? 'You' : nameFor(expense.payer_id)} paid
                  </Text>
                </View>
                <Text className="text-sm font-semibold text-ink-900">
                  {formatMoney(expense.amount_cents, expense.currency)}
                </Text>
              </View>
            ))}
          </>
        ) : null}
      </ScrollView>

      <View className="border-t border-ink-100 px-5 pb-2 pt-3">
        <Button label="Add an expense" onPress={() => setAdding(true)} icon="add" />
      </View>

      <Modal
        visible={adding}
        transparent
        animationType="slide"
        onRequestClose={() => setAdding(false)}
      >
        <View className="flex-1 justify-end bg-ink-900/60">
          <View className="rounded-t-3xl bg-white px-6 pb-8 pt-5">
            <View className="mb-4 flex-row items-center justify-between">
              <Text className="text-xl font-bold text-ink-900">Add an expense</Text>
              <Pressable
                accessibilityRole="button"
                accessibilityLabel="Close"
                onPress={() => setAdding(false)}
              >
                <Ionicons name="close" size={24} color={colors.muted} />
              </Pressable>
            </View>

            <Text className="mb-2 text-sm font-semibold text-ink-900">What was it for?</Text>
            <TextInput
              value={description}
              onChangeText={setDescription}
              placeholder="Ferry tickets"
              placeholderTextColor={colors.mutedLight}
              maxLength={120}
              className="mb-4 rounded-2xl border border-ink-200 px-4 py-3.5 text-base text-ink-900"
            />

            <Text className="mb-2 text-sm font-semibold text-ink-900">How much?</Text>
            <TextInput
              value={amount}
              onChangeText={setAmount}
              placeholder="48.00"
              placeholderTextColor={colors.mutedLight}
              keyboardType="decimal-pad"
              className="rounded-2xl border border-ink-200 px-4 py-3.5 text-base text-ink-900"
            />

            <Text className="mt-2 text-xs text-ink-400">
              Split evenly between all {members.length} travellers on this trip.
            </Text>

            <View className="mt-5">
              <Button label="Save expense" onPress={() => void submit()} loading={saving} />
            </View>
          </View>
        </View>
      </Modal>
    </View>
  );
}
