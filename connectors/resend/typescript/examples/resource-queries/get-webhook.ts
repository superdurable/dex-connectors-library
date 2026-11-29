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
  newGetWebhookStep,
  type Connection,
  type GetWebhookInput,
  type Webhook,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Get webhook from Resend. */
export class GetWebhookFlow implements Flow<GetWebhookInput> {
  private readonly complete = new ReturnGetWebhook();
  private readonly read;
  constructor(connection: Connection) {
    this.read = newGetWebhookStep<GetWebhookInput>({
      stepType: 'GetWebhook',
      annotations: { groupId: 'get-webhook', groupLabel: 'Resend', explanation: 'Get webhook from Resend.' },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      found: new StepRef('ReturnGetWebhook'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendGetWebhook';
  }
  getSteps(): StepList<GetWebhookInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
}

// dex:group group-id:get-webhook group-label:"Resend"
// dex:explanation text:"Return the projected Webhook."
class ReturnGetWebhook implements Step<QueryResult<Webhook>> {
  getStepType(): string {
    return 'ReturnGetWebhook';
  }
  execute(_context: Context, result: QueryResult<Webhook>): StepDecision {
    return gracefulComplete(result.value);
  }
}
