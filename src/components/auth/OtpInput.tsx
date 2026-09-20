import React, { useEffect, useRef } from 'react';
import { Pressable, Text, TextInput, View } from 'react-native';

import { colors } from '@/constants/theme';

interface OtpInputProps {
  value: string;
  onChange: (value: string) => void;
  length?: number;
  autoFocus?: boolean;
  editable?: boolean;
  /** Fired when the last box is filled, so the screen can submit on its own. */
  onComplete?: (value: string) => void;
}

/**
 * The familiar row of boxes.
 *
 * One real (invisible) TextInput owns the value and the keyboard; the boxes are
 * a rendering of it. That keeps iOS/Android SMS autofill working, which a row
 * of separate one-character inputs breaks.
 */
export function OtpInput({
  value,
  onChange,
  length = 6,
  autoFocus = true,
  editable = true,
  onComplete,
}: OtpInputProps) {
  const inputRef = useRef<TextInput>(null);
  const completedFor = useRef<string | null>(null);

  useEffect(() => {
    if (value.length === length && completedFor.current !== value) {
      completedFor.current = value;
      onComplete?.(value);
    }
    if (value.length < length) completedFor.current = null;
  }, [value, length, onComplete]);

  const digits = value.split('');
  const focusedIndex = Math.min(value.length, length - 1);

  return (
    <Pressable
      accessibilityRole="none"
      onPress={() => inputRef.current?.focus()}
      className="flex-row justify-between"
    >
      {Array.from({ length }).map((_, index) => {
        const filled = index < digits.length;
        const focused = editable && index === focusedIndex;

        return (
          <View
            // eslint-disable-next-line react/no-array-index-key
            key={index}
            className={`h-16 w-[14%] items-center justify-center rounded-2xl border ${
              focused
                ? 'border-brand-400 bg-brand-50'
                : filled
                  ? 'border-ink-200 bg-white'
                  : 'border-ink-200 bg-ink-100'
            }`}
          >
            <Text className="text-2xl font-bold text-ink-900">{digits[index] ?? ''}</Text>
          </View>
        );
      })}

      <TextInput
        ref={inputRef}
        value={value}
        onChangeText={(next) => onChange(next.replace(/\D/g, '').slice(0, length))}
        keyboardType="number-pad"
        textContentType="oneTimeCode"
        autoComplete="sms-otp"
        autoFocus={autoFocus}
        editable={editable}
        maxLength={length}
        caretHidden
        accessibilityLabel="Verification code"
        selectionColor={colors.brand}
        // Off-screen rather than display:none — a hidden input cannot hold focus.
        style={{ position: 'absolute', opacity: 0, height: 1, width: 1 }}
      />
    </Pressable>
  );
}
