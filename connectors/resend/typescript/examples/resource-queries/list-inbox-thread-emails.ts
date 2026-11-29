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
  newListInboxThreadEmailsStep,
  type Connection,
  type ListInboxThreadEmailsInput,
  type InboxThreadEmailPage,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** List inbox thread emails from Resend. */
export class ListInboxThreadEmailsFlow implements Flow<ListInboxThreadEmailsInput> {
  private readonly complete = new ReturnListInboxThreadEmails();
  private readonly read;
  constructor(connection: Connection) {
    this.read = newListInboxThreadEmailsStep<ListInboxThreadEmailsInput>({
      stepType: 'ListInboxThreadEmails',
      annotations: {
        groupId: 'list-inbox-thread-emails',
        groupLabel: 'Resend',
        explanation: 'List inbox thread emails from Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      listed: new StepRef('ReturnListInboxThreadEmails'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendListInboxThreadEmails';
  }
  getSteps(): StepList<ListInboxThreadEmailsInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
}

// dex:group group-id:list-inbox-thread-emails group-label:"Resend"
// dex:explanation text:"Return the projected InboxThreadEmailPage."
class ReturnListInboxThreadEmails implements Step<QueryResult<InboxThreadEmailPage>> {
  getStepType(): string {
    return 'ReturnListInboxThreadEmails';
  }
  execute(_context: Context, result: QueryResult<InboxThreadEmailPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}
