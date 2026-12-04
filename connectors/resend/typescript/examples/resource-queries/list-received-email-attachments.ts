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
  newListReceivedEmailAttachmentsStep,
  type Connection,
  type ListReceivedEmailAttachmentsInput,
  exactIntegerJSONCodec,
  type EmailAttachmentPage,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** List received email attachments from Resend. */
export class ListReceivedEmailAttachmentsFlow implements Flow<ListReceivedEmailAttachmentsInput> {
  private readonly complete = new ReturnListReceivedEmailAttachments();
  private readonly read;
  constructor(connection: Connection) {
    this.read = newListReceivedEmailAttachmentsStep<ListReceivedEmailAttachmentsInput>({
      stepType: 'ListReceivedEmailAttachments',
      annotations: {
        groupId: 'list-received-email-attachments',
        groupLabel: 'Resend',
        explanation: 'List received email attachments from Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      listed: new StepRef('ReturnListReceivedEmailAttachments'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendListReceivedEmailAttachments';
  }
  getSteps(): StepList<ListReceivedEmailAttachmentsInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
}

// dex:group group-id:list-received-email-attachments group-label:"Resend"
// dex:explanation text:"Return the projected EmailAttachmentPage."
class ReturnListReceivedEmailAttachments implements Step<QueryResult<EmailAttachmentPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<EmailAttachmentPage>>();
  getStepType(): string {
    return 'ReturnListReceivedEmailAttachments';
  }
  execute(_context: Context, result: QueryResult<EmailAttachmentPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}
