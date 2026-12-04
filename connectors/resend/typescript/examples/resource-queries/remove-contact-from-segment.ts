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
  newRemoveContactFromSegmentStep,
  type Connection,
  type ContactSegmentInput,
  exactIntegerJSONCodec,
  type RemovedContactSegment,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Remove contact from segment in Resend. */
export class RemoveContactFromSegmentFlow implements Flow<ContactSegmentInput> {
  private readonly complete = new ReturnRemoveContactFromSegment();
  private readonly action;
  constructor(connection: Connection) {
    this.action = newRemoveContactFromSegmentStep<ContactSegmentInput>({
      stepType: 'RemoveContactFromSegment',
      annotations: {
        groupId: 'remove-contact-from-segment',
        groupLabel: 'Resend',
        explanation: 'Remove contact from segment in Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      removed: new StepRef('ReturnRemoveContactFromSegment'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendRemoveContactFromSegment';
  }
  getSteps(): StepList<ContactSegmentInput> {
    return StepList.startStep(this.action).otherSteps(this.complete);
  }
}

// dex:group group-id:remove-contact-from-segment group-label:"Resend"
// dex:explanation text:"Return the projected RemovedContactSegment."
class ReturnRemoveContactFromSegment implements Step<MutationResult<RemovedContactSegment>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<RemovedContactSegment>>();
  getStepType(): string {
    return 'ReturnRemoveContactFromSegment';
  }
  execute(_context: Context, result: MutationResult<RemovedContactSegment>): StepDecision {
    return gracefulComplete(result.value);
  }
}
