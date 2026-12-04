// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { Registry } from '@superdurable/dex';
import { expect, it } from 'vitest';
import { LeadFormsFlow } from '../examples/lead-forms/flow.js';
import { Connection, newConnection, newConnectionWithOperations } from '../src/index.js';
import { Mock } from '../src/mock.js';

it('binds the original two queries through both existing factories', () => {
  const bound = new Mock('facebook-lead-ads').connection();
  const operations = {
    listLeadForms: () => bound.operations.listLeadForms(),
    getLead: () => bound.operations.getLead(),
  };
  const direct: Connection = new Connection(bound.reference, operations);
  new Registry([new LeadFormsFlow(direct)]);
  expect(direct.operations).toBe(operations);
  for (const bind of [newConnection, newConnectionWithOperations]) {
    const connection = bind(operations, bound.reference);
    new Registry([new LeadFormsFlow(connection)]);
    expect(connection.operations.getLead()).toBe(bound.operations.getLead());
    expect(() => connection.operations.listLeads()).toThrow('listLeads');
  }
});
