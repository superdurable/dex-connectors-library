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
class Complete implements Step<MutationResult<basecamp.EnrollmentResult>> {
  readonly inputCodec = jsonCodec<MutationResult<basecamp.EnrollmentResult>>();
  getStepType() {
    return 'ReturnEnrollPerson';
  }
  execute(_context: Context, input: MutationResult<basecamp.EnrollmentResult>): StepDecision {
    return gracefulComplete(input.value);
  }
}

/** Enroll an existing or new account person within the configured send cap. */
export class EnrollPersonFlow implements Flow<basecamp.EnrollPersonInput> {
  constructor(private readonly connection: basecamp.Connection<basecamp.Operations>) {}
  getFlowType() {
    return 'BasecampEnrollPersonTypeScript';
  }
  getSteps(): StepList<basecamp.EnrollPersonInput> {
    const complete = new Complete();
    const operation = basecamp.newEnrollPersonStep<basecamp.EnrollPersonInput>({
      stepType: 'EnrollPerson',
      inputCodec: jsonCodec<basecamp.EnrollPersonInput>(),
      annotations: {
        groupId: 'basecamp',
        groupLabel: 'Basecamp',
        explanation: 'Enroll an existing or new account person in the selected account.',
      },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      enrolled: complete,
    });
    return StepList.startStep(operation).otherSteps(complete);
  }
  getPersistenceSchema(): PersistenceSchema {
    return {};
  }
}
