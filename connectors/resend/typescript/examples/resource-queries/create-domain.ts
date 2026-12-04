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
  newCreateDomainStep,
  type Connection,
  type CreateDomainInput,
  exactIntegerJSONCodec,
  type DomainReference,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Create domain in Resend. */
export class CreateDomainFlow implements Flow<CreateDomainInput> {
  private readonly complete = new ReturnCreateDomain();
  private readonly action;
  constructor(connection: Connection) {
    this.action = newCreateDomainStep<CreateDomainInput>({
      stepType: 'CreateDomain',
      annotations: {
        groupId: 'create-domain',
        groupLabel: 'Resend',
        explanation: 'Create domain in Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      created: new StepRef('ReturnCreateDomain'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendCreateDomain';
  }
  getSteps(): StepList<CreateDomainInput> {
    return StepList.startStep(this.action).otherSteps(this.complete);
  }
}

// dex:group group-id:create-domain group-label:"Resend"
// dex:explanation text:"Return the projected DomainReference."
class ReturnCreateDomain implements Step<MutationResult<DomainReference>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<DomainReference>>();
  getStepType(): string {
    return 'ReturnCreateDomain';
  }
  execute(_context: Context, result: MutationResult<DomainReference>): StepDecision {
    return gracefulComplete(result.value);
  }
}
