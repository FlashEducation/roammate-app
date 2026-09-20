/**
 * Design tokens shared by NativeWind classes and the handful of places that
 * need raw values (gradients, Reanimated interpolations, native props).
 */
export const colors = {
  brand: '#06B6D4',
  brandLight: '#22D3EE',
  brandLighter: '#67E8F9',
  brandSurface: '#ECFEFF',
  ink: '#0B1220',
  inkSoft: '#1F2937',
  muted: '#64748B',
  mutedLight: '#94A3B8',
  border: '#E2E8F0',
  surface: '#FFFFFF',
  surfaceAlt: '#F8FAFC',
  like: '#22D3EE',
  pass: '#FF4D6D',
  danger: '#DC2626',
  success: '#10B981',
} as const;

export const gradients = {
  brand: ['#22D3EE', '#06B6D4'] as const,
  night: ['#0B1220', '#12263F'] as const,
  card: ['transparent', 'rgba(11,18,32,0.85)'] as const,
};

export const SWIPE_THRESHOLD_RATIO = 0.28;
export const CARD_ASPECT_RATIO = 0.72;
