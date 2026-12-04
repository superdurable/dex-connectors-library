// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

export * from './generated/models.js';
export * from './generated/definitions.js';
export * from './generated/steps.js';
export { Connection } from './generated/connection.js';
export { newProjectConnection } from './project.js';
export {
  HeapClient,
  SetUserPropertiesOperation,
  TrackEventOperation,
  SetAccountPropertiesOperation,
  type HeapClientOptions,
} from './client.js';

import type { ConnectionRef } from '@superdurable/connectors-sdk';
import { Connection, type Operations } from './generated/connection.js';

type HeapOperations = Pick<Operations, 'setUserProperties'> &
  Partial<Pick<Operations, 'setAccountProperties' | 'trackEvent'>>;

/** Bind a provider or scripted client. A user-property-only client can still serve user-property update Steps. */
export function newConnection(client: HeapOperations, reference: ConnectionRef): Connection {
  return newConnectionWithOperations(client, reference);
}

/** Bind the available operations and report omitted mutations when a Step requests them. */
export function newConnectionWithOperations(
  operations: HeapOperations,
  reference: ConnectionRef,
): Connection {
  if (!operations || typeof operations.setUserProperties !== 'function')
    throw new TypeError('Heap user-property update operation is required');
  if (operations.setAccountProperties && operations.trackEvent)
    return new Connection(reference, operations as Operations);
  return new Connection(reference, {
    setUserProperties: () => operations.setUserProperties(),
    setAccountProperties: () => {
      if (!operations.setAccountProperties)
        throw new TypeError('setAccountProperties is not bound to this Heap connection');
      return operations.setAccountProperties();
    },
    trackEvent: () => {
      if (!operations.trackEvent) throw new TypeError('trackEvent is not bound to this Heap connection');
      return operations.trackEvent();
    },
  });
}
