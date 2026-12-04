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
  newUpdateWebhookStep,
  type Connection,
  type UpdateWebhookInput,
  exactIntegerJSONCodec,
  type WebhookReference,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Update webhook in Resend. */
export class UpdateWebhookFlow implements Flow<UpdateWebhookInput> {
  private readonly complete = new ReturnUpdateWebhook();
  private readonly action;
  constructor(connection: Connection) {
    this.action = newUpdateWebhookStep<UpdateWebhookInput>({
      stepType: 'UpdateWebhook',
      annotations: {
        groupId: 'update-webhook',
        groupLabel: 'Resend',
        explanation: 'Update webhook in Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      updated: new StepRef('ReturnUpdateWebhook'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendUpdateWebhook';
  }
  getSteps(): StepList<UpdateWebhookInput> {
    return StepList.startStep(this.action).otherSteps(this.complete);
  }
}

// dex:group group-id:update-webhook group-label:"Resend"
// dex:explanation text:"Return the projected WebhookReference."
class ReturnUpdateWebhook implements Step<MutationResult<WebhookReference>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<WebhookReference>>();
  getStepType(): string {
    return 'ReturnUpdateWebhook';
  }
  execute(_context: Context, result: MutationResult<WebhookReference>): StepDecision {
    return gracefulComplete(result.value);
  }
}
