// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  Attribute, StepList, StepRef, goTo, gracefulComplete, jsonCodec,
  type Context, type Flow, type PersistenceSchema, type Step, type StepDecision,
} from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import {
  newListBoardMembersStep, type Connection, type BoardMembersPage,
} from '@superdurable/connector-miro';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'miro';

/** Non-secret inputs for the listBoardMembers Flow. */
export interface ListBoardMembersRequest {
  boardId: string;
  offset: number;
  limit: number;
}

const resultAttribute = new Attribute<BoardMembersPage>('miro-list-board-members', jsonCodec<BoardMembersPage>());

/** Read one offset page of members on a board. */
export class ListBoardMembersFlow implements Flow<ListBoardMembersRequest> {
  private readonly start = new StartRequest();
  private readonly complete = new CompleteRequest();
  private readonly read;

  /** Bind the static provider connection. */
  constructor(connection: Connection) {
    if (connection.reference.name !== ConnectionName) throw new TypeError('Miro connection name differs');
    this.read = newListBoardMembersStep<ListBoardMembersRequest>({
      stepType: 'CallListBoardMembers',
      annotations: { groupId: 'miro', groupLabel: 'Miro', explanation: 'Read one offset page of members on a board.' },
      connection, connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: new StepRef('CompleteListBoardMembers'),
    });
  }

  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'MiroListBoardMembersTypeScript'; }

  /** Register the start, provider read, and completion Steps. */
  getSteps(): StepList<ListBoardMembersRequest> {
    return StepList.startStep(this.start).otherSteps(this.read, this.complete);
  }

  /** Persist the provider result. */
  getPersistenceSchema(): PersistenceSchema { return { attributes: [resultAttribute] }; }
}

// dex:group group-id:miro group-label:"Miro"
// dex:explanation text:"Start the Miro request."
class StartRequest implements Step<ListBoardMembersRequest> {
  getStepType(): string { return 'StartListBoardMembers'; }

  execute(_context: Context, input: ListBoardMembersRequest): StepDecision {
    return goTo(new StepRef('CallListBoardMembers'), input);
  }
}

// dex:group group-id:result group-label:"Result"
// dex:explanation text:"Record the provider result and complete the Flow."
class CompleteRequest implements Step<QueryResult<BoardMembersPage>> {
  getStepType(): string { return 'CompleteListBoardMembers'; }

  execute(context: Context, result: QueryResult<BoardMembersPage>): StepDecision {
    resultAttribute.set(context, result.value);
    return gracefulComplete(result.value);
  }
}
