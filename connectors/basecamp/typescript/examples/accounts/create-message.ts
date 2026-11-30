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
class Complete implements Step<MutationResult<basecamp.Message>> {
  readonly inputCodec = jsonCodec<MutationResult<basecamp.Message>>();
  getStepType() {
    return 'ReturnCreateMessage';
  }
  execute(_context: Context, input: MutationResult<basecamp.Message>): StepDecision {
    return gracefulComplete(input.value);
  }
}

/** Create a message within the configured send cap. */
export class CreateMessageFlow implements Flow<basecamp.CreateMessageInput> {
  constructor(private readonly connection: basecamp.Connection<basecamp.Operations>) {}
  getFlowType() {
    return 'BasecampCreateMessageTypeScript';
  }
  getSteps(): StepList<basecamp.CreateMessageInput> {
    const complete = new Complete();
    const operation = basecamp.newCreateMessageStep<basecamp.CreateMessageInput>({
      stepType: 'CreateMessage',
      inputCodec: jsonCodec<basecamp.CreateMessageInput>(),
      annotations: {
        groupId: 'basecamp',
        groupLabel: 'Basecamp',
        explanation: 'Create a message in the selected account.',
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
