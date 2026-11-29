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
  newListSuppressionsStep,
  type Connection,
  type ListSuppressionsInput,
  type SuppressionPage,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** List suppressions from Resend. */
export class ListSuppressionsFlow implements Flow<ListSuppressionsInput> {
  private readonly complete = new ReturnListSuppressions();
  private readonly read;
  constructor(connection: Connection) {
    this.read = newListSuppressionsStep<ListSuppressionsInput>({
      stepType: 'ListSuppressions',
      annotations: {
        groupId: 'list-suppressions',
        groupLabel: 'Resend',
        explanation: 'List suppressions from Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      listed: new StepRef('ReturnListSuppressions'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendListSuppressions';
  }
  getSteps(): StepList<ListSuppressionsInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
}

// dex:group group-id:list-suppressions group-label:"Resend"
// dex:explanation text:"Return the projected SuppressionPage."
class ReturnListSuppressions implements Step<QueryResult<SuppressionPage>> {
  getStepType(): string {
    return 'ReturnListSuppressions';
  }
  execute(_context: Context, result: QueryResult<SuppressionPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}
