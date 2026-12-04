// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  StepList,
  StepRef,
  gracefulComplete,
  type Context,
  type Flow,
  type Step,
  type StepDecision,
} from '@superdurable/dex';
import type { MutationResult } from '@superdurable/connectors-sdk';
import {
  newUpdateDomainStep,
  type Connection,
  type UpdateDomainInput,
  exactIntegerJSONCodec,
  type DomainReference,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Update domain in Resend. */
export class UpdateDomainFlow implements Flow<UpdateDomainInput> {
  private readonly complete = new ReturnUpdateDomain();
  private readonly action;
  constructor(connection: Connection) {
    this.action = newUpdateDomainStep<UpdateDomainInput>({
      stepType: 'UpdateDomain',
      annotations: {
        groupId: 'update-domain',
        groupLabel: 'Resend',
        explanation: 'Update domain in Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      updated: new StepRef('ReturnUpdateDomain'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendUpdateDomain';
  }
  getSteps(): StepList<UpdateDomainInput> {
    return StepList.startStep(this.action).otherSteps(this.complete);
  }
}

// dex:group group-id:update-domain group-label:"Resend"
// dex:explanation text:"Return the projected DomainReference."
class ReturnUpdateDomain implements Step<MutationResult<DomainReference>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<DomainReference>>();
  getStepType(): string {
    return 'ReturnUpdateDomain';
  }
  execute(_context: Context, result: MutationResult<DomainReference>): StepDecision {
    return gracefulComplete(result.value);
  }
}
