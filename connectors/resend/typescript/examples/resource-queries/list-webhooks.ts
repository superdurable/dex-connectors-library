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
  newListWebhooksStep,
  type Connection,
  type ListWebhooksInput,
  type WebhookPage,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** List webhooks from Resend. */
export class ListWebhooksFlow implements Flow<ListWebhooksInput> {
  private readonly complete = new ReturnListWebhooks();
  private readonly read;
  constructor(connection: Connection) {
    this.read = newListWebhooksStep<ListWebhooksInput>({
      stepType: 'ListWebhooks',
      annotations: {
        groupId: 'list-webhooks',
        groupLabel: 'Resend',
        explanation: 'List webhooks from Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      listed: new StepRef('ReturnListWebhooks'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendListWebhooks';
  }
  getSteps(): StepList<ListWebhooksInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
}

// dex:group group-id:list-webhooks group-label:"Resend"
// dex:explanation text:"Return the projected WebhookPage."
class ReturnListWebhooks implements Step<QueryResult<WebhookPage>> {
  getStepType(): string {
    return 'ReturnListWebhooks';
  }
  execute(_context: Context, result: QueryResult<WebhookPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}
