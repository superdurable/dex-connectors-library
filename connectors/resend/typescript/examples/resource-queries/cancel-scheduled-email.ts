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
  newCancelScheduledEmailStep,
  type Connection,
  type CancelScheduledEmailInput,
  exactIntegerJSONCodec,
  type EmailReference,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Cancel scheduled email in Resend. */
export class CancelScheduledEmailFlow implements Flow<CancelScheduledEmailInput> {
  private readonly complete = new ReturnCancelScheduledEmail();
  private readonly action;
  constructor(connection: Connection) {
    this.action = newCancelScheduledEmailStep<CancelScheduledEmailInput>({
      stepType: 'CancelScheduledEmail',
      annotations: {
        groupId: 'cancel-scheduled-email',
        groupLabel: 'Resend',
        explanation: 'Cancel scheduled email in Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      cancelled: new StepRef('ReturnCancelScheduledEmail'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendCancelScheduledEmail';
  }
  getSteps(): StepList<CancelScheduledEmailInput> {
    return StepList.startStep(this.action).otherSteps(this.complete);
  }
}

// dex:group group-id:cancel-scheduled-email group-label:"Resend"
// dex:explanation text:"Return the projected EmailReference."
class ReturnCancelScheduledEmail implements Step<MutationResult<EmailReference>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<EmailReference>>();
  getStepType(): string {
    return 'ReturnCancelScheduledEmail';
  }
  execute(_context: Context, result: MutationResult<EmailReference>): StepDecision {
    return gracefulComplete(result.value);
  }
}
