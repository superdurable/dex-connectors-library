// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  Attribute, StepList, StepRef, goTo, gracefulComplete, jsonCodec,
  type Context, type Flow, type PersistenceSchema, type Step, type StepDecision,
} from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import {
  newListBoardItemsStep, type Connection, type BoardItemsPage,
} from '@superdurable/connector-miro';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'miro';

/** Non-secret inputs for the listBoardItems Flow. */
export interface ListBoardItemsRequest {
  boardId: string;
  limit: number;
  cursor?: string;
}

const resultAttribute = new Attribute<BoardItemsPage>('miro-list-board-items', jsonCodec<BoardItemsPage>());

/** Read one cursor page of items on a board. */
export class ListBoardItemsFlow implements Flow<ListBoardItemsRequest> {
  private readonly start = new StartRequest();
  private readonly complete = new CompleteRequest();
  private readonly read;

  /** Bind the static provider connection. */
  constructor(connection: Connection) {
    if (connection.reference.name !== ConnectionName) throw new TypeError('Miro connection name differs');
    this.read = newListBoardItemsStep<ListBoardItemsRequest>({
      stepType: 'CallListBoardItems',
      annotations: { groupId: 'miro', groupLabel: 'Miro', explanation: 'Read one cursor page of items on a board.' },
      connection, connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: new StepRef('CompleteListBoardItems'),
    });
  }

  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'MiroListBoardItemsTypeScript'; }

  /** Register the start, provider read, and completion Steps. */
  getSteps(): StepList<ListBoardItemsRequest> {
    return StepList.startStep(this.start).otherSteps(this.read, this.complete);
  }

  /** Persist the provider result. */
  getPersistenceSchema(): PersistenceSchema { return { attributes: [resultAttribute] }; }
}

// dex:group group-id:miro group-label:"Miro"
// dex:explanation text:"Start the Miro request."
class StartRequest implements Step<ListBoardItemsRequest> {
  getStepType(): string { return 'StartListBoardItems'; }

  execute(_context: Context, input: ListBoardItemsRequest): StepDecision {
    return goTo(new StepRef('CallListBoardItems'), input);
  }
}

// dex:group group-id:result group-label:"Result"
// dex:explanation text:"Record the provider result and complete the Flow."
class CompleteRequest implements Step<QueryResult<BoardItemsPage>> {
  getStepType(): string { return 'CompleteListBoardItems'; }

  execute(context: Context, result: QueryResult<BoardItemsPage>): StepDecision {
    resultAttribute.set(context, result.value);
    return gracefulComplete(result.value);
  }
}
