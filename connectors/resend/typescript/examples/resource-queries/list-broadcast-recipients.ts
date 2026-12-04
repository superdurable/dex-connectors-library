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
  newListBroadcastRecipientsStep,
  type Connection,
  type ListBroadcastRecipientsInput,
  exactIntegerJSONCodec,
  type BroadcastRecipientPage,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** List broadcast recipients from Resend. */
export class ListBroadcastRecipientsFlow implements Flow<ListBroadcastRecipientsInput> {
  private readonly complete = new ReturnListBroadcastRecipients();
  private readonly read;
  constructor(connection: Connection) {
    this.read = newListBroadcastRecipientsStep<ListBroadcastRecipientsInput>({
      stepType: 'ListBroadcastRecipients',
      annotations: {
        groupId: 'list-broadcast-recipients',
        groupLabel: 'Resend',
        explanation: 'List broadcast recipients from Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      listed: new StepRef('ReturnListBroadcastRecipients'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendListBroadcastRecipients';
  }
  getSteps(): StepList<ListBroadcastRecipientsInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
}

// dex:group group-id:list-broadcast-recipients group-label:"Resend"
// dex:explanation text:"Return the projected BroadcastRecipientPage."
class ReturnListBroadcastRecipients implements Step<QueryResult<BroadcastRecipientPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<BroadcastRecipientPage>>();
  getStepType(): string {
    return 'ReturnListBroadcastRecipients';
  }
  execute(_context: Context, result: QueryResult<BroadcastRecipientPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}
