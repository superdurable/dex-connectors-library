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
  newGetDeployStep,
  type Connection,
  type GetDeployInput,
  type Deploy,
} from '@superdurable/connector-netlify';

/** Static Dex Web connection for the Netlify example. */
export const ConnectionName = 'netlify';
const resultAttribute = new Attribute<Deploy>('netlify-typescript-getDeploy', jsonCodec<Deploy>());

/** Read a deploy belonging to the selected site. */
export class GetDeployFlow implements Flow<GetDeployInput> {
  private readonly complete = new CompleteGetDeploy();
  private readonly operationStep;
  /** Bind the required static connection. */ constructor(connection: Connection) {
    if (connection.reference.name !== ConnectionName) throw new TypeError('Netlify connection name differs');
    this.operationStep = newGetDeployStep<GetDeployInput>({
      stepType: 'CallGetDeploy',
      annotations: {
        groupId: 'provider',
        groupLabel: 'Netlify',
        explanation: 'Read a deploy belonging to the selected site.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      found: this.complete,
    });
  }
  /** Stable Flow identity. */ getFlowType(): string {
    return 'NetlifyGetDeployTypeScript';
  }
  /** Register the provider and completion Steps. */ getSteps(): StepList<GetDeployInput> {
    return StepList.startStep(this.operationStep).otherSteps(this.complete);
  }
  /** Register the persisted provider result. */ getPersistenceSchema(): PersistenceSchema {
    return { attributes: [resultAttribute] };
  }
}

// dex:group group-id:result group-label:"Result"
// dex:explanation text:"Persist the query result and complete the Flow."
class CompleteGetDeploy implements Step<QueryResult<Deploy>> {
  readonly inputCodec = jsonCodec<QueryResult<Deploy>>();
  getStepType(): string {
    return 'CompleteGetDeploy';
  }
  execute(context: Context, result: QueryResult<Deploy>): StepDecision {
    resultAttribute.set(context, result.value);
    return gracefulComplete(result.value);
  }
}
