import React from 'react';
import { Text, View } from 'react-native';

import type { MessageRow } from '@/types/database';
import { formatClockTime } from '@/utils/format';

export function MessageBubble({ message, mine }: { message: MessageRow; mine: boolean }) {
  const retracted = Boolean(message.deleted_at);

  return (
    <View
      className={`mb-3 max-w-[78%] ${mine ? 'self-end items-end' : 'self-start items-start'}`}
    >
      <View
        className={`rounded-2xl px-4 py-3 ${
          retracted
            ? mine
              ? 'rounded-br-md bg-brand-500/50'
              : 'rounded-bl-md bg-ink-100'
            : mine
              ? 'rounded-br-md bg-brand-500'
              : 'rounded-bl-md bg-ink-100'
        }`}
      >
        {retracted ? (
          <Text
            className={`text-[15px] italic leading-5 ${mine ? 'text-white/70' : 'text-ink-400'}`}
          >
            Message taken back
          </Text>
        ) : (
          <Text className={`text-[15px] leading-5 ${mine ? 'text-white' : 'text-ink-900'}`}>
            {message.content}
          </Text>
        )}
      </View>

      {/* Just the time. There were double ticks here, which read as "delivered
          and read" — nothing tracks either, so it was a promise the app could
          not keep. */}
      <View className="mt-1 flex-row items-center px-1">
        <Text className="text-[11px] text-ink-400">{formatClockTime(message.created_at)}</Text>
      </View>
    </View>
  );
}
