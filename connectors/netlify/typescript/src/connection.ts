// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import type { ConnectionRef } from '@superdurable/connectors-sdk';
import { Connection, type Operations } from './generated/connection.js';
export { Connection };

type NetlifyOperations = Pick<Operations, 'listSites' | 'listDeploys'> & Partial<Operations>;

/** Bind the supplied Netlify operations to a named connection. */
export function newConnection(client: NetlifyOperations, reference: ConnectionRef): Connection {
  return newConnectionWithOperations(client, reference);
}

/** Bind application-supplied operations, including an existing list-only connection. */
export function newConnectionWithOperations(
  operations: NetlifyOperations,
  reference: ConnectionRef,
): Connection {
  if (!operations || typeof operations.listSites !== 'function' || typeof operations.listDeploys !== 'function')
    throw new TypeError('Netlify list operations are required');
  if (
    typeof operations.getSite === 'function' &&
    typeof operations.getDeploy === 'function' &&
    typeof operations.deleteSite === 'function' &&
    typeof operations.cancelDeploy === 'function'
  )
    return new Connection(reference, operations as Operations);
  function missing(name: string): never {
    throw new TypeError(name + ' is not bound to this Netlify connection');
  }
  return new Connection(reference, {
    listSites: () => operations.listSites(),
    listDeploys: () => operations.listDeploys(),
    getSite: () => operations.getSite?.() ?? missing('getSite'),
    getDeploy: () => operations.getDeploy?.() ?? missing('getDeploy'),
    deleteSite: () => operations.deleteSite?.() ?? missing('deleteSite'),
    cancelDeploy: () => operations.cancelDeploy?.() ?? missing('cancelDeploy'),
  });
}
