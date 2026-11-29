// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  Attribute,
  StepList,
  StepRef,
  gracefulComplete,
  type Context,
  type Flow,
  type PersistenceSchema,
  type Step,
  type StepDecision,
} from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import {
  exactIntegerJSONCodec,
  newListFormsPageStep,
  type Connection,
  type ListFormsPageInput,
  type ListFormsPageOutput,
} from '@superdurable/connector-jinshuju';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'jinshuju';
const resultAttribute = new Attribute<ListFormsPageOutput>(
  'jinshuju-result',
  exactIntegerJSONCodec<ListFormsPageOutput>(),
);

/** Query Jinshuju through a typed connector Step. */
export class JinshujuInspectionFlow implements Flow<ListFormsPageInput> {
  private readonly complete = new CompleteInspection();
  private readonly read;

  /** Bind one named provider connection. */
  constructor(connection: Connection) {
    if (connection.reference.name !== ConnectionName) throw new TypeError('Jinshuju connection name differs');
    this.read = newListFormsPageStep<ListFormsPageInput>({
      stepType: 'CallListFormsPage',
      annotations: {
        groupId: 'provider',
        groupLabel: 'Jinshuju',
        explanation: 'Read provider data through Jinshuju.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      listed: new StepRef('CompleteJinshuju'),
    });
  }

  /** Return the stable Flow identity. */ getFlowType(): string {
    return 'JinshujuInspectionTypeScript';
  }
  /** Register provider and completion Steps. */ getSteps(): StepList<ListFormsPageInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
  /** Persist the selected provider result. */ getPersistenceSchema(): PersistenceSchema {
    return { attributes: [resultAttribute] };
  }
}

// dex:group group-id:result group-label:"Result"
// dex:explanation text:"Persist the selected provider result and complete the Flow."
class CompleteInspection implements Step<QueryResult<ListFormsPageOutput>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<ListFormsPageOutput>>();
  /** Return the stable Step identity. */ getStepType(): string {
    return 'CompleteJinshuju';
  }
  /** Persist the Query result. */
  execute(context: Context, result: QueryResult<ListFormsPageOutput>): StepDecision {
    resultAttribute.set(context, result.value);
    return gracefulComplete(result.value);
  }
}
