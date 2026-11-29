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
  newListEmailsStep,
  type Connection,
  type ListEmailsInput,
  type EmailPage,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** List emails from Resend. */
export class ListEmailsFlow implements Flow<ListEmailsInput> {
  private readonly complete = new ReturnListEmails();
  private readonly read;
  constructor(connection: Connection) {
    this.read = newListEmailsStep<ListEmailsInput>({
      stepType: 'ListEmails',
      annotations: { groupId: 'list-emails', groupLabel: 'Resend', explanation: 'List emails from Resend.' },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      listed: new StepRef('ReturnListEmails'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendListEmails';
  }
  getSteps(): StepList<ListEmailsInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
}

// dex:group group-id:list-emails group-label:"Resend"
// dex:explanation text:"Return the projected EmailPage."
class ReturnListEmails implements Step<QueryResult<EmailPage>> {
  getStepType(): string {
    return 'ReturnListEmails';
  }
  execute(_context: Context, result: QueryResult<EmailPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}
