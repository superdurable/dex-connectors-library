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
  newSendEventStep,
  type Connection,
  type SendEventInput,
  exactIntegerJSONCodec,
  type EventSendReference,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Send event in Resend. */
export class SendEventFlow implements Flow<SendEventInput> {
  private readonly complete = new ReturnSendEvent();
  private readonly action;
  constructor(connection: Connection) {
    this.action = newSendEventStep<SendEventInput>({
      stepType: 'SendEvent',
      annotations: {
        groupId: 'send-event',
        groupLabel: 'Resend',
        explanation: 'Send event in Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      sent: new StepRef('ReturnSendEvent'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendSendEvent';
  }
  getSteps(): StepList<SendEventInput> {
    return StepList.startStep(this.action).otherSteps(this.complete);
  }
}

// dex:group group-id:send-event group-label:"Resend"
// dex:explanation text:"Return the projected EventSendReference."
class ReturnSendEvent implements Step<MutationResult<EventSendReference>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<EventSendReference>>();
  getStepType(): string {
    return 'ReturnSendEvent';
  }
  execute(_context: Context, result: MutationResult<EventSendReference>): StepDecision {
    return gracefulComplete(result.value);
  }
}
