import { Ionicons } from '@expo/vector-icons';
import React, { useMemo, useState } from 'react';
import { FlatList, Modal, Pressable, Text, TextInput, View } from 'react-native';

import { COUNTRIES, type Country } from '@/constants/countries';
import { colors } from '@/constants/theme';
import { digitsOnly } from '@/utils/phone';

interface CountryCodePickerProps {
  visible: boolean;
  selected: Country;
  onSelect: (country: Country) => void;
  onClose: () => void;
}

/**
 * Country list for the verification screen. The list is not exhaustive, so the
 * search box doubles as an escape hatch: typing digits offers that dialling
 * code directly rather than dead-ending someone whose country is missing.
 */
export function CountryCodePicker({
  visible,
  selected,
  onSelect,
  onClose,
}: CountryCodePickerProps) {
  const [query, setQuery] = useState('');

  const results = useMemo(() => {
    const term = query.trim().toLowerCase();
    if (!term) return COUNTRIES;
    const bare = digitsOnly(term);
    return COUNTRIES.filter(
      (country) =>
        country.name.toLowerCase().includes(term) ||
        country.code.toLowerCase() === term ||
        (bare.length > 0 && country.dial.includes(bare)),
    );
  }, [query]);

  const typedDial = digitsOnly(query);
  const offerCustom = typedDial.length > 0 && results.length === 0;

  const choose = (country: Country) => {
    setQuery('');
    onSelect(country);
  };

  return (
    <Modal visible={visible} animationType="slide" onRequestClose={onClose}>
      <View className="flex-1 bg-white pt-14">
        <View className="flex-row items-center border-b border-ink-100 px-5 pb-3">
          <Text className="flex-1 text-xl font-bold text-ink-900">Country</Text>
          <Pressable accessibilityRole="button" accessibilityLabel="Close" onPress={onClose}>
            <Ionicons name="close" size={24} color={colors.muted} />
          </Pressable>
        </View>

        <View className="px-5 py-3">
          <TextInput
            value={query}
            onChangeText={setQuery}
            placeholder="Search by country or code"
            placeholderTextColor={colors.mutedLight}
            autoCorrect={false}
            className="rounded-2xl border border-ink-200 px-4 py-3 text-base text-ink-900"
          />
        </View>

        {offerCustom ? (
          <Pressable
            accessibilityRole="button"
            onPress={() =>
              choose({
                code: 'XX',
                name: `Country code +${typedDial}`,
                dial: `+${typedDial}`,
                flag: '',
              })
            }
            className="mx-5 mb-2 flex-row items-center rounded-2xl border border-brand-300 bg-brand-50 px-4 py-4"
          >
            <Ionicons name="globe-outline" size={20} color={colors.brand} />
            <Text className="ml-3 flex-1 text-base text-ink-900">
              Use country code +{typedDial}
            </Text>
            <Ionicons name="arrow-forward" size={18} color={colors.brand} />
          </Pressable>
        ) : null}

        <FlatList
          data={results}
          keyExtractor={(item) => `${item.code}-${item.dial}`}
          keyboardShouldPersistTaps="handled"
          renderItem={({ item }) => {
            const active = item.code === selected.code && item.dial === selected.dial;
            return (
              <Pressable
                accessibilityRole="button"
                accessibilityState={{ selected: active }}
                onPress={() => choose(item)}
                className="flex-row items-center border-b border-ink-100 px-5 py-3.5"
              >
                <Text className="text-xl">{item.flag}</Text>
                <Text className="ml-3 flex-1 text-base text-ink-900">{item.name}</Text>
                <Text className="text-base text-ink-500">{item.dial}</Text>
                {active ? (
                  <Ionicons
                    name="checkmark"
                    size={18}
                    color={colors.brand}
                    style={{ marginLeft: 8 }}
                  />
                ) : null}
              </Pressable>
            );
          }}
        />
      </View>
    </Modal>
  );
}
