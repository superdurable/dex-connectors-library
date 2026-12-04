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
  newListBroadcastClickedLinksStep,
  type Connection,
  type ListBroadcastClickedLinksInput,
  exactIntegerJSONCodec,
  type BroadcastClickedLinkPage,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** List broadcast clicked links from Resend. */
export class ListBroadcastClickedLinksFlow implements Flow<ListBroadcastClickedLinksInput> {
  private readonly complete = new ReturnListBroadcastClickedLinks();
  private readonly read;
  constructor(connection: Connection) {
    this.read = newListBroadcastClickedLinksStep<ListBroadcastClickedLinksInput>({
      stepType: 'ListBroadcastClickedLinks',
      annotations: {
        groupId: 'list-broadcast-clicked-links',
        groupLabel: 'Resend',
        explanation: 'List broadcast clicked links from Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      listed: new StepRef('ReturnListBroadcastClickedLinks'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendListBroadcastClickedLinks';
  }
  getSteps(): StepList<ListBroadcastClickedLinksInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
}

// dex:group group-id:list-broadcast-clicked-links group-label:"Resend"
// dex:explanation text:"Return the projected BroadcastClickedLinkPage."
class ReturnListBroadcastClickedLinks implements Step<QueryResult<BroadcastClickedLinkPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<BroadcastClickedLinkPage>>();
  getStepType(): string {
    return 'ReturnListBroadcastClickedLinks';
  }
  execute(_context: Context, result: QueryResult<BroadcastClickedLinkPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}
