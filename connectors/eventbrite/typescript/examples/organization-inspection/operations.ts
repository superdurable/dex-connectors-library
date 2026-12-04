// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  exactIntegerJSONCodec,
  newCancelEventStep,
  newCopyEventStep,
  newCreateEventStep,
  newCreateTicketClassStep,
  newDeleteEventStep,
  newGetEventStep,
  newGetOrderStep,
  newGetTicketClassStep,
  newListAttendeesByEventStep,
  newListAttendeesByOrganizationStep,
  newListOrdersByEventStep,
  newListOrdersByOrganizationStep,
  newListTicketClassesStep,
  newPublishEventStep,
  newUnpublishEventStep,
  newUpdateEventStep,
  newUpdateTicketClassStep,
  type AttendeesPage,
  type CancelEventInput,
  type Connection,
  type CopyEventInput,
  type CreateEventInput,
  type CreateTicketClassInput,
  type DeleteEventInput,
  type DeletedEvent,
  type EventMetadata,
  type GetEventInput,
  type GetOrderInput,
  type GetTicketClassInput,
  type ListAttendeesByEventInput,
  type ListAttendeesByOrganizationInput,
  type ListOrdersByEventInput,
  type ListOrdersByOrganizationInput,
  type ListTicketClassesInput,
  type OrderMetadata,
  type OrdersPage,
  type PublishEventInput,
  type TicketClassMetadata,
  type TicketClassesPage,
  type UnpublishEventInput,
  type UpdateEventInput,
  type UpdateTicketClassInput,
} from '@superdurable/connector-eventbrite';

const ConnectionName = 'eventbrite';


