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
  newListInboxLabelsStep,
  type Connection,
  type ListInboxLabelsInput,
  type InboxLabelList,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** List inbox labels from Resend. */
export class ListInboxLabelsFlow implements Flow<ListInboxLabelsInput> {
  private readonly complete = new ReturnListInboxLabels();
  private readonly read;
  constructor(connection: Connection) {
    this.read = newListInboxLabelsStep<ListInboxLabelsInput>({
      stepType: 'ListInboxLabels',
      annotations: {
        groupId: 'list-inbox-labels',
        groupLabel: 'Resend',
        explanation: 'List inbox labels from Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      listed: new StepRef('ReturnListInboxLabels'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendListInboxLabels';
  }
  getSteps(): StepList<ListInboxLabelsInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
}

// dex:group group-id:list-inbox-labels group-label:"Resend"
// dex:explanation text:"Return the projected InboxLabelList."
class ReturnListInboxLabels implements Step<QueryResult<InboxLabelList>> {
  getStepType(): string {
    return 'ReturnListInboxLabels';
  }
  execute(_context: Context, result: QueryResult<InboxLabelList>): StepDecision {
    return gracefulComplete(result.value);
  }
}
