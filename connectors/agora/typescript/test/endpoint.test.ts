// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it, expect } from 'vitest';
import { StaticCredentialProvider } from '@superdurable/connectors-sdk';
import { AgoraClient } from '../src/client.js';

it.each([
  'https://api.agora.io/x',
  'https://api.agora.io/x/../',
  'https://user@api.agora.io',
  'https://api.agora.io?secret=test',
])('rejects invalid endpoint %s before dispatch', (endpoint) => {
  expect(() => new AgoraClient({ baseUrl: endpoint }, new StaticCredentialProvider([]))).toThrow();
});
