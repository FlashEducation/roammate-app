import { Ionicons } from '@expo/vector-icons';
import React, { useState } from 'react';
import { Pressable, TextInput, View } from 'react-native';

import { colors } from '@/constants/theme';
import { isWeb } from '@/lib/webUrl';

export function ChatInput({
  onSend,
  sending = false,
}: {
  onSend: (content: string) => void;
  sending?: boolean;
}) {
  const [value, setValue] = useState('');
  const canSend = value.trim().length > 0 && !sending;

  const submit = () => {
    if (!canSend) return;
    onSend(value.trim());
    setValue('');
  };

  return (
    <View className="flex-row items-end border-t border-ink-200 bg-white px-4 pb-2 pt-3">
      <View className="mr-2 flex-1 flex-row items-center rounded-full bg-ink-100 px-4 py-2.5">
        <TextInput
          value={value}
          onChangeText={setValue}
          placeholder="Type a message..."
          placeholderTextColor={colors.mutedLight}
          multiline
          maxLength={2000}
          className="max-h-24 flex-1 text-base text-ink-900"
          onSubmitEditing={submit}
          onKeyPress={(event) => {
            // With a real keyboard Enter sends; Shift+Enter starts a new line.
            const key = event.nativeEvent as { key: string; shiftKey?: boolean };
            if (!isWeb || key.key !== 'Enter' || key.shiftKey) return;
            if (!window.matchMedia('(pointer: fine)').matches) return;
            event.preventDefault();
            submit();
          }}
        />
      </View>

      <Pressable
        accessibilityRole="button"
        accessibilityLabel="Send message"
        disabled={!canSend}
        onPress={submit}
        className={`h-11 w-11 items-center justify-center rounded-full ${
          canSend ? 'bg-brand-500' : 'bg-ink-200'
        }`}
      >
        <Ionicons name="send" size={18} color={canSend ? '#FFFFFF' : colors.mutedLight} />
      </Pressable>
    </View>
  );
}
