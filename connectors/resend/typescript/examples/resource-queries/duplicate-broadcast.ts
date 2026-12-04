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
  newDuplicateBroadcastStep,
  type Connection,
  type DuplicateBroadcastInput,
  exactIntegerJSONCodec,
  type BroadcastReference,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Duplicate broadcast in Resend. */
export class DuplicateBroadcastFlow implements Flow<DuplicateBroadcastInput> {
  private readonly complete = new ReturnDuplicateBroadcast();
  private readonly action;
  constructor(connection: Connection) {
    this.action = newDuplicateBroadcastStep<DuplicateBroadcastInput>({
      stepType: 'DuplicateBroadcast',
      annotations: {
        groupId: 'duplicate-broadcast',
        groupLabel: 'Resend',
        explanation: 'Duplicate broadcast in Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      duplicated: new StepRef('ReturnDuplicateBroadcast'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendDuplicateBroadcast';
  }
  getSteps(): StepList<DuplicateBroadcastInput> {
    return StepList.startStep(this.action).otherSteps(this.complete);
  }
}

// dex:group group-id:duplicate-broadcast group-label:"Resend"
// dex:explanation text:"Return the projected BroadcastReference."
class ReturnDuplicateBroadcast implements Step<MutationResult<BroadcastReference>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<BroadcastReference>>();
  getStepType(): string {
    return 'ReturnDuplicateBroadcast';
  }
  execute(_context: Context, result: MutationResult<BroadcastReference>): StepDecision {
    return gracefulComplete(result.value);
  }
}
