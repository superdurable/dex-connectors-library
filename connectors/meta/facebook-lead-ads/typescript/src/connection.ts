// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import type { ConnectionRef } from '@superdurable/connectors-sdk';
import { Connection as GeneratedConnection, type Operations } from './generated/connection.js';

type BoundOperations = Pick<Operations, 'listLeadForms' | 'getLead'> & Partial<Pick<Operations, 'listLeads'>>;

/** A named connection may supply the original queries or a narrower set of Step bindings. */
export type Connection<Bindings = BoundOperations> = GeneratedConnection<Bindings>;
/** Construct a named connection retaining the supplied bindings. */
export const Connection = GeneratedConnection;
export type { Operations };

/** Bind provider queries to a named Facebook Lead Ads connection. */
export function newConnection(client: BoundOperations, reference: ConnectionRef): Connection<Operations> {
  if (!client) throw new TypeError('connector client is required');
  if (client.listLeads) return new Connection(reference, client as Operations);
  return new Connection(reference, {
    listLeadForms: () => client.listLeadForms(),
    getLead: () => client.getLead(),
    listLeads() { throw new TypeError('Supply listLeads to bind this Step'); },
  });
}

/** Bind injected queries, including existing partial scripts. */
export function newConnectionWithOperations(operations: BoundOperations, reference: ConnectionRef): Connection<Operations> {
  return newConnection(operations, reference);
}
