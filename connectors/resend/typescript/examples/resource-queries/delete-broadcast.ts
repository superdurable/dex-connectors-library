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
  newDeleteBroadcastStep,
  type Connection,
  type DeleteBroadcastInput,
  exactIntegerJSONCodec,
  type DeletedBroadcast,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Delete broadcast in Resend. */
export class DeleteBroadcastFlow implements Flow<DeleteBroadcastInput> {
  private readonly complete = new ReturnDeleteBroadcast();
  private readonly deletion;
  constructor(connection: Connection) {
    this.deletion = newDeleteBroadcastStep<DeleteBroadcastInput>({
      stepType: 'DeleteBroadcast',
      annotations: {
        groupId: 'delete-broadcast',
        groupLabel: 'Resend',
        explanation: 'Delete broadcast in Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      deleted: new StepRef('ReturnDeleteBroadcast'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendDeleteBroadcast';
  }
  getSteps(): StepList<DeleteBroadcastInput> {
    return StepList.startStep(this.deletion).otherSteps(this.complete);
  }
}

// dex:group group-id:delete-broadcast group-label:"Resend"
// dex:explanation text:"Return the projected DeletedBroadcast."
class ReturnDeleteBroadcast implements Step<MutationResult<DeletedBroadcast>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<DeletedBroadcast>>();
  getStepType(): string {
    return 'ReturnDeleteBroadcast';
  }
  execute(_context: Context, result: MutationResult<DeletedBroadcast>): StepDecision {
    return gracefulComplete(result.value);
  }
}
