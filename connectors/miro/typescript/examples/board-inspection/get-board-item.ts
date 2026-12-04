// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  Attribute, StepList, StepRef, goTo, gracefulComplete, jsonCodec,
  type Context, type Flow, type PersistenceSchema, type Step, type StepDecision,
} from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import {
  newGetBoardItemStep, type Connection, type BoardItemMetadata,
} from '@superdurable/connector-miro';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'miro';

/** Non-secret inputs for the getBoardItem Flow. */
export interface GetBoardItemRequest {
  boardId: string;
  itemId: string;
}

const resultAttribute = new Attribute<BoardItemMetadata>('miro-get-board-item', jsonCodec<BoardItemMetadata>());

/** Read the identity and available text of one board item. */
export class GetBoardItemFlow implements Flow<GetBoardItemRequest> {
  private readonly start = new StartRequest();
  private readonly complete = new CompleteRequest();
  private readonly read;

  /** Bind the static provider connection. */
  constructor(connection: Connection) {
    if (connection.reference.name !== ConnectionName) throw new TypeError('Miro connection name differs');
    this.read = newGetBoardItemStep<GetBoardItemRequest>({
      stepType: 'CallGetBoardItem',
      annotations: { groupId: 'miro', groupLabel: 'Miro', explanation: 'Read the identity and available text of one board item.' },
      connection, connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: new StepRef('CompleteGetBoardItem'),
    });
  }

  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'MiroGetBoardItemTypeScript'; }

  /** Register the start, provider read, and completion Steps. */
  getSteps(): StepList<GetBoardItemRequest> {
    return StepList.startStep(this.start).otherSteps(this.read, this.complete);
  }

  /** Persist the provider result. */
  getPersistenceSchema(): PersistenceSchema { return { attributes: [resultAttribute] }; }
}

// dex:group group-id:miro group-label:"Miro"
// dex:explanation text:"Start the Miro request."
class StartRequest implements Step<GetBoardItemRequest> {
  getStepType(): string { return 'StartGetBoardItem'; }

  execute(_context: Context, input: GetBoardItemRequest): StepDecision {
    return goTo(new StepRef('CallGetBoardItem'), input);
  }
}

// dex:group group-id:result group-label:"Result"
// dex:explanation text:"Record the provider result and complete the Flow."
class CompleteRequest implements Step<QueryResult<BoardItemMetadata>> {
  getStepType(): string { return 'CompleteGetBoardItem'; }

  execute(context: Context, result: QueryResult<BoardItemMetadata>): StepDecision {
    resultAttribute.set(context, result.value);
    return gracefulComplete(result.value);
  }
}
