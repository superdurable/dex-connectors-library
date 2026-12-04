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
  newGetUsageStep,
  type Connection,
  type GetUsageInput,
  exactIntegerJSONCodec,
  type AccountUsage,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Get usage from Resend. */
export class GetUsageFlow implements Flow<GetUsageInput> {
  private readonly complete = new ReturnGetUsage();
  private readonly read;
  constructor(connection: Connection) {
    this.read = newGetUsageStep<GetUsageInput>({
      stepType: 'GetUsage',
      annotations: { groupId: 'get-usage', groupLabel: 'Resend', explanation: 'Get usage from Resend.' },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      found: new StepRef('ReturnGetUsage'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendGetUsage';
  }
  getSteps(): StepList<GetUsageInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
}

// dex:group group-id:get-usage group-label:"Resend"
// dex:explanation text:"Return the projected AccountUsage."
class ReturnGetUsage implements Step<QueryResult<AccountUsage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<AccountUsage>>();
  getStepType(): string {
    return 'ReturnGetUsage';
  }
  execute(_context: Context, result: QueryResult<AccountUsage>): StepDecision {
    return gracefulComplete(result.value);
  }
}
