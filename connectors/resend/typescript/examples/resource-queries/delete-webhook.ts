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
  newDeleteWebhookStep,
  type Connection,
  type DeleteWebhookInput,
  exactIntegerJSONCodec,
  type DeletedWebhook,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Delete webhook in Resend. */
export class DeleteWebhookFlow implements Flow<DeleteWebhookInput> {
  private readonly complete = new ReturnDeleteWebhook();
  private readonly deletion;
  constructor(connection: Connection) {
    this.deletion = newDeleteWebhookStep<DeleteWebhookInput>({
      stepType: 'DeleteWebhook',
      annotations: {
        groupId: 'delete-webhook',
        groupLabel: 'Resend',
        explanation: 'Delete webhook in Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      deleted: new StepRef('ReturnDeleteWebhook'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendDeleteWebhook';
  }
  getSteps(): StepList<DeleteWebhookInput> {
    return StepList.startStep(this.deletion).otherSteps(this.complete);
  }
}

// dex:group group-id:delete-webhook group-label:"Resend"
// dex:explanation text:"Return the projected DeletedWebhook."
class ReturnDeleteWebhook implements Step<MutationResult<DeletedWebhook>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<DeletedWebhook>>();
  getStepType(): string {
    return 'ReturnDeleteWebhook';
  }
  execute(_context: Context, result: MutationResult<DeletedWebhook>): StepDecision {
    return gracefulComplete(result.value);
  }
}
