// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import type { ConnectionRef } from '@superdurable/connectors-sdk';
import { Connection as GeneratedConnection, type Operations } from './generated/connection.js';

type LeadQueries = Pick<Operations, 'listLeads' | 'getLead'>;

/** Bind Close operations to a named connection. The default type retains the original lead Queries. */
export type Connection<BoundOperations = LeadQueries> = GeneratedConnection<BoundOperations>;
/** Construct a named Close connection and infer its supplied operation types. */
export const Connection = GeneratedConnection;

/** Bind the client's Query methods and retain their concrete types. */
export function newConnection<BoundOperations extends LeadQueries>(
  client: BoundOperations,
  reference: ConnectionRef,
): Connection<BoundOperations> {
  if (!client) throw new TypeError('connector client is required');
  return new GeneratedConnection(reference, client);
}

/** Bind injected Queries, including clients that supply only the original lead Queries. */
export function newConnectionWithOperations<BoundOperations extends LeadQueries>(
  operations: BoundOperations,
  reference: ConnectionRef,
): Connection<BoundOperations> {
  return new GeneratedConnection(reference, operations);
}
