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
  newCreateSegmentStep,
  type Connection,
  type CreateSegmentInput,
  exactIntegerJSONCodec,
  type SegmentReference,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Create segment in Resend. */
export class CreateSegmentFlow implements Flow<CreateSegmentInput> {
  private readonly complete = new ReturnCreateSegment();
  private readonly action;
  constructor(connection: Connection) {
    this.action = newCreateSegmentStep<CreateSegmentInput>({
      stepType: 'CreateSegment',
      annotations: {
        groupId: 'create-segment',
        groupLabel: 'Resend',
        explanation: 'Create segment in Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      created: new StepRef('ReturnCreateSegment'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendCreateSegment';
  }
  getSteps(): StepList<CreateSegmentInput> {
    return StepList.startStep(this.action).otherSteps(this.complete);
  }
}

// dex:group group-id:create-segment group-label:"Resend"
// dex:explanation text:"Return the projected SegmentReference."
class ReturnCreateSegment implements Step<MutationResult<SegmentReference>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<SegmentReference>>();
  getStepType(): string {
    return 'ReturnCreateSegment';
  }
  execute(_context: Context, result: MutationResult<SegmentReference>): StepDecision {
    return gracefulComplete(result.value);
  }
}
