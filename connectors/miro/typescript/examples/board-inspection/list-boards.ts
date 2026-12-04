// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  Attribute, StepList, StepRef, goTo, gracefulComplete, jsonCodec,
  type Context, type Flow, type PersistenceSchema, type Step, type StepDecision,
} from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import {
  newListBoardsStep, type Connection, type BoardsPage,
} from '@superdurable/connector-miro';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'miro';

/** Non-secret inputs for the listBoards Flow. */
export interface ListBoardsRequest {
  offset: number;
  limit: number;
  query?: string;
}

const resultAttribute = new Attribute<BoardsPage>('miro-list-boards', jsonCodec<BoardsPage>());

/** Read one offset page of accessible boards. */
export class ListBoardsFlow implements Flow<ListBoardsRequest> {
  private readonly start = new StartRequest();
  private readonly complete = new CompleteRequest();
  private readonly read;

  /** Bind the static provider connection. */
  constructor(connection: Connection) {
    if (connection.reference.name !== ConnectionName) throw new TypeError('Miro connection name differs');
    this.read = newListBoardsStep<ListBoardsRequest>({
      stepType: 'CallListBoards',
      annotations: { groupId: 'miro', groupLabel: 'Miro', explanation: 'Read one offset page of accessible boards.' },
      connection, connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: new StepRef('CompleteListBoards'),
    });
  }

  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'MiroListBoardsTypeScript'; }

  /** Register the start, provider read, and completion Steps. */
  getSteps(): StepList<ListBoardsRequest> {
    return StepList.startStep(this.start).otherSteps(this.read, this.complete);
  }

  /** Persist the provider result. */
  getPersistenceSchema(): PersistenceSchema { return { attributes: [resultAttribute] }; }
}

// dex:group group-id:miro group-label:"Miro"
// dex:explanation text:"Start the Miro request."
class StartRequest implements Step<ListBoardsRequest> {
  getStepType(): string { return 'StartListBoards'; }

  execute(_context: Context, input: ListBoardsRequest): StepDecision {
    return goTo(new StepRef('CallListBoards'), input);
  }
}

// dex:group group-id:result group-label:"Result"
// dex:explanation text:"Record the provider result and complete the Flow."
class CompleteRequest implements Step<QueryResult<BoardsPage>> {
  getStepType(): string { return 'CompleteListBoards'; }

  execute(context: Context, result: QueryResult<BoardsPage>): StepDecision {
    resultAttribute.set(context, result.value);
    return gracefulComplete(result.value);
  }
}
