import React from 'react';
import { Text, View } from 'react-native';

/**
 * The browser's own date picker. Every phone and computer has one people
 * already know, and it hands back ISO YYYY-MM-DD, or '' while incomplete,
 * which is exactly what the iPhone version of this field does.
 */
export function DateField({
  label,
  value,
  onChange,
  hint,
}: {
  label: string;
  value: string;
  onChange: (next: string) => void;
  hint?: string;
}) {
  return (
    <View>
      <Text className="mb-2 text-sm font-semibold text-ink-900">{label}</Text>
      {React.createElement('input', {
        type: 'date',
        value,
        max: '2099-12-31',
        'aria-label': label,
        onChange: (event: { target: { value: string } }) => onChange(event.target.value),
        style: {
          boxSizing: 'border-box',
          width: '100%',
          minWidth: 0,
          height: 52,
          padding: '0 16px',
          border: '1px solid #CBD5E1',
          borderRadius: 16,
          background: '#fff',
          color: '#0B1220',
          font: '16px system-ui, -apple-system, sans-serif',
          appearance: 'none',
          WebkitAppearance: 'none',
        },
      })}
      {hint ? <Text className="mt-1 text-xs text-ink-400">{hint}</Text> : null}
    </View>
  );
}
