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
  newDeleteSegmentStep,
  type Connection,
  type DeleteSegmentInput,
  exactIntegerJSONCodec,
  type DeletedSegment,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Delete segment in Resend. */
export class DeleteSegmentFlow implements Flow<DeleteSegmentInput> {
  private readonly complete = new ReturnDeleteSegment();
  private readonly deletion;
  constructor(connection: Connection) {
    this.deletion = newDeleteSegmentStep<DeleteSegmentInput>({
      stepType: 'DeleteSegment',
      annotations: {
        groupId: 'delete-segment',
        groupLabel: 'Resend',
        explanation: 'Delete segment in Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      deleted: new StepRef('ReturnDeleteSegment'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendDeleteSegment';
  }
  getSteps(): StepList<DeleteSegmentInput> {
    return StepList.startStep(this.deletion).otherSteps(this.complete);
  }
}

// dex:group group-id:delete-segment group-label:"Resend"
// dex:explanation text:"Return the projected DeletedSegment."
class ReturnDeleteSegment implements Step<MutationResult<DeletedSegment>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<DeletedSegment>>();
  getStepType(): string {
    return 'ReturnDeleteSegment';
  }
  execute(_context: Context, result: MutationResult<DeletedSegment>): StepDecision {
    return gracefulComplete(result.value);
  }
}
