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
  newReplyInboxThreadEmailStep,
  type Connection,
  type ReplyInboxThreadEmailInput,
  exactIntegerJSONCodec,
  type SentInboxThreadEmail,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Reply inbox thread email in Resend. */
export class ReplyInboxThreadEmailFlow implements Flow<ReplyInboxThreadEmailInput> {
  private readonly complete = new ReturnReplyInboxThreadEmail();
  private readonly action;
  constructor(connection: Connection) {
    this.action = newReplyInboxThreadEmailStep<ReplyInboxThreadEmailInput>({
      stepType: 'ReplyInboxThreadEmail',
      annotations: {
        groupId: 'reply-inbox-thread-email',
        groupLabel: 'Resend',
        explanation: 'Reply inbox thread email in Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      sent: new StepRef('ReturnReplyInboxThreadEmail'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendReplyInboxThreadEmail';
  }
  getSteps(): StepList<ReplyInboxThreadEmailInput> {
    return StepList.startStep(this.action).otherSteps(this.complete);
  }
}

// dex:group group-id:reply-inbox-thread-email group-label:"Resend"
// dex:explanation text:"Return the projected SentInboxThreadEmail."
class ReturnReplyInboxThreadEmail implements Step<MutationResult<SentInboxThreadEmail>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<SentInboxThreadEmail>>();
  getStepType(): string {
    return 'ReturnReplyInboxThreadEmail';
  }
  execute(_context: Context, result: MutationResult<SentInboxThreadEmail>): StepDecision {
    return gracefulComplete(result.value);
  }
}
