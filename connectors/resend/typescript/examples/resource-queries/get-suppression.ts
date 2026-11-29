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
  newGetSuppressionStep,
  type Connection,
  type GetSuppressionInput,
  type Suppression,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Get suppression from Resend. */
export class GetSuppressionFlow implements Flow<GetSuppressionInput> {
  private readonly complete = new ReturnGetSuppression();
  private readonly read;
  constructor(connection: Connection) {
    this.read = newGetSuppressionStep<GetSuppressionInput>({
      stepType: 'GetSuppression',
      annotations: {
        groupId: 'get-suppression',
        groupLabel: 'Resend',
        explanation: 'Get suppression from Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      found: new StepRef('ReturnGetSuppression'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendGetSuppression';
  }
  getSteps(): StepList<GetSuppressionInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
}

// dex:group group-id:get-suppression group-label:"Resend"
// dex:explanation text:"Return the projected Suppression."
class ReturnGetSuppression implements Step<QueryResult<Suppression>> {
  getStepType(): string {
    return 'ReturnGetSuppression';
  }
  execute(_context: Context, result: QueryResult<Suppression>): StepDecision {
    return gracefulComplete(result.value);
  }
}
