// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { expect, it } from 'vitest';
import { Mock } from '../src/mock.js';
import { newConnectionWithOperations, type Connection } from '../src/index.js';

it('retains the listPins-only application binding', () => {
  const full = new Mock('pinterest').connection();
  const operation = full.operations.listPins();
  const partial: Connection = newConnectionWithOperations({ listPins: () => operation }, full.reference);
  expect(partial.operations.listPins()).toBe(operation);
  expect(() => partial.operations.getBoard()).toThrow('getBoard is not bound');
});
