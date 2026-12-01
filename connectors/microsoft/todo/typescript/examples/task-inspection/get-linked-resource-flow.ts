// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  Attribute, StepList, StepRef, goTo, gracefulComplete, jsonCodec,
  type Context, type Flow, type PersistenceSchema, type Step, type StepDecision,
} from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import {
  newGetLinkedResourceStep, type Connection, type LinkedResource,
} from '@superdurable/connector-microsoft-todo';

const connectionName = 'microsoft-todo';

/** Graph IDs selected from the preceding To Do list or resource result. */
export interface Request {
  /** Stable Graph list ID. */
  listId: string;
  /** Stable Graph task ID. */
  taskId: string;
  /** Stable Graph resource ID. */
  resourceId: string;
}
const resultAttribute = new Attribute<LinkedResource>('microsoft-todo-get-linked-resource', jsonCodec<LinkedResource>());

/** Read one linked resource by its Graph IDs. */
export class GetLinkedResourceFlow implements Flow<Request> {
  private readonly start = new StartGetLinkedResource();
  private readonly complete = new CompleteGetLinkedResource();
  private readonly read;

  /** Bind the static provider connection. */
  constructor(connection: Connection) {
    if (connection.reference.name !== connectionName) throw new TypeError('Microsoft To Do connection name differs');
    this.read = newGetLinkedResourceStep<Request>({
      stepType: 'CallGetLinkedResource',
      annotations: { groupId: 'provider', groupLabel: 'Microsoft To Do', explanation: 'Read one linked resource by its Graph IDs.' },
      connection, connectionName, mapToOperationInput: input => input,
      retrieved: new StepRef('CompleteGetLinkedResource'),
    });
  }

  /** Return the stable example Flow identity. */ getFlowType(): string { return 'MicrosoftTodoGetLinkedResourceTypeScript'; }
  /** Register the provider and completion Steps. */
  getSteps(): StepList<Request> { return StepList.startStep(this.start).otherSteps(this.read, this.complete); }
  /** Persist the provider result. */
  getPersistenceSchema(): PersistenceSchema { return { attributes: [resultAttribute] }; }
}

// dex:group group-id:provider group-label:"Microsoft To Do"
// dex:explanation text:"Pass the selected Graph IDs to the provider Step."
class StartGetLinkedResource implements Step<Request> {
  /** Return the stable starting Step identity. */
  getStepType(): string { return 'StartGetLinkedResource'; }

  /** Forward the selected IDs to the connector Step. */
  execute(_context: Context, input: Request): StepDecision {
    return goTo(new StepRef('CallGetLinkedResource'), input);
  }
}

// dex:group group-id:result group-label:"Result"
// dex:explanation text:"Persist the result and complete the Flow."
class CompleteGetLinkedResource implements Step<QueryResult<LinkedResource>> {
  /** Return the stable Step identity. */ getStepType(): string { return 'CompleteGetLinkedResource'; }
  /** Persist and return the provider result. */
  execute(context: Context, result: QueryResult<LinkedResource>): StepDecision {
    resultAttribute.set(context, result.value);
    return gracefulComplete(result.value);
  }
}
