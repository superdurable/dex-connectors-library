// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { expect, it } from 'vitest';
import { newConnection, newConnectionWithOperations } from '../src/index.js';
import { GeneratedMock } from '../src/mock.js';

it('retains profile and event connection bindings', () => {
  const bound = new GeneratedMock('klaviyo').connection();
  const original = bound.operations.getProfile();
  const event = bound.operations.createEvent();
  for (const bind of [newConnection, newConnectionWithOperations]) {
    const connection = bind({ getProfile: () => original, createEvent: () => event }, bound.reference);
    expect(connection.operations.getProfile()).toBe(original);
    expect(connection.operations.createEvent()).toBe(event);
    expect(() => connection.operations.listProfiles()).toThrow('listProfiles is not bound');
  }
});
