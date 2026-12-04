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
  newGetEmailAttachmentStep,
  type Connection,
  type GetEmailAttachmentInput,
  exactIntegerJSONCodec,
  type EmailAttachment,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Get email attachment from Resend. */
export class GetEmailAttachmentFlow implements Flow<GetEmailAttachmentInput> {
  private readonly complete = new ReturnGetEmailAttachment();
  private readonly read;
  constructor(connection: Connection) {
    this.read = newGetEmailAttachmentStep<GetEmailAttachmentInput>({
      stepType: 'GetEmailAttachment',
      annotations: {
        groupId: 'get-email-attachment',
        groupLabel: 'Resend',
        explanation: 'Get email attachment from Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      found: new StepRef('ReturnGetEmailAttachment'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendGetEmailAttachment';
  }
  getSteps(): StepList<GetEmailAttachmentInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
}

// dex:group group-id:get-email-attachment group-label:"Resend"
// dex:explanation text:"Return the projected EmailAttachment."
class ReturnGetEmailAttachment implements Step<QueryResult<EmailAttachment>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<EmailAttachment>>();
  getStepType(): string {
    return 'ReturnGetEmailAttachment';
  }
  execute(_context: Context, result: QueryResult<EmailAttachment>): StepDecision {
    return gracefulComplete(result.value);
  }
}
