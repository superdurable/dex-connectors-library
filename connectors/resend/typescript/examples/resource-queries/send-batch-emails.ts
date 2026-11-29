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
  newSendBatchEmailsStep,
  type Connection,
  type SendBatchEmailsInput,
  exactIntegerJSONCodec,
  type SentEmailPage,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Send an ordered email batch through Resend. */
export class SendBatchEmailsFlow implements Flow<SendBatchEmailsInput> {
  private readonly complete = new ReturnSendBatchEmails();
  private readonly action;
  constructor(connection: Connection) {
    this.action = newSendBatchEmailsStep<SendBatchEmailsInput>({
      stepType: 'SendBatchEmails',
      annotations: {
        groupId: 'send-batch-emails',
        groupLabel: 'Resend',
        explanation: 'Send an ordered email batch through Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      sent: new StepRef('ReturnSendBatchEmails'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendSendBatchEmails';
  }
  getSteps(): StepList<SendBatchEmailsInput> {
    return StepList.startStep(this.action).otherSteps(this.complete);
  }
}

// dex:group group-id:send-batch-emails group-label:"Resend"
// dex:explanation text:"Return the projected SentEmailPage."
class ReturnSendBatchEmails implements Step<MutationResult<SentEmailPage>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<SentEmailPage>>();
  getStepType(): string {
    return 'ReturnSendBatchEmails';
  }
  execute(_context: Context, result: MutationResult<SentEmailPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}
