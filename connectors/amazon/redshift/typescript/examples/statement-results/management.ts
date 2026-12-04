// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, jsonCodec, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  newExecuteStatementStep,
  type ExecuteStatementInput,
  type StatementIdentity,
  newDescribeStatementStep,
  type DescribeStatementInput,
  type StatementStatus,
  newListStatementsStep,
  type ListStatementsInput,
  type StatementPage,
  newCancelStatementStep,
  type CancelStatementInput,
  type StatementCancellation,
} from '@superdurable/connector-amazon-redshift';

const ConnectionName = 'amazon-redshift';


/** Submit a SQL statement and return its provider ID. */
export class ExecuteStatementFlow implements Flow<ExecuteStatementInput> {
  private readonly completed = new ExecuteStatementCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'RedshiftExecuteStatementTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ExecuteStatementInput> {
    const operation = newExecuteStatementStep<ExecuteStatementInput>({
      stepType: 'RedshiftExecuteStatement',
      annotations: { groupId: 'redshift-statements', groupLabel: 'Redshift Statements',
        explanation: 'Submit a SQL statement and return its provider ID.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      submitted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:redshift-statements group-label:"Redshift Statements"
// dex:explanation text:"Return the submitted result."
class ExecuteStatementCompleted implements Step<MutationResult<StatementIdentity>> {
  readonly inputCodec = jsonCodec<MutationResult<StatementIdentity>>();
  getStepType(): string { return 'RedshiftExecuteStatementCompleted'; }
  execute(_context: Context, result: MutationResult<StatementIdentity>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read the status of the specified statement. */
export class DescribeStatementFlow implements Flow<DescribeStatementInput> {
  private readonly completed = new DescribeStatementCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'RedshiftDescribeStatementTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DescribeStatementInput> {
    const operation = newDescribeStatementStep<DescribeStatementInput>({
      stepType: 'RedshiftDescribeStatement',
      annotations: { groupId: 'redshift-statements', groupLabel: 'Redshift Statements',
        explanation: 'Read the status of the specified statement.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      described: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:redshift-statements group-label:"Redshift Statements"
// dex:explanation text:"Return the described result."
class DescribeStatementCompleted implements Step<QueryResult<StatementStatus>> {
  readonly inputCodec = jsonCodec<QueryResult<StatementStatus>>();
  getStepType(): string { return 'RedshiftDescribeStatementCompleted'; }
  execute(_context: Context, result: QueryResult<StatementStatus>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one page of statement IDs and statuses. */
export class ListStatementsFlow implements Flow<ListStatementsInput> {
  private readonly completed = new ListStatementsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'RedshiftListStatementsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListStatementsInput> {
    const operation = newListStatementsStep<ListStatementsInput>({
      stepType: 'RedshiftListStatements',
      annotations: { groupId: 'redshift-statements', groupLabel: 'Redshift Statements',
        explanation: 'Read one page of statement IDs and statuses.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:redshift-statements group-label:"Redshift Statements"
// dex:explanation text:"Return the listed result."
class ListStatementsCompleted implements Step<QueryResult<StatementPage>> {
  readonly inputCodec = jsonCodec<QueryResult<StatementPage>>();
  getStepType(): string { return 'RedshiftListStatementsCompleted'; }
  execute(_context: Context, result: QueryResult<StatementPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Cancel the specified statement and confirm its state. */
export class CancelStatementFlow implements Flow<CancelStatementInput> {
  private readonly completed = new CancelStatementCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'RedshiftCancelStatementTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CancelStatementInput> {
    const operation = newCancelStatementStep<CancelStatementInput>({
      stepType: 'RedshiftCancelStatement',
      annotations: { groupId: 'redshift-statements', groupLabel: 'Redshift Statements',
        explanation: 'Cancel the specified statement and confirm its state.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      canceled: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:redshift-statements group-label:"Redshift Statements"
// dex:explanation text:"Return the canceled result."
class CancelStatementCompleted implements Step<MutationResult<StatementCancellation>> {
  readonly inputCodec = jsonCodec<MutationResult<StatementCancellation>>();
  getStepType(): string { return 'RedshiftCancelStatementCompleted'; }
  execute(_context: Context, result: MutationResult<StatementCancellation>): StepDecision {
    return gracefulComplete(result.value);
  }
}
