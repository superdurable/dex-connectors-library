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
  newDuplicateAutomationStep,
  type Connection,
  type DuplicateAutomationInput,
  exactIntegerJSONCodec,
  type AutomationReference,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Duplicate automation in Resend. */
export class DuplicateAutomationFlow implements Flow<DuplicateAutomationInput> {
  private readonly complete = new ReturnDuplicateAutomation();
  private readonly action;
  constructor(connection: Connection) {
    this.action = newDuplicateAutomationStep<DuplicateAutomationInput>({
      stepType: 'DuplicateAutomation',
      annotations: {
        groupId: 'duplicate-automation',
        groupLabel: 'Resend',
        explanation: 'Duplicate automation in Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      duplicated: new StepRef('ReturnDuplicateAutomation'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendDuplicateAutomation';
  }
  getSteps(): StepList<DuplicateAutomationInput> {
    return StepList.startStep(this.action).otherSteps(this.complete);
  }
}

// dex:group group-id:duplicate-automation group-label:"Resend"
// dex:explanation text:"Return the projected AutomationReference."
class ReturnDuplicateAutomation implements Step<MutationResult<AutomationReference>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<AutomationReference>>();
  getStepType(): string {
    return 'ReturnDuplicateAutomation';
  }
  execute(_context: Context, result: MutationResult<AutomationReference>): StepDecision {
    return gracefulComplete(result.value);
  }
}
