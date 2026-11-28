import { defineConfig } from 'eslint/config'
import shared from '../eslint.config.mjs'

export default defineConfig(
  await shared,
  {
    files: ['**/*.ts'],
    languageOptions: {
      parserOptions: {
        project: './tsconfig.json',
        tsconfigRootDir: import.meta.dirname,
      },
    },
    rules: {
      'ts/no-floating-promises': 'error',
    },
  },
  {
    files: ['src/main.ts', 'src/database/seed-main-tickets.ts'],
    rules: {
      'antfu/no-top-level-await': 'off',
    },
  },
)
