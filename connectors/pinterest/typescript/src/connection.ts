// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import type { ConnectionRef } from '@superdurable/connectors-sdk';
import { Connection, type Operations } from './generated/connection.js';
export { Connection };

type PinterestOperations = Pick<Operations, 'listPins'> & Partial<Operations>;

/** Bind the supplied Pinterest Queries and retain their individual types. */
export function newConnection(client: PinterestOperations, reference: ConnectionRef): Connection {
  return newConnectionWithOperations(client, reference);
}

/** Bind application-supplied Queries, including an existing listPins-only connection. */
export function newConnectionWithOperations(
  operations: PinterestOperations,
  reference: ConnectionRef,
): Connection {
  if (!operations || typeof operations.listPins !== 'function')
    throw new TypeError('Pinterest listPins operation is required');
  if (
    typeof operations.getBoard === 'function' &&
    typeof operations.getPin === 'function' &&
    typeof operations.listBoards === 'function' &&
    typeof operations.listBoardPins === 'function' &&
    typeof operations.listBoardSections === 'function' &&
    typeof operations.listBoardSectionPins === 'function'
  )
    return new Connection(reference, operations as Operations);
  function missing(name: string): never {
    throw new TypeError(name + ' is not bound to this Pinterest connection');
  }
  return new Connection(reference, {
    listPins: () => operations.listPins(),
    getBoard: () => operations.getBoard?.() ?? missing('getBoard'),
    getPin: () => operations.getPin?.() ?? missing('getPin'),
    listBoards: () => operations.listBoards?.() ?? missing('listBoards'),
    listBoardPins: () => operations.listBoardPins?.() ?? missing('listBoardPins'),
    listBoardSections: () => operations.listBoardSections?.() ?? missing('listBoardSections'),
    listBoardSectionPins: () => operations.listBoardSectionPins?.() ?? missing('listBoardSectionPins'),
  });
}
