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
  newListWebhookEventAttemptsStep,
  type Connection,
  type ListWebhookEventAttemptsInput,
  exactIntegerJSONCodec,
  type WebhookEventAttemptPage,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** List webhook event attempts from Resend. */
export class ListWebhookEventAttemptsFlow implements Flow<ListWebhookEventAttemptsInput> {
  private readonly complete = new ReturnListWebhookEventAttempts();
  private readonly read;
  constructor(connection: Connection) {
    this.read = newListWebhookEventAttemptsStep<ListWebhookEventAttemptsInput>({
      stepType: 'ListWebhookEventAttempts',
      annotations: {
        groupId: 'list-webhook-event-attempts',
        groupLabel: 'Resend',
        explanation: 'List webhook event attempts from Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      listed: new StepRef('ReturnListWebhookEventAttempts'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendListWebhookEventAttempts';
  }
  getSteps(): StepList<ListWebhookEventAttemptsInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
}

// dex:group group-id:list-webhook-event-attempts group-label:"Resend"
// dex:explanation text:"Return the projected WebhookEventAttemptPage."
class ReturnListWebhookEventAttempts implements Step<QueryResult<WebhookEventAttemptPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<WebhookEventAttemptPage>>();
  getStepType(): string {
    return 'ReturnListWebhookEventAttempts';
  }
  execute(_context: Context, result: QueryResult<WebhookEventAttemptPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}
