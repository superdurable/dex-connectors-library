// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it, expect } from 'vitest';
import { StaticCredentialProvider } from '@superdurable/connectors-sdk';
import { EmqClient } from '../src/client.js';

it.each([
  'https://host/public_api/v1/',
  'https://host/other',
  'https://host/x/../public_api/v1',
  'http://127.0.0.2/public_api/v1',
  'https://user@host/public_api/v1',
  'https://host/%70ublic_api/v1',
])('rejects invalid endpoint %s before dispatch', (endpoint) => {
  expect(() => new EmqClient({ platformEndpoint: endpoint }, new StaticCredentialProvider([]))).toThrow();
});
