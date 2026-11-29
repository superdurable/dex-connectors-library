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
  newDeleteContactStep,
  type Connection,
  type DeleteContactInput,
  exactIntegerJSONCodec,
  type DeletedContact,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Delete contact in Resend. */
export class DeleteContactFlow implements Flow<DeleteContactInput> {
  private readonly complete = new ReturnDeleteContact();
  private readonly deletion;
  constructor(connection: Connection) {
    this.deletion = newDeleteContactStep<DeleteContactInput>({
      stepType: 'DeleteContact',
      annotations: {
        groupId: 'delete-contact',
        groupLabel: 'Resend',
        explanation: 'Delete contact in Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      deleted: new StepRef('ReturnDeleteContact'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendDeleteContact';
  }
  getSteps(): StepList<DeleteContactInput> {
    return StepList.startStep(this.deletion).otherSteps(this.complete);
  }
}

// dex:group group-id:delete-contact group-label:"Resend"
// dex:explanation text:"Return the projected DeletedContact."
class ReturnDeleteContact implements Step<MutationResult<DeletedContact>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<DeletedContact>>();
  getStepType(): string {
    return 'ReturnDeleteContact';
  }
  execute(_context: Context, result: MutationResult<DeletedContact>): StepDecision {
    return gracefulComplete(result.value);
  }
}
