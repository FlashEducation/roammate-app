import { Ionicons } from '@expo/vector-icons';
import React, { useState } from 'react';
import { Alert, Modal, Text, View } from 'react-native';

import { Button } from '@/components/ui/Button';
import { colors } from '@/constants/theme';

interface BlockModalProps {
  visible: boolean;
  subjectName: string;
  onClose: () => void;
  onConfirm: () => Promise<void>;
}

/** Confirmation for blocking, which also removes the match and its messages. */
export function BlockModal({ visible, subjectName, onClose, onConfirm }: BlockModalProps) {
  const [submitting, setSubmitting] = useState(false);

  const confirm = async () => {
    setSubmitting(true);
    try {
      await onConfirm();
      onClose();
    } catch (error) {
      Alert.alert(
        'Could not block',
        error instanceof Error ? error.message : 'Please try again.',
      );
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <Modal visible={visible} transparent animationType="fade" onRequestClose={onClose}>
      <View className="flex-1 items-center justify-center bg-ink-900/60 px-8">
        <View className="w-full rounded-3xl bg-white px-6 py-7">
          <View className="mb-4 h-14 w-14 items-center justify-center self-center rounded-full bg-red-50">
            <Ionicons name="hand-left" size={26} color={colors.danger} />
          </View>

          <Text className="text-center text-xl font-bold text-ink-900">
            Block {subjectName}?
          </Text>
          <Text className="mt-2 text-center text-sm leading-5 text-ink-500">
            You will not see each other in Discover again, your match will be removed and the
            conversation will be deleted. If one of you organizes a trip the other is on, that
            person is taken off it. On anyone else's trip you stop getting each other's messages.
            You can unblock from your profile settings.
          </Text>

          <View className="mt-6">
            <Button
              label={`Block ${subjectName}`}
              onPress={confirm}
              variant="danger"
              loading={submitting}
            />
            <View className="h-2" />
            <Button label="Cancel" onPress={onClose} variant="ghost" />
          </View>
        </View>
      </View>
    </Modal>
  );
}
