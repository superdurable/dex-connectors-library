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
  newCreateDomainClaimStep,
  type Connection,
  type CreateDomainClaimInput,
  exactIntegerJSONCodec,
  type DomainClaim,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Create domain claim in Resend. */
export class CreateDomainClaimFlow implements Flow<CreateDomainClaimInput> {
  private readonly complete = new ReturnCreateDomainClaim();
  private readonly action;
  constructor(connection: Connection) {
    this.action = newCreateDomainClaimStep<CreateDomainClaimInput>({
      stepType: 'CreateDomainClaim',
      annotations: {
        groupId: 'create-domain-claim',
        groupLabel: 'Resend',
        explanation: 'Create domain claim in Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      created: new StepRef('ReturnCreateDomainClaim'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendCreateDomainClaim';
  }
  getSteps(): StepList<CreateDomainClaimInput> {
    return StepList.startStep(this.action).otherSteps(this.complete);
  }
}

// dex:group group-id:create-domain-claim group-label:"Resend"
// dex:explanation text:"Return the projected DomainClaim."
class ReturnCreateDomainClaim implements Step<MutationResult<DomainClaim>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<DomainClaim>>();
  getStepType(): string {
    return 'ReturnCreateDomainClaim';
  }
  execute(_context: Context, result: MutationResult<DomainClaim>): StepDecision {
    return gracefulComplete(result.value);
  }
}
