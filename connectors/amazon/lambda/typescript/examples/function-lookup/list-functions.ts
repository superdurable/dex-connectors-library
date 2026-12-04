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
import type { QueryResult } from '@superdurable/connectors-sdk';
import {
  newListFunctionsStep,
  type Connection,
  type ListFunctionsInput,
  type FunctionPage,
} from '@superdurable/connector-amazon-lambda';

/** List one page of function names and ARNs. */
export class ListFunctionsFlow implements Flow<ListFunctionsInput> {
  private readonly complete = new CompleteListFunctions();
  private readonly operation;

  /** Bind the operation to the project's named connection. */
  constructor(connection: Connection) {
    this.operation = newListFunctionsStep<ListFunctionsInput>({
      stepType: 'CallListFunctions',
      connection,
      connectionName: 'amazon-lambda',
      annotations: {
        groupId: 'lambda',
        groupLabel: 'Amazon Lambda',
        explanation: 'List one page of function names and ARNs.',
      },
      mapToOperationInput: (input) => input,
      listed: this.complete,
    });
  }
  getFlowType(): string {
    return 'AmazonLambdaListFunctionsTypeScript';
  }
  getSteps(): StepList<ListFunctionsInput> {
    return StepList.startStep(this.operation).otherSteps(this.complete);
  }
  getPersistenceSchema(): PersistenceSchema {
    return {};
  }
}

// dex:group group-id:lambda group-label:"Amazon Lambda"
// dex:explanation text:"Return the confirmed Lambda result."
class CompleteListFunctions implements Step<QueryResult<FunctionPage>> {
  getStepType(): string {
    return 'CompleteListFunctions';
  }
  execute(_context: Context, result: QueryResult<FunctionPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}
