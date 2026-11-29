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
  newVerifyDomainClaimStep,
  type Connection,
  type VerifyDomainClaimInput,
  exactIntegerJSONCodec,
  type DomainClaim,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Verify domain claim in Resend. */
export class VerifyDomainClaimFlow implements Flow<VerifyDomainClaimInput> {
  private readonly complete = new ReturnVerifyDomainClaim();
  private readonly action;
  constructor(connection: Connection) {
    this.action = newVerifyDomainClaimStep<VerifyDomainClaimInput>({
      stepType: 'VerifyDomainClaim',
      annotations: {
        groupId: 'verify-domain-claim',
        groupLabel: 'Resend',
        explanation: 'Verify domain claim in Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      verificationStarted: new StepRef('ReturnVerifyDomainClaim'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendVerifyDomainClaim';
  }
  getSteps(): StepList<VerifyDomainClaimInput> {
    return StepList.startStep(this.action).otherSteps(this.complete);
  }
}

// dex:group group-id:verify-domain-claim group-label:"Resend"
// dex:explanation text:"Return the projected DomainClaim."
class ReturnVerifyDomainClaim implements Step<MutationResult<DomainClaim>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<DomainClaim>>();
  getStepType(): string {
    return 'ReturnVerifyDomainClaim';
  }
  execute(_context: Context, result: MutationResult<DomainClaim>): StepDecision {
    return gracefulComplete(result.value);
  }
}
