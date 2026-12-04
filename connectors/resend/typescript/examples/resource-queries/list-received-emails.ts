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
  newListReceivedEmailsStep,
  type Connection,
  type ListReceivedEmailsInput,
  exactIntegerJSONCodec,
  type ReceivedEmailPage,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** List received emails from Resend. */
export class ListReceivedEmailsFlow implements Flow<ListReceivedEmailsInput> {
  private readonly complete = new ReturnListReceivedEmails();
  private readonly read;
  constructor(connection: Connection) {
    this.read = newListReceivedEmailsStep<ListReceivedEmailsInput>({
      stepType: 'ListReceivedEmails',
      annotations: {
        groupId: 'list-received-emails',
        groupLabel: 'Resend',
        explanation: 'List received emails from Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      listed: new StepRef('ReturnListReceivedEmails'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendListReceivedEmails';
  }
  getSteps(): StepList<ListReceivedEmailsInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
}

// dex:group group-id:list-received-emails group-label:"Resend"
// dex:explanation text:"Return the projected ReceivedEmailPage."
class ReturnListReceivedEmails implements Step<QueryResult<ReceivedEmailPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<ReceivedEmailPage>>();
  getStepType(): string {
    return 'ReturnListReceivedEmails';
  }
  execute(_context: Context, result: QueryResult<ReceivedEmailPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}
