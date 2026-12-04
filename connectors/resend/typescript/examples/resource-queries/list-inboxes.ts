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
  newListInboxesStep,
  type Connection,
  type ListInboxesInput,
  exactIntegerJSONCodec,
  type InboxPage,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** List inboxes from Resend. */
export class ListInboxesFlow implements Flow<ListInboxesInput> {
  private readonly complete = new ReturnListInboxes();
  private readonly read;
  constructor(connection: Connection) {
    this.read = newListInboxesStep<ListInboxesInput>({
      stepType: 'ListInboxes',
      annotations: {
        groupId: 'list-inboxes',
        groupLabel: 'Resend',
        explanation: 'List inboxes from Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      listed: new StepRef('ReturnListInboxes'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendListInboxes';
  }
  getSteps(): StepList<ListInboxesInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
}

// dex:group group-id:list-inboxes group-label:"Resend"
// dex:explanation text:"Return the projected InboxPage."
class ReturnListInboxes implements Step<QueryResult<InboxPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<InboxPage>>();
  getStepType(): string {
    return 'ReturnListInboxes';
  }
  execute(_context: Context, result: QueryResult<InboxPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}
