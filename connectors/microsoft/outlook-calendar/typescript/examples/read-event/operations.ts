// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, jsonCodec, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  newListCalendarsStep,
  type ListCalendarsInput,
  type ListCalendarsOutput,
  newGetCalendarStep,
  type GetCalendarInput,
  type Calendar,
  newCreateCalendarStep,
  type CreateCalendarInput,
  newUpdateCalendarStep,
  type UpdateCalendarInput,
  newDeleteCalendarStep,
  type DeleteCalendarInput,
  type DeleteCalendarOutput,
  newDeleteEventStep,
  type DeleteEventInput,
  type DeleteEventOutput,
} from '@superdurable/connector-microsoft-outlook-calendar';

const ConnectionName = 'outlook-calendar-scheduler';


/** Read one calendar page from the connected mailbox. */
export class ListCalendarsFlow implements Flow<ListCalendarsInput> {
  private readonly completed = new ListCalendarsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'OutlookCalendarListCalendarsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListCalendarsInput> {
    const operation = newListCalendarsStep<ListCalendarsInput>({
      stepType: 'OutlookCalendarListCalendars',
      annotations: { groupId: 'outlook-calendar', groupLabel: 'OutlookCalendar',
        explanation: 'Read one calendar page from the connected mailbox.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:outlook-calendar group-label:"OutlookCalendar"
// dex:explanation text:"Return the listed result."
class ListCalendarsCompleted implements Step<QueryResult<ListCalendarsOutput>> {
  readonly inputCodec = jsonCodec<QueryResult<ListCalendarsOutput>>();
  getStepType(): string { return 'OutlookCalendarListCalendarsCompleted'; }
  execute(_context: Context, result: QueryResult<ListCalendarsOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read a calendar by its Graph ID. */
export class GetCalendarFlow implements Flow<GetCalendarInput> {
  private readonly completed = new GetCalendarCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'OutlookCalendarGetCalendarTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetCalendarInput> {
    const operation = newGetCalendarStep<GetCalendarInput>({
      stepType: 'OutlookCalendarGetCalendar',
      annotations: { groupId: 'outlook-calendar', groupLabel: 'OutlookCalendar',
        explanation: 'Read a calendar by its Graph ID.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:outlook-calendar group-label:"OutlookCalendar"
// dex:explanation text:"Return the found result."
class GetCalendarCompleted implements Step<QueryResult<Calendar>> {
  readonly inputCodec = jsonCodec<QueryResult<Calendar>>();
  getStepType(): string { return 'OutlookCalendarGetCalendarCompleted'; }
  execute(_context: Context, result: QueryResult<Calendar>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create a named calendar in the connected mailbox. */
export class CreateCalendarFlow implements Flow<CreateCalendarInput> {
  private readonly completed = new CreateCalendarCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'OutlookCalendarCreateCalendarTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateCalendarInput> {
    const operation = newCreateCalendarStep<CreateCalendarInput>({
      stepType: 'OutlookCalendarCreateCalendar',
      annotations: { groupId: 'outlook-calendar', groupLabel: 'OutlookCalendar',
        explanation: 'Create a named calendar in the connected mailbox.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:outlook-calendar group-label:"OutlookCalendar"
// dex:explanation text:"Return the created result."
class CreateCalendarCompleted implements Step<MutationResult<Calendar>> {
  readonly inputCodec = jsonCodec<MutationResult<Calendar>>();
  getStepType(): string { return 'OutlookCalendarCreateCalendarCompleted'; }
  execute(_context: Context, result: MutationResult<Calendar>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Set the name of a calendar by ID. */
export class UpdateCalendarFlow implements Flow<UpdateCalendarInput> {
  private readonly completed = new UpdateCalendarCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'OutlookCalendarUpdateCalendarTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateCalendarInput> {
    const operation = newUpdateCalendarStep<UpdateCalendarInput>({
      stepType: 'OutlookCalendarUpdateCalendar',
      annotations: { groupId: 'outlook-calendar', groupLabel: 'OutlookCalendar',
        explanation: 'Set the name of a calendar by ID.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:outlook-calendar group-label:"OutlookCalendar"
// dex:explanation text:"Return the updated result."
class UpdateCalendarCompleted implements Step<MutationResult<Calendar>> {
  readonly inputCodec = jsonCodec<MutationResult<Calendar>>();
  getStepType(): string { return 'OutlookCalendarUpdateCalendarCompleted'; }
  execute(_context: Context, result: MutationResult<Calendar>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete one non-default calendar by ID. */
export class DeleteCalendarFlow implements Flow<DeleteCalendarInput> {
  private readonly completed = new DeleteCalendarCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'OutlookCalendarDeleteCalendarTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteCalendarInput> {
    const operation = newDeleteCalendarStep<DeleteCalendarInput>({
      stepType: 'OutlookCalendarDeleteCalendar',
      annotations: { groupId: 'outlook-calendar', groupLabel: 'OutlookCalendar',
        explanation: 'Delete one non-default calendar by ID.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:outlook-calendar group-label:"OutlookCalendar"
// dex:explanation text:"Return the deleted result."
class DeleteCalendarCompleted implements Step<MutationResult<DeleteCalendarOutput>> {
  readonly inputCodec = jsonCodec<MutationResult<DeleteCalendarOutput>>();
  getStepType(): string { return 'OutlookCalendarDeleteCalendarCompleted'; }
  execute(_context: Context, result: MutationResult<DeleteCalendarOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete one event or occurrence by Graph ID. */
export class DeleteEventFlow implements Flow<DeleteEventInput> {
  private readonly completed = new DeleteEventCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'OutlookCalendarDeleteEventTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteEventInput> {
    const operation = newDeleteEventStep<DeleteEventInput>({
      stepType: 'OutlookCalendarDeleteEvent',
      annotations: { groupId: 'outlook-calendar', groupLabel: 'OutlookCalendar',
        explanation: 'Delete one event or occurrence by Graph ID.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:outlook-calendar group-label:"OutlookCalendar"
// dex:explanation text:"Return the deleted result."
class DeleteEventCompleted implements Step<MutationResult<DeleteEventOutput>> {
  readonly inputCodec = jsonCodec<MutationResult<DeleteEventOutput>>();
  getStepType(): string { return 'OutlookCalendarDeleteEventCompleted'; }
  execute(_context: Context, result: MutationResult<DeleteEventOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}
