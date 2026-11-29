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
  newStopAutomationStep,
  type Connection,
  type StopAutomationInput,
  exactIntegerJSONCodec,
  type AutomationStatus,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Stop automation in Resend. */
export class StopAutomationFlow implements Flow<StopAutomationInput> {
  private readonly complete = new ReturnStopAutomation();
  private readonly action;
  constructor(connection: Connection) {
    this.action = newStopAutomationStep<StopAutomationInput>({
      stepType: 'StopAutomation',
      annotations: {
        groupId: 'stop-automation',
        groupLabel: 'Resend',
        explanation: 'Stop automation in Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      stopped: new StepRef('ReturnStopAutomation'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendStopAutomation';
  }
  getSteps(): StepList<StopAutomationInput> {
    return StepList.startStep(this.action).otherSteps(this.complete);
  }
}

// dex:group group-id:stop-automation group-label:"Resend"
// dex:explanation text:"Return the projected AutomationStatus."
class ReturnStopAutomation implements Step<MutationResult<AutomationStatus>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<AutomationStatus>>();
  getStepType(): string {
    return 'ReturnStopAutomation';
  }
  execute(_context: Context, result: MutationResult<AutomationStatus>): StepDecision {
    return gracefulComplete(result.value);
  }
}
