// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import eslint from '@eslint/js';
import tseslint from 'typescript-eslint';

export default tseslint.config(
  eslint.configs.recommended,
  ...tseslint.configs.recommended,
  { ignores: ['dist', 'node_modules'] },
  { files: ['src/generated/models.ts'], rules: { '@typescript-eslint/no-empty-object-type': 'off' } },
  { files: ['**/*.ts'], rules: { '@typescript-eslint/no-explicit-any': 'error' } },
);
