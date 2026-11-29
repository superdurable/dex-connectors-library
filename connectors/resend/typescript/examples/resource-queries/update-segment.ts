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
import type { MutationResult } from '@superdurable/connectors-sdk';
import {
  newUpdateSegmentStep,
  type Connection,
  type UpdateSegmentInput,
  exactIntegerJSONCodec,
  type SegmentReference,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Update segment in Resend. */
export class UpdateSegmentFlow implements Flow<UpdateSegmentInput> {
  private readonly complete = new ReturnUpdateSegment();
  private readonly action;
  constructor(connection: Connection) {
    this.action = newUpdateSegmentStep<UpdateSegmentInput>({
      stepType: 'UpdateSegment',
      annotations: {
        groupId: 'update-segment',
        groupLabel: 'Resend',
        explanation: 'Update segment in Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      updated: new StepRef('ReturnUpdateSegment'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendUpdateSegment';
  }
  getSteps(): StepList<UpdateSegmentInput> {
    return StepList.startStep(this.action).otherSteps(this.complete);
  }
}

// dex:group group-id:update-segment group-label:"Resend"
// dex:explanation text:"Return the projected SegmentReference."
class ReturnUpdateSegment implements Step<MutationResult<SegmentReference>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<SegmentReference>>();
  getStepType(): string {
    return 'ReturnUpdateSegment';
  }
  execute(_context: Context, result: MutationResult<SegmentReference>): StepDecision {
    return gracefulComplete(result.value);
  }
}
