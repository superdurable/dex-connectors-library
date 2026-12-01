// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  Attribute, StepList, StepRef, goTo, gracefulComplete, jsonCodec,
  type Context, type Flow, type PersistenceSchema, type Step, type StepDecision,
} from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import {
  newGetTaskStep, type Connection, type Task,
} from '@superdurable/connector-microsoft-todo';

const connectionName = 'microsoft-todo';

/** Graph IDs selected from the preceding To Do list or resource result. */
export interface Request {
  /** Stable Graph list ID. */
  listId: string;
  /** Stable Graph task ID. */
  taskId: string;
}
const resultAttribute = new Attribute<Task>('microsoft-todo-get-task', jsonCodec<Task>());

/** Read one To Do task by its list and task IDs. */
export class GetTaskFlow implements Flow<Request> {
  private readonly start = new StartGetTask();
  private readonly complete = new CompleteGetTask();
  private readonly read;

  /** Bind the static provider connection. */
  constructor(connection: Connection) {
    if (connection.reference.name !== connectionName) throw new TypeError('Microsoft To Do connection name differs');
    this.read = newGetTaskStep<Request>({
      stepType: 'CallGetTask',
      annotations: { groupId: 'provider', groupLabel: 'Microsoft To Do', explanation: 'Read one To Do task by its list and task IDs.' },
      connection, connectionName, mapToOperationInput: input => input,
      retrieved: new StepRef('CompleteGetTask'),
    });
  }

  /** Return the stable example Flow identity. */ getFlowType(): string { return 'MicrosoftTodoGetTaskTypeScript'; }
  /** Register the provider and completion Steps. */
  getSteps(): StepList<Request> { return StepList.startStep(this.start).otherSteps(this.read, this.complete); }
  /** Persist the provider result. */
  getPersistenceSchema(): PersistenceSchema { return { attributes: [resultAttribute] }; }
}

// dex:group group-id:provider group-label:"Microsoft To Do"
// dex:explanation text:"Pass the selected Graph IDs to the provider Step."
class StartGetTask implements Step<Request> {
  /** Return the stable starting Step identity. */
  getStepType(): string { return 'StartGetTask'; }

  /** Forward the selected IDs to the connector Step. */
  execute(_context: Context, input: Request): StepDecision {
    return goTo(new StepRef('CallGetTask'), input);
  }
}

// dex:group group-id:result group-label:"Result"
// dex:explanation text:"Persist the result and complete the Flow."
class CompleteGetTask implements Step<QueryResult<Task>> {
  /** Return the stable Step identity. */ getStepType(): string { return 'CompleteGetTask'; }
  /** Persist and return the provider result. */
  execute(context: Context, result: QueryResult<Task>): StepDecision {
    resultAttribute.set(context, result.value);
    return gracefulComplete(result.value);
  }
}
