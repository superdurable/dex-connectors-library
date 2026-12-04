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
  newListEventsStep,
  type Connection,
  type ListEventsInput,
  type EventPage,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** List events from Resend. */
export class ListEventsFlow implements Flow<ListEventsInput> {
  private readonly complete = new ReturnListEvents();
  private readonly read;
  constructor(connection: Connection) {
    this.read = newListEventsStep<ListEventsInput>({
      stepType: 'ListEvents',
      annotations: {
        groupId: 'list-events',
        groupLabel: 'Resend',
        explanation: 'List events from Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      listed: new StepRef('ReturnListEvents'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendListEvents';
  }
  getSteps(): StepList<ListEventsInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
}

// dex:group group-id:list-events group-label:"Resend"
// dex:explanation text:"Return the projected EventPage."
class ReturnListEvents implements Step<QueryResult<EventPage>> {
  getStepType(): string {
    return 'ReturnListEvents';
  }
  execute(_context: Context, result: QueryResult<EventPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}
