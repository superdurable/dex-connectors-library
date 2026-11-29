// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT
import { StepRef } from '@superdurable/dex';
import { expect, it } from 'vitest';
import { Connection, GeneratedMock, newConnection, newConnectionWithOperations, newListProjectsStep } from '../src/index.js';

it('binds an existing two-query client without changing its identity or operation types', () => {
  const mock = new GeneratedMock('harvest');
  const reads = {listProjects: () => mock.listProjects(), listTimeEntries: () => mock.listTimeEntries()};
  const reference = {provider:'harvest', name:'harvest'};
  for (const bound of [new Connection(reference, reads), newConnection(reads, reference), newConnectionWithOperations(reads, reference)]) {
    expect(bound.operations).toBe(reads);
    expect(bound.operations.listTimeEntries()).toBe(mock.listTimeEntries());
    expect(() => newListProjectsStep({
      connection: bound, connectionName: 'harvest', stepType:'Projects',
      annotations:{groupId:'harvest',groupLabel:'Harvest',explanation:'Read projects.'},
      mapToOperationInput: () => ({}), listed: new StepRef('Complete'),
    })).not.toThrow();
  }
});
