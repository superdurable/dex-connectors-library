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
  newUpdateScheduledEmailStep,
  type Connection,
  type UpdateScheduledEmailInput,
  exactIntegerJSONCodec,
  type EmailReference,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Update scheduled email in Resend. */
export class UpdateScheduledEmailFlow implements Flow<UpdateScheduledEmailInput> {
  private readonly complete = new ReturnUpdateScheduledEmail();
  private readonly action;
  constructor(connection: Connection) {
    this.action = newUpdateScheduledEmailStep<UpdateScheduledEmailInput>({
      stepType: 'UpdateScheduledEmail',
      annotations: {
        groupId: 'update-scheduled-email',
        groupLabel: 'Resend',
        explanation: 'Update scheduled email in Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      updated: new StepRef('ReturnUpdateScheduledEmail'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendUpdateScheduledEmail';
  }
  getSteps(): StepList<UpdateScheduledEmailInput> {
    return StepList.startStep(this.action).otherSteps(this.complete);
  }
}

// dex:group group-id:update-scheduled-email group-label:"Resend"
// dex:explanation text:"Return the projected EmailReference."
class ReturnUpdateScheduledEmail implements Step<MutationResult<EmailReference>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<EmailReference>>();
  getStepType(): string {
    return 'ReturnUpdateScheduledEmail';
  }
  execute(_context: Context, result: MutationResult<EmailReference>): StepDecision {
    return gracefulComplete(result.value);
  }
}
