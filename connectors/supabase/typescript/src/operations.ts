// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { isDeepStrictEqual } from 'node:util';
import { definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, newQueryBranch, newQueryRetry, zeroReceipt, type Call, type Failure, type Mutation, type MutationAttempt, type Query, type QueryAttempt } from '@superdurable/connectors-sdk';
import { CheckpointError, InsufficientTimeError, newFence } from '@superdurable/connectors-sdk/singledispatch';
import { failure, isDefiniteRowRefusal, mutationExchange, parseProviderJSON, queryExchange, rowWriteExchange, type SupabaseClient } from './client.js';
import { CreateRowDefinition, DeleteRowDefinition, GetRowDefinition, SelectRowsDefinition, UpdateRowDefinition, UpsertRowsDefinition } from './generated/definitions.js';
import type { CreateRowInput, CreateRowOutput, DeleteRowInput, DeleteRowOutput, GetRowInput, GetRowOutput, SelectRowsInput, SelectRowsOutput, UpdateRowInput, UpdateRowOutput, UpsertRowsInput, UpsertRowsOutput } from './generated/models.js';

const identifier = /^[A-Za-z0-9_-]+$/;
const columnList = /^[A-Za-z_][A-Za-z0-9_]*(,[A-Za-z_][A-Za-z0-9_]*)*$/;
const emptyOutput = { data: null };

/** Read one bounded PostgREST page. */
export class SelectRowsOperation implements Query<SelectRowsInput, SelectRowsOutput> {
  /** Bind one Supabase client. */ constructor(private readonly client: SupabaseClient) {}
  /** Return the manifest operation contract. */ definition() { return SelectRowsDefinition; }
  /** Validate, request, and classify one query attempt. */
  async invoke(call: Call, input: SelectRowsInput): Promise<QueryAttempt<SelectRowsOutput>> {
    if (!identifier.test(input.table) || !Number.isInteger(input.limit ?? 0) || (input.limit ?? 0) < 0 || (input.limit ?? 0) > 1000 || !Number.isInteger(input.offset ?? 0) || (input.offset ?? 0) < 0) {
      return newQueryBranch('defect', emptyOutput, zeroReceipt(), failure('selectRows', 'VALIDATION', 'invalid table, limit, or offset'));
    }
    if (input.columns && !columnList.test(input.columns)) return newQueryBranch('defect', emptyOutput, zeroReceipt(), failure('selectRows', 'VALIDATION', 'columns must be comma-separated identifiers'));
    const query = new URLSearchParams();
    query.set('select', input.columns || '*'); query.set('limit', String(input.limit || 100));
    if (input.offset) query.set('offset', String(input.offset));
    return queryExchange(await this.client.exchange(call, 'selectRows', 'GET', `/${input.table}`, query));
  }
}

/** Repeat-safe merge by database-enforced conflict columns. */
export class UpsertRowsOperation implements Mutation<UpsertRowsInput, UpsertRowsOutput> {
  /** Bind one Supabase client. */ constructor(private readonly client: SupabaseClient) {}
  /** Return the manifest operation contract. */ definition() { return UpsertRowsDefinition; }
  /** Reuse the Dex Call ID; the conflict key makes repeated writes safe. */ idempotencyKey(callId: string): string { return callId; }
  /** Validate, request, and classify one mutation attempt. */
  async invoke(call: Call, input: UpsertRowsInput): Promise<MutationAttempt<UpsertRowsOutput>> {
    if (!identifier.test(input.table) || !columnList.test(input.onConflict) || !Array.isArray(input.rows) || input.rows.length < 1 || input.rows.length > 100) {
      return newMutationBranch('defect', emptyOutput, zeroReceipt(), failure('upsertRows', 'VALIDATION', 'table, unique onConflict, and 1 through 100 rows are required'));
    }
    const conflictColumns = input.onConflict.split(',');
    const seenKeys = new Set<string>();
    for (const row of input.rows) {
      if (!row || typeof row !== 'object' || Array.isArray(row) || Object.keys(row).length === 0) return newMutationBranch('defect', emptyOutput, zeroReceipt(), failure('upsertRows', 'VALIDATION', 'rows must not be empty'));
      const keyValues = conflictColumns.map(column => row[column]);
      if (keyValues.some(value => value === null || value === undefined)) return newMutationBranch('defect', emptyOutput, zeroReceipt(), failure('upsertRows', 'VALIDATION', 'every row must contain non-null onConflict columns'));
      let key: string;
      try { key = JSON.stringify(keyValues); if (key === undefined) throw new TypeError(); }
      catch { return newMutationBranch('defect', emptyOutput, zeroReceipt(), failure('upsertRows', 'VALIDATION', 'onConflict values must be JSON serializable')); }
      if (seenKeys.has(key)) return newMutationBranch('defect', emptyOutput, zeroReceipt(), failure('upsertRows', 'VALIDATION', 'rows contain duplicate onConflict values'));
      seenKeys.add(key);
    }
    let body: Uint8Array;
    try { body = Buffer.from(JSON.stringify(input.rows), 'utf8'); }
    catch { return newMutationBranch('defect', emptyOutput, zeroReceipt(), failure('upsertRows', 'VALIDATION', 'onConflict values must be JSON serializable')); }
    const query = new URLSearchParams({ on_conflict: input.onConflict });
    return mutationExchange(await this.client.exchange(call, 'upsertRows', 'POST', `/${input.table}`, query, body));
  }
}

