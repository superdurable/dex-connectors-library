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
  newListBroadcastsStep,
  type Connection,
  type ListBroadcastsInput,
  type BroadcastPage,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** List broadcasts from Resend. */
export class ListBroadcastsFlow implements Flow<ListBroadcastsInput> {
  private readonly complete = new ReturnListBroadcasts();
  private readonly read;
  constructor(connection: Connection) {
    this.read = newListBroadcastsStep<ListBroadcastsInput>({
      stepType: 'ListBroadcasts',
      annotations: {
        groupId: 'list-broadcasts',
        groupLabel: 'Resend',
        explanation: 'List broadcasts from Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      listed: new StepRef('ReturnListBroadcasts'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendListBroadcasts';
  }
  getSteps(): StepList<ListBroadcastsInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
}

// dex:group group-id:list-broadcasts group-label:"Resend"
// dex:explanation text:"Return the projected BroadcastPage."
class ReturnListBroadcasts implements Step<QueryResult<BroadcastPage>> {
  getStepType(): string {
    return 'ReturnListBroadcasts';
  }
  execute(_context: Context, result: QueryResult<BroadcastPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}
