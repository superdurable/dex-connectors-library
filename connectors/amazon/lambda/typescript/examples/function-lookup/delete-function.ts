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
  newDeleteFunctionStep,
  type Connection,
  type DeleteFunctionInput,
  type FunctionWriteResult,
} from '@superdurable/connector-amazon-lambda';

/** Delete the explicitly named function and its versions and aliases. */
export class DeleteFunctionFlow implements Flow<DeleteFunctionInput> {
  private readonly complete = new CompleteDeleteFunction();
  private readonly operation;

  /** Bind the operation to the project's named connection. */
  constructor(connection: Connection) {
    this.operation = newDeleteFunctionStep<DeleteFunctionInput>({
      stepType: 'CallDeleteFunction',
      connection,
      connectionName: 'amazon-lambda',
      annotations: {
        groupId: 'lambda',
        groupLabel: 'Amazon Lambda',
        explanation: 'Delete the explicitly named function and its versions and aliases.',
      },
      mapToOperationInput: (input) => input,
      deleted: this.complete,
    });
  }
  getFlowType(): string {
    return 'AmazonLambdaDeleteFunctionTypeScript';
  }
  getSteps(): StepList<DeleteFunctionInput> {
    return StepList.startStep(this.operation).otherSteps(this.complete);
  }
  getPersistenceSchema(): PersistenceSchema {
    return {};
  }
}

// dex:group group-id:lambda group-label:"Amazon Lambda"
// dex:explanation text:"Return the confirmed Lambda result."
class CompleteDeleteFunction implements Step<MutationResult<FunctionWriteResult>> {
  getStepType(): string {
    return 'CompleteDeleteFunction';
  }
  execute(_context: Context, result: MutationResult<FunctionWriteResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}
