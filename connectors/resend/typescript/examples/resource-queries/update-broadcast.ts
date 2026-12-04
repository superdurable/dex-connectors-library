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
  newUpdateBroadcastStep,
  type Connection,
  type UpdateBroadcastInput,
  exactIntegerJSONCodec,
  type BroadcastReference,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Update broadcast in Resend. */
export class UpdateBroadcastFlow implements Flow<UpdateBroadcastInput> {
  private readonly complete = new ReturnUpdateBroadcast();
  private readonly action;
  constructor(connection: Connection) {
    this.action = newUpdateBroadcastStep<UpdateBroadcastInput>({
      stepType: 'UpdateBroadcast',
      annotations: {
        groupId: 'update-broadcast',
        groupLabel: 'Resend',
        explanation: 'Update broadcast in Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      updated: new StepRef('ReturnUpdateBroadcast'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendUpdateBroadcast';
  }
  getSteps(): StepList<UpdateBroadcastInput> {
    return StepList.startStep(this.action).otherSteps(this.complete);
  }
}

// dex:group group-id:update-broadcast group-label:"Resend"
// dex:explanation text:"Return the projected BroadcastReference."
class ReturnUpdateBroadcast implements Step<MutationResult<BroadcastReference>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<BroadcastReference>>();
  getStepType(): string {
    return 'ReturnUpdateBroadcast';
  }
  execute(_context: Context, result: MutationResult<BroadcastReference>): StepDecision {
    return gracefulComplete(result.value);
  }
}
