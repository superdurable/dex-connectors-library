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
  newGetBoardStep,
  type Connection,
  type GetBoardInput,
  type Board,
} from '@superdurable/connector-pinterest';

/** Static Dex Web connection for the Pins example. */
export const ConnectionName = 'pinterest';
const resultAttribute = new Attribute<Board>('pinterest-typescript-getBoard', jsonCodec<Board>());

/** Read one board and its display name. */
export class GetBoardFlow implements Flow<GetBoardInput> {
  private readonly complete = new CompleteGetBoard();
  private readonly read;
  /** Bind the required static connection. */ constructor(connection: Connection) {
    if (connection.reference.name !== ConnectionName) throw new TypeError('Pins connection name differs');
    this.read = newGetBoardStep<GetBoardInput>({
      stepType: 'CallGetBoard',
      annotations: {
        groupId: 'provider',
        groupLabel: 'Pinterest',
        explanation: 'Read one board and its display name.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      found: this.complete,
    });
  }
  /** Stable Flow identity. */ getFlowType(): string {
    return 'PinterestGetBoardTypeScript';
  }
  /** Register the provider and completion Steps. */ getSteps(): StepList<GetBoardInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
  /** Register the persisted provider result. */ getPersistenceSchema(): PersistenceSchema {
    return { attributes: [resultAttribute] };
  }
}

// dex:group group-id:result group-label:"Result"
// dex:explanation text:"Persist the query result and complete the Flow."
class CompleteGetBoard implements Step<QueryResult<Board>> {
  readonly inputCodec = jsonCodec<QueryResult<Board>>();
  getStepType(): string {
    return 'CompleteGetBoard';
  }
  execute(context: Context, result: QueryResult<Board>): StepDecision {
    resultAttribute.set(context, result.value);
    return gracefulComplete(result.value);
  }
}
