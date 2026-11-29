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
  newListWebhookEventsStep,
  type Connection,
  type ListWebhookEventsInput,
  type WebhookEventPage,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** List webhook events from Resend. */
export class ListWebhookEventsFlow implements Flow<ListWebhookEventsInput> {
  private readonly complete = new ReturnListWebhookEvents();
  private readonly read;
  constructor(connection: Connection) {
    this.read = newListWebhookEventsStep<ListWebhookEventsInput>({
      stepType: 'ListWebhookEvents',
      annotations: {
        groupId: 'list-webhook-events',
        groupLabel: 'Resend',
        explanation: 'List webhook events from Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      listed: new StepRef('ReturnListWebhookEvents'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendListWebhookEvents';
  }
  getSteps(): StepList<ListWebhookEventsInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
}

// dex:group group-id:list-webhook-events group-label:"Resend"
// dex:explanation text:"Return the projected WebhookEventPage."
class ReturnListWebhookEvents implements Step<QueryResult<WebhookEventPage>> {
  getStepType(): string {
    return 'ReturnListWebhookEvents';
  }
  execute(_context: Context, result: QueryResult<WebhookEventPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}
