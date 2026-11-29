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
  newCreateBroadcastStep,
  type Connection,
  type CreateBroadcastInput,
  exactIntegerJSONCodec,
  type BroadcastReference,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Create broadcast in Resend. */
export class CreateBroadcastFlow implements Flow<CreateBroadcastInput> {
  private readonly complete = new ReturnCreateBroadcast();
  private readonly action;
  constructor(connection: Connection) {
    this.action = newCreateBroadcastStep<CreateBroadcastInput>({
      stepType: 'CreateBroadcast',
      annotations: {
        groupId: 'create-broadcast',
        groupLabel: 'Resend',
        explanation: 'Create broadcast in Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      created: new StepRef('ReturnCreateBroadcast'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendCreateBroadcast';
  }
  getSteps(): StepList<CreateBroadcastInput> {
    return StepList.startStep(this.action).otherSteps(this.complete);
  }
}

// dex:group group-id:create-broadcast group-label:"Resend"
// dex:explanation text:"Return the projected BroadcastReference."
class ReturnCreateBroadcast implements Step<MutationResult<BroadcastReference>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<BroadcastReference>>();
  getStepType(): string {
    return 'ReturnCreateBroadcast';
  }
  execute(_context: Context, result: MutationResult<BroadcastReference>): StepDecision {
    return gracefulComplete(result.value);
  }
}
