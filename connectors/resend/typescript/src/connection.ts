// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import type { ConnectionRef } from '@superdurable/connectors-sdk';
import { Connection, type Operations } from './generated/connection.js';

type EmailOperations = Pick<Operations, 'sendEmail' | 'getEmail'>;

/** Bind a client to a named Resend connection, retaining its supplied operation types. */
export function newConnection<T extends EmailOperations>(client: T, reference: ConnectionRef): Connection<T> {
  if (!client) throw new TypeError('connector client is required');
  return new Connection(reference, client);
}

/** Bind custom and scripted operations, including clients implementing the original email pair. */
export function newConnectionWithOperations<T extends EmailOperations>(
  operations: T,
  reference: ConnectionRef,
): Connection<T> {
  return new Connection(reference, operations);
}
