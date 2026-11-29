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
  newGetEmailMetricsStep,
  type Connection,
  type GetEmailMetricsInput,
  type EmailMetrics,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Get email metrics from Resend. */
export class GetEmailMetricsFlow implements Flow<GetEmailMetricsInput> {
  private readonly complete = new ReturnGetEmailMetrics();
  private readonly read;
  constructor(connection: Connection) {
    this.read = newGetEmailMetricsStep<GetEmailMetricsInput>({
      stepType: 'GetEmailMetrics',
      annotations: {
        groupId: 'get-email-metrics',
        groupLabel: 'Resend',
        explanation: 'Get email metrics from Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      found: new StepRef('ReturnGetEmailMetrics'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendGetEmailMetrics';
  }
  getSteps(): StepList<GetEmailMetricsInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
}

// dex:group group-id:get-email-metrics group-label:"Resend"
// dex:explanation text:"Return the projected EmailMetrics."
class ReturnGetEmailMetrics implements Step<QueryResult<EmailMetrics>> {
  getStepType(): string {
    return 'ReturnGetEmailMetrics';
  }
  execute(_context: Context, result: QueryResult<EmailMetrics>): StepDecision {
    return gracefulComplete(result.value);
  }
}
