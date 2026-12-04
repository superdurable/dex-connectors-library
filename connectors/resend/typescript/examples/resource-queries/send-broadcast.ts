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
  newSendBroadcastStep,
  type Connection,
  type SendBroadcastInput,
  exactIntegerJSONCodec,
  type BroadcastReference,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Send broadcast in Resend. */
export class SendBroadcastFlow implements Flow<SendBroadcastInput> {
  private readonly complete = new ReturnSendBroadcast();
  private readonly action;
  constructor(connection: Connection) {
    this.action = newSendBroadcastStep<SendBroadcastInput>({
      stepType: 'SendBroadcast',
      annotations: {
        groupId: 'send-broadcast',
        groupLabel: 'Resend',
        explanation: 'Send broadcast in Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      sent: new StepRef('ReturnSendBroadcast'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendSendBroadcast';
  }
  getSteps(): StepList<SendBroadcastInput> {
    return StepList.startStep(this.action).otherSteps(this.complete);
  }
}

// dex:group group-id:send-broadcast group-label:"Resend"
// dex:explanation text:"Return the projected BroadcastReference."
class ReturnSendBroadcast implements Step<MutationResult<BroadcastReference>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<BroadcastReference>>();
  getStepType(): string {
    return 'ReturnSendBroadcast';
  }
  execute(_context: Context, result: MutationResult<BroadcastReference>): StepDecision {
    return gracefulComplete(result.value);
  }
}
