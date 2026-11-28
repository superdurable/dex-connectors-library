// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT
export * from './generated/models.js';
export * from './generated/definitions.js';
export * from './generated/steps.js';
export { Connection } from './generated/connection.js';
export { newProjectConnection } from './project.js';
export {
  InstagramBusinessClient,
  GetAccountOperation,
  GetMediaOperation,
  ListMediaOperation,
  type InstagramBusinessClientOptions,
} from './client.js';

import type { ConnectionRef } from '@superdurable/connectors-sdk';
import { Connection, type Operations } from './generated/connection.js';

type MediaOperations = Pick<Operations, 'listMedia'> & Partial<Pick<Operations, 'getAccount' | 'getMedia'>>;

/** Bind a provider or scripted client. A listing-only client can still serve listing Steps. */
export function newConnection(client: MediaOperations, reference: ConnectionRef): Connection {
  return newConnectionWithOperations(client, reference);
}

/** Bind the available operations and report omitted queries when a Step requests them. */
export function newConnectionWithOperations(
  operations: MediaOperations,
  reference: ConnectionRef,
): Connection {
  if (!operations || typeof operations.listMedia !== 'function')
    throw new TypeError('Instagram Business listing operation is required');
  if (operations.getAccount && operations.getMedia)
    return new Connection(reference, operations as Operations);
  return new Connection(reference, {
    listMedia: () => operations.listMedia(),
    getAccount: () => {
      if (!operations.getAccount)
        throw new TypeError('getAccount is not bound to this Instagram Business connection');
      return operations.getAccount();
    },
    getMedia: () => {
      if (!operations.getMedia)
        throw new TypeError('getMedia is not bound to this Instagram Business connection');
      return operations.getMedia();
    },
  });
}
