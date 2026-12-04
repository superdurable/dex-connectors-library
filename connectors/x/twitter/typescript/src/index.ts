// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

export * from './generated/models.js';
export * from './generated/definitions.js';
export * from './generated/steps.js';
export { Connection } from './generated/connection.js';
export { newProjectConnection } from './project.js';
export {
  XClient,
  GetPostOperation,
  GetUserOperation,
  SearchRecentPostsOperation,
  type XClientOptions,
} from './client.js';

import type { ConnectionRef } from '@superdurable/connectors-sdk';
import { Connection, type Operations } from './generated/connection.js';

type PostOperations = Pick<Operations, 'getPost'> &
  Partial<Pick<Operations, 'getUser' | 'searchRecentPosts'>>;

/** Bind a provider or scripted client. A post-only client can still serve Post lookup Steps. */
export function newConnection(client: PostOperations, reference: ConnectionRef): Connection {
  return newConnectionWithOperations(client, reference);
}

/** Bind the available operations and report omitted queries when a Step requests them. */
export function newConnectionWithOperations(
  operations: PostOperations,
  reference: ConnectionRef,
): Connection {
  if (!operations || typeof operations.getPost !== 'function')
    throw new TypeError('X Post lookup operation is required');
  if (operations.getUser && operations.searchRecentPosts)
    return new Connection(reference, operations as Operations);
  return new Connection(reference, {
    getPost: () => operations.getPost(),
    getUser: () => {
      if (!operations.getUser) throw new TypeError('getUser is not bound to this X connection');
      return operations.getUser();
    },
    searchRecentPosts: () => {
      if (!operations.searchRecentPosts)
        throw new TypeError('searchRecentPosts is not bound to this X connection');
      return operations.searchRecentPosts();
    },
  });
}
