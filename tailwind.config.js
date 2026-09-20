/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ['./App.tsx', './src/**/*.{ts,tsx}'],
  presets: [require('nativewind/preset')],
  theme: {
    extend: {
      colors: {
        brand: {
          50: '#ECFEFF',
          100: '#CFFAFE',
          200: '#A5F3FC',
          300: '#67E8F9',
          400: '#22D3EE',
          500: '#06B6D4',
          600: '#0891B2',
          700: '#0E7490',
        },
        ink: {
          900: '#0B1220',
          800: '#111C30',
          700: '#1F2937',
          500: '#64748B',
          400: '#94A3B8',
          200: '#E2E8F0',
          100: '#F1F5F9',
        },
        pass: '#FF4D6D',
        like: '#22D3EE',
      },
      fontSize: {
        display: ['34px', { lineHeight: '38px' }],
      },
      borderRadius: {
        card: '28px',
      },
    },
  },
  plugins: [],
};
