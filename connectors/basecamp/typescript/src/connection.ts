// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import type { ConnectionRef } from '@superdurable/connectors-sdk';
import { Connection as GeneratedConnection, type Operations } from './generated/connection.js';

export type { Operations } from './generated/connection.js';

type AccountOperations = Pick<Operations, 'listAccounts'>;
type BasecampBindings = AccountOperations & Partial<Operations>;

/** Named Basecamp connection retaining the supplied operation bindings. */
export type Connection<Bindings = BasecampBindings> = GeneratedConnection<Bindings>;
/** Construct a connection for a client or an injected set of operations. */
export const Connection = GeneratedConnection;

/** Bind a provider client to its named connection. */
export function newConnection<Bindings extends BasecampBindings>(
  client: Bindings,
  reference: ConnectionRef,
): Connection<Bindings> {
  return new Connection(reference, client);
}

/** Bind the operations an application supplies, including its required account query. */
export function newConnectionWithOperations<Bindings extends BasecampBindings>(
  operations: Bindings,
  reference: ConnectionRef,
): Connection<Bindings> {
  return new Connection(reference, operations);
}
