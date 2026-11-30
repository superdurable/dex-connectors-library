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
// dex:explanation text:"Return the to-do confirmed by Basecamp."
class Complete implements Step<MutationResult<basecamp.Todo>> {
  readonly inputCodec = jsonCodec<MutationResult<basecamp.Todo>>();
  getStepType() {
    return 'ReturnUpdateTodo';
  }
  execute(_context: Context, input: MutationResult<basecamp.Todo>): StepDecision {
    return gracefulComplete(input.value);
  }
}

/** Replace the selected to-do with its complete editable state. */
export class UpdateTodoFlow implements Flow<basecamp.UpdateTodoInput> {
  constructor(private readonly connection: basecamp.Connection<basecamp.Operations>) {}
  getFlowType() {
    return 'BasecampUpdateTodoTypeScript';
  }
  getSteps(): StepList<basecamp.UpdateTodoInput> {
    const complete = new Complete();
    const update = basecamp.newUpdateTodoStep<basecamp.UpdateTodoInput>({
      stepType: 'UpdateTodo',
      inputCodec: jsonCodec<basecamp.UpdateTodoInput>(),
      annotations: {
        groupId: 'basecamp',
        groupLabel: 'Basecamp',
        explanation: 'Replace the selected to-do.',
      },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      updated: complete,
    });
    return StepList.startStep(update).otherSteps(complete);
  }
  getPersistenceSchema(): PersistenceSchema {
    return {};
  }
}
