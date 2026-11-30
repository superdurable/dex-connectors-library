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
import { definitionMaxSends, type MutationResult } from '@superdurable/connectors-sdk';
import * as basecamp from '@superdurable/connector-basecamp';

const ConnectionName = 'basecamp';

// dex:group group-id:basecamp group-label:"Basecamp"
// dex:explanation text:"Return the result confirmed by Basecamp."
class Complete implements Step<MutationResult<basecamp.Project>> {
  readonly inputCodec = jsonCodec<MutationResult<basecamp.Project>>();
  getStepType() {
    return 'ReturnCreateProject';
  }
  execute(_context: Context, input: MutationResult<basecamp.Project>): StepDecision {
    return gracefulComplete(input.value);
  }
}

/** Create a project within the configured send cap. */
export class CreateProjectFlow implements Flow<basecamp.CreateProjectInput> {
  constructor(
    private readonly connection: basecamp.Connection<basecamp.Operations>,
    private readonly maxSends = definitionMaxSends(basecamp.CreateProjectDefinition),
  ) {}
  getFlowType() {
    return 'BasecampCreateProjectTypeScript';
  }
  getSteps(): StepList<basecamp.CreateProjectInput> {
    const complete = new Complete();
    const operation = basecamp.newCreateProjectStep<basecamp.CreateProjectInput>({
      stepType: 'CreateProject',
      inputCodec: jsonCodec<basecamp.CreateProjectInput>(),
      annotations: {
        groupId: 'basecamp',
        groupLabel: 'Basecamp',
        explanation: 'Create a project in the selected account.',
      },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      created: complete,
      maxSends: this.maxSends,
    });
    return StepList.startStep(operation).otherSteps(complete);
  }
  getPersistenceSchema(): PersistenceSchema {
    return {};
  }
}
