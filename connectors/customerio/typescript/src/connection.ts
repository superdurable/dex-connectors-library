// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import type { ConnectionRef } from '@superdurable/connectors-sdk';
import { Connection, type Operations } from './generated/connection.js';

type CustomerReads = Pick<Operations, 'getCustomersByEmail'> & Partial<Operations>;

/** Bind the operations exposed by a client, including email-only clients. */
export function newConnection<T extends CustomerReads>(client: T, reference: ConnectionRef): Connection<T> {
  return new Connection(reference, client);
}

/** Bind scripted queries without requiring an application to supply unused operations. */
export function newConnectionWithOperations<T extends CustomerReads>(
  operations: T,
  reference: ConnectionRef,
): Connection<T> {
  return new Connection(reference, operations);
}
