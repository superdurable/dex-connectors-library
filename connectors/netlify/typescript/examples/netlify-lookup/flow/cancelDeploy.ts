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
import type { MutationResult } from '@superdurable/connectors-sdk';
import {
  newCancelDeployStep,
  type Connection,
  type CancelDeployInput,
  type Deploy,
} from '@superdurable/connector-netlify';

/** Static Dex Web connection for the Netlify example. */
export const ConnectionName = 'netlify';
const resultAttribute = new Attribute<Deploy>('netlify-typescript-cancelDeploy', jsonCodec<Deploy>());

/** Cancel the selected Netlify deploy. */
export class CancelDeployFlow implements Flow<CancelDeployInput> {
  private readonly complete = new CompleteCancelDeploy();
  private readonly operationStep;
  /** Bind the required static connection. */ constructor(connection: Connection) {
    if (connection.reference.name !== ConnectionName) throw new TypeError('Netlify connection name differs');
    this.operationStep = newCancelDeployStep<CancelDeployInput>({
      stepType: 'CallCancelDeploy',
      annotations: {
        groupId: 'provider',
        groupLabel: 'Netlify',
        explanation: 'Cancel the selected Netlify deploy.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      cancelled: this.complete,
    });
  }
  /** Stable Flow identity. */ getFlowType(): string {
    return 'NetlifyCancelDeployTypeScript';
  }
  /** Register the provider and completion Steps. */ getSteps(): StepList<CancelDeployInput> {
    return StepList.startStep(this.operationStep).otherSteps(this.complete);
  }
  /** Register the persisted provider result. */ getPersistenceSchema(): PersistenceSchema {
    return { attributes: [resultAttribute] };
  }
}

// dex:group group-id:result group-label:"Result"
// dex:explanation text:"Persist the mutation result and complete the Flow."
class CompleteCancelDeploy implements Step<MutationResult<Deploy>> {
  readonly inputCodec = jsonCodec<MutationResult<Deploy>>();
  getStepType(): string {
    return 'CompleteCancelDeploy';
  }
  execute(context: Context, result: MutationResult<Deploy>): StepDecision {
    resultAttribute.set(context, result.value);
    return gracefulComplete(result.value);
  }
}
