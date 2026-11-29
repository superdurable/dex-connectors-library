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
  newGetLogStep,
  type Connection,
  type GetLogInput,
  exactIntegerJSONCodec,
  type RequestLog,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Get log from Resend. */
export class GetLogFlow implements Flow<GetLogInput> {
  private readonly complete = new ReturnGetLog();
  private readonly read;
  constructor(connection: Connection) {
    this.read = newGetLogStep<GetLogInput>({
      stepType: 'GetLog',
      annotations: { groupId: 'get-log', groupLabel: 'Resend', explanation: 'Get log from Resend.' },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      found: new StepRef('ReturnGetLog'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendGetLog';
  }
  getSteps(): StepList<GetLogInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
}

// dex:group group-id:get-log group-label:"Resend"
// dex:explanation text:"Return the projected RequestLog."
class ReturnGetLog implements Step<QueryResult<RequestLog>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<RequestLog>>();
  getStepType(): string {
    return 'ReturnGetLog';
  }
  execute(_context: Context, result: QueryResult<RequestLog>): StepDecision {
    return gracefulComplete(result.value);
  }
}
