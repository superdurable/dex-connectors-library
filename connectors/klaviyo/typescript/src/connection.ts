// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import type { ConnectionRef } from '@superdurable/connectors-sdk';
import { Connection, type Operations } from './generated/connection.js';

export { Connection };

type AvailableOperations = Pick<Operations, 'createEvent' | 'getProfile'> & Partial<Pick<Operations, 'listProfiles'>>;

/** Bind the available Klaviyo operations to a named connection. */
export function newConnection(client: AvailableOperations, reference: ConnectionRef): Connection {
  return newConnectionWithOperations(client, reference);
}

/** Retain existing profile and event bindings and require a supplied page query when binding a listProfiles Step. */
export function newConnectionWithOperations(operations: AvailableOperations, reference: ConnectionRef): Connection {
  if (!operations || typeof operations.getProfile !== 'function' || typeof operations.createEvent !== 'function') throw new TypeError('Klaviyo getProfile and createEvent operations are required');
  if (typeof operations.listProfiles === 'function') return new Connection(reference, operations as Operations);
  return new Connection(reference, {
    createEvent: () => operations.createEvent(),
    getProfile: () => operations.getProfile(),
    listProfiles: () => { throw new TypeError('listProfiles is not bound to this Klaviyo connection'); },
  });
}
