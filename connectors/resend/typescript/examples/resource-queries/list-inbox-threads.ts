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
  newListInboxThreadsStep,
  type Connection,
  type ListInboxThreadsInput,
  exactIntegerJSONCodec,
  type InboxThreadPage,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** List inbox threads from Resend. */
export class ListInboxThreadsFlow implements Flow<ListInboxThreadsInput> {
  private readonly complete = new ReturnListInboxThreads();
  private readonly read;
  constructor(connection: Connection) {
    this.read = newListInboxThreadsStep<ListInboxThreadsInput>({
      stepType: 'ListInboxThreads',
      annotations: {
        groupId: 'list-inbox-threads',
        groupLabel: 'Resend',
        explanation: 'List inbox threads from Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      listed: new StepRef('ReturnListInboxThreads'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendListInboxThreads';
  }
  getSteps(): StepList<ListInboxThreadsInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
}

// dex:group group-id:list-inbox-threads group-label:"Resend"
// dex:explanation text:"Return the projected InboxThreadPage."
class ReturnListInboxThreads implements Step<QueryResult<InboxThreadPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<InboxThreadPage>>();
  getStepType(): string {
    return 'ReturnListInboxThreads';
  }
  execute(_context: Context, result: QueryResult<InboxThreadPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}
