import antfu from '@antfu/eslint-config'

const blocksAndFunctions = [
  'block-like',
  { selector: 'VariableDeclaration[declarations.0.init.type=/FunctionExpression$/]' },
  { selector: 'ExportNamedDeclaration[declaration.declarations.0.init.type=/FunctionExpression$/]' },
]

export default antfu(
  {
    angular: false,
    vue: false,
    jsx: false,
    typescript: true,
    stylistic: {
      indent: 2,
      quotes: 'single',
      semi: false,
      quoteProps: 'consistent-as-needed',
      jsx: false,
    },
    ignores: [
      '**/dist/**',
      '**/.angular/**',
      '**/coverage/**',
      '**/public/**',
      '**/.gitlab-ci.yml',
    ],
  },
  {
    files: ['**/*.{js,mjs,cjs,ts,mts,cts}'],
    rules: {
      'antfu/curly': 'off',
      'curly': ['error', 'all'],
      'style/brace-style': [
        'error',
        '1tbs',
        { allowSingleLine: true },
      ],
      'style/curly-newline': [
        'error',
        { minElements: 1, consistent: true },
      ],
      'style/padding-line-between-statements': [
        'error',
        { blankLine: 'always', prev: '*', next: 'return' },
        { blankLine: 'always', prev: blocksAndFunctions, next: '*' },
        { blankLine: 'always', prev: '*', next: blocksAndFunctions },
      ],
      'style/lines-between-class-members': [
        'error',
        {
          enforce: [
            { blankLine: 'always', prev: 'method', next: '*' },
            { blankLine: 'always', prev: '*', next: 'method' },
          ],
        },
        { exceptAfterOverload: true },
      ],
      'eslint-comments/no-unlimited-disable': 'off',
      'no-alert': 'off',
      'no-console': 'off',
      'no-debugger': 'off',
    },
  },
  {
    files: ['**/*.{ts,mts,cts}'],
    rules: {
      'ts/ban-ts-comment': 'off',
      'ts/explicit-module-boundary-types': 'off',
      'ts/no-explicit-any': 'off',
      'ts/no-require-imports': 'off',
    },
  },
)
