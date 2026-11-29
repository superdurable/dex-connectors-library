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
  newGetAutomationStep,
  type Connection,
  type GetAutomationInput,
  type Automation,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Get automation from Resend. */
export class GetAutomationFlow implements Flow<GetAutomationInput> {
  private readonly complete = new ReturnGetAutomation();
  private readonly read;
  constructor(connection: Connection) {
    this.read = newGetAutomationStep<GetAutomationInput>({
      stepType: 'GetAutomation',
      annotations: {
        groupId: 'get-automation',
        groupLabel: 'Resend',
        explanation: 'Get automation from Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      found: new StepRef('ReturnGetAutomation'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendGetAutomation';
  }
  getSteps(): StepList<GetAutomationInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
}

// dex:group group-id:get-automation group-label:"Resend"
// dex:explanation text:"Return the projected Automation."
class ReturnGetAutomation implements Step<QueryResult<Automation>> {
  getStepType(): string {
    return 'ReturnGetAutomation';
  }
  execute(_context: Context, result: QueryResult<Automation>): StepDecision {
    return gracefulComplete(result.value);
  }
}
