// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

export * from './generated/models.js';
export * from './generated/definitions.js';
export * from './generated/steps.js';
import type { ConnectionRef } from '@superdurable/connectors-sdk';
import { Connection as GeneratedConnection, type Operations } from './generated/connection.js';
export { type Operations } from './generated/connection.js';
/** A named binding whose default shape accepts historical table-only clients. */
export type Connection<Bound = Pick<Operations, 'listTables'>> = GeneratedConnection<Bound>;
/** Construct a named ClickHouse binding with an explicit operation set. */
export const Connection = GeneratedConnection;

/** Bind the supplied operations and retain the concrete client's type for typed Steps. */
export function newConnection<Bound extends Pick<Operations, 'listTables'>>(
  client: Bound,
  reference: ConnectionRef,
): Connection<Bound> {
  return new Connection(reference, client);
}

/** Bind a scripted table query and any additional metadata operations it provides. */
export function newConnectionWithOperations<Bound extends Pick<Operations, 'listTables'>>(
  operations: Bound,
  reference: ConnectionRef,
): Connection<Bound> {
  return newConnection(operations, reference);
}
export { newProjectConnection } from './project.js';
export {
  ClickHouseClient,
  ListTablesOperation,
  ListDatabasesOperation,
  ListColumnsOperation,
  type ClickHouseClientOptions,
} from './client.js';