/** Read at most one row by a column equality filter. */
export class GetRowOperation implements Query<GetRowInput, GetRowOutput> {
  /** Bind one Supabase client. */
  constructor(private readonly client: SupabaseClient) {}
  /** Return the generated lookup contract. */
  definition() { return GetRowDefinition; }
  /** Classify the matching row or the missing and malformed results. */
  async invoke(call: Call, input: GetRowInput): Promise<QueryAttempt<GetRowOutput>> {
    const operation = 'getRow';
    const query = rowFilter(input.table, input.column, input.value);
    if (!query) return newQueryBranch('defect', emptyOutput, zeroReceipt(), failure(operation, 'VALIDATION', invalidFilterMessage));
    const response = await readRow(this.client, call, operation, input.table, query);
    if (response.failure) {
      return response.branch ? newQueryBranch(response.branch, emptyOutput, zeroReceipt(), response.failure) :
        newQueryRetry(response.failure, response.retryAfterMs);
    }
    if (!response.row) return newQueryBranch('notFound', emptyOutput, zeroReceipt(), failure(operation, 'NOT_FOUND', 'row was not found'));
    return newQueryBranch('found', { data: response.row }, zeroReceipt());
  }
}

/** Replace named columns of matching rows with absolute values. */
export class UpdateRowOperation implements Mutation<UpdateRowInput, UpdateRowOutput> {
  /** Bind one Supabase client. */
  constructor(private readonly client: SupabaseClient) {}
  /** Return the generated update contract. */
  definition() { return UpdateRowDefinition; }
  /** Reuse the stable Dex Call ID. */
  idempotencyKey(callId: string): string { return callId; }
  /** Update matching rows and retry unknown write outcomes. */
  async invoke(call: Call, input: UpdateRowInput): Promise<MutationAttempt<UpdateRowOutput>> {
    const operation = 'updateRow';
    const query = rowFilter(input.table, input.column, input.value);
    if (!query || !isObject(input.values) || !Object.keys(input.values).length)
      return writeDefect(operation, 'table, filter, and replacement values are required');
    const body = encodeRowValues(input.values);
    if (!body) return writeDefect(operation, 'replacement columns or values are invalid');
    const exchange = await this.client.exchange(call, operation, 'PATCH', '/' + input.table, query, body);
    if (!('body' in exchange)) return rowWriteExchange(exchange, emptyOutput);
    const rows = parseProviderJSON(exchange.body);
    if (!Array.isArray(rows))
      return newMutationRetry(failure(operation, 'PROTOCOL', 'provider returned an invalid row array'));
    return newMutationBranch('updated', { data: rows }, zeroReceipt());
  }
}

