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
  newListEmailAttachmentsStep,
  type Connection,
  type ListEmailAttachmentsInput,
  exactIntegerJSONCodec,
  type EmailAttachmentPage,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** List email attachments from Resend. */
export class ListEmailAttachmentsFlow implements Flow<ListEmailAttachmentsInput> {
  private readonly complete = new ReturnListEmailAttachments();
  private readonly read;
  constructor(connection: Connection) {
    this.read = newListEmailAttachmentsStep<ListEmailAttachmentsInput>({
      stepType: 'ListEmailAttachments',
      annotations: {
        groupId: 'list-email-attachments',
        groupLabel: 'Resend',
        explanation: 'List email attachments from Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      listed: new StepRef('ReturnListEmailAttachments'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendListEmailAttachments';
  }
  getSteps(): StepList<ListEmailAttachmentsInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
}

// dex:group group-id:list-email-attachments group-label:"Resend"
// dex:explanation text:"Return the projected EmailAttachmentPage."
class ReturnListEmailAttachments implements Step<QueryResult<EmailAttachmentPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<EmailAttachmentPage>>();
  getStepType(): string {
    return 'ReturnListEmailAttachments';
  }
  execute(_context: Context, result: QueryResult<EmailAttachmentPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}
