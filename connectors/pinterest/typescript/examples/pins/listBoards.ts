// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  Attribute,
  StepList,
  gracefulComplete,
  jsonCodec,
  type Context,
  type Flow,
  type PersistenceSchema,
  type Step,
  type StepDecision,
} from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import {
  newListBoardsStep,
  type Connection,
  type ListBoardsInput,
  type BoardsPage,
} from '@superdurable/connector-pinterest';

/** Static Dex Web connection for the Pins example. */
export const ConnectionName = 'pinterest';
const resultAttribute = new Attribute<BoardsPage>('pinterest-typescript-listBoards', jsonCodec<BoardsPage>());

/** List one page of boards owned by the account. */
export class ListBoardsFlow implements Flow<ListBoardsInput> {
  private readonly complete = new CompleteListBoards();
  private readonly read;
  /** Bind the required static connection. */ constructor(connection: Connection) {
    if (connection.reference.name !== ConnectionName) throw new TypeError('Pins connection name differs');
    this.read = newListBoardsStep<ListBoardsInput>({
      stepType: 'CallListBoards',
      annotations: {
        groupId: 'provider',
        groupLabel: 'Pinterest',
        explanation: 'List one page of boards owned by the account.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      listed: this.complete,
    });
  }
  /** Stable Flow identity. */ getFlowType(): string {
    return 'PinterestListBoardsTypeScript';
  }
  /** Register the provider and completion Steps. */ getSteps(): StepList<ListBoardsInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
  /** Register the persisted provider result. */ getPersistenceSchema(): PersistenceSchema {
    return { attributes: [resultAttribute] };
  }
}

// dex:group group-id:result group-label:"Result"
// dex:explanation text:"Persist the query result and complete the Flow."
class CompleteListBoards implements Step<QueryResult<BoardsPage>> {
  readonly inputCodec = jsonCodec<QueryResult<BoardsPage>>();
  getStepType(): string {
    return 'CompleteListBoards';
  }
  execute(context: Context, result: QueryResult<BoardsPage>): StepDecision {
    resultAttribute.set(context, result.value);
    return gracefulComplete(result.value);
  }
}