/** Delete rows by a required equality filter. */
export class DeleteRowOperation implements Mutation<DeleteRowInput, DeleteRowOutput> {
  /** Bind one Supabase client. */
  constructor(private readonly client: SupabaseClient) {}
  /** Return the generated delete contract. */
  definition() { return DeleteRowDefinition; }
  /** Reuse the stable Dex Call ID. */
  idempotencyKey(callId: string): string { return callId; }
  /** Delete matching rows or accept an empty result on a repeated call. */
  async invoke(call: Call, input: DeleteRowInput): Promise<MutationAttempt<DeleteRowOutput>> {
    const operation = 'deleteRow';
    const query = rowFilter(input.table, input.column, input.value);
    if (!query) return writeDefect(operation, invalidFilterMessage);
    const exchange = await this.client.exchange(call, operation, 'DELETE', '/' + input.table, query);
    if (!('body' in exchange)) return rowWriteExchange(exchange, emptyOutput);
    const rows = parseProviderJSON(exchange.body);
    if (!Array.isArray(rows))
      return newMutationRetry(failure(operation, 'PROTOCOL', 'provider returned an invalid row array'));
    return newMutationBranch('deleted', { data: rows }, zeroReceipt());
  }
}

/** Insert one row with bounded dispatch and unique-key read-back. */
export class CreateRowOperation implements Mutation<CreateRowInput, CreateRowOutput> {
  /** Bind one Supabase client. */
  constructor(private readonly client: SupabaseClient) {}
  /** Return the generated fenced insert contract. */
  definition() { return CreateRowDefinition; }
  /** Reuse the stable Dex Call ID for checkpoints. */
  idempotencyKey(callId: string): string { return callId; }
  /** Reconcile a possibly dispatched insert before sending again. */
  async invoke(call: Call, input: CreateRowInput): Promise<MutationAttempt<CreateRowOutput>> {
    const operation = 'createRow';
    const query = rowFilter(input.table, input.uniqueColumn, input.uniqueValue);
    if (!query || !isObject(input.values) || !Object.keys(input.values).length)
      return writeDefect(operation, 'table, unique column, unique value, and row values are required');
    if (!Object.hasOwn(input.values, input.uniqueColumn) || input.values[input.uniqueColumn] !== input.uniqueValue)
      return writeDefect(operation, 'row must contain the unique string value');
    const body = encodeRowValues(input.values);
    if (!body) return writeDefect(operation, 'row columns or values are invalid');
    let fence: ReturnType<typeof newFence>;
    const maxSends = call.maxSendsOverride ?? definitionMaxSends(CreateRowDefinition);
    try { fence = newFence(call, CreateRowDefinition.stepDefaults?.executeMethodTimeoutMs ?? 0, { maxSends }); }
    catch {
      return newMutationBranch('defect', emptyOutput, zeroReceipt(), failure(operation, 'LOCAL_DEFECT', 'insert checkpoint is unavailable'));
    }
    const decision = fence.decide();
    if (decision.kind === 'failClosed') return createRetry('insert checkpoint is unavailable');
    if (decision.kind !== 'sendAllowed') {
      const response = await readRow(this.client, call, operation, input.table, query);
      if (response.failure)
        return decision.kind === 'readBackRequired' ? createUncertain('insert could not be confirmed') : newMutationRetry(response.failure);
      if (response.row && response.plainRow) {
        const expected = JSON.parse(Buffer.from(body).toString('utf8')) as Record<string, unknown>;
        const actual = response.plainRow;
        if (Object.entries(expected).every(([column, value]) => isDeepStrictEqual(actual[column] ?? null, value)))
          return newMutationBranch('created', { data: response.row }, zeroReceipt());
        return decision.kind === 'readBackRequired' ? createUncertain('insert could not be confirmed') :
          newMutationRetry(failure(operation, 'PROTOCOL', 'unique-key row does not match this insert'));
      }
      if (decision.kind === 'readBackRequired') return createUncertain('insert outcome is unknown after the send limit');
    }
    const dispatch = this.client.exchange.bind(this.client, call, operation, 'POST', '/' + input.table, new URLSearchParams(), body);
    let response: Awaited<ReturnType<SupabaseClient['exchange']>>;
    try { response = await fence.dispatch(dispatch); }
    catch (error) {
      if (error instanceof CheckpointError || error instanceof InsufficientTimeError ||
          error instanceof AggregateError && error.errors.some(cause => cause instanceof InsufficientTimeError))
        return createRetry('insert was not dispatched');
      return createRetry('insert outcome is unknown');
    }
    if (!('body' in response)) {
      if (response.status === 429 || response.status === 503) {
        if (!await recordCanResend(fence)) return createRetry('retry checkpoint is unavailable');
        return newMutationRetry(response.failure, response.retryAfterMs);
      }
      if (!response.branch) return createRetry('insert outcome is unknown');
      if (response.branch === 'providerRejected' && (decision.priorSendUpperBound ?? 0) === 0 && isDefiniteRowRefusal(response)) {
        await recordCanResend(fence);
        return newMutationBranch('providerRejected', emptyOutput, zeroReceipt(), response.failure);
      }
      return createRetry('insert response could not be confirmed');
    }
    const rows = parseProviderJSON(response.body);
    if (!Array.isArray(rows) || rows.length !== 1) return createRetry('insert response did not contain one row');
    return newMutationBranch('created', { data: rows[0] }, zeroReceipt());
  }
}

