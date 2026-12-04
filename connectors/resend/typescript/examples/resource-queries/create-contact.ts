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
  newCreateContactStep,
  type Connection,
  createContactInputWithDefaults,
  type CreateContactInput,
  exactIntegerJSONCodec,
  type ContactReference,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

type CreateContactFlowInput = Pick<CreateContactInput, 'email'> & Partial<Omit<CreateContactInput, 'email'>>;

/** Create a Resend contact from its email address and optional profile fields. */
export class CreateContactFlow implements Flow<CreateContactFlowInput> {
  private readonly complete = new ReturnCreateContact();
  private readonly action;
  constructor(connection: Connection) {
    this.action = newCreateContactStep<CreateContactFlowInput>({
      stepType: 'CreateContact',
      annotations: {
        groupId: 'create-contact',
        groupLabel: 'Resend',
        explanation: 'Create contact in Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: createContactInputWithDefaults,
      created: new StepRef('ReturnCreateContact'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendCreateContact';
  }
  getSteps(): StepList<CreateContactFlowInput> {
    return StepList.startStep(this.action).otherSteps(this.complete);
  }
}

// dex:group group-id:create-contact group-label:"Resend"
// dex:explanation text:"Return the projected ContactReference."
class ReturnCreateContact implements Step<MutationResult<ContactReference>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<ContactReference>>();
  getStepType(): string {
    return 'ReturnCreateContact';
  }
  execute(_context: Context, result: MutationResult<ContactReference>): StepDecision {
    return gracefulComplete(result.value);
  }
}
