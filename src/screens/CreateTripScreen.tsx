import { Ionicons } from '@expo/vector-icons';
import { useNavigation } from '@react-navigation/native';
import type { NativeStackNavigationProp } from '@react-navigation/native-stack';
import React, { useState } from 'react';
import {
  Alert,
  KeyboardAvoidingView,
  Platform,
  Pressable,
  ScrollView,
  Text,
  TextInput,
  View,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { Button } from '@/components/ui/Button';
import { DateField } from '@/components/ui/DateField';
import { colors } from '@/constants/theme';
import type { RootStackParamList } from '@/navigation/types';
import { createTrip, inviteToTripByEmail } from '@/services/trips';

/** How many yeses a join request needs. 50 stands for "everyone". */
const APPROVAL_CHOICES = [
  { value: 1, label: '1' },
  { value: 2, label: '2' },
  { value: 3, label: '3' },
  { value: 50, label: 'Everyone' },
];

const COMPLETE_DATE = /^\d{4}-\d{2}-\d{2}$/;
const LOOKS_LIKE_EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

/**
 * Starting a trip.
 *
 * A trip belongs to the traveler who runs it rather than being an account of
 * its own, so this creates something alongside your profile instead of turning
 * you into one — and you can run more than one.
 *
 * The bar is asked for here rather than buried in settings, because it is the
 * rule the crew lives under and it is easiest to think about while you are
 * deciding what the trip is.
 */
export function CreateTripScreen() {
  const navigation = useNavigation<NativeStackNavigationProp<RootStackParamList>>();

  const [title, setTitle] = useState('');
  const [destinations, setDestinations] = useState('');
  const [capacity, setCapacity] = useState('');
  const [startDate, setStartDate] = useState('');
  const [endDate, setEndDate] = useState('');
  const [approvals, setApprovals] = useState(1);
  const [busy, setBusy] = useState(false);
  const [squad, setSquad] = useState<string[]>([]);
  const [squadEmail, setSquadEmail] = useState('');

  const canCreate = title.trim().length > 0 && !busy;

  /**
   * Everyone the organizer means to bring, including an address they typed
   * but did not press Add on — losing it to a missed tap would be silent and
   * the invitation would simply never arrive.
   */
  const squadToInvite = (): string[] => {
    const typed = squadEmail.trim().toLowerCase();
    const all = typed && LOOKS_LIKE_EMAIL.test(typed) ? [...squad, typed] : squad;
    return [...new Set(all)];
  };

  const addToSquad = () => {
    const candidate = squadEmail.trim().toLowerCase();
    if (!LOOKS_LIKE_EMAIL.test(candidate)) return;
    setSquad((current) => (current.includes(candidate) ? current : [...current, candidate]));
    setSquadEmail('');
  };

  const submit = async () => {
    if (!canCreate) return;
    setBusy(true);
    try {
      const parsedCapacity = Number.parseInt(capacity, 10);
      const groupId = await createTrip({
        title: title.trim(),
        destinations: destinations
          .split(',')
          .map((d) => d.trim())
          .filter(Boolean),
        capacity: Number.isFinite(parsedCapacity) ? parsedCapacity : null,
        startDate: COMPLETE_DATE.test(startDate) ? startDate : null,
        endDate: COMPLETE_DATE.test(endDate) ? endDate : null,
        approvalsRequired: approvals,
      });

      // The invitations go out after the trip exists, and a failure among
      // them must not undo it: the trip is the thing that was asked for, and
      // an address that bounced can be retried from the trip itself.
      const failed: string[] = [];
      for (const email of squadToInvite()) {
        try {
          await inviteToTripByEmail(groupId, email);
        } catch {
          failed.push(email);
        }
      }

      if (failed.length > 0) {
        Alert.alert(
          failed.length === 1 ? 'One invitation did not send' : 'Some invitations did not send',
          `${failed.join(', ')}\n\nThe trip is made. Invite them again from the trip.`,
        );
      }

      // Straight into the trip: there is nothing to do on this screen again,
      // and the first thing anybody wants is to look at what they made.
      navigation.replace('Trip', { groupId, title: title.trim() });
    } catch (error) {
      Alert.alert(
        'Could not start the trip',
        error instanceof Error ? error.message : 'Please try again.',
      );
    } finally {
      setBusy(false);
    }
  };

  return (
    <SafeAreaView className="flex-1 bg-white" edges={['top', 'bottom']}>
      <KeyboardAvoidingView
        className="flex-1"
        behavior={Platform.OS === 'ios' ? 'padding' : undefined}
      >
        <View className="flex-row items-center px-3 pb-1 pt-2">
          <Pressable
            accessibilityRole="button"
            accessibilityLabel="Back"
            onPress={() => navigation.goBack()}
            hitSlop={8}
            className="flex-row items-center py-1 pr-3"
          >
            <Ionicons name="chevron-back" size={26} color={colors.brand} />
            <Text className="text-base font-semibold text-brand-700">Back</Text>
          </Pressable>
        </View>

        <ScrollView
          className="flex-1 px-6"
          contentContainerStyle={{ paddingTop: 12, paddingBottom: 48 }}
          keyboardShouldPersistTaps="handled"
        >
          <View className="h-14 w-14 items-center justify-center rounded-2xl bg-brand-50">
            <Ionicons name="map-outline" size={26} color={colors.brand} />
          </View>

          <Text className="mt-5 text-3xl font-extrabold text-ink-900">Start a trip</Text>
          <Text className="mt-2 text-base leading-6 text-ink-500">
            Travelers will see this in the deck and ask to join. You keep your own profile —
            a trip belongs to you, it is not an account.
          </Text>

          <Text className="mb-2 mt-8 text-sm font-semibold text-ink-900">Trip name</Text>
          <TextInput
            value={title}
            onChangeText={setTitle}
            placeholder="Lisbon in March"
            placeholderTextColor={colors.mutedLight}
            maxLength={80}
            className="rounded-2xl border border-ink-200 px-4 py-3.5 text-base text-ink-900"
          />

          <Text className="mb-2 mt-5 text-sm font-semibold text-ink-900">Where</Text>
          <TextInput
            value={destinations}
            onChangeText={setDestinations}
            placeholder="Portugal, Spain"
            placeholderTextColor={colors.mutedLight}
            className="rounded-2xl border border-ink-200 px-4 py-3.5 text-base text-ink-900"
          />
          <Text className="mt-1.5 text-xs text-ink-400">Separate places with a comma.</Text>

          <Text className="mb-2 mt-5 text-sm font-semibold text-ink-900">
            How many people, including you
          </Text>
          <TextInput
            value={capacity}
            onChangeText={(v) => setCapacity(v.replace(/[^0-9]/g, ''))}
            placeholder="6"
            placeholderTextColor={colors.mutedLight}
            keyboardType="number-pad"
            maxLength={2}
            className="rounded-2xl border border-ink-200 px-4 py-3.5 text-base text-ink-900"
          />

          <View className="mt-5">
            <DateField label="Start date" value={startDate} onChange={setStartDate} />
          </View>
          <View className="mt-4">
            <DateField label="End date" value={endDate} onChange={setEndDate} />
          </View>

          <Text className="mb-2 mt-7 text-sm font-semibold text-ink-900">
            How many of the crew must say yes
          </Text>
          <View className="flex-row">
            {APPROVAL_CHOICES.map((choice) => {
              const active = approvals === choice.value;
              return (
                <Pressable
                  key={choice.value}
                  accessibilityRole="button"
                  accessibilityState={{ selected: active }}
                  onPress={() => setApprovals(choice.value)}
                  className={`mr-2 flex-1 items-center rounded-xl border py-3 ${
                    active ? 'border-brand-500 bg-brand-50' : 'border-ink-200'
                  }`}
                >
                  <Text
                    className={`text-[15px] font-semibold ${
                      active ? 'text-brand-700' : 'text-ink-500'
                    }`}
                  >
                    {choice.label}
                  </Text>
                </Pressable>
              );
            })}
          </View>
          <Text className="mt-2 text-xs leading-4 text-ink-500">
            {approvals >= 50
              ? 'Everyone aboard has to agree before a traveler joins.'
              : `${approvals === 1 ? 'One yes' : `${approvals} yeses`} from the crew is enough. You can settle any match on your own, and appoint Navigators who can too.`}
          </Text>
          {/* Bringing a group that already exists.
              The in-app invitation needs a prior match, which friends who
              decided to travel together have no reason to have — so for the
              commonest way a trip starts, email is the only road, and asking
              here means the trip is born with its crew instead of acquiring
              one. */}
          <Text className="mb-2 mt-8 text-sm font-semibold text-ink-900">
            Bring your squad (optional)
          </Text>
          <Text className="mb-3 text-xs leading-4 text-ink-500">
            Already travelling with people? Invite them by email and they join straight
            away — no vote, because you asked for them by name.
          </Text>

          <View className="flex-row items-center">
            <TextInput
              value={squadEmail}
              onChangeText={setSquadEmail}
              onSubmitEditing={addToSquad}
              placeholder="friend@email.com"
              placeholderTextColor={colors.mutedLight}
              autoCapitalize="none"
              autoCorrect={false}
              keyboardType="email-address"
              returnKeyType="done"
              className="flex-1 rounded-2xl border border-ink-200 px-4 py-3.5 text-base text-ink-900"
            />
            <Pressable
              accessibilityRole="button"
              accessibilityLabel="Add to the squad"
              onPress={addToSquad}
              disabled={!LOOKS_LIKE_EMAIL.test(squadEmail.trim().toLowerCase())}
              className={`ml-2 h-12 w-12 items-center justify-center rounded-2xl ${
                LOOKS_LIKE_EMAIL.test(squadEmail.trim().toLowerCase())
                  ? 'bg-brand-400'
                  : 'bg-ink-100'
              }`}
            >
              <Ionicons name="add" size={24} color={colors.ink} />
            </Pressable>
          </View>

          {squad.length > 0 ? (
            <View className="mt-3 flex-row flex-wrap">
              {squad.map((email) => (
                <Pressable
                  key={email}
                  accessibilityRole="button"
                  accessibilityLabel={`Remove ${email}`}
                  onPress={() => setSquad((current) => current.filter((e) => e !== email))}
                  className="mb-2 mr-2 flex-row items-center rounded-full bg-brand-50 py-1.5 pl-3 pr-2"
                >
                  <Text className="text-xs font-semibold text-brand-700">{email}</Text>
                  <Ionicons
                    name="close"
                    size={14}
                    color={colors.brand}
                    style={{ marginLeft: 4 }}
                  />
                </Pressable>
              ))}
            </View>
          ) : null}
        </ScrollView>

        <View className="border-t border-ink-100 px-6 pb-2 pt-3">
          <Button label="Start trip" onPress={() => void submit()} loading={busy} disabled={!canCreate} />
        </View>
      </KeyboardAvoidingView>
    </SafeAreaView>
  );
}
