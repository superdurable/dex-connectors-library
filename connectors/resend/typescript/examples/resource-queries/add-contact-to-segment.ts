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
  newAddContactToSegmentStep,
  type Connection,
  type ContactSegmentInput,
  exactIntegerJSONCodec,
  type ContactSegmentReference,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Add contact to segment in Resend. */
export class AddContactToSegmentFlow implements Flow<ContactSegmentInput> {
  private readonly complete = new ReturnAddContactToSegment();
  private readonly action;
  constructor(connection: Connection) {
    this.action = newAddContactToSegmentStep<ContactSegmentInput>({
      stepType: 'AddContactToSegment',
      annotations: {
        groupId: 'add-contact-to-segment',
        groupLabel: 'Resend',
        explanation: 'Add contact to segment in Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      added: new StepRef('ReturnAddContactToSegment'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendAddContactToSegment';
  }
  getSteps(): StepList<ContactSegmentInput> {
    return StepList.startStep(this.action).otherSteps(this.complete);
  }
}

// dex:group group-id:add-contact-to-segment group-label:"Resend"
// dex:explanation text:"Return the projected ContactSegmentReference."
class ReturnAddContactToSegment implements Step<MutationResult<ContactSegmentReference>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<ContactSegmentReference>>();
  getStepType(): string {
    return 'ReturnAddContactToSegment';
  }
  execute(_context: Context, result: MutationResult<ContactSegmentReference>): StepDecision {
    return gracefulComplete(result.value);
  }
}
