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
  newUpdateAutomationStep,
  type Connection,
  type UpdateAutomationInput,
  exactIntegerJSONCodec,
  type AutomationReference,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Update automation in Resend. */
export class UpdateAutomationFlow implements Flow<UpdateAutomationInput> {
  private readonly complete = new ReturnUpdateAutomation();
  private readonly action;
  constructor(connection: Connection) {
    this.action = newUpdateAutomationStep<UpdateAutomationInput>({
      stepType: 'UpdateAutomation',
      annotations: {
        groupId: 'update-automation',
        groupLabel: 'Resend',
        explanation: 'Update automation in Resend.',
      },
      inputCodec: exactIntegerJSONCodec<UpdateAutomationInput>(),
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      updated: new StepRef('ReturnUpdateAutomation'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendUpdateAutomation';
  }
  getSteps(): StepList<UpdateAutomationInput> {
    return StepList.startStep(this.action).otherSteps(this.complete);
  }
}

// dex:group group-id:update-automation group-label:"Resend"
// dex:explanation text:"Return the projected AutomationReference."
class ReturnUpdateAutomation implements Step<MutationResult<AutomationReference>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<AutomationReference>>();
  getStepType(): string {
    return 'ReturnUpdateAutomation';
  }
  execute(_context: Context, result: MutationResult<AutomationReference>): StepDecision {
    return gracefulComplete(result.value);
  }
}
