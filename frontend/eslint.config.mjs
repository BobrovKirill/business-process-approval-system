import angular from 'angular-eslint'
import { defineConfig } from 'eslint/config'
import shared from '../eslint.config.mjs'

export default defineConfig(
  {
    files: ['**/*.{js,mjs,cjs,ts,mts,cts}'],
    extends: [await shared],
  },
  {
    files: ['**/*.ts'],
    extends: [angular.configs.tsRecommended],
    processor: angular.processInlineTemplates,
  },
  {
    files: ['**/*.html'],
    extends: [angular.configs.templateRecommended, angular.configs.templateAccessibility],
  },
)
