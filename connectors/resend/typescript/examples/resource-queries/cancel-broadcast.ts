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
import type { MutationResult } from '@superdurable/connectors-sdk';
import {
  newCancelBroadcastStep,
  type Connection,
  type CancelBroadcastInput,
  exactIntegerJSONCodec,
  type BroadcastReference,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Cancel broadcast in Resend. */
export class CancelBroadcastFlow implements Flow<CancelBroadcastInput> {
  private readonly complete = new ReturnCancelBroadcast();
  private readonly action;
  constructor(connection: Connection) {
    this.action = newCancelBroadcastStep<CancelBroadcastInput>({
      stepType: 'CancelBroadcast',
      annotations: {
        groupId: 'cancel-broadcast',
        groupLabel: 'Resend',
        explanation: 'Cancel broadcast in Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      cancelled: new StepRef('ReturnCancelBroadcast'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendCancelBroadcast';
  }
  getSteps(): StepList<CancelBroadcastInput> {
    return StepList.startStep(this.action).otherSteps(this.complete);
  }
}

// dex:group group-id:cancel-broadcast group-label:"Resend"
// dex:explanation text:"Return the projected BroadcastReference."
class ReturnCancelBroadcast implements Step<MutationResult<BroadcastReference>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<BroadcastReference>>();
  getStepType(): string {
    return 'ReturnCancelBroadcast';
  }
  execute(_context: Context, result: MutationResult<BroadcastReference>): StepDecision {
    return gracefulComplete(result.value);
  }
}
