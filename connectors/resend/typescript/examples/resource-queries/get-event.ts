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
  newGetEventStep,
  type Connection,
  type GetEventInput,
  type Event,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Get event from Resend. */
export class GetEventFlow implements Flow<GetEventInput> {
  private readonly complete = new ReturnGetEvent();
  private readonly read;
  constructor(connection: Connection) {
    this.read = newGetEventStep<GetEventInput>({
      stepType: 'GetEvent',
      annotations: { groupId: 'get-event', groupLabel: 'Resend', explanation: 'Get event from Resend.' },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      found: new StepRef('ReturnGetEvent'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendGetEvent';
  }
  getSteps(): StepList<GetEventInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
}

// dex:group group-id:get-event group-label:"Resend"
// dex:explanation text:"Return the projected Event."
class ReturnGetEvent implements Step<QueryResult<Event>> {
  getStepType(): string {
    return 'ReturnGetEvent';
  }
  execute(_context: Context, result: QueryResult<Event>): StepDecision {
    return gracefulComplete(result.value);
  }
}
