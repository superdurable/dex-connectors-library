// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import type { ConnectionRef } from '@superdurable/connectors-sdk';
import { Connection as GeneratedConnection, type Operations } from './generated/connection.js';

type DocumentOperations = Pick<Operations, 'indexDocument' | 'deleteDocument' | 'searchDocuments'>;

/** Bind Elasticsearch operations to a named connection. The default type retains the original document operations. */
export type Connection<BoundOperations = DocumentOperations> = GeneratedConnection<BoundOperations>;
/** Construct a named Elasticsearch connection and infer its supplied operation types. */
export const Connection = GeneratedConnection;

/** Bind the client's operations and retain their concrete types. */
export function newConnection<BoundOperations extends DocumentOperations>(
  client: BoundOperations,
  reference: ConnectionRef,
): Connection<BoundOperations> {
  if (!client) throw new TypeError('connector client is required');
  return new GeneratedConnection(reference, client);
}

/** Bind injected operations, including clients that supply only the original document operations. */
export function newConnectionWithOperations<BoundOperations extends DocumentOperations>(
  operations: BoundOperations,
  reference: ConnectionRef,
): Connection<BoundOperations> {
  return new GeneratedConnection(reference, operations);
}
