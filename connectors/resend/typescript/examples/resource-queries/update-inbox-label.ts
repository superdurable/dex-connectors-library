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
  newUpdateInboxLabelStep,
  type Connection,
  type UpdateInboxLabelInput,
  exactIntegerJSONCodec,
  type InboxLabelReference,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Update inbox label in Resend. */
export class UpdateInboxLabelFlow implements Flow<UpdateInboxLabelInput> {
  private readonly complete = new ReturnUpdateInboxLabel();
  private readonly action;
  constructor(connection: Connection) {
    this.action = newUpdateInboxLabelStep<UpdateInboxLabelInput>({
      stepType: 'UpdateInboxLabel',
      annotations: {
        groupId: 'update-inbox-label',
        groupLabel: 'Resend',
        explanation: 'Update inbox label in Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      updated: new StepRef('ReturnUpdateInboxLabel'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendUpdateInboxLabel';
  }
  getSteps(): StepList<UpdateInboxLabelInput> {
    return StepList.startStep(this.action).otherSteps(this.complete);
  }
}

// dex:group group-id:update-inbox-label group-label:"Resend"
// dex:explanation text:"Return the projected InboxLabelReference."
class ReturnUpdateInboxLabel implements Step<MutationResult<InboxLabelReference>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<InboxLabelReference>>();
  getStepType(): string {
    return 'ReturnUpdateInboxLabel';
  }
  execute(_context: Context, result: MutationResult<InboxLabelReference>): StepDecision {
    return gracefulComplete(result.value);
  }
}
