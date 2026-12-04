// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  Attribute, StepList, StepRef, goTo, gracefulComplete, jsonCodec,
  type Context, type Flow, type PersistenceSchema, type Step, type StepDecision,
} from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import {
  newGetTaskListStep, type Connection, type TaskList,
} from '@superdurable/connector-microsoft-todo';

const connectionName = 'microsoft-todo';

/** Graph IDs selected from the preceding To Do list or resource result. */
export interface Request {
  /** Stable Graph list ID. */
  listId: string;
}
const resultAttribute = new Attribute<TaskList>('microsoft-todo-get-task-list', jsonCodec<TaskList>());

/** Read one To Do list by its Graph ID. */
export class GetTaskListFlow implements Flow<Request> {
  private readonly start = new StartGetTaskList();
  private readonly complete = new CompleteGetTaskList();
  private readonly read;

  /** Bind the static provider connection. */
  constructor(connection: Connection) {
    if (connection.reference.name !== connectionName) throw new TypeError('Microsoft To Do connection name differs');
    this.read = newGetTaskListStep<Request>({
      stepType: 'CallGetTaskList',
      annotations: { groupId: 'provider', groupLabel: 'Microsoft To Do', explanation: 'Read one To Do list by its Graph ID.' },
      connection, connectionName, mapToOperationInput: input => input,
      retrieved: new StepRef('CompleteGetTaskList'),
    });
  }

  /** Return the stable example Flow identity. */ getFlowType(): string { return 'MicrosoftTodoGetTaskListTypeScript'; }
  /** Register the provider and completion Steps. */
  getSteps(): StepList<Request> { return StepList.startStep(this.start).otherSteps(this.read, this.complete); }
  /** Persist the provider result. */
  getPersistenceSchema(): PersistenceSchema { return { attributes: [resultAttribute] }; }
}

// dex:group group-id:provider group-label:"Microsoft To Do"
// dex:explanation text:"Pass the selected Graph IDs to the provider Step."
class StartGetTaskList implements Step<Request> {
  /** Return the stable starting Step identity. */
  getStepType(): string { return 'StartGetTaskList'; }

  /** Forward the selected IDs to the connector Step. */
  execute(_context: Context, input: Request): StepDecision {
    return goTo(new StepRef('CallGetTaskList'), input);
  }
}

// dex:group group-id:result group-label:"Result"
// dex:explanation text:"Persist the result and complete the Flow."
class CompleteGetTaskList implements Step<QueryResult<TaskList>> {
  /** Return the stable Step identity. */ getStepType(): string { return 'CompleteGetTaskList'; }
  /** Persist and return the provider result. */
  execute(context: Context, result: QueryResult<TaskList>): StepDecision {
    resultAttribute.set(context, result.value);
    return gracefulComplete(result.value);
  }
}
