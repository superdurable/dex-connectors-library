// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import type { ConnectionRef } from '@superdurable/connectors-sdk';
import { Connection, type Operations } from './generated/connection.js';
export { Connection };

type SearchConsoleOperations = Pick<Operations, 'listSites'> & Partial<Operations>;

/** Bind the supplied SearchConsole Queries and retain their individual types. */
export function newConnection(client: SearchConsoleOperations, reference: ConnectionRef): Connection {
  return newConnectionWithOperations(client, reference);
}

/** Bind application-supplied Queries, including an existing listSites-only connection. */
export function newConnectionWithOperations(
  operations: SearchConsoleOperations,
  reference: ConnectionRef,
): Connection {
  if (!operations || typeof operations.listSites !== 'function')
    throw new TypeError('SearchConsole listSites operation is required');
  if (
    typeof operations.listSitemaps === 'function' &&
    typeof operations.getSitemap === 'function' &&
    typeof operations.getSite === 'function' &&
    typeof operations.querySearchAnalytics === 'function' &&
    typeof operations.inspectURL === 'function'
  )
    return new Connection(reference, operations as Operations);
  function missing(name: string): never {
    throw new TypeError(name + ' is not bound to this SearchConsole connection');
  }
  return new Connection(reference, {
    listSitemaps: () => operations.listSitemaps?.() ?? missing('listSitemaps'),
    getSitemap: () => operations.getSitemap?.() ?? missing('getSitemap'),
    listSites: () => operations.listSites(),
    getSite: () => operations.getSite?.() ?? missing('getSite'),
    querySearchAnalytics: () => operations.querySearchAnalytics?.() ?? missing('querySearchAnalytics'),
    inspectURL: () => operations.inspectURL?.() ?? missing('inspectURL'),
  });
}
