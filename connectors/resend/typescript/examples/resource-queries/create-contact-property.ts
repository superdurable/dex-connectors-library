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
  newCreateContactPropertyStep,
  type Connection,
  type CreateContactPropertyInput,
  exactIntegerJSONCodec,
  type ContactPropertyReference,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Create contact property in Resend. */
export class CreateContactPropertyFlow implements Flow<CreateContactPropertyInput> {
  private readonly complete = new ReturnCreateContactProperty();
  private readonly action;
  constructor(connection: Connection) {
    this.action = newCreateContactPropertyStep<CreateContactPropertyInput>({
      stepType: 'CreateContactProperty',
      annotations: {
        groupId: 'create-contact-property',
        groupLabel: 'Resend',
        explanation: 'Create contact property in Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      created: new StepRef('ReturnCreateContactProperty'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendCreateContactProperty';
  }
  getSteps(): StepList<CreateContactPropertyInput> {
    return StepList.startStep(this.action).otherSteps(this.complete);
  }
}

// dex:group group-id:create-contact-property group-label:"Resend"
// dex:explanation text:"Return the projected ContactPropertyReference."
class ReturnCreateContactProperty implements Step<MutationResult<ContactPropertyReference>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<ContactPropertyReference>>();
  getStepType(): string {
    return 'ReturnCreateContactProperty';
  }
  execute(_context: Context, result: MutationResult<ContactPropertyReference>): StepDecision {
    return gracefulComplete(result.value);
  }
}
