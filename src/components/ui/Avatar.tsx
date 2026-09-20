import React from 'react';
import { Image, Text, View } from 'react-native';

import { initialsFor } from '@/utils/format';

interface AvatarProps {
  uri: string | null;
  name?: string | null;
  size?: number;
  ring?: boolean;
  className?: string;
}

export function Avatar({ uri, name, size = 44, ring = false, className = '' }: AvatarProps) {
  const dimensions = { width: size, height: size, borderRadius: size / 2 };

  if (uri) {
    return (
      <Image
        accessibilityIgnoresInvertColors
        source={{ uri }}
        style={dimensions}
        className={`${ring ? 'border-2 border-white' : ''} ${className}`}
      />
    );
  }

  return (
    <View
      style={dimensions}
      className={`items-center justify-center bg-brand-100 ${ring ? 'border-2 border-white' : ''} ${className}`}
    >
      <Text style={{ fontSize: size * 0.36 }} className="font-semibold text-brand-700">
        {initialsFor(name ?? null)}
      </Text>
    </View>
  );
}

/** Overlapping avatar row used on group trip cards. */
export function AvatarStack({
  uris,
  extraCount = 0,
  size = 34,
}: {
  uris: string[];
  extraCount?: number;
  size?: number;
}) {
  return (
    <View className="flex-row items-center">
      {uris.map((uri, index) => (
        <View key={`${uri}-${index}`} style={{ marginLeft: index === 0 ? 0 : -size * 0.32 }}>
          <Avatar uri={uri} size={size} ring />
        </View>
      ))}
      {extraCount > 0 ? (
        <View
          style={{
            width: size,
            height: size,
            borderRadius: size / 2,
            marginLeft: uris.length ? -size * 0.32 : 0,
          }}
          className="items-center justify-center border-2 border-white bg-ink-900/70"
        >
          <Text className="text-xs font-semibold text-white">+{extraCount}</Text>
        </View>
      ) : null}
    </View>
  );
}