const invalidFilterMessage = 'table, filter column, and nonempty value are required';
const reservedFilters = new Set(['select', 'columns', 'on_conflict', 'order', 'limit', 'offset', 'and', 'or']);

function rowFilter(table: string, column: string, value: string): URLSearchParams | undefined {
  if (!identifier.test(table) || !identifier.test(column) || reservedFilters.has(column) || !value.trim())
    return undefined;
  return new URLSearchParams({ [column]: 'eq.' + value });
}

function isObject(value: unknown): value is Record<string, unknown> {
  return value !== null && typeof value === 'object' && !Array.isArray(value);
}

function encodeRowValues(values: Record<string, unknown>): Uint8Array | undefined {
  if (!Object.keys(values).every(column => identifier.test(column))) return undefined;
  try {
    return Buffer.from(JSON.stringify(values, (_key, value: unknown) => {
      if (value === undefined || (typeof value === 'number' && !Number.isFinite(value)))
        throw new TypeError('row value is not JSON');
      return value;
    }));
  } catch { return undefined; }
}

interface RowRead {
  row?: Record<string, unknown>;
  plainRow?: Record<string, unknown>;
  failure?: Failure;
  branch?: string;
  retryAfterMs?: number;
}

async function readRow(client: SupabaseClient, call: Call, operation: string, table: string, query: URLSearchParams): Promise<RowRead> {
  query.set('select', '*');
  query.set('limit', '1');
  const response = await client.exchange(call, operation, 'GET', '/' + table, query);
  if (!('body' in response)) return response;
  const rows = parseProviderJSON(response.body);
  if (!Array.isArray(rows) || rows.length > 1)
    return { branch: 'invalidResponse', failure: failure(operation, 'PROTOCOL', 'provider returned an invalid row array') };
  if (!rows.length) return {};
  const plainRows = JSON.parse(Buffer.from(response.body).toString('utf8')) as unknown[];
  if (!isObject(rows[0]) || !isObject(plainRows[0]))
    return { branch: 'invalidResponse', failure: failure(operation, 'PROTOCOL', 'provider returned an invalid row') };
  return { row: rows[0], plainRow: plainRows[0] };
}

function writeDefect<Output extends { data: unknown }>(operation: string, message: string): MutationAttempt<Output> {
  return newMutationBranch('defect', emptyOutput as Output, zeroReceipt(), failure(operation, 'VALIDATION', message));
}

function createRetry(message: string): MutationAttempt<CreateRowOutput> {
  return newMutationRetry(failure('createRow', 'AVAILABILITY', message));
}

function createUncertain(message: string): MutationAttempt<CreateRowOutput> {
  return newMutationUncertain(emptyOutput, failure('createRow', 'AVAILABILITY', message), zeroReceipt());
}

async function recordCanResend(fence: ReturnType<typeof newFence>): Promise<boolean> {
  try { await fence.recordCanResend(); return true; }
  catch (error) {
    if (!(error instanceof CheckpointError)) throw error;
    return false;
  }
}
