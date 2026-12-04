// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import type { ConnectionRef } from '@superdurable/connectors-sdk';
import { Connection as GeneratedConnection, type Operations } from './generated/connection.js';

type EventOperations = Pick<Operations, 'exportEvents' | 'trackEvent'>;

/** Construct a named connection with its exact operation set. */
export const Connection = GeneratedConnection;

/** An explicitly event-only connection remains assignable to this type. Factories infer all bound queries. */
export type Connection<Bound = EventOperations> = GeneratedConnection<Bound>;

/** Bind a provider client while retaining the operations implemented by that client. */
export function newConnection<Bound extends EventOperations>(client: Bound, reference: ConnectionRef): Connection<Bound> {
  if (!client) throw new TypeError('connector client is required');
  return new Connection(reference, client);
}

/** Bind scripted operations. Existing event-only bindings may omit the two queries. */
export function newConnectionWithOperations<Bound extends EventOperations>(operations: Bound, reference: ConnectionRef): Connection<Bound> {
  return new Connection(reference, operations);
}
