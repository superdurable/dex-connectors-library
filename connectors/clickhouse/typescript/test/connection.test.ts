// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { expect, it } from 'vitest';
import { newConnectionWithOperations, type Connection } from '../src/index.js';
import { Mock } from '../src/mock.js';

it('retains a table-only binding for existing callers', () => {
  const mock = new Mock('clickhouse');
  const table = mock.listTables();
  const reference = { provider: 'clickhouse', name: 'clickhouse' };
  const binding: Connection = newConnectionWithOperations({ listTables: () => table }, reference);
  expect(binding.operations.listTables()).toBe(table);
  const complete = newConnectionWithOperations(mock, reference);
  expect(complete.operations.listDatabases()).toBe(mock.listDatabases());
  expect(complete.operations.listColumns()).toBe(mock.listColumns());
});
