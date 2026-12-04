// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import js from '@eslint/js';
import tseslint from 'typescript-eslint';

export default tseslint.config(js.configs.recommended, ...tseslint.configs.recommended, {
  files: ['src/**/*.ts', 'test/**/*.ts', 'examples/**/*.ts'],
  rules: { '@typescript-eslint/no-explicit-any': 'error' },
}, {
  files: ['src/generated/models.ts'],
  rules: { '@typescript-eslint/no-empty-object-type': ['error', { allowInterfaces: 'always' }] },
});
