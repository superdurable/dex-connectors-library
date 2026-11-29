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
  newListAutomationRunsStep,
  type Connection,
  type ListAutomationRunsInput,
  type AutomationRunPage,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** List automation runs from Resend. */
export class ListAutomationRunsFlow implements Flow<ListAutomationRunsInput> {
  private readonly complete = new ReturnListAutomationRuns();
  private readonly read;
  constructor(connection: Connection) {
    this.read = newListAutomationRunsStep<ListAutomationRunsInput>({
      stepType: 'ListAutomationRuns',
      annotations: {
        groupId: 'list-automation-runs',
        groupLabel: 'Resend',
        explanation: 'List automation runs from Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      listed: new StepRef('ReturnListAutomationRuns'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendListAutomationRuns';
  }
  getSteps(): StepList<ListAutomationRunsInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
}

// dex:group group-id:list-automation-runs group-label:"Resend"
// dex:explanation text:"Return the projected AutomationRunPage."
class ReturnListAutomationRuns implements Step<QueryResult<AutomationRunPage>> {
  getStepType(): string {
    return 'ReturnListAutomationRuns';
  }
  execute(_context: Context, result: QueryResult<AutomationRunPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}
