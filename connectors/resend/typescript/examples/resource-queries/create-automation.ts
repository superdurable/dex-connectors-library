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
  newCreateAutomationStep,
  type Connection,
  type CreateAutomationInput,
  exactIntegerJSONCodec,
  type AutomationReference,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Create automation in Resend. */
export class CreateAutomationFlow implements Flow<CreateAutomationInput> {
  private readonly complete = new ReturnCreateAutomation();
  private readonly action;
  constructor(connection: Connection) {
    this.action = newCreateAutomationStep<CreateAutomationInput>({
      stepType: 'CreateAutomation',
      annotations: {
        groupId: 'create-automation',
        groupLabel: 'Resend',
        explanation: 'Create automation in Resend.',
      },
      connection,
      inputCodec: exactIntegerJSONCodec<CreateAutomationInput>(),
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      created: new StepRef('ReturnCreateAutomation'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendCreateAutomation';
  }
  getSteps(): StepList<CreateAutomationInput> {
    return StepList.startStep(this.action).otherSteps(this.complete);
  }
}

// dex:group group-id:create-automation group-label:"Resend"
// dex:explanation text:"Return the projected AutomationReference."
class ReturnCreateAutomation implements Step<MutationResult<AutomationReference>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<AutomationReference>>();
  getStepType(): string {
    return 'ReturnCreateAutomation';
  }
  execute(_context: Context, result: MutationResult<AutomationReference>): StepDecision {
    return gracefulComplete(result.value);
  }
}
