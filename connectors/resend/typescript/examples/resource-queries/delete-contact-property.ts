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
  newDeleteContactPropertyStep,
  type Connection,
  type DeleteContactPropertyInput,
  exactIntegerJSONCodec,
  type DeletedContactProperty,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Delete contact property in Resend. */
export class DeleteContactPropertyFlow implements Flow<DeleteContactPropertyInput> {
  private readonly complete = new ReturnDeleteContactProperty();
  private readonly deletion;
  constructor(connection: Connection) {
    this.deletion = newDeleteContactPropertyStep<DeleteContactPropertyInput>({
      stepType: 'DeleteContactProperty',
      annotations: {
        groupId: 'delete-contact-property',
        groupLabel: 'Resend',
        explanation: 'Delete contact property in Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      deleted: new StepRef('ReturnDeleteContactProperty'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendDeleteContactProperty';
  }
  getSteps(): StepList<DeleteContactPropertyInput> {
    return StepList.startStep(this.deletion).otherSteps(this.complete);
  }
}

// dex:group group-id:delete-contact-property group-label:"Resend"
// dex:explanation text:"Return the projected DeletedContactProperty."
class ReturnDeleteContactProperty implements Step<MutationResult<DeletedContactProperty>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<DeletedContactProperty>>();
  getStepType(): string {
    return 'ReturnDeleteContactProperty';
  }
  execute(_context: Context, result: MutationResult<DeletedContactProperty>): StepDecision {
    return gracefulComplete(result.value);
  }
}
