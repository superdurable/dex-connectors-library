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
  newCreateEventStep,
  type Connection,
  type CreateEventInput,
  exactIntegerJSONCodec,
  type EventReference,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Create event in Resend. */
export class CreateEventFlow implements Flow<CreateEventInput> {
  private readonly complete = new ReturnCreateEvent();
  private readonly action;
  constructor(connection: Connection) {
    this.action = newCreateEventStep<CreateEventInput>({
      stepType: 'CreateEvent',
      annotations: {
        groupId: 'create-event',
        groupLabel: 'Resend',
        explanation: 'Create event in Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      created: new StepRef('ReturnCreateEvent'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendCreateEvent';
  }
  getSteps(): StepList<CreateEventInput> {
    return StepList.startStep(this.action).otherSteps(this.complete);
  }
}

// dex:group group-id:create-event group-label:"Resend"
// dex:explanation text:"Return the projected EventReference."
class ReturnCreateEvent implements Step<MutationResult<EventReference>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<EventReference>>();
  getStepType(): string {
    return 'ReturnCreateEvent';
  }
  execute(_context: Context, result: MutationResult<EventReference>): StepDecision {
    return gracefulComplete(result.value);
  }
}