/** Read one event's ID, name, and status. */
export class GetEventFlow implements Flow<GetEventInput> {
  private readonly completed = new GetEventCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'EventbriteGetEventTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetEventInput> {
    const operation = newGetEventStep<GetEventInput>({
      stepType: 'EventbriteGetEvent',
      annotations: { groupId: 'eventbrite', groupLabel: 'Eventbrite',
        explanation: "Read one event's ID, name, and status." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:eventbrite group-label:"Eventbrite"
// dex:explanation text:"Return the found result."
class GetEventCompleted implements Step<QueryResult<EventMetadata>> {
  getStepType(): string { return 'EventbriteGetEventCompleted'; }
  execute(_context: Context, result: QueryResult<EventMetadata>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Publish one draft event and confirm its live status. */
export class PublishEventFlow implements Flow<PublishEventInput> {
  private readonly completed = new PublishEventCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'EventbritePublishEventTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<PublishEventInput> {
    const operation = newPublishEventStep<PublishEventInput>({
      stepType: 'EventbritePublishEvent',
      annotations: { groupId: 'eventbrite', groupLabel: 'Eventbrite',
        explanation: "Publish one draft event and confirm its live status." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      published: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:eventbrite group-label:"Eventbrite"
// dex:explanation text:"Return the published result."
class PublishEventCompleted implements Step<MutationResult<EventMetadata>> {
  getStepType(): string { return 'EventbritePublishEventCompleted'; }
  execute(_context: Context, result: MutationResult<EventMetadata>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create one draft event in an organization. */
export class CreateEventFlow implements Flow<CreateEventInput> {
  private readonly completed = new CreateEventCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'EventbriteCreateEventTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateEventInput> {
    const operation = newCreateEventStep<CreateEventInput>({
      stepType: 'EventbriteCreateEvent',
      annotations: { groupId: 'eventbrite', groupLabel: 'Eventbrite',
        explanation: "Create one draft event in an organization." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:eventbrite group-label:"Eventbrite"
// dex:explanation text:"Return the created result."
class CreateEventCompleted implements Step<MutationResult<EventMetadata>> {
  getStepType(): string { return 'EventbriteCreateEventCompleted'; }
  execute(_context: Context, result: MutationResult<EventMetadata>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Copy an event into a new draft event with a new ID. */
export class CopyEventFlow implements Flow<CopyEventInput> {
  private readonly completed = new CopyEventCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'EventbriteCopyEventTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CopyEventInput> {
    const operation = newCopyEventStep<CopyEventInput>({
      stepType: 'EventbriteCopyEvent',
      annotations: { groupId: 'eventbrite', groupLabel: 'Eventbrite',
        explanation: "Copy an event into a new draft event with a new ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      copied: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:eventbrite group-label:"Eventbrite"
// dex:explanation text:"Return the copied result."
class CopyEventCompleted implements Step<MutationResult<EventMetadata>> {
  getStepType(): string { return 'EventbriteCopyEventCompleted'; }
  execute(_context: Context, result: MutationResult<EventMetadata>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace one event's name with the requested text. */
export class UpdateEventFlow implements Flow<UpdateEventInput> {
  private readonly completed = new UpdateEventCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'EventbriteUpdateEventTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateEventInput> {
    const operation = newUpdateEventStep<UpdateEventInput>({
      stepType: 'EventbriteUpdateEvent',
      annotations: { groupId: 'eventbrite', groupLabel: 'Eventbrite',
        explanation: "Replace one event's name with the requested text." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:eventbrite group-label:"Eventbrite"
// dex:explanation text:"Return the updated result."
class UpdateEventCompleted implements Step<MutationResult<EventMetadata>> {
  getStepType(): string { return 'EventbriteUpdateEventCompleted'; }
  execute(_context: Context, result: MutationResult<EventMetadata>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Remove one live event from publication after checking its current status. */
export class UnpublishEventFlow implements Flow<UnpublishEventInput> {
  private readonly completed = new UnpublishEventCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'EventbriteUnpublishEventTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UnpublishEventInput> {
    const operation = newUnpublishEventStep<UnpublishEventInput>({
      stepType: 'EventbriteUnpublishEvent',
      annotations: { groupId: 'eventbrite', groupLabel: 'Eventbrite',
        explanation: "Remove one live event from publication after checking its current status." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      unpublished: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:eventbrite group-label:"Eventbrite"
// dex:explanation text:"Return the unpublished result."
class UnpublishEventCompleted implements Step<MutationResult<EventMetadata>> {
  getStepType(): string { return 'EventbriteUnpublishEventCompleted'; }
  execute(_context: Context, result: MutationResult<EventMetadata>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Cancel one event after checking its current status. */
export class CancelEventFlow implements Flow<CancelEventInput> {
  private readonly completed = new CancelEventCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'EventbriteCancelEventTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CancelEventInput> {
    const operation = newCancelEventStep<CancelEventInput>({
      stepType: 'EventbriteCancelEvent',
      annotations: { groupId: 'eventbrite', groupLabel: 'Eventbrite',
        explanation: "Cancel one event after checking its current status." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      canceled: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:eventbrite group-label:"Eventbrite"
// dex:explanation text:"Return the canceled result."
class CancelEventCompleted implements Step<MutationResult<EventMetadata>> {
  getStepType(): string { return 'EventbriteCancelEventCompleted'; }
  execute(_context: Context, result: MutationResult<EventMetadata>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete an event, treating an already absent event as deleted. */
export class DeleteEventFlow implements Flow<DeleteEventInput> {
  private readonly completed = new DeleteEventCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'EventbriteDeleteEventTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteEventInput> {
    const operation = newDeleteEventStep<DeleteEventInput>({
      stepType: 'EventbriteDeleteEvent',
      annotations: { groupId: 'eventbrite', groupLabel: 'Eventbrite',
        explanation: "Delete an event, treating an already absent event as deleted." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:eventbrite group-label:"Eventbrite"
// dex:explanation text:"Return the deleted result."
class DeleteEventCompleted implements Step<MutationResult<DeletedEvent>> {
  getStepType(): string { return 'EventbriteDeleteEventCompleted'; }
  execute(_context: Context, result: MutationResult<DeletedEvent>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List one page of attendee identities and statuses for an event. */
export class ListAttendeesByEventFlow implements Flow<ListAttendeesByEventInput> {
  private readonly completed = new ListAttendeesByEventCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'EventbriteListAttendeesByEventTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListAttendeesByEventInput> {
    const operation = newListAttendeesByEventStep<ListAttendeesByEventInput>({
      stepType: 'EventbriteListAttendeesByEvent',
      annotations: { groupId: 'eventbrite', groupLabel: 'Eventbrite',
        explanation: "List one page of attendee identities and statuses for an event." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:eventbrite group-label:"Eventbrite"
// dex:explanation text:"Return the listed result."
class ListAttendeesByEventCompleted implements Step<QueryResult<AttendeesPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<AttendeesPage>>();
  getStepType(): string { return 'EventbriteListAttendeesByEventCompleted'; }
  execute(_context: Context, result: QueryResult<AttendeesPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List one page of attendee identities and statuses across an organization. */
export class ListAttendeesByOrganizationFlow implements Flow<ListAttendeesByOrganizationInput> {
  private readonly completed = new ListAttendeesByOrganizationCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'EventbriteListAttendeesByOrganizationTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListAttendeesByOrganizationInput> {
    const operation = newListAttendeesByOrganizationStep<ListAttendeesByOrganizationInput>({
      stepType: 'EventbriteListAttendeesByOrganization',
      annotations: { groupId: 'eventbrite', groupLabel: 'Eventbrite',
        explanation: "List one page of attendee identities and statuses across an organization." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:eventbrite group-label:"Eventbrite"
// dex:explanation text:"Return the listed result."
class ListAttendeesByOrganizationCompleted implements Step<QueryResult<AttendeesPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<AttendeesPage>>();
  getStepType(): string { return 'EventbriteListAttendeesByOrganizationCompleted'; }
  execute(_context: Context, result: QueryResult<AttendeesPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one order's identity, status, and creation time. */
export class GetOrderFlow implements Flow<GetOrderInput> {
  private readonly completed = new GetOrderCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'EventbriteGetOrderTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetOrderInput> {
    const operation = newGetOrderStep<GetOrderInput>({
      stepType: 'EventbriteGetOrder',
      annotations: { groupId: 'eventbrite', groupLabel: 'Eventbrite',
        explanation: "Read one order's identity, status, and creation time." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:eventbrite group-label:"Eventbrite"
// dex:explanation text:"Return the found result."
class GetOrderCompleted implements Step<QueryResult<OrderMetadata>> {
  getStepType(): string { return 'EventbriteGetOrderCompleted'; }
  execute(_context: Context, result: QueryResult<OrderMetadata>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List one page of order identities and statuses for an event. */
export class ListOrdersByEventFlow implements Flow<ListOrdersByEventInput> {
  private readonly completed = new ListOrdersByEventCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'EventbriteListOrdersByEventTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListOrdersByEventInput> {
    const operation = newListOrdersByEventStep<ListOrdersByEventInput>({
      stepType: 'EventbriteListOrdersByEvent',
      annotations: { groupId: 'eventbrite', groupLabel: 'Eventbrite',
        explanation: "List one page of order identities and statuses for an event." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:eventbrite group-label:"Eventbrite"
// dex:explanation text:"Return the listed result."
class ListOrdersByEventCompleted implements Step<QueryResult<OrdersPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<OrdersPage>>();
  getStepType(): string { return 'EventbriteListOrdersByEventCompleted'; }
  execute(_context: Context, result: QueryResult<OrdersPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List one page of order identities and statuses across an organization. */
export class ListOrdersByOrganizationFlow implements Flow<ListOrdersByOrganizationInput> {
  private readonly completed = new ListOrdersByOrganizationCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'EventbriteListOrdersByOrganizationTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListOrdersByOrganizationInput> {
    const operation = newListOrdersByOrganizationStep<ListOrdersByOrganizationInput>({
      stepType: 'EventbriteListOrdersByOrganization',
      annotations: { groupId: 'eventbrite', groupLabel: 'Eventbrite',
        explanation: "List one page of order identities and statuses across an organization." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:eventbrite group-label:"Eventbrite"
// dex:explanation text:"Return the listed result."
class ListOrdersByOrganizationCompleted implements Step<QueryResult<OrdersPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<OrdersPage>>();
  getStepType(): string { return 'EventbriteListOrdersByOrganizationCompleted'; }
  execute(_context: Context, result: QueryResult<OrdersPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Retrieve one ticket class identity, name, and quantity. */
export class GetTicketClassFlow implements Flow<GetTicketClassInput> {
  private readonly completed = new GetTicketClassCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'EventbriteGetTicketClassTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetTicketClassInput> {
    const operation = newGetTicketClassStep<GetTicketClassInput>({
      stepType: 'EventbriteGetTicketClass',
      annotations: { groupId: 'eventbrite', groupLabel: 'Eventbrite',
        explanation: "Retrieve one ticket class identity, name, and quantity." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:eventbrite group-label:"Eventbrite"
// dex:explanation text:"Return the found result."
class GetTicketClassCompleted implements Step<QueryResult<TicketClassMetadata>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<TicketClassMetadata>>();
  getStepType(): string { return 'EventbriteGetTicketClassCompleted'; }
  execute(_context: Context, result: QueryResult<TicketClassMetadata>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List one event's ticket classes with pagination. */
export class ListTicketClassesFlow implements Flow<ListTicketClassesInput> {
  private readonly completed = new ListTicketClassesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'EventbriteListTicketClassesTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListTicketClassesInput> {
    const operation = newListTicketClassesStep<ListTicketClassesInput>({
      stepType: 'EventbriteListTicketClasses',
      annotations: { groupId: 'eventbrite', groupLabel: 'Eventbrite',
        explanation: "List one event's ticket classes with pagination." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:eventbrite group-label:"Eventbrite"
// dex:explanation text:"Return the listed result."
class ListTicketClassesCompleted implements Step<QueryResult<TicketClassesPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<TicketClassesPage>>();
  getStepType(): string { return 'EventbriteListTicketClassesCompleted'; }
  execute(_context: Context, result: QueryResult<TicketClassesPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace one ticket class name and verify the change. */
export class UpdateTicketClassFlow implements Flow<UpdateTicketClassInput> {
  private readonly completed = new UpdateTicketClassCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'EventbriteUpdateTicketClassTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateTicketClassInput> {
    const operation = newUpdateTicketClassStep<UpdateTicketClassInput>({
      stepType: 'EventbriteUpdateTicketClass',
      annotations: { groupId: 'eventbrite', groupLabel: 'Eventbrite',
        explanation: "Replace one ticket class name and verify the change." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:eventbrite group-label:"Eventbrite"
// dex:explanation text:"Return the updated result."
class UpdateTicketClassCompleted implements Step<MutationResult<TicketClassMetadata>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<TicketClassMetadata>>();
  getStepType(): string { return 'EventbriteUpdateTicketClassCompleted'; }
  execute(_context: Context, result: MutationResult<TicketClassMetadata>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create one free ticket class for an event. */
export class CreateTicketClassFlow implements Flow<CreateTicketClassInput> {
  private readonly completed = new CreateTicketClassCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'EventbriteCreateTicketClassTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateTicketClassInput> {
    const operation = newCreateTicketClassStep<CreateTicketClassInput>({
      stepType: 'EventbriteCreateTicketClass',
      inputCodec: exactIntegerJSONCodec<CreateTicketClassInput>(),
      annotations: { groupId: 'eventbrite', groupLabel: 'Eventbrite',
        explanation: "Create one free ticket class for an event." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:eventbrite group-label:"Eventbrite"
// dex:explanation text:"Return the created result."
class CreateTicketClassCompleted implements Step<MutationResult<TicketClassMetadata>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<TicketClassMetadata>>();
  getStepType(): string { return 'EventbriteCreateTicketClassCompleted'; }
  execute(_context: Context, result: MutationResult<TicketClassMetadata>): StepDecision {
    return gracefulComplete(result.value);
  }
}
