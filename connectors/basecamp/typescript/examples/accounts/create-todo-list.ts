// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  StepList,
  gracefulComplete,
  jsonCodec,
  type Context,
  type Flow,
  type PersistenceSchema,
  type Step,
  type StepDecision,
} from '@superdurable/dex';
import type { MutationResult } from '@superdurable/connectors-sdk';
import * as basecamp from '@superdurable/connector-basecamp';

const ConnectionName = 'basecamp';

// dex:group group-id:basecamp group-label:"Basecamp"
// dex:explanation text:"Return the result confirmed by Basecamp."
class Complete implements Step<MutationResult<basecamp.TodoList>> {
  readonly inputCodec = jsonCodec<MutationResult<basecamp.TodoList>>();
  getStepType() {
    return 'ReturnCreateTodoList';
  }
  execute(_context: Context, input: MutationResult<basecamp.TodoList>): StepDecision {
    return gracefulComplete(input.value);
  }
}

/** Create a to-do list within the configured send cap. */
export class CreateTodoListFlow implements Flow<basecamp.CreateTodoListInput> {
  constructor(private readonly connection: basecamp.Connection<basecamp.Operations>) {}
  getFlowType() {
    return 'BasecampCreateTodoListTypeScript';
  }
  getSteps(): StepList<basecamp.CreateTodoListInput> {
    const complete = new Complete();
    const operation = basecamp.newCreateTodoListStep<basecamp.CreateTodoListInput>({
      stepType: 'CreateTodoList',
      inputCodec: jsonCodec<basecamp.CreateTodoListInput>(),
      annotations: {
        groupId: 'basecamp',
        groupLabel: 'Basecamp',
        explanation: 'Create a to-do list in the selected account.',
      },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      created: complete,
    });
    return StepList.startStep(operation).otherSteps(complete);
  }
  getPersistenceSchema(): PersistenceSchema {
    return {};
  }
}
