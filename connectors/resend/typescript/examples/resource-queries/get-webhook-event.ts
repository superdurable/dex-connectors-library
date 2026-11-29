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
import type { QueryResult } from '@superdurable/connectors-sdk';
import {
  newGetWebhookEventStep,
  type Connection,
  type GetWebhookEventInput,
  type WebhookEvent,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Get webhook event from Resend. */
export class GetWebhookEventFlow implements Flow<GetWebhookEventInput> {
  private readonly complete = new ReturnGetWebhookEvent();
  private readonly read;
  constructor(connection: Connection) {
    this.read = newGetWebhookEventStep<GetWebhookEventInput>({
      stepType: 'GetWebhookEvent',
      annotations: {
        groupId: 'get-webhook-event',
        groupLabel: 'Resend',
        explanation: 'Get webhook event from Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      found: new StepRef('ReturnGetWebhookEvent'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendGetWebhookEvent';
  }
  getSteps(): StepList<GetWebhookEventInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
}

// dex:group group-id:get-webhook-event group-label:"Resend"
// dex:explanation text:"Return the projected WebhookEvent."
class ReturnGetWebhookEvent implements Step<QueryResult<WebhookEvent>> {
  getStepType(): string {
    return 'ReturnGetWebhookEvent';
  }
  execute(_context: Context, result: QueryResult<WebhookEvent>): StepDecision {
    return gracefulComplete(result.value);
  }
}
