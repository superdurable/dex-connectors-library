// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  StepList,
  gracefulComplete,
  type Context,
  type Flow,
  type PersistenceSchema,
  type Step,
  type StepDecision,
} from '@superdurable/dex';
import type { MutationResult } from '@superdurable/connectors-sdk';
import {
  newUpdateFunctionDescriptionStep,
  type Connection,
  type UpdateFunctionDescriptionInput,
  type FunctionDetails,
} from '@superdurable/connector-amazon-lambda';

/** Replace the description of the named function. */
export class UpdateFunctionDescriptionFlow implements Flow<UpdateFunctionDescriptionInput> {
  private readonly complete = new CompleteUpdateFunctionDescription();
  private readonly operation;

  /** Bind the operation to the project's named connection. */
  constructor(connection: Connection) {
    this.operation = newUpdateFunctionDescriptionStep<UpdateFunctionDescriptionInput>({
      stepType: 'CallUpdateFunctionDescription',
      connection,
      connectionName: 'amazon-lambda',
      annotations: {
        groupId: 'lambda',
        groupLabel: 'Amazon Lambda',
        explanation: 'Replace the description of the named function.',
      },
      mapToOperationInput: (input) => input,
      updated: this.complete,
    });
  }
  getFlowType(): string {
    return 'AmazonLambdaUpdateFunctionDescriptionTypeScript';
  }
  getSteps(): StepList<UpdateFunctionDescriptionInput> {
    return StepList.startStep(this.operation).otherSteps(this.complete);
  }
  getPersistenceSchema(): PersistenceSchema {
    return {};
  }
}

// dex:group group-id:lambda group-label:"Amazon Lambda"
// dex:explanation text:"Return the confirmed Lambda result."
class CompleteUpdateFunctionDescription implements Step<MutationResult<FunctionDetails>> {
  getStepType(): string {
    return 'CompleteUpdateFunctionDescription';
  }
  execute(_context: Context, result: MutationResult<FunctionDetails>): StepDecision {
    return gracefulComplete(result.value);
  }
}
