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
  newUpdateContactStep,
  type Connection,
  type UpdateContactInput,
  exactIntegerJSONCodec,
  type ContactReference,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Update contact in Resend. */
export class UpdateContactFlow implements Flow<UpdateContactInput> {
  private readonly complete = new ReturnUpdateContact();
  private readonly action;
  constructor(connection: Connection) {
    this.action = newUpdateContactStep<UpdateContactInput>({
      stepType: 'UpdateContact',
      annotations: {
        groupId: 'update-contact',
        groupLabel: 'Resend',
        explanation: 'Update contact in Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      updated: new StepRef('ReturnUpdateContact'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendUpdateContact';
  }
  getSteps(): StepList<UpdateContactInput> {
    return StepList.startStep(this.action).otherSteps(this.complete);
  }
}

// dex:group group-id:update-contact group-label:"Resend"
// dex:explanation text:"Return the projected ContactReference."
class ReturnUpdateContact implements Step<MutationResult<ContactReference>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<ContactReference>>();
  getStepType(): string {
    return 'ReturnUpdateContact';
  }
  execute(_context: Context, result: MutationResult<ContactReference>): StepDecision {
    return gracefulComplete(result.value);
  }
}
