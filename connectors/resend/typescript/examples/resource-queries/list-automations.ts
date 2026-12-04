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
  newListAutomationsStep,
  type Connection,
  type ListAutomationsInput,
  type AutomationPage,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** List automations from Resend. */
export class ListAutomationsFlow implements Flow<ListAutomationsInput> {
  private readonly complete = new ReturnListAutomations();
  private readonly read;
  constructor(connection: Connection) {
    this.read = newListAutomationsStep<ListAutomationsInput>({
      stepType: 'ListAutomations',
      annotations: {
        groupId: 'list-automations',
        groupLabel: 'Resend',
        explanation: 'List automations from Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      listed: new StepRef('ReturnListAutomations'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendListAutomations';
  }
  getSteps(): StepList<ListAutomationsInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
}

// dex:group group-id:list-automations group-label:"Resend"
// dex:explanation text:"Return the projected AutomationPage."
class ReturnListAutomations implements Step<QueryResult<AutomationPage>> {
  getStepType(): string {
    return 'ReturnListAutomations';
  }
  execute(_context: Context, result: QueryResult<AutomationPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}
