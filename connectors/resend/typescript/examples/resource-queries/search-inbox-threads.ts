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
  newSearchInboxThreadsStep,
  type Connection,
  type SearchInboxThreadsInput,
  exactIntegerJSONCodec,
  type InboxThreadPage,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Search inbox threads from Resend. */
export class SearchInboxThreadsFlow implements Flow<SearchInboxThreadsInput> {
  private readonly complete = new ReturnSearchInboxThreads();
  private readonly read;
  constructor(connection: Connection) {
    this.read = newSearchInboxThreadsStep<SearchInboxThreadsInput>({
      stepType: 'SearchInboxThreads',
      annotations: {
        groupId: 'search-inbox-threads',
        groupLabel: 'Resend',
        explanation: 'Search inbox threads from Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      listed: new StepRef('ReturnSearchInboxThreads'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendSearchInboxThreads';
  }
  getSteps(): StepList<SearchInboxThreadsInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
}

// dex:group group-id:search-inbox-threads group-label:"Resend"
// dex:explanation text:"Return the projected InboxThreadPage."
class ReturnSearchInboxThreads implements Step<QueryResult<InboxThreadPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<InboxThreadPage>>();
  getStepType(): string {
    return 'ReturnSearchInboxThreads';
  }
  execute(_context: Context, result: QueryResult<InboxThreadPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}
