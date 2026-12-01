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
  newGetPinStep,
  type Connection,
  type GetPinInput,
  type Pin,
} from '@superdurable/connector-pinterest';

/** Static Dex Web connection for the Pins example. */
export const ConnectionName = 'pinterest';
const resultAttribute = new Attribute<Pin>('pinterest-typescript-getPin', jsonCodec<Pin>());

/** Read one Pin, its board ID, and its title. */
export class GetPinFlow implements Flow<GetPinInput> {
  private readonly complete = new CompleteGetPin();
  private readonly read;
  /** Bind the required static connection. */ constructor(connection: Connection) {
    if (connection.reference.name !== ConnectionName) throw new TypeError('Pins connection name differs');
    this.read = newGetPinStep<GetPinInput>({
      stepType: 'CallGetPin',
      annotations: {
        groupId: 'provider',
        groupLabel: 'Pinterest',
        explanation: 'Read one Pin, its board ID, and its title.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      found: this.complete,
    });
  }
  /** Stable Flow identity. */ getFlowType(): string {
    return 'PinterestGetPinTypeScript';
  }
  /** Register the provider and completion Steps. */ getSteps(): StepList<GetPinInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
  /** Register the persisted provider result. */ getPersistenceSchema(): PersistenceSchema {
    return { attributes: [resultAttribute] };
  }
}

// dex:group group-id:result group-label:"Result"
// dex:explanation text:"Persist the query result and complete the Flow."
class CompleteGetPin implements Step<QueryResult<Pin>> {
  readonly inputCodec = jsonCodec<QueryResult<Pin>>();
  getStepType(): string {
    return 'CompleteGetPin';
  }
  execute(context: Context, result: QueryResult<Pin>): StepDecision {
    resultAttribute.set(context, result.value);
    return gracefulComplete(result.value);
  }
}
