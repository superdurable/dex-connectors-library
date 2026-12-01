// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  Attribute, StepList, StepRef, goTo, gracefulComplete, jsonCodec,
  type Context, type Flow, type PersistenceSchema, type Step, type StepDecision,
} from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import {
  newGetBoardStep, type Connection, type BoardMetadata,
} from '@superdurable/connector-miro';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'miro';

/** Non-secret inputs for the getBoard Flow. */
export interface BoardInspectionRequest {
  boardId: string;
}

const resultAttribute = new Attribute<BoardMetadata>('miro-board', jsonCodec<BoardMetadata>());

/** Read one board’s ID and name. */
export class BoardInspectionFlow implements Flow<BoardInspectionRequest> {
  private readonly start = new StartRequest();
  private readonly complete = new CompleteRequest();
  private readonly read;

  /** Bind the static provider connection. */
  constructor(connection: Connection) {
    if (connection.reference.name !== ConnectionName) throw new TypeError('Miro connection name differs');
    this.read = newGetBoardStep<BoardInspectionRequest>({
      stepType: 'CallGetBoard',
      annotations: { groupId: 'provider', groupLabel: 'Miro', explanation: 'Read one board’s ID and name.' },
      connection, connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: new StepRef('CompleteMiro'),
    });
  }

  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'MiroBoardInspectionTypeScript'; }

  /** Register the start, provider read, and completion Steps. */
  getSteps(): StepList<BoardInspectionRequest> {
    return StepList.startStep(this.start).otherSteps(this.read, this.complete);
  }

  /** Persist the provider result. */
  getPersistenceSchema(): PersistenceSchema { return { attributes: [resultAttribute] }; }
}

// dex:group group-id:miro group-label:"Miro"
// dex:explanation text:"Start the Miro request."
class StartRequest implements Step<BoardInspectionRequest> {
  getStepType(): string { return 'StartBoardInspection'; }

  execute(_context: Context, input: BoardInspectionRequest): StepDecision {
    return goTo(new StepRef('CallGetBoard'), input);
  }
}

// dex:group group-id:result group-label:"Result"
// dex:explanation text:"Record the provider result and complete the Flow."
class CompleteRequest implements Step<QueryResult<BoardMetadata>> {
  getStepType(): string { return 'CompleteMiro'; }

  execute(context: Context, result: QueryResult<BoardMetadata>): StepDecision {
    resultAttribute.set(context, result.value);
    return gracefulComplete(result.value);
  }
}
