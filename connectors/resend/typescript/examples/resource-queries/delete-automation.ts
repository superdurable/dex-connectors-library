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
  newDeleteAutomationStep,
  type Connection,
  type DeleteAutomationInput,
  exactIntegerJSONCodec,
  type DeletedAutomation,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Delete automation in Resend. */
export class DeleteAutomationFlow implements Flow<DeleteAutomationInput> {
  private readonly complete = new ReturnDeleteAutomation();
  private readonly deletion;
  constructor(connection: Connection) {
    this.deletion = newDeleteAutomationStep<DeleteAutomationInput>({
      stepType: 'DeleteAutomation',
      annotations: {
        groupId: 'delete-automation',
        groupLabel: 'Resend',
        explanation: 'Delete automation in Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      deleted: new StepRef('ReturnDeleteAutomation'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendDeleteAutomation';
  }
  getSteps(): StepList<DeleteAutomationInput> {
    return StepList.startStep(this.deletion).otherSteps(this.complete);
  }
}

// dex:group group-id:delete-automation group-label:"Resend"
// dex:explanation text:"Return the projected DeletedAutomation."
class ReturnDeleteAutomation implements Step<MutationResult<DeletedAutomation>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<DeletedAutomation>>();
  getStepType(): string {
    return 'ReturnDeleteAutomation';
  }
  execute(_context: Context, result: MutationResult<DeletedAutomation>): StepDecision {
    return gracefulComplete(result.value);
  }
}
