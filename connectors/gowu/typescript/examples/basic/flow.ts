// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { Attribute, StepList, StepRef, gracefulComplete, jsonCodec, type Context, type Flow, type PersistenceSchema, type Step, type StepDecision } from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import { newGetAccessClientStep, type Connection, type GetAccessClientInput, type AccessClientResult } from '@superdurable/connector-gowu';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'gowu';
const resultAttribute = new Attribute<AccessClientResult>('gowu-result', jsonCodec<AccessClientResult>());

/** Query Gowu through a typed connector Step. */
export class GowuInspectionFlow implements Flow<GetAccessClientInput> {
  private readonly complete = new CompleteInspection();
  private readonly read;

  /** Bind one named provider connection. */
  constructor(connection: Connection) {
    if (connection.reference.name !== ConnectionName) throw new TypeError('Gowu connection name differs');
    this.read = newGetAccessClientStep<GetAccessClientInput>({
      stepType: 'CallGetAccessClient',
      annotations: { groupId: 'provider', groupLabel: 'Gowu', explanation: 'Read provider data through Gowu.' },
      connection, connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: new StepRef('CompleteGowu'),
    });
  }

  /** Return the stable Flow identity. */ getFlowType(): string { return 'GowuInspectionTypeScript'; }
  /** Register provider and completion Steps. */ getSteps(): StepList<GetAccessClientInput> { return StepList.startStep(this.read).otherSteps(this.complete); }
  /** Persist the selected provider result. */ getPersistenceSchema(): PersistenceSchema { return { attributes: [resultAttribute] }; }
}

// dex:group group-id:result group-label:"Result"
// dex:explanation text:"Persist the selected provider result and complete the Flow."
class CompleteInspection implements Step<QueryResult<AccessClientResult>> {
  /** Return the stable Step identity. */ getStepType(): string { return 'CompleteGowu'; }
  /** Persist the Query result. */
  execute(context: Context, result: QueryResult<AccessClientResult>): StepDecision {
    resultAttribute.set(context, result.value);
    return gracefulComplete(result.value);
  }
}
