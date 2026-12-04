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
  newReplayWebhookEventStep,
  type Connection,
  type ReplayWebhookEventInput,
  exactIntegerJSONCodec,
  type WebhookEvent,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Replay webhook event in Resend. */
export class ReplayWebhookEventFlow implements Flow<ReplayWebhookEventInput> {
  private readonly complete = new ReturnReplayWebhookEvent();
  private readonly action;
  constructor(connection: Connection) {
    this.action = newReplayWebhookEventStep<ReplayWebhookEventInput>({
      stepType: 'ReplayWebhookEvent',
      annotations: {
        groupId: 'replay-webhook-event',
        groupLabel: 'Resend',
        explanation: 'Replay webhook event in Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      replayed: new StepRef('ReturnReplayWebhookEvent'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendReplayWebhookEvent';
  }
  getSteps(): StepList<ReplayWebhookEventInput> {
    return StepList.startStep(this.action).otherSteps(this.complete);
  }
}

// dex:group group-id:replay-webhook-event group-label:"Resend"
// dex:explanation text:"Return the projected WebhookEvent."
class ReturnReplayWebhookEvent implements Step<MutationResult<WebhookEvent>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<WebhookEvent>>();
  getStepType(): string {
    return 'ReturnReplayWebhookEvent';
  }
  execute(_context: Context, result: MutationResult<WebhookEvent>): StepDecision {
    return gracefulComplete(result.value);
  }
}
