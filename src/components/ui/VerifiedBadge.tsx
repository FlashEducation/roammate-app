import { Ionicons } from '@expo/vector-icons';
import React from 'react';
import { Text, View } from 'react-native';

import { colors } from '@/constants/theme';
import { isRegistryCheckCurrent } from '@/services/verification';

/**
 * Shown wherever a traveler is presented to someone else.
 *
 * Verification is the one thing that separates a real traveler from a throwaway
 * account, and Roamsquad requires it of everybody — but until this badge existed
 * the deck gave no sign of it, so the work bought no trust.
 */
export function VerifiedBadge({
  verified,
  size = 'md',
  tone = 'light',
}: {
  verified: boolean;
  size?: 'sm' | 'md';
  tone?: 'light' | 'dark';
}) {
  if (!verified) return null;

  const small = size === 'sm';
  const onDark = tone === 'dark';

  return (
    <View
      accessibilityLabel="Phone verified"
      className={`flex-row items-center rounded-full ${
        onDark ? 'bg-white/20' : 'bg-brand-50'
      } ${small ? 'px-2 py-0.5' : 'px-2.5 py-1'}`}
    >
      <Ionicons
        name="shield-checkmark"
        size={small ? 11 : 13}
        color={onDark ? '#FFFFFF' : colors.brand}
      />
      <Text
        className={`ml-1 font-semibold ${small ? 'text-[10px]' : 'text-xs'} ${
          onDark ? 'text-white' : 'text-brand-700'
        }`}
      >
        Verified
      </Text>
    </View>
  );
}

function CheckBadge({
  icon,
  text,
  label,
  tone,
}: {
  icon: keyof typeof Ionicons.glyphMap;
  text: string;
  label: string;
  tone: 'light' | 'dark';
}) {
  const onDark = tone === 'dark';

  return (
    <View
      accessibilityLabel={label}
      className={`mr-1.5 mt-1.5 flex-row items-center rounded-full px-2 py-0.5 ${
        onDark ? 'bg-ink-900/70' : 'bg-brand-50'
      }`}
    >
      <Ionicons name={icon} size={11} color={onDark ? '#FFFFFF' : colors.brand} />
      <Text
        className={`ml-1 text-[10px] font-semibold ${onDark ? 'text-white' : 'text-brand-700'}`}
      >
        {text}
      </Text>
    </View>
  );
}

/**
 * The optional checks somebody has passed: an ID matched to their face, and a
 * US sex offender registry search that came back clear within the last year.
 *
 * The second is not called a "background check", because it looks at no other
 * kind of record. A missing badge is never explained to anybody but the
 * traveler: most people will not have asked for one, and that is all it should
 * suggest.
 */
export function CheckBadges({
  idVerifiedAt,
  registryCheckedAt,
  tone = 'light',
}: {
  idVerifiedAt: string | null | undefined;
  registryCheckedAt: string | null | undefined;
  tone?: 'light' | 'dark';
}) {
  const registry = isRegistryCheckCurrent(registryCheckedAt);
  if (!idVerifiedAt && !registry) return null;

  return (
    <View className="flex-row flex-wrap">
      {idVerifiedAt ? (
        <CheckBadge icon="id-card" text="ID verified" label="ID verified" tone={tone} />
      ) : null}
      {registry ? (
        <CheckBadge
          icon="document-text"
          text="Registry check"
          label="US sex offender registry check clear"
          tone={tone}
        />
      ) : null}
    </View>
  );
}
