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
  newGetSegmentStep,
  type Connection,
  type GetSegmentInput,
  type Segment,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Get segment from Resend. */
export class GetSegmentFlow implements Flow<GetSegmentInput> {
  private readonly complete = new ReturnGetSegment();
  private readonly read;
  constructor(connection: Connection) {
    this.read = newGetSegmentStep<GetSegmentInput>({
      stepType: 'GetSegment',
      annotations: { groupId: 'get-segment', groupLabel: 'Resend', explanation: 'Get segment from Resend.' },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      found: new StepRef('ReturnGetSegment'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendGetSegment';
  }
  getSteps(): StepList<GetSegmentInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
}

// dex:group group-id:get-segment group-label:"Resend"
// dex:explanation text:"Return the projected Segment."
class ReturnGetSegment implements Step<QueryResult<Segment>> {
  getStepType(): string {
    return 'ReturnGetSegment';
  }
  execute(_context: Context, result: QueryResult<Segment>): StepDecision {
    return gracefulComplete(result.value);
  }
}
