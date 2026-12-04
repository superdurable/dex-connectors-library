// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { Registry } from '@superdurable/dex';
import { expect, it } from 'vitest';
import { ProjectDiscoveryFlow } from '../examples/project-discovery/flow.js';
import { Connection, newConnection, newConnectionWithOperations } from '../src/index.js';
import { Mock } from '../src/mock.js';

it('binds the original two queries through both existing factories', () => {
  const bound = new Mock('azure-devops').connection();
  const operations = {
    listProjects: () => bound.operations.listProjects(),
    getWorkItem: () => bound.operations.getWorkItem(),
  };
  const direct: Connection = new Connection(bound.reference, operations);
  new Registry([new ProjectDiscoveryFlow(direct)]);
  expect(direct.operations).toBe(operations);
  for (const bind of [newConnection, newConnectionWithOperations]) {
    const connection = bind(operations, bound.reference);
    new Registry([new ProjectDiscoveryFlow(connection)]);
    expect(connection.operations.getWorkItem()).toBe(bound.operations.getWorkItem());
    expect(() => connection.operations.queryWorkItems()).toThrow('queryWorkItems');
  }
});
