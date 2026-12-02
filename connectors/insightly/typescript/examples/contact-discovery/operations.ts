// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, jsonCodec, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  newListRecordsStep,
  type ListRecordsInput,
  type RecordsPage,
  newGetRecordStep,
  type GetRecordInput,
  type Record,
  newSearchRecordsStep,
  type SearchRecordsInput,
  newCreateRecordStep,
  type CreateRecordInput,
  newUpdateRecordStep,
  type UpdateRecordInput,
  newDeleteRecordStep,
  type DeleteRecordInput,
  type DeletedRecord,
} from '@superdurable/connector-insightly';

const ConnectionName = 'insightly';


/** List one page of CRM records. */
export class ListRecordsFlow implements Flow<ListRecordsInput> {
  private readonly completed = new ListRecordsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'InsightlyListRecordsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListRecordsInput> {
    const operation = newListRecordsStep<ListRecordsInput>({
      stepType: 'InsightlyListRecords',
      annotations: { groupId: 'insightly', groupLabel: 'Insightly',
        explanation: 'List one page of CRM records.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:insightly group-label:"Insightly"
// dex:explanation text:"Return the listed result."
class ListRecordsCompleted implements Step<QueryResult<RecordsPage>> {
  readonly inputCodec = jsonCodec<QueryResult<RecordsPage>>();
  getStepType(): string { return 'InsightlyListRecordsCompleted'; }
  execute(_context: Context, result: QueryResult<RecordsPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read a CRM record by ID. */
export class GetRecordFlow implements Flow<GetRecordInput> {
  private readonly completed = new GetRecordCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'InsightlyGetRecordTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetRecordInput> {
    const operation = newGetRecordStep<GetRecordInput>({
      stepType: 'InsightlyGetRecord',
      annotations: { groupId: 'insightly', groupLabel: 'Insightly',
        explanation: 'Read a CRM record by ID.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:insightly group-label:"Insightly"
// dex:explanation text:"Return the found result."
class GetRecordCompleted implements Step<QueryResult<Record>> {
  readonly inputCodec = jsonCodec<QueryResult<Record>>();
  getStepType(): string { return 'InsightlyGetRecordCompleted'; }
  execute(_context: Context, result: QueryResult<Record>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Search CRM records by exact field value. */
export class SearchRecordsFlow implements Flow<SearchRecordsInput> {
  private readonly completed = new SearchRecordsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'InsightlySearchRecordsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<SearchRecordsInput> {
    const operation = newSearchRecordsStep<SearchRecordsInput>({
      stepType: 'InsightlySearchRecords',
      annotations: { groupId: 'insightly', groupLabel: 'Insightly',
        explanation: 'Search CRM records by exact field value.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      searched: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:insightly group-label:"Insightly"
// dex:explanation text:"Return the searched result."
class SearchRecordsCompleted implements Step<QueryResult<RecordsPage>> {
  readonly inputCodec = jsonCodec<QueryResult<RecordsPage>>();
  getStepType(): string { return 'InsightlySearchRecordsCompleted'; }
  execute(_context: Context, result: QueryResult<RecordsPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create a primary CRM record. */
export class CreateRecordFlow implements Flow<CreateRecordInput> {
  private readonly completed = new CreateRecordCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'InsightlyCreateRecordTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateRecordInput> {
    const operation = newCreateRecordStep<CreateRecordInput>({
      stepType: 'InsightlyCreateRecord',
      annotations: { groupId: 'insightly', groupLabel: 'Insightly',
        explanation: 'Create a primary CRM record.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:insightly group-label:"Insightly"
// dex:explanation text:"Return the created result."
class CreateRecordCompleted implements Step<MutationResult<Record>> {
  readonly inputCodec = jsonCodec<MutationResult<Record>>();
  getStepType(): string { return 'InsightlyCreateRecordCompleted'; }
  execute(_context: Context, result: MutationResult<Record>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Update fields on a primary CRM record. */
export class UpdateRecordFlow implements Flow<UpdateRecordInput> {
  private readonly completed = new UpdateRecordCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'InsightlyUpdateRecordTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateRecordInput> {
    const operation = newUpdateRecordStep<UpdateRecordInput>({
      stepType: 'InsightlyUpdateRecord',
      annotations: { groupId: 'insightly', groupLabel: 'Insightly',
        explanation: 'Update fields on a primary CRM record.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:insightly group-label:"Insightly"
// dex:explanation text:"Return the updated result."
class UpdateRecordCompleted implements Step<MutationResult<Record>> {
  readonly inputCodec = jsonCodec<MutationResult<Record>>();
  getStepType(): string { return 'InsightlyUpdateRecordCompleted'; }
  execute(_context: Context, result: MutationResult<Record>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete a primary CRM record. */
export class DeleteRecordFlow implements Flow<DeleteRecordInput> {
  private readonly completed = new DeleteRecordCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'InsightlyDeleteRecordTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteRecordInput> {
    const operation = newDeleteRecordStep<DeleteRecordInput>({
      stepType: 'InsightlyDeleteRecord',
      annotations: { groupId: 'insightly', groupLabel: 'Insightly',
        explanation: 'Delete a primary CRM record.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:insightly group-label:"Insightly"
// dex:explanation text:"Return the deleted result."
class DeleteRecordCompleted implements Step<MutationResult<DeletedRecord>> {
  readonly inputCodec = jsonCodec<MutationResult<DeletedRecord>>();
  getStepType(): string { return 'InsightlyDeleteRecordCompleted'; }
  execute(_context: Context, result: MutationResult<DeletedRecord>): StepDecision {
    return gracefulComplete(result.value);
  }
}
