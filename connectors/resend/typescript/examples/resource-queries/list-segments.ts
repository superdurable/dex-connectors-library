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
  newListSegmentsStep,
  type Connection,
  type ListSegmentsInput,
  type SegmentPage,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** List segments from Resend. */
export class ListSegmentsFlow implements Flow<ListSegmentsInput> {
  private readonly complete = new ReturnListSegments();
  private readonly read;
  constructor(connection: Connection) {
    this.read = newListSegmentsStep<ListSegmentsInput>({
      stepType: 'ListSegments',
      annotations: {
        groupId: 'list-segments',
        groupLabel: 'Resend',
        explanation: 'List segments from Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      listed: new StepRef('ReturnListSegments'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendListSegments';
  }
  getSteps(): StepList<ListSegmentsInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
}

// dex:group group-id:list-segments group-label:"Resend"
// dex:explanation text:"Return the projected SegmentPage."
class ReturnListSegments implements Step<QueryResult<SegmentPage>> {
  getStepType(): string {
    return 'ReturnListSegments';
  }
  execute(_context: Context, result: QueryResult<SegmentPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}
