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
  newGetReceivedEmailAttachmentStep,
  type Connection,
  type GetReceivedEmailAttachmentInput,
  exactIntegerJSONCodec,
  type EmailAttachment,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Get received email attachment from Resend. */
export class GetReceivedEmailAttachmentFlow implements Flow<GetReceivedEmailAttachmentInput> {
  private readonly complete = new ReturnGetReceivedEmailAttachment();
  private readonly read;
  constructor(connection: Connection) {
    this.read = newGetReceivedEmailAttachmentStep<GetReceivedEmailAttachmentInput>({
      stepType: 'GetReceivedEmailAttachment',
      annotations: {
        groupId: 'get-received-email-attachment',
        groupLabel: 'Resend',
        explanation: 'Get received email attachment from Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      found: new StepRef('ReturnGetReceivedEmailAttachment'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendGetReceivedEmailAttachment';
  }
  getSteps(): StepList<GetReceivedEmailAttachmentInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
}

// dex:group group-id:get-received-email-attachment group-label:"Resend"
// dex:explanation text:"Return the projected EmailAttachment."
class ReturnGetReceivedEmailAttachment implements Step<QueryResult<EmailAttachment>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<EmailAttachment>>();
  getStepType(): string {
    return 'ReturnGetReceivedEmailAttachment';
  }
  execute(_context: Context, result: QueryResult<EmailAttachment>): StepDecision {
    return gracefulComplete(result.value);
  }
}
