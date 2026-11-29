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
  newDeleteEventStep,
  type Connection,
  type DeleteEventInput,
  exactIntegerJSONCodec,
  type DeletedEvent,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Delete event in Resend. */
export class DeleteEventFlow implements Flow<DeleteEventInput> {
  private readonly complete = new ReturnDeleteEvent();
  private readonly deletion;
  constructor(connection: Connection) {
    this.deletion = newDeleteEventStep<DeleteEventInput>({
      stepType: 'DeleteEvent',
      annotations: { groupId: 'delete-event', groupLabel: 'Resend', explanation: 'Delete event in Resend.' },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      deleted: new StepRef('ReturnDeleteEvent'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendDeleteEvent';
  }
  getSteps(): StepList<DeleteEventInput> {
    return StepList.startStep(this.deletion).otherSteps(this.complete);
  }
}

// dex:group group-id:delete-event group-label:"Resend"
// dex:explanation text:"Return the projected DeletedEvent."
class ReturnDeleteEvent implements Step<MutationResult<DeletedEvent>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<DeletedEvent>>();
  getStepType(): string {
    return 'ReturnDeleteEvent';
  }
  execute(_context: Context, result: MutationResult<DeletedEvent>): StepDecision {
    return gracefulComplete(result.value);
  }
}
