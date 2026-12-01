// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { Attribute, StepList, StepRef, goTo, gracefulComplete, jsonCodec, type Context, type Flow, type PersistenceSchema, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  newCreateRowStep, newDeleteRowStep, newGetRowStep, newUpdateRowStep,
  type Connection, type DeleteRowInput, type DeleteRowOutput, type GetRowInput,
  type GetRowOutput, type CreateRowOutput, type UpdateRowInput, type UpdateRowOutput,
} from '@superdurable/connector-supabase';

const ConnectionName = 'supabase';

/** A test table, unused unique key, and replacement name. */
export interface RowLifecycleRequest { table: string; uniqueValue: string; updatedName: string }

const rowRequest = new Attribute('supabase-test-row-request', jsonCodec<RowLifecycleRequest>());

/** Read one row by its equality filter. */
export class RowLookupFlow implements Flow<GetRowInput> {
  private readonly complete = new Listed();
  /** Keep the connection outside Flow state. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable lookup Flow identity. */
  getFlowType(): string { return 'SupabaseRowLookupTypeScript'; }
  /** Register lookup and completion. */
  getSteps(): StepList<GetRowInput> {
    const list = newGetRowStep<GetRowInput>({
      stepType: 'LookupSupabaseRow',
      annotations: { groupId: 'supabase-row', groupLabel: 'Supabase Row', explanation: 'Look up one row by its equality filter.' },
      connection: this.connection, connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.complete,
    });
    return StepList.startStep(list).otherSteps(this.complete);
  }
}

/** Insert, update, and remove one disposable row. */
export class RowLifecycleFlow implements Flow<RowLifecycleRequest> {
  private readonly start = new StartLifecycle();
  private readonly created = new Created();
  private readonly updated = new Updated();
  private readonly deleted = new Deleted();
  /** Keep the connection outside Flow state. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable lifecycle Flow identity. */
  getFlowType(): string { return 'SupabaseTestRowLifecycleTypeScript'; }
  /** Register the create, update, and delete Steps. */
  getSteps(): StepList<RowLifecycleRequest> {
    const create = newCreateRowStep<RowLifecycleRequest>({
      stepType: 'CreateSupabaseTestRow',
      annotations: { groupId: 'supabase-row', groupLabel: 'Supabase Row', explanation: 'Insert a disposable row with a unique external key.' },
      connection: this.connection, connectionName: ConnectionName,
      mapToOperationInput: input => ({ table: input.table, uniqueColumn: 'external_key', uniqueValue: input.uniqueValue,
        values: { external_key: input.uniqueValue, name: 'Dex demo' } }),
      created: this.created,
    });
    const update = newUpdateRowStep<UpdateRowInput>({
      stepType: 'UpdateSupabaseTestRow',
      annotations: { groupId: 'supabase-row', groupLabel: 'Supabase Row', explanation: 'Replace the name on the inserted row.' },
      connection: this.connection, connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.updated,
    });
    const remove = newDeleteRowStep<DeleteRowInput>({
      stepType: 'DeleteSupabaseTestRow',
      annotations: { groupId: 'supabase-row', groupLabel: 'Supabase Row', explanation: 'Delete the disposable row by its unique key.' },
      connection: this.connection, connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.deleted,
    });
    return StepList.startStep(this.start).otherSteps(create, this.created, update, this.updated, remove, this.deleted);
  }
  /** Register the request used by the filtered update and delete. */
  getPersistenceSchema(): PersistenceSchema { return { attributes: [rowRequest] }; }
}

// dex:group group-id:supabase-row group-label:"Supabase Row"
// dex:explanation text:"Return the selected row."
class Listed implements Step<QueryResult<GetRowOutput>> {
  readonly inputCodec = jsonCodec<QueryResult<GetRowOutput>>();
  getStepType(): string { return 'SupabaseLookupCompleted'; }
  execute(_context: Context, result: QueryResult<GetRowOutput>): StepDecision { return gracefulComplete(result.value); }
}

// dex:group group-id:supabase-row group-label:"Supabase Row"
// dex:explanation text:"Persist the unique key before inserting the disposable row."
class StartLifecycle implements Step<RowLifecycleRequest> {
  readonly inputCodec = jsonCodec<RowLifecycleRequest>();
  getStepType(): string { return 'StartSupabaseTestRowLifecycle'; }
  execute(context: Context, request: RowLifecycleRequest): StepDecision {
    rowRequest.set(context, request);
    return goTo(new StepRef('CreateSupabaseTestRow'), request);
  }
}

// dex:group group-id:supabase-row group-label:"Supabase Row"
// dex:explanation text:"Update the inserted row by its original unique key."
class Created implements Step<MutationResult<CreateRowOutput>> {
  readonly inputCodec = jsonCodec<MutationResult<CreateRowOutput>>();
  getStepType(): string { return 'SupabaseTestRowCreated'; }
  execute(context: Context): StepDecision {
    const request = rowRequest.get(context);
    return goTo(new StepRef('UpdateSupabaseTestRow'), { table: request.table, column: 'external_key', value: request.uniqueValue, values: { name: request.updatedName } });
  }
}

// dex:group group-id:supabase-row group-label:"Supabase Row"
// dex:explanation text:"Remove the disposable row by that same key."
class Updated implements Step<MutationResult<UpdateRowOutput>> {
  readonly inputCodec = jsonCodec<MutationResult<UpdateRowOutput>>();
  getStepType(): string { return 'SupabaseTestRowUpdated'; }
  execute(context: Context): StepDecision {
    const request = rowRequest.get(context);
    return goTo(new StepRef('DeleteSupabaseTestRow'), { table: request.table, column: 'external_key', value: request.uniqueValue });
  }
}

// dex:group group-id:supabase-row group-label:"Supabase Row"
// dex:explanation text:"Return the deleted row representation."
class Deleted implements Step<MutationResult<DeleteRowOutput>> {
  readonly inputCodec = jsonCodec<MutationResult<DeleteRowOutput>>();
  getStepType(): string { return 'SupabaseTestRowDeleted'; }
  execute(_context: Context, result: MutationResult<DeleteRowOutput>): StepDecision { return gracefulComplete(result.value); }
}
