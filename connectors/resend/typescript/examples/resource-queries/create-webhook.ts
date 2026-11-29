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
  newCreateWebhookStep,
  type Connection,
  type CreateWebhookInput,
  exactIntegerJSONCodec,
  type WebhookReference,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Create webhook in Resend. */
export class CreateWebhookFlow implements Flow<CreateWebhookInput> {
  private readonly complete = new ReturnCreateWebhook();
  private readonly action;
  constructor(connection: Connection) {
    this.action = newCreateWebhookStep<CreateWebhookInput>({
      stepType: 'CreateWebhook',
      annotations: {
        groupId: 'create-webhook',
        groupLabel: 'Resend',
        explanation: 'Create webhook in Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      created: new StepRef('ReturnCreateWebhook'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendCreateWebhook';
  }
  getSteps(): StepList<CreateWebhookInput> {
    return StepList.startStep(this.action).otherSteps(this.complete);
  }
}

// dex:group group-id:create-webhook group-label:"Resend"
// dex:explanation text:"Return the projected WebhookReference."
class ReturnCreateWebhook implements Step<MutationResult<WebhookReference>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<WebhookReference>>();
  getStepType(): string {
    return 'ReturnCreateWebhook';
  }
  execute(_context: Context, result: MutationResult<WebhookReference>): StepDecision {
    return gracefulComplete(result.value);
  }
}
