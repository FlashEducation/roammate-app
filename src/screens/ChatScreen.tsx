import { Ionicons } from '@expo/vector-icons';
import type { RouteProp } from '@react-navigation/native';
import { useNavigation, useRoute } from '@react-navigation/native';
import type { NativeStackNavigationProp } from '@react-navigation/native-stack';
import React, { useCallback, useMemo, useRef, useState } from 'react';
import {
  ActionSheetIOS,
  ActivityIndicator,
  Alert,
  FlatList,
  KeyboardAvoidingView,
  Platform,
  Pressable,
  Text,
  View,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { BlockModal } from '@/components/BlockModal';
import { ChatInput } from '@/components/chat/ChatInput';
import { JoinPollCard } from '@/components/chat/JoinPollCard';
import { MessageBubble } from '@/components/chat/MessageBubble';
import { ReportModal } from '@/components/ReportModal';
import { Avatar } from '@/components/ui/Avatar';
import { colors } from '@/constants/theme';
import { useAuth } from '@/context/AuthContext';
import { useChat } from '@/hooks/useChat';
import type { RootStackParamList } from '@/navigation/types';
import { EVENTS, track } from '@/services/analytics';
import { unmatch } from '@/services/matches';
import { retractMessage } from '@/services/messages';
import type { Thread } from '@/services/messages';
import { blockUser, reportAndBlock, reportUser } from '@/services/moderation';
import type { MessageRow, ReportReason } from '@/types/database';

type Navigation = NativeStackNavigationProp<RootStackParamList>;
type ChatRoute = RouteProp<RootStackParamList, 'Chat'>;

export function ChatScreen() {
  const navigation = useNavigation<Navigation>();
  const { params } = useRoute<ChatRoute>();
  const { userId } = useAuth();

  const thread = useMemo<Thread>(
    () => ({ kind: 'match', matchId: params.matchId }),
    [params.matchId],
  );
  const { messages, loading, sending, error, send, hasMore, loadingMore, loadOlder, retract } =
    useChat(thread, userId);
  const [reportVisible, setReportVisible] = useState(false);
  // Set when reporting one message rather than the person as a whole.
  const [reportedMessage, setReportedMessage] = useState<MessageRow | null>(null);
  const [blockVisible, setBlockVisible] = useState(false);
  const listRef = useRef<FlatList>(null);

  /**
   * Long-press a message: your own can be taken back, theirs can be reported.
   * Reporting without being able to retract is a lopsided arrangement in an
   * app where strangers talk.
   */
  const reportMessage = useCallback(
    (message: MessageRow) => {
      if (message.deleted_at) return;

      if (message.sender_id === userId) {
        Alert.alert('Take this message back?', 'It stays in the thread marked as withdrawn.', [
          { text: 'Cancel', style: 'cancel' },
          {
            text: 'Take back',
            style: 'destructive',
            onPress: () => {
              void (async () => {
                try {
                  await retractMessage(message.id);
                  retract(message.id);
                } catch (retractError) {
                  Alert.alert(
                    'Could not take it back',
                    retractError instanceof Error ? retractError.message : 'Please try again.',
                  );
                }
              })();
            },
          },
        ]);
        return;
      }

      Alert.alert('Report this message?', `"${message.content.slice(0, 120)}"`, [
        { text: 'Cancel', style: 'cancel' },
        {
          text: 'Report message',
          style: 'destructive',
          onPress: () => {
            setReportedMessage(message);
            setReportVisible(true);
          },
        },
      ]);
    },
    [userId, retract],
  );

  const leaveConversation = useCallback(() => {
    navigation.navigate('Main', { screen: 'Messages' });
  }, [navigation]);

  const handleBlock = useCallback(async () => {
    if (!userId) return;
    await blockUser(userId, params.partnerId);
    leaveConversation();
  }, [userId, params.partnerId, leaveConversation]);

  const handleReport = useCallback(
    async (reason: ReportReason, details: string, alsoBlock: boolean) => {
      if (!userId) return;

      const payload = {
        reporterId: userId,
        reportedId: params.partnerId,
        matchId: params.matchId,
        reason,
        details,
        messageId: reportedMessage?.id ?? null,
        // Copied onto the report: the sender can delete the original, and a
        // moderator needs to see what was actually said.
        reportedText: reportedMessage?.content ?? null,
      };

      if (alsoBlock) {
        await reportAndBlock(payload);
        track(
          EVENTS.reportFiled,
          { reason, about_message: Boolean(reportedMessage), blocked: true },
          userId,
        );
        track(EVENTS.blockCreated, { from: 'chat' }, userId);
        leaveConversation();
      } else {
        await reportUser(payload);
        track(
          EVENTS.reportFiled,
          { reason, about_message: Boolean(reportedMessage), blocked: false },
          userId,
        );
      }

      setReportedMessage(null);
    },
    [userId, params.partnerId, params.matchId, leaveConversation, reportedMessage],
  );

  const confirmUnmatch = useCallback(() => {
    Alert.alert(
      'Unmatch?',
      `This removes your match with ${params.partnerName} and deletes the chat.`,
      [
        { text: 'Cancel', style: 'cancel' },
        {
          text: 'Unmatch',
          style: 'destructive',
          onPress: () => {
            void (async () => {
              try {
                await unmatch(params.matchId);
                leaveConversation();
              } catch (unmatchError) {
                Alert.alert(
                  'Could not unmatch',
                  unmatchError instanceof Error ? unmatchError.message : 'Please try again.',
                );
              }
            })();
          },
        },
      ],
    );
  }, [params.matchId, params.partnerName, leaveConversation]);

  /** Safety menu — reporting and blocking must be reachable from the chat. */
  const openMenu = useCallback(() => {
    const options = ['Report', 'Block', 'Unmatch', 'Cancel'];

    const choose = (index: number) => {
      if (index === 0) setReportVisible(true);
      if (index === 1) setBlockVisible(true);
      if (index === 2) confirmUnmatch();
    };

    if (Platform.OS === 'ios') {
      ActionSheetIOS.showActionSheetWithOptions(
        { options, destructiveButtonIndex: 1, cancelButtonIndex: 3 },
        choose,
      );
      return;
    }

    Alert.alert(params.partnerName, 'Safety options', [
      { text: 'Report', onPress: () => choose(0) },
      { text: 'Block', style: 'destructive', onPress: () => choose(1) },
      { text: 'Unmatch', onPress: () => choose(2) },
      { text: 'Cancel', style: 'cancel' },
    ]);
  }, [params.partnerName, confirmUnmatch]);

  return (
    <SafeAreaView className="flex-1 bg-white" edges={['top', 'bottom']}>
      <View className="flex-row items-center border-b border-ink-100 px-4 pb-3 pt-1">
        <Pressable
          accessibilityRole="button"
          accessibilityLabel="Back"
          onPress={() => navigation.goBack()}
          className="pr-2"
        >
          <Ionicons name="chevron-back" size={26} color={colors.ink} />
        </Pressable>

        <Avatar uri={params.partnerAvatar} name={params.partnerName} size={42} />

        <View className="ml-3 flex-1">
          <Text className="text-base font-bold text-ink-900" numberOfLines={1}>
            {params.partnerName}
          </Text>
          <Text className="text-xs text-brand-600">Matched — say hello</Text>
        </View>

        <Pressable
          accessibilityRole="button"
          accessibilityLabel="Safety options"
          onPress={openMenu}
          className="h-10 w-10 items-center justify-center"
        >
          <Ionicons name="ellipsis-vertical" size={20} color={colors.ink} />
        </Pressable>
      </View>

      <KeyboardAvoidingView
        className="flex-1"
        behavior={Platform.OS === 'ios' ? 'padding' : undefined}
        keyboardVerticalOffset={Platform.OS === 'ios' ? 8 : 0}
      >
        {loading ? (
          <View className="flex-1 items-center justify-center">
            <ActivityIndicator color={colors.brand} />
          </View>
        ) : (
          <FlatList
            ref={listRef}
            data={messages}
            keyExtractor={(item) => item.id}
            contentContainerStyle={{ padding: 16, paddingBottom: 8 }}
            renderItem={({ item }) =>
              // A join poll is a row in the same thread, but nobody wrote it,
              // so it is neither reportable nor a bubble.
              item.invite_id ? (
                <JoinPollCard inviteId={item.invite_id} />
              ) : (
                <Pressable
                  onLongPress={() => reportMessage(item)}
                  delayLongPress={350}
                  accessibilityRole="text"
                  accessibilityHint={
                    item.sender_id === userId ? undefined : 'Long press to report this message'
                  }
                >
                  <MessageBubble message={item} mine={item.sender_id === userId} />
                </Pressable>
              )
            }
            onContentSizeChange={() => listRef.current?.scrollToEnd({ animated: true })}
            // Older messages live above, so reaching the top loads history.
            onStartReached={() => void loadOlder()}
            onStartReachedThreshold={0.3}
            ListHeaderComponent={
              hasMore ? (
                <View className="items-center py-3">
                  {loadingMore ? (
                    <ActivityIndicator color={colors.brand} />
                  ) : (
                    <Pressable accessibilityRole="button" onPress={() => void loadOlder()}>
                      <Text className="text-xs font-semibold text-brand-600">
                        Load earlier messages
                      </Text>
                    </Pressable>
                  )}
                </View>
              ) : null
            }
            ListEmptyComponent={
              <View className="mt-16 items-center px-10">
                <Ionicons name="chatbubbles-outline" size={40} color={colors.mutedLight} />
                <Text className="mt-3 text-center text-sm text-ink-500">
                  You matched with {params.partnerName}. Break the ice — ask about the plan, the
                  dates or the budget.
                </Text>
              </View>
            }
          />
        )}

        {error ? (
          <Text className="px-5 pb-1 text-center text-xs text-red-500">{error}</Text>
        ) : null}

        <ChatInput onSend={(content) => void send(content)} sending={sending} />
      </KeyboardAvoidingView>

      <ReportModal
        visible={reportVisible}
        subjectName={params.partnerName}
        quotedMessage={reportedMessage?.content ?? null}
        onClose={() => {
          setReportVisible(false);
          setReportedMessage(null);
        }}
        onSubmit={handleReport}
      />

      <BlockModal
        visible={blockVisible}
        subjectName={params.partnerName}
        onClose={() => setBlockVisible(false)}
        onConfirm={handleBlock}
      />
    </SafeAreaView>
  );
}
