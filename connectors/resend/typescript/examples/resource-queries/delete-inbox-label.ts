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
  newDeleteInboxLabelStep,
  type Connection,
  type DeleteInboxLabelInput,
  exactIntegerJSONCodec,
  type DeletedInboxLabel,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Delete inbox label in Resend. */
export class DeleteInboxLabelFlow implements Flow<DeleteInboxLabelInput> {
  private readonly complete = new ReturnDeleteInboxLabel();
  private readonly deletion;
  constructor(connection: Connection) {
    this.deletion = newDeleteInboxLabelStep<DeleteInboxLabelInput>({
      stepType: 'DeleteInboxLabel',
      annotations: {
        groupId: 'delete-inbox-label',
        groupLabel: 'Resend',
        explanation: 'Delete inbox label in Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      deleted: new StepRef('ReturnDeleteInboxLabel'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendDeleteInboxLabel';
  }
  getSteps(): StepList<DeleteInboxLabelInput> {
    return StepList.startStep(this.deletion).otherSteps(this.complete);
  }
}

// dex:group group-id:delete-inbox-label group-label:"Resend"
// dex:explanation text:"Return the projected DeletedInboxLabel."
class ReturnDeleteInboxLabel implements Step<MutationResult<DeletedInboxLabel>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<DeletedInboxLabel>>();
  getStepType(): string {
    return 'ReturnDeleteInboxLabel';
  }
  execute(_context: Context, result: MutationResult<DeletedInboxLabel>): StepDecision {
    return gracefulComplete(result.value);
  }
}
