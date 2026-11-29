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
  newCreateInboxLabelStep,
  type Connection,
  type CreateInboxLabelInput,
  exactIntegerJSONCodec,
  type InboxLabelReference,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Create inbox label in Resend. */
export class CreateInboxLabelFlow implements Flow<CreateInboxLabelInput> {
  private readonly complete = new ReturnCreateInboxLabel();
  private readonly action;
  constructor(connection: Connection) {
    this.action = newCreateInboxLabelStep<CreateInboxLabelInput>({
      stepType: 'CreateInboxLabel',
      annotations: {
        groupId: 'create-inbox-label',
        groupLabel: 'Resend',
        explanation: 'Create inbox label in Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      created: new StepRef('ReturnCreateInboxLabel'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendCreateInboxLabel';
  }
  getSteps(): StepList<CreateInboxLabelInput> {
    return StepList.startStep(this.action).otherSteps(this.complete);
  }
}

// dex:group group-id:create-inbox-label group-label:"Resend"
// dex:explanation text:"Return the projected InboxLabelReference."
class ReturnCreateInboxLabel implements Step<MutationResult<InboxLabelReference>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<InboxLabelReference>>();
  getStepType(): string {
    return 'ReturnCreateInboxLabel';
  }
  execute(_context: Context, result: MutationResult<InboxLabelReference>): StepDecision {
    return gracefulComplete(result.value);
  }
}
