module.exports = {
  root: true,
  extends: ['expo'],
  ignorePatterns: ['node_modules/', 'supabase/functions/', 'dist/', '.expo/'],
  rules: {
    'import/order': [
      'warn',
      {
        groups: ['builtin', 'external', 'internal', 'parent', 'sibling'],
        'newlines-between': 'always',
        alphabetize: { order: 'asc', caseInsensitive: true },
      },
    ],
  },
};
