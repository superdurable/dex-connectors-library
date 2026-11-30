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
class Complete implements Step<MutationResult<basecamp.Todo>> {
  readonly inputCodec = jsonCodec<MutationResult<basecamp.Todo>>();
  getStepType() {
    return 'ReturnCreateTodo';
  }
  execute(_context: Context, input: MutationResult<basecamp.Todo>): StepDecision {
    return gracefulComplete(input.value);
  }
}

/** Create a to-do within the configured send cap. */
export class CreateTodoFlow implements Flow<basecamp.CreateTodoInput> {
  constructor(private readonly connection: basecamp.Connection<basecamp.Operations>) {}
  getFlowType() {
    return 'BasecampCreateTodoTypeScript';
  }
  getSteps(): StepList<basecamp.CreateTodoInput> {
    const complete = new Complete();
    const operation = basecamp.newCreateTodoStep<basecamp.CreateTodoInput>({
      stepType: 'CreateTodo',
      inputCodec: jsonCodec<basecamp.CreateTodoInput>(),
      annotations: {
        groupId: 'basecamp',
        groupLabel: 'Basecamp',
        explanation: 'Create a to-do in the selected account.',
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
