import { Ionicons } from '@expo/vector-icons';
import React, { useState } from 'react';
import { Alert, Modal, Pressable, ScrollView, Text, TextInput, View } from 'react-native';

import { Button } from '@/components/ui/Button';
import { colors } from '@/constants/theme';
import { REPORT_REASONS } from '@/services/moderation';
import type { ReportReason } from '@/types/database';

interface ReportModalProps {
  visible: boolean;
  /** Name shown in the sheet's copy. */
  subjectName: string;
  /** Set when the report is about one message; shown so it is unambiguous. */
  quotedMessage?: string | null;
  onClose: () => void;
  onSubmit: (reason: ReportReason, details: string, alsoBlock: boolean) => Promise<void>;
}

/**
 * Reporting sheet required by App Store Guideline 1.2 for user-generated
 * content. Blocking is offered in the same flow and defaults to on.
 */
export function ReportModal({
  visible,
  subjectName,
  quotedMessage,
  onClose,
  onSubmit,
}: ReportModalProps) {
  const [reason, setReason] = useState<ReportReason | null>(null);
  const [details, setDetails] = useState('');
  const [alsoBlock, setAlsoBlock] = useState(true);
  const [submitting, setSubmitting] = useState(false);

  const close = () => {
    setReason(null);
    setDetails('');
    setAlsoBlock(true);
    onClose();
  };

  const submit = async () => {
    if (!reason) {
      Alert.alert('Pick a reason', 'Let us know what went wrong so we can review it.');
      return;
    }

    setSubmitting(true);
    try {
      await onSubmit(reason, details, alsoBlock);
      close();
      Alert.alert('Report received', 'Thanks — our team reviews every report within 24 hours.');
    } catch (error) {
      Alert.alert(
        'Could not send the report',
        error instanceof Error ? error.message : 'Please try again.',
      );
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <Modal visible={visible} transparent animationType="slide" onRequestClose={close}>
      <View className="flex-1 justify-end bg-ink-900/60">
        <View className="max-h-[88%] rounded-t-3xl bg-white px-6 pb-8 pt-5">
          <View className="mb-4 flex-row items-center justify-between">
            <Text className="text-xl font-bold text-ink-900">Report {subjectName}</Text>
            <Pressable accessibilityRole="button" accessibilityLabel="Close" onPress={close}>
              <Ionicons name="close" size={24} color={colors.muted} />
            </Pressable>
          </View>

          <ScrollView keyboardShouldPersistTaps="handled">
            <Text className="mb-3 text-sm text-ink-500">
              Reports are confidential. We review every one and take action on anything that
              breaks our community rules.
            </Text>

            {quotedMessage ? (
              <View className="mb-4 rounded-2xl border-l-2 border-ink-200 bg-ink-100 px-4 py-3">
                <Text className="text-[11px] font-bold uppercase tracking-wider text-ink-400">
                  Reporting this message
                </Text>
                <Text className="mt-1 text-sm text-ink-700" numberOfLines={4}>
                  {quotedMessage}
                </Text>
              </View>
            ) : null}

            {REPORT_REASONS.map((option) => {
              const selected = reason === option.value;
              return (
                <Pressable
                  key={option.value}
                  accessibilityRole="radio"
                  accessibilityState={{ selected }}
                  onPress={() => setReason(option.value)}
                  className={`mb-2 flex-row items-center rounded-2xl border px-4 py-3.5 ${
                    selected ? 'border-brand-400 bg-brand-50' : 'border-ink-200 bg-white'
                  }`}
                >
                  <Ionicons
                    name={selected ? 'radio-button-on' : 'radio-button-off'}
                    size={20}
                    color={selected ? colors.brand : colors.mutedLight}
                  />
                  <Text className="ml-3 text-base text-ink-900">{option.label}</Text>
                </Pressable>
              );
            })}

            <Text className="mb-2 mt-4 text-sm font-semibold text-ink-900">
              Anything else? (optional)
            </Text>
            <TextInput
              value={details}
              onChangeText={setDetails}
              multiline
              maxLength={1000}
              placeholder="Add any detail that would help our review."
              placeholderTextColor={colors.mutedLight}
              className="min-h-[90px] rounded-2xl border border-ink-200 px-4 py-3 text-base text-ink-900"
              textAlignVertical="top"
            />

            <Pressable
              accessibilityRole="checkbox"
              accessibilityState={{ checked: alsoBlock }}
              onPress={() => setAlsoBlock((value) => !value)}
              className="mt-4 flex-row items-center"
            >
              <Ionicons
                name={alsoBlock ? 'checkbox' : 'square-outline'}
                size={22}
                color={alsoBlock ? colors.brand : colors.mutedLight}
              />
              <Text className="ml-3 flex-1 text-sm text-ink-700">
                Also block {subjectName} so you stop getting each other's messages
              </Text>
            </Pressable>

            <View className="mt-6">
              <Button label="Submit report" onPress={submit} loading={submitting} />
              <View className="h-2" />
              <Button label="Cancel" onPress={close} variant="ghost" />
            </View>
          </ScrollView>
        </View>
      </View>
    </Modal>
  );
}
