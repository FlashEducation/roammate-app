import React from 'react';
import { Text, TextInput, View } from 'react-native';

import { colors } from '@/constants/theme';

/**
 * A date entered as digits, formatted as it is typed.
 *
 * The trip dates used to be a free text box validated against YYYY-MM-DD,
 * which meant anyone typing "March 2027" — the obvious thing to type — got an
 * error instead of a trip. This accepts only digits, inserts the dashes
 * itself, and cannot be made to hold a malformed string. It is deliberately
 * not a calendar: this is the flow that creates every trip in the deck, and a
 * numeric keypad is faster than scrolling a year ahead in a picker.
 */
export function DateField({
  label,
  value,
  onChange,
  hint,
}: {
  label: string;
  /** ISO YYYY-MM-DD, or '' while incomplete. */
  value: string;
  onChange: (next: string) => void;
  hint?: string;
}) {
  const format = (raw: string): string => {
    const digits = raw.replace(/\D/g, '').slice(0, 8);
    const year = digits.slice(0, 4);
    const month = digits.slice(4, 6);
    const day = digits.slice(6, 8);

    return [year, month, day].filter(Boolean).join('-');
  };

  // Complete but impossible dates (2027-02-31) are worth catching here rather
  // than at save time, while the field still has focus.
  const complete = /^\d{4}-\d{2}-\d{2}$/.test(value);
  const real =
    complete &&
    (() => {
      const [y, m, d] = value.split('-').map(Number);
      const probe = new Date(Date.UTC(y as number, (m as number) - 1, d as number));
      return (
        probe.getUTCFullYear() === y &&
        probe.getUTCMonth() === (m as number) - 1 &&
        probe.getUTCDate() === d
      );
    })();

  return (
    <View>
      <Text className="mb-2 text-sm font-semibold text-ink-900">{label}</Text>
      <TextInput
        value={value}
        onChangeText={(raw) => onChange(format(raw))}
        placeholder="2027-03-05"
        placeholderTextColor={colors.mutedLight}
        keyboardType="number-pad"
        maxLength={10}
        accessibilityLabel={`${label}, year month day`}
        className={`rounded-2xl border px-4 py-3.5 text-base text-ink-900 ${
          complete && !real ? 'border-pass' : 'border-ink-200'
        }`}
      />
      {complete && !real ? (
        <Text className="mt-1 text-xs text-pass">That day does not exist.</Text>
      ) : hint ? (
        <Text className="mt-1 text-xs text-ink-400">{hint}</Text>
      ) : null}
    </View>
  );
}
