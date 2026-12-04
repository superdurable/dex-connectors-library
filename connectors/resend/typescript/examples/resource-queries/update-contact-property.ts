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
  newUpdateContactPropertyStep,
  type Connection,
  type UpdateContactPropertyInput,
  exactIntegerJSONCodec,
  type ContactPropertyReference,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Update contact property in Resend. */
export class UpdateContactPropertyFlow implements Flow<UpdateContactPropertyInput> {
  private readonly complete = new ReturnUpdateContactProperty();
  private readonly action;
  constructor(connection: Connection) {
    this.action = newUpdateContactPropertyStep<UpdateContactPropertyInput>({
      stepType: 'UpdateContactProperty',
      annotations: {
        groupId: 'update-contact-property',
        groupLabel: 'Resend',
        explanation: 'Update contact property in Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      updated: new StepRef('ReturnUpdateContactProperty'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendUpdateContactProperty';
  }
  getSteps(): StepList<UpdateContactPropertyInput> {
    return StepList.startStep(this.action).otherSteps(this.complete);
  }
}

// dex:group group-id:update-contact-property group-label:"Resend"
// dex:explanation text:"Return the projected ContactPropertyReference."
class ReturnUpdateContactProperty implements Step<MutationResult<ContactPropertyReference>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<ContactPropertyReference>>();
  getStepType(): string {
    return 'ReturnUpdateContactProperty';
  }
  execute(_context: Context, result: MutationResult<ContactPropertyReference>): StepDecision {
    return gracefulComplete(result.value);
  }
}
