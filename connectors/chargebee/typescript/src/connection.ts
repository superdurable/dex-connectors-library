// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import type { ConnectionRef } from '@superdurable/connectors-sdk';
import { Connection as GeneratedConnection, type Operations } from './generated/connection.js';

type SubscriptionOperations = Pick<Operations, 'getSubscription'>;
type ChargebeeBindings = SubscriptionOperations & Partial<Operations>;

/** Named Chargebee connection retaining the supplied query bindings. */
export type Connection<Bindings = ChargebeeBindings> = GeneratedConnection<Bindings>;
/** Construct a connection for a client or an injected set of queries. */
export const Connection = GeneratedConnection;

/** Bind a provider client to its named connection. */
export function newConnection<Bindings extends ChargebeeBindings>(
  client: Bindings,
  reference: ConnectionRef,
): Connection<Bindings> {
  return new Connection(reference, client);
}

/** Bind injected queries without requiring mocks for unused metadata queries. */
export function newConnectionWithOperations<Bindings extends ChargebeeBindings>(
  operations: Bindings,
  reference: ConnectionRef,
): Connection<Bindings> {
  return new Connection(reference, operations);
}
