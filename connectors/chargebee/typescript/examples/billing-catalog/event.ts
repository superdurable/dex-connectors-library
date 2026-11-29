// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  StepList,
  StepRef,
  goTo,
  gracefulComplete,
  type Context,
  type Flow,
  type Step,
  type StepDecision,
} from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import {
  newListEventsStep,
  newGetEventStep,
  exactIntegerJSONCodec,
  type ListEventsInput,
  type GetEventInput,
  type EventSummary,
  type EventPage,
  type Connection,
  type Operations,
} from '@superdurable/connector-chargebee';

const connectionName = 'chargebee';
/** Inspect the first event from one page, completing immediately if the page is empty. */
export class InspectEventFlow implements Flow<ListEventsInput> {
  private readonly select = new SelectEvent();
  private readonly complete = new ReturnEvent();
  private readonly page;
  private readonly read;
  /** Bind the list and lookup Steps to the chargebee connection. */
  constructor(connection: Connection<Operations>) {
    this.page = newListEventsStep<ListEventsInput>({
      stepType: 'ListBillingEvents',
      annotations: {
        groupId: 'chargebee',
        groupLabel: 'Chargebee',
        explanation: 'Read the requested event page.',
      },
      connection,
      connectionName,
      mapToOperationInput: (selection) => selection,
      listed: new StepRef('SelectBillingEvent'),
    });
    this.read = newGetEventStep<GetEventInput>({
      stepType: 'ReadBillingEvent',
      annotations: {
        groupId: 'chargebee',
        groupLabel: 'Chargebee',
        explanation: 'Look up the event selected from the page.',
      },
      connection,
      connectionName,
      mapToOperationInput: (selection) => selection,
      found: new StepRef('ReturnBillingEvent'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptChargebeeInspectEvent';
  }
  getSteps(): StepList<ListEventsInput> {
    return StepList.startStep(this.page).otherSteps(this.select, this.read, this.complete);
  }
}

// dex:group group-id:chargebee group-label:"Chargebee"
// dex:explanation text:"Select the first event on the requested page."
class SelectEvent implements Step<QueryResult<EventPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<EventPage>>();
  getStepType(): string {
    return 'SelectBillingEvent';
  }
  execute(_context: Context, result: QueryResult<EventPage>): StepDecision {
    const item = result.value.events?.[0];
    if (!item) return gracefulComplete();
    return goTo(new StepRef('ReadBillingEvent'), { eventId: item.id });
  }
}
// dex:group group-id:chargebee group-label:"Chargebee"
// dex:explanation text:"Return the selected event metadata."
class ReturnEvent implements Step<QueryResult<EventSummary>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<EventSummary>>();
  getStepType(): string {
    return 'ReturnBillingEvent';
  }
  execute(_context: Context, result: QueryResult<EventSummary>): StepDecision {
    return gracefulComplete(result.value);
  }
}
