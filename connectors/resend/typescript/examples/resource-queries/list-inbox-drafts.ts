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
  newListInboxDraftsStep,
  type Connection,
  type ListInboxDraftsInput,
  type InboxDraftPage,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** List inbox drafts from Resend. */
export class ListInboxDraftsFlow implements Flow<ListInboxDraftsInput> {
  private readonly complete = new ReturnListInboxDrafts();
  private readonly read;
  constructor(connection: Connection) {
    this.read = newListInboxDraftsStep<ListInboxDraftsInput>({
      stepType: 'ListInboxDrafts',
      annotations: {
        groupId: 'list-inbox-drafts',
        groupLabel: 'Resend',
        explanation: 'List inbox drafts from Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      listed: new StepRef('ReturnListInboxDrafts'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendListInboxDrafts';
  }
  getSteps(): StepList<ListInboxDraftsInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
}

// dex:group group-id:list-inbox-drafts group-label:"Resend"
// dex:explanation text:"Return the projected InboxDraftPage."
class ReturnListInboxDrafts implements Step<QueryResult<InboxDraftPage>> {
  getStepType(): string {
    return 'ReturnListInboxDrafts';
  }
  execute(_context: Context, result: QueryResult<InboxDraftPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}
