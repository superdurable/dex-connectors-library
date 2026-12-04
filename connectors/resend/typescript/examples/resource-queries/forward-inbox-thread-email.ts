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
  newForwardInboxThreadEmailStep,
  type Connection,
  type ForwardInboxThreadEmailInput,
  exactIntegerJSONCodec,
  type SentInboxThreadEmail,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Forward inbox thread email in Resend. */
export class ForwardInboxThreadEmailFlow implements Flow<ForwardInboxThreadEmailInput> {
  private readonly complete = new ReturnForwardInboxThreadEmail();
  private readonly action;
  constructor(connection: Connection) {
    this.action = newForwardInboxThreadEmailStep<ForwardInboxThreadEmailInput>({
      stepType: 'ForwardInboxThreadEmail',
      annotations: {
        groupId: 'forward-inbox-thread-email',
        groupLabel: 'Resend',
        explanation: 'Forward inbox thread email in Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      sent: new StepRef('ReturnForwardInboxThreadEmail'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendForwardInboxThreadEmail';
  }
  getSteps(): StepList<ForwardInboxThreadEmailInput> {
    return StepList.startStep(this.action).otherSteps(this.complete);
  }
}

// dex:group group-id:forward-inbox-thread-email group-label:"Resend"
// dex:explanation text:"Return the projected SentInboxThreadEmail."
class ReturnForwardInboxThreadEmail implements Step<MutationResult<SentInboxThreadEmail>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<SentInboxThreadEmail>>();
  getStepType(): string {
    return 'ReturnForwardInboxThreadEmail';
  }
  execute(_context: Context, result: MutationResult<SentInboxThreadEmail>): StepDecision {
    return gracefulComplete(result.value);
  }
}
