// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

export * from './generated/models.js';
export * from './generated/definitions.js';
export * from './generated/steps.js';
export { Connection } from './generated/connection.js';
export { newProjectConnection } from './project.js';
export {
  LucidClient,
  ListDocumentsOperation,
  GetDocumentOperation,
  SearchDocumentsOperation,
  type LucidClientOptions,
} from './client.js';

import type { ConnectionRef } from '@superdurable/connectors-sdk';
import { Connection, type Operations } from './generated/connection.js';

type DocumentOperations = Pick<Operations, 'listDocuments'> &
  Partial<Pick<Operations, 'getDocument' | 'searchDocuments'>>;

/** Bind a provider or scripted client. A listing-only client can still serve listing Steps. */
export function newConnection(client: DocumentOperations, reference: ConnectionRef): Connection {
  return newConnectionWithOperations(client, reference);
}

/** Bind the available operations and report omitted queries when a Step requests them. */
export function newConnectionWithOperations(
  operations: DocumentOperations,
  reference: ConnectionRef,
): Connection {
  if (!operations || typeof operations.listDocuments !== 'function')
    throw new TypeError('Lucid listing operation is required');
  if (operations.getDocument && operations.searchDocuments)
    return new Connection(reference, operations as Operations);
  return new Connection(reference, {
    listDocuments: () => operations.listDocuments(),
    getDocument: () => {
      if (!operations.getDocument) throw new TypeError('getDocument is not bound to this Lucid connection');
      return operations.getDocument();
    },
    searchDocuments: () => {
      if (!operations.searchDocuments)
        throw new TypeError('searchDocuments is not bound to this Lucid connection');
      return operations.searchDocuments();
    },
  });
}
