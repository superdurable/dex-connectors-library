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
import type { QueryResult } from '@superdurable/connectors-sdk';
import {
  newGetAutomationRunStep,
  type Connection,
  type GetAutomationRunInput,
  type AutomationRun,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Get automation run from Resend. */
export class GetAutomationRunFlow implements Flow<GetAutomationRunInput> {
  private readonly complete = new ReturnGetAutomationRun();
  private readonly read;
  constructor(connection: Connection) {
    this.read = newGetAutomationRunStep<GetAutomationRunInput>({
      stepType: 'GetAutomationRun',
      annotations: {
        groupId: 'get-automation-run',
        groupLabel: 'Resend',
        explanation: 'Get automation run from Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      found: new StepRef('ReturnGetAutomationRun'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendGetAutomationRun';
  }
  getSteps(): StepList<GetAutomationRunInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
}

// dex:group group-id:get-automation-run group-label:"Resend"
// dex:explanation text:"Return the projected AutomationRun."
class ReturnGetAutomationRun implements Step<QueryResult<AutomationRun>> {
  getStepType(): string {
    return 'ReturnGetAutomationRun';
  }
  execute(_context: Context, result: QueryResult<AutomationRun>): StepDecision {
    return gracefulComplete(result.value);
  }
}
