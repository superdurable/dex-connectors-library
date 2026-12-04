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
  newSendInboxDraftStep,
  type Connection,
  type SendInboxDraftInput,
  exactIntegerJSONCodec,
  type SentInboxDraft,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Send inbox draft in Resend. */
export class SendInboxDraftFlow implements Flow<SendInboxDraftInput> {
  private readonly complete = new ReturnSendInboxDraft();
  private readonly action;
  constructor(connection: Connection) {
    this.action = newSendInboxDraftStep<SendInboxDraftInput>({
      stepType: 'SendInboxDraft',
      annotations: {
        groupId: 'send-inbox-draft',
        groupLabel: 'Resend',
        explanation: 'Send inbox draft in Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      sent: new StepRef('ReturnSendInboxDraft'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendSendInboxDraft';
  }
  getSteps(): StepList<SendInboxDraftInput> {
    return StepList.startStep(this.action).otherSteps(this.complete);
  }
}

// dex:group group-id:send-inbox-draft group-label:"Resend"
// dex:explanation text:"Return the projected SentInboxDraft."
class ReturnSendInboxDraft implements Step<MutationResult<SentInboxDraft>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<SentInboxDraft>>();
  getStepType(): string {
    return 'ReturnSendInboxDraft';
  }
  execute(_context: Context, result: MutationResult<SentInboxDraft>): StepDecision {
    return gracefulComplete(result.value);
  }
}
