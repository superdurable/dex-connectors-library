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
  newVerifyDomainStep,
  type Connection,
  type VerifyDomainInput,
  exactIntegerJSONCodec,
  type DomainReference,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Verify domain in Resend. */
export class VerifyDomainFlow implements Flow<VerifyDomainInput> {
  private readonly complete = new ReturnVerifyDomain();
  private readonly action;
  constructor(connection: Connection) {
    this.action = newVerifyDomainStep<VerifyDomainInput>({
      stepType: 'VerifyDomain',
      annotations: {
        groupId: 'verify-domain',
        groupLabel: 'Resend',
        explanation: 'Verify domain in Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      verificationStarted: new StepRef('ReturnVerifyDomain'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendVerifyDomain';
  }
  getSteps(): StepList<VerifyDomainInput> {
    return StepList.startStep(this.action).otherSteps(this.complete);
  }
}

// dex:group group-id:verify-domain group-label:"Resend"
// dex:explanation text:"Return the projected DomainReference."
class ReturnVerifyDomain implements Step<MutationResult<DomainReference>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<DomainReference>>();
  getStepType(): string {
    return 'ReturnVerifyDomain';
  }
  execute(_context: Context, result: MutationResult<DomainReference>): StepDecision {
    return gracefulComplete(result.value);
  }
}
