import { Ionicons } from '@expo/vector-icons';
import React from 'react';
import { Text, View } from 'react-native';

import { colors } from '@/constants/theme';
import type { MessageRow } from '@/types/database';
import { formatClockTime } from '@/utils/format';

export function MessageBubble({ message, mine }: { message: MessageRow; mine: boolean }) {
  return (
    <View
      className={`mb-3 max-w-[78%] ${mine ? 'self-end items-end' : 'self-start items-start'}`}
    >
      <View
        className={`rounded-2xl px-4 py-3 ${
          mine ? 'rounded-br-md bg-brand-500' : 'rounded-bl-md bg-ink-100'
        }`}
      >
        <Text className={`text-[15px] leading-5 ${mine ? 'text-white' : 'text-ink-900'}`}>
          {message.content}
        </Text>
      </View>

      <View className="mt-1 flex-row items-center px-1">
        <Text className="text-[11px] text-ink-400">{formatClockTime(message.created_at)}</Text>
        {mine ? (
          <Ionicons
            name="checkmark-done"
            size={13}
            color={colors.mutedLight}
            style={{ marginLeft: 4 }}
          />
        ) : null}
      </View>
    </View>
  );
}
