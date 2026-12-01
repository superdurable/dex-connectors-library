// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  Attribute, StepList, StepRef, goTo, gracefulComplete, jsonCodec,
  type Context, type Flow, type PersistenceSchema, type Step, type StepDecision,
} from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import {
  newListLinkedResourcesStep, type Connection, type LinkedResourcesPage,
} from '@superdurable/connector-microsoft-todo';

const connectionName = 'microsoft-todo';

/** Graph IDs selected from the preceding To Do list or resource result. */
export interface Request {
  /** Stable Graph list ID. */
  listId: string;
  /** Stable Graph task ID. */
  taskId: string;
}
const resultAttribute = new Attribute<LinkedResourcesPage>('microsoft-todo-list-linked-resources', jsonCodec<LinkedResourcesPage>());

/** Read the linked resources for one To Do task. */
export class ListLinkedResourcesFlow implements Flow<Request> {
  private readonly start = new StartListLinkedResources();
  private readonly complete = new CompleteListLinkedResources();
  private readonly read;

  /** Bind the static provider connection. */
  constructor(connection: Connection) {
    if (connection.reference.name !== connectionName) throw new TypeError('Microsoft To Do connection name differs');
    this.read = newListLinkedResourcesStep<Request>({
      stepType: 'CallListLinkedResources',
      annotations: { groupId: 'provider', groupLabel: 'Microsoft To Do', explanation: 'Read the linked resources for one To Do task.' },
      connection, connectionName, mapToOperationInput: input => input,
      listed: new StepRef('CompleteListLinkedResources'),
    });
  }

  /** Return the stable example Flow identity. */ getFlowType(): string { return 'MicrosoftTodoListLinkedResourcesTypeScript'; }
  /** Register the provider and completion Steps. */
  getSteps(): StepList<Request> { return StepList.startStep(this.start).otherSteps(this.read, this.complete); }
  /** Persist the provider result. */
  getPersistenceSchema(): PersistenceSchema { return { attributes: [resultAttribute] }; }
}

// dex:group group-id:provider group-label:"Microsoft To Do"
// dex:explanation text:"Pass the selected Graph IDs to the provider Step."
class StartListLinkedResources implements Step<Request> {
  /** Return the stable starting Step identity. */
  getStepType(): string { return 'StartListLinkedResources'; }

  /** Forward the selected IDs to the connector Step. */
  execute(_context: Context, input: Request): StepDecision {
    return goTo(new StepRef('CallListLinkedResources'), input);
  }
}

// dex:group group-id:result group-label:"Result"
// dex:explanation text:"Persist the result and complete the Flow."
class CompleteListLinkedResources implements Step<QueryResult<LinkedResourcesPage>> {
  /** Return the stable Step identity. */ getStepType(): string { return 'CompleteListLinkedResources'; }
  /** Persist and return the provider result. */
  execute(context: Context, result: QueryResult<LinkedResourcesPage>): StepDecision {
    resultAttribute.set(context, result.value);
    return gracefulComplete(result.value);
  }
}
