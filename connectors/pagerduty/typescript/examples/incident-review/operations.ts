// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, jsonCodec, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  newListIncidentNotesStep,
  type ListIncidentNotesInput,
  type IncidentNotes,
  newListLogEntriesStep,
  type ListLogEntriesInput,
  type LogEntryPage,
  newGetLogEntryStep,
  type GetLogEntryInput,
  type LogEntry,
  newGetUserStep,
  type GetUserInput,
  type User,
  newUpdateIncidentStep,
  type UpdateIncidentInput,
  type Incident,
  newCreateIncidentStep,
  type CreateIncidentInput,
  newCreateIncidentNoteStep,
  type CreateIncidentNoteInput,
  type IncidentNote,
} from '@superdurable/connector-pagerduty';

const ConnectionName = 'pagerduty';


/** List notes on a PagerDuty incident. */
export class ListIncidentNotesFlow implements Flow<ListIncidentNotesInput> {
  private readonly completed = new ListIncidentNotesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'PagerDutyListIncidentNotesTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListIncidentNotesInput> {
    const operation = newListIncidentNotesStep<ListIncidentNotesInput>({
      stepType: 'PagerDutyListIncidentNotes',
      annotations: { groupId: 'pagerduty', groupLabel: 'PagerDuty',
        explanation: 'List notes on a PagerDuty incident.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:pagerduty group-label:"PagerDuty"
// dex:explanation text:"Return the listed result."
class ListIncidentNotesCompleted implements Step<QueryResult<IncidentNotes>> {
  readonly inputCodec = jsonCodec<QueryResult<IncidentNotes>>();
  getStepType(): string { return 'PagerDutyListIncidentNotesCompleted'; }
  execute(_context: Context, result: QueryResult<IncidentNotes>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read a page of PagerDuty log entries. */
export class ListLogEntriesFlow implements Flow<ListLogEntriesInput> {
  private readonly completed = new ListLogEntriesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'PagerDutyListLogEntriesTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListLogEntriesInput> {
    const operation = newListLogEntriesStep<ListLogEntriesInput>({
      stepType: 'PagerDutyListLogEntries',
      annotations: { groupId: 'pagerduty', groupLabel: 'PagerDuty',
        explanation: 'Read a page of PagerDuty log entries.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:pagerduty group-label:"PagerDuty"
// dex:explanation text:"Return the listed result."
class ListLogEntriesCompleted implements Step<QueryResult<LogEntryPage>> {
  readonly inputCodec = jsonCodec<QueryResult<LogEntryPage>>();
  getStepType(): string { return 'PagerDutyListLogEntriesCompleted'; }
  execute(_context: Context, result: QueryResult<LogEntryPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Look up a PagerDuty log entry. */
export class GetLogEntryFlow implements Flow<GetLogEntryInput> {
  private readonly completed = new GetLogEntryCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'PagerDutyGetLogEntryTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetLogEntryInput> {
    const operation = newGetLogEntryStep<GetLogEntryInput>({
      stepType: 'PagerDutyGetLogEntry',
      annotations: { groupId: 'pagerduty', groupLabel: 'PagerDuty',
        explanation: 'Look up a PagerDuty log entry.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:pagerduty group-label:"PagerDuty"
// dex:explanation text:"Return the found result."
class GetLogEntryCompleted implements Step<QueryResult<LogEntry>> {
  readonly inputCodec = jsonCodec<QueryResult<LogEntry>>();
  getStepType(): string { return 'PagerDutyGetLogEntryCompleted'; }
  execute(_context: Context, result: QueryResult<LogEntry>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Look up a PagerDuty user. */
export class GetUserFlow implements Flow<GetUserInput> {
  private readonly completed = new GetUserCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'PagerDutyGetUserTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetUserInput> {
    const operation = newGetUserStep<GetUserInput>({
      stepType: 'PagerDutyGetUser',
      annotations: { groupId: 'pagerduty', groupLabel: 'PagerDuty',
        explanation: 'Look up a PagerDuty user.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:pagerduty group-label:"PagerDuty"
// dex:explanation text:"Return the found result."
class GetUserCompleted implements Step<QueryResult<User>> {
  readonly inputCodec = jsonCodec<QueryResult<User>>();
  getStepType(): string { return 'PagerDutyGetUserCompleted'; }
  execute(_context: Context, result: QueryResult<User>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Acknowledge or resolve a PagerDuty incident. */
export class UpdateIncidentFlow implements Flow<UpdateIncidentInput> {
  private readonly completed = new UpdateIncidentCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'PagerDutyUpdateIncidentTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateIncidentInput> {
    const operation = newUpdateIncidentStep<UpdateIncidentInput>({
      stepType: 'PagerDutyUpdateIncident',
      annotations: { groupId: 'pagerduty', groupLabel: 'PagerDuty',
        explanation: 'Acknowledge or resolve a PagerDuty incident.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:pagerduty group-label:"PagerDuty"
// dex:explanation text:"Return the updated result."
class UpdateIncidentCompleted implements Step<MutationResult<Incident>> {
  readonly inputCodec = jsonCodec<MutationResult<Incident>>();
  getStepType(): string { return 'PagerDutyUpdateIncidentCompleted'; }
  execute(_context: Context, result: MutationResult<Incident>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create an incident using a stable incident key. */
export class CreateIncidentFlow implements Flow<CreateIncidentInput> {
  private readonly completed = new CreateIncidentCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'PagerDutyCreateIncidentTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateIncidentInput> {
    const operation = newCreateIncidentStep<CreateIncidentInput>({
      stepType: 'PagerDutyCreateIncident',
      annotations: { groupId: 'pagerduty', groupLabel: 'PagerDuty',
        explanation: 'Create an incident using a stable incident key.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:pagerduty group-label:"PagerDuty"
// dex:explanation text:"Return the created result."
class CreateIncidentCompleted implements Step<MutationResult<Incident>> {
  readonly inputCodec = jsonCodec<MutationResult<Incident>>();
  getStepType(): string { return 'PagerDutyCreateIncidentCompleted'; }
  execute(_context: Context, result: MutationResult<Incident>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Attach a note to a PagerDuty incident. */
export class CreateIncidentNoteFlow implements Flow<CreateIncidentNoteInput> {
  private readonly completed = new CreateIncidentNoteCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'PagerDutyCreateIncidentNoteTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateIncidentNoteInput> {
    const operation = newCreateIncidentNoteStep<CreateIncidentNoteInput>({
      stepType: 'PagerDutyCreateIncidentNote',
      annotations: { groupId: 'pagerduty', groupLabel: 'PagerDuty',
        explanation: 'Attach a note to a PagerDuty incident.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:pagerduty group-label:"PagerDuty"
// dex:explanation text:"Return the created result."
class CreateIncidentNoteCompleted implements Step<MutationResult<IncidentNote>> {
  readonly inputCodec = jsonCodec<MutationResult<IncidentNote>>();
  getStepType(): string { return 'PagerDutyCreateIncidentNoteCompleted'; }
  execute(_context: Context, result: MutationResult<IncidentNote>): StepDecision {
    return gracefulComplete(result.value);
  }
}
