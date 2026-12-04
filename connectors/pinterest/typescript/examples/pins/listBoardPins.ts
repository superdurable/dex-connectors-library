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
  newListBoardPinsStep,
  type Connection,
  type ListBoardPinsInput,
  type PinsPage,
} from '@superdurable/connector-pinterest';

/** Static Dex Web connection for the Pins example. */
export const ConnectionName = 'pinterest';
const resultAttribute = new Attribute<PinsPage>('pinterest-typescript-listBoardPins', jsonCodec<PinsPage>());

/** List one page of Pins on a board. */
export class ListBoardPinsFlow implements Flow<ListBoardPinsInput> {
  private readonly complete = new CompleteListBoardPins();
  private readonly read;
  /** Bind the required static connection. */ constructor(connection: Connection) {
    if (connection.reference.name !== ConnectionName) throw new TypeError('Pins connection name differs');
    this.read = newListBoardPinsStep<ListBoardPinsInput>({
      stepType: 'CallListBoardPins',
      annotations: {
        groupId: 'provider',
        groupLabel: 'Pinterest',
        explanation: 'List one page of Pins on a board.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      listed: this.complete,
    });
  }
  /** Stable Flow identity. */ getFlowType(): string {
    return 'PinterestListBoardPinsTypeScript';
  }
  /** Register the provider and completion Steps. */ getSteps(): StepList<ListBoardPinsInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
  /** Register the persisted provider result. */ getPersistenceSchema(): PersistenceSchema {
    return { attributes: [resultAttribute] };
  }
}

// dex:group group-id:result group-label:"Result"
// dex:explanation text:"Persist the query result and complete the Flow."
class CompleteListBoardPins implements Step<QueryResult<PinsPage>> {
  readonly inputCodec = jsonCodec<QueryResult<PinsPage>>();
  getStepType(): string {
    return 'CompleteListBoardPins';
  }
  execute(context: Context, result: QueryResult<PinsPage>): StepDecision {
    resultAttribute.set(context, result.value);
    return gracefulComplete(result.value);
  }
}
