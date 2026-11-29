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
  newListContactSegmentsStep,
  type Connection,
  type ListContactSegmentsInput,
  type SegmentPage,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** List contact segments from Resend. */
export class ListContactSegmentsFlow implements Flow<ListContactSegmentsInput> {
  private readonly complete = new ReturnListContactSegments();
  private readonly read;
  constructor(connection: Connection) {
    this.read = newListContactSegmentsStep<ListContactSegmentsInput>({
      stepType: 'ListContactSegments',
      annotations: {
        groupId: 'list-contact-segments',
        groupLabel: 'Resend',
        explanation: 'List contact segments from Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      listed: new StepRef('ReturnListContactSegments'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendListContactSegments';
  }
  getSteps(): StepList<ListContactSegmentsInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
}

// dex:group group-id:list-contact-segments group-label:"Resend"
// dex:explanation text:"Return the projected SegmentPage."
class ReturnListContactSegments implements Step<QueryResult<SegmentPage>> {
  getStepType(): string {
    return 'ReturnListContactSegments';
  }
  execute(_context: Context, result: QueryResult<SegmentPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}
