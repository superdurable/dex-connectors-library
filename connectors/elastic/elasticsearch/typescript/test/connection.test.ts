// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { expect, it } from 'vitest';
import { newConnectionWithOperations } from '../src/index.js';
import { Mock } from '../src/mock.js';

it('preserves custom connections implementing the three original document operations', () => {
  const mock = new Mock('elasticsearch');
  const original = {
    indexDocument: () => mock.indexDocument(),
    deleteDocument: () => mock.deleteDocument(),
    searchDocuments: () => mock.searchDocuments(),
  };
  const connection = newConnectionWithOperations(original, {
    provider: 'elasticsearch',
    name: 'elasticsearch',
  });
  expect(connection.operations.indexDocument()).toBe(mock.indexDocument());
  expect(connection.operations.deleteDocument()).toBe(mock.deleteDocument());
  expect(connection.operations.searchDocuments()).toBe(mock.searchDocuments());
});
