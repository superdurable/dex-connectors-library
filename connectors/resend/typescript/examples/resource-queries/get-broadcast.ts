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
  newGetBroadcastStep,
  type Connection,
  type GetBroadcastInput,
  type Broadcast,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Get broadcast from Resend. */
export class GetBroadcastFlow implements Flow<GetBroadcastInput> {
  private readonly complete = new ReturnGetBroadcast();
  private readonly read;
  constructor(connection: Connection) {
    this.read = newGetBroadcastStep<GetBroadcastInput>({
      stepType: 'GetBroadcast',
      annotations: {
        groupId: 'get-broadcast',
        groupLabel: 'Resend',
        explanation: 'Get broadcast from Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      found: new StepRef('ReturnGetBroadcast'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendGetBroadcast';
  }
  getSteps(): StepList<GetBroadcastInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
}

// dex:group group-id:get-broadcast group-label:"Resend"
// dex:explanation text:"Return the projected Broadcast."
class ReturnGetBroadcast implements Step<QueryResult<Broadcast>> {
  getStepType(): string {
    return 'ReturnGetBroadcast';
  }
  execute(_context: Context, result: QueryResult<Broadcast>): StepDecision {
    return gracefulComplete(result.value);
  }
}
