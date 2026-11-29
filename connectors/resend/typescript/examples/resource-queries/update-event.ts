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
  newUpdateEventStep,
  type Connection,
  type UpdateEventInput,
  exactIntegerJSONCodec,
  type EventReference,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Update event in Resend. */
export class UpdateEventFlow implements Flow<UpdateEventInput> {
  private readonly complete = new ReturnUpdateEvent();
  private readonly action;
  constructor(connection: Connection) {
    this.action = newUpdateEventStep<UpdateEventInput>({
      stepType: 'UpdateEvent',
      annotations: {
        groupId: 'update-event',
        groupLabel: 'Resend',
        explanation: 'Update event in Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      updated: new StepRef('ReturnUpdateEvent'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendUpdateEvent';
  }
  getSteps(): StepList<UpdateEventInput> {
    return StepList.startStep(this.action).otherSteps(this.complete);
  }
}

// dex:group group-id:update-event group-label:"Resend"
// dex:explanation text:"Return the projected EventReference."
class ReturnUpdateEvent implements Step<MutationResult<EventReference>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<EventReference>>();
  getStepType(): string {
    return 'ReturnUpdateEvent';
  }
  execute(_context: Context, result: MutationResult<EventReference>): StepDecision {
    return gracefulComplete(result.value);
  }
}
