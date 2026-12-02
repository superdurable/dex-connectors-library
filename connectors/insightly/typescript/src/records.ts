// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain,
  newQueryBranch, newQueryRetry, type Call, type Failure, type Mutation,
  type MutationAttempt, type MutationDefinition, type Query, type QueryAttempt, type QueryDefinition,
} from '@superdurable/connectors-sdk';
import { encodeQueryValues } from '@superdurable/connectors-sdk/providerhttp';
import { CheckpointError, DispatchNotAllowedError, InsufficientTimeError, newFence, type Fence } from '@superdurable/connectors-sdk/singledispatch';
import { isObject, isPositiveSafeInteger, parseJSON, type Exchange, type InsightlyClient } from './client.js';
import {
  CreateRecordDefinition, DeleteRecordDefinition, GetRecordDefinition,
  ListRecordsDefinition, SearchRecordsDefinition, UpdateRecordDefinition,
} from './generated/definitions.js';
import type {
  CreateRecordInput, DeleteRecordInput, DeletedRecord, GetRecordInput, ListRecordsInput,
  Record as CRMRecord, RecordsPage, SearchRecordsInput, UpdateRecordInput,
} from './generated/models.js';

const resources = new Map([
  ['contacts', { path: '/Contacts', idField: 'CONTACT_ID' }],
  ['leads', { path: '/Leads', idField: 'LEAD_ID' }],
  ['organisations', { path: '/Organisations', idField: 'ORGANISATION_ID' }],
  ['opportunities', { path: '/Opportunities', idField: 'OPPORTUNITY_ID' }],
  ['projects', { path: '/Projects', idField: 'PROJECT_ID' }],
  ['tasks', { path: '/Tasks', idField: 'TASK_ID' }],
]);
const fieldName = /^[A-Z][A-Z0-9_]{0,99}$/u;
const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);
const emptyRecord = (): CRMRecord => ({ recordType: '', id: 0, fields: {} });
const emptyPage = (): RecordsPage => ({ records: [] });
const emptyDeletedRecord = (): DeletedRecord => ({ recordType: '', id: 0 });

/** List one page of primary CRM records. */
export class ListRecordsOperation implements Query<ListRecordsInput, RecordsPage> {
  /** Bind the provider client. */ constructor(private readonly client: InsightlyClient) {}
  /** Return the generated list definition. */ definition(): QueryDefinition { return ListRecordsDefinition; }

  /** Validate the page and keep all provider fields. */
  async invoke(call: Call, input: ListRecordsInput): Promise<QueryAttempt<RecordsPage>> {
    const operation = 'listRecords';
    const resource = resources.get(input.recordType);
    const skip = input.skip ?? 0;
    if (!resource || !validPage(input.top, skip)) return queryFailure(operation, 'defect', emptyPage(), 'VALIDATION');
    const query = encodeQueryValues({ skip: [String(skip)], top: [String(input.top)] });
    return readPage(this.client, call, operation, resource.path + '?' + query, input.recordType, 'listed');
  }
}

/** Read one primary CRM record by ID. */
export class GetRecordOperation implements Query<GetRecordInput, CRMRecord> {
  /** Bind the provider client. */ constructor(private readonly client: InsightlyClient) {}
  /** Return the generated read definition. */ definition(): QueryDefinition { return GetRecordDefinition; }

  /** Read a record with its provider field graph. */
  async invoke(call: Call, input: GetRecordInput): Promise<QueryAttempt<CRMRecord>> {
    const operation = 'getRecord';
    const empty = emptyRecord();
    const resource = resources.get(input.recordType);
    if (!resource || !isPositiveSafeInteger(input.id)) return queryFailure(operation, 'defect', empty, 'VALIDATION');
    const result = await this.client.exchange(call, operation, resource.path + '/' + input.id, true);
    if (result.retry) return newQueryRetry(result.failure!, result.retryAfterMs);
    if (result.failure) return newQueryBranch(result.branch!, empty, {}, result.failure);
    const record = decodeRecord(input.recordType, parseJSON(result.body!));
    return record ? newQueryBranch('found', record) : queryFailure(operation, 'invalidResponse', empty, 'PROTOCOL');
  }
}

/** Search one CRM resource by an exact field value. */
export class SearchRecordsOperation implements Query<SearchRecordsInput, RecordsPage> {
  /** Bind the provider client. */ constructor(private readonly client: InsightlyClient) {}
  /** Return the generated search definition. */ definition(): QueryDefinition { return SearchRecordsDefinition; }

  /** Return a bounded page of exact matches. */
  async invoke(call: Call, input: SearchRecordsInput): Promise<QueryAttempt<RecordsPage>> {
    const operation = 'searchRecords';
    const resource = resources.get(input.recordType);
    const skip = input.skip ?? 0;
    if (!resource || !validFieldName(input.fieldName) || !input.fieldValue || !validPage(input.top, skip))
      return queryFailure(operation, 'defect', emptyPage(), 'VALIDATION');
    const query = encodeQueryValues({
      field_name: [input.fieldName], field_value: [input.fieldValue], skip: [String(skip)], top: [String(input.top)],
    });
    return readPage(this.client, call, operation, resource.path + '/Search?' + query, input.recordType, 'searched');
  }
}

/** Create a CRM record with a durable send cap. */
export class CreateRecordOperation implements Mutation<CreateRecordInput, CRMRecord> {
  /** Bind the provider client. */ constructor(private readonly client: InsightlyClient) {}
  /** Return the generated bounded create definition. */ definition(): MutationDefinition { return CreateRecordDefinition; }
  /** Use the stable Dex call ID. */ idempotencyKey(callId: string): string { return callId; }

  /** Dispatch once per attempt and recover a known provider ID before sending again. */
  async invoke(call: Call, input: CreateRecordInput): Promise<MutationAttempt<CRMRecord>> {
    const operation = 'createRecord';
    const empty = emptyRecord();
    const resource = resources.get(input.recordType);
    if (!resource || !validFields(input.fields, resource.idField))
      return writeFailure(operation, 'defect', empty, 'VALIDATION');
    const body = encode(input.fields);
    if (!body) return writeFailure(operation, 'defect', empty, 'LOCAL_DEFECT');
    const definition = this.definition();
    const cap = call.maxSendsOverride ?? definitionMaxSends(definition);
    let fence: Fence;
    try { fence = newFence(call, definition.stepDefaults.executeMethodTimeoutMs ?? 30_000, { maxSends: cap }); }
    catch { return writeFailure(operation, 'defect', empty, 'LOCAL_DEFECT'); }
    const decision = fence.decide();
    if (decision.kind === 'failClosed') return retry(operation, 'TRANSPORT');
    if (decision.marker?.providerId) {
      const providerId = decision.marker.providerId;
      const result = await this.client.request(call, 'GET', resource.path + '/' + providerId);
      if (result.status === 200 && !result.error) {
        const record = decodeRecord(input.recordType, parseJSON(result.body));
        if (record && String(record.id) === providerId) return newMutationBranch('created', record);
      }
      return decision.kind === 'readBackRequired' ? uncertain('TRANSPORT') : retry(operation, 'TRANSPORT');
    }
    if (decision.kind !== 'sendAllowed' && decision.kind !== 'readBackThenResendAllowed') return uncertain('TRANSPORT');
    const prior = decision.priorSendUpperBound ?? 0;
    let result: Exchange;
    try {
      result = await fence.dispatch(signal => this.client.request(call, 'POST', resource.path, body, signal));
    } catch (error) {
      if (error instanceof CheckpointError || error instanceof DispatchNotAllowedError || error instanceof InsufficientTimeError ||
        error instanceof AggregateError && error.errors.some(cause => cause instanceof InsufficientTimeError))
        return retry(operation, 'AVAILABILITY');
      return unknownCreate(prior, cap, 'TRANSPORT');
    }
    return resolveCreate(input, fence, prior, cap, result);
  }
}

/** Set selected fields on an existing CRM record. */
export class UpdateRecordOperation implements Mutation<UpdateRecordInput, CRMRecord> {
  /** Bind the provider client. */ constructor(private readonly client: InsightlyClient) {}
  /** Return the generated update definition. */ definition(): MutationDefinition { return UpdateRecordDefinition; }
  /** Use the stable Dex call ID. */ idempotencyKey(callId: string): string { return callId; }

  /** Repeat the same field values and verify the returned record ID. */
  async invoke(call: Call, input: UpdateRecordInput): Promise<MutationAttempt<CRMRecord>> {
    const operation = 'updateRecord';
    const empty = emptyRecord();
    const resource = resources.get(input.recordType);
    if (!resource || !isPositiveSafeInteger(input.id) || !validFields(input.fields, resource.idField))
      return writeFailure(operation, 'defect', empty, 'VALIDATION');
    const body = encode({ ...input.fields, [resource.idField]: input.id });
    if (!body) return writeFailure(operation, 'defect', empty, 'LOCAL_DEFECT');
    const result = await this.client.request(call, 'PUT', resource.path, body);
    const failed = classifyWrite(operation, empty, result, true);
    if (failed) return failed;
    if (result.error) return retry(operation, 'TRANSPORT');
    const record = decodeRecord(input.recordType, parseJSON(result.body));
    return record?.id === input.id ? newMutationBranch('updated', record) : retry(operation, 'PROTOCOL');
  }
}

/** Delete a CRM record or confirm that it is already absent. */
export class DeleteRecordOperation implements Mutation<DeleteRecordInput, DeletedRecord> {
  /** Bind the provider client. */ constructor(private readonly client: InsightlyClient) {}
  /** Return the generated delete definition. */ definition(): MutationDefinition { return DeleteRecordDefinition; }
  /** Use the stable Dex call ID. */ idempotencyKey(callId: string): string { return callId; }

  /** Return success after a completed deletion or evidenced absence. */
  async invoke(call: Call, input: DeleteRecordInput): Promise<MutationAttempt<DeletedRecord>> {
    const operation = 'deleteRecord';
    const empty = emptyDeletedRecord();
    const resource = resources.get(input.recordType);
    if (!resource || !isPositiveSafeInteger(input.id)) return writeFailure(operation, 'defect', empty, 'VALIDATION');
    const result = await this.client.request(call, 'DELETE', resource.path + '/' + input.id);
    if ((result.status === 404 && definiteRefusal(result)) ||
      (result.status >= 200 && result.status < 300 && !result.error))
      return newMutationBranch('deleted', { recordType: input.recordType, id: input.id });
    return classifyWrite(operation, empty, result) ?? retry(operation, 'TRANSPORT');
  }
}

async function readPage(
  client: InsightlyClient, call: Call, operation: string, path: string, recordType: string, branch: string,
): Promise<QueryAttempt<RecordsPage>> {
  const result = await client.exchange(call, operation, path, false);
  if (result.retry) return newQueryRetry(result.failure!, result.retryAfterMs);
  if (result.failure) return newQueryBranch(result.branch!, emptyPage(), {}, result.failure);
  const body = parseJSON(result.body!);
  const invalid = () => queryFailure(operation, 'invalidResponse', emptyPage(), 'PROTOCOL');
  if (!Array.isArray(body)) return invalid();
  const records: CRMRecord[] = [];
  for (const entry of body) {
    const record = decodeRecord(recordType, entry);
    if (!record) return invalid();
    records.push(record);
  }
  return newQueryBranch(branch, { records });
}

function decodeRecord(recordType: string, fields: unknown): CRMRecord | undefined {
  if (!isObject(fields)) return undefined;
  const id = fields[resources.get(recordType)!.idField];
  return isPositiveSafeInteger(id) ? { recordType, id, fields } : undefined;
}

function validPage(top: number, skip: number): boolean {
  return Number.isSafeInteger(top) && top >= 1 && top <= 500 && Number.isSafeInteger(skip) && skip >= 0;
}

function validFieldName(value: string): boolean {
  return fieldName.exec(value)?.[0] === value;
}

function validFields(fields: Record<string, unknown> | null, idField: string): boolean {
  if (!isObject(fields)) return false;
  const keys = Object.keys(fields);
  return keys.length >= 1 && keys.length <= 100 && keys.every(key => key !== idField && validFieldName(key));
}

function encode(value: unknown): Uint8Array | undefined {
  try {
    return Buffer.from(JSON.stringify(value, (_key: string, entry: unknown) => {
      if (entry === undefined || typeof entry === 'function' || typeof entry === 'symbol' ||
        typeof entry === 'number' && !Number.isFinite(entry)) throw new TypeError('invalid CRM field value');
      return entry;
    }));
  } catch { return undefined; }
}

function definiteRefusal(result: Exchange): boolean {
  if (result.error || !refusalStatuses.has(result.status)) return false;
  const body = parseJSON(result.body);
  if (!isObject(body)) return false;
  const entries = Object.entries(body);
  if (entries.length !== 1 || entries[0]![0].toLowerCase() !== 'errors') return false;
  const errors: unknown = entries[0]![1];
  if (!Array.isArray(errors) || !errors.length) return false;
  let firstMessage = '';
  for (const [index, entry] of errors.entries()) {
    if (entry === null) continue;
    if (!isObject(entry)) return false;
    for (const [key, message] of Object.entries(entry)) {
      if (key.toLowerCase() !== 'message' || message === null) continue;
      if (typeof message !== 'string') return false;
      if (index === 0) firstMessage = message;
    }
  }
  return !!firstMessage;
}

async function resolveCreate(
  input: CreateRecordInput, fence: Fence, prior: number, cap: number, result: Exchange,
): Promise<MutationAttempt<CRMRecord>> {
  const operation = 'createRecord';
  if (result.status === 429 || result.status === 503 || (result.error === 'request' && result.beforeDispatch)) {
    if (!await recordResend(fence)) return retry(operation, 'AVAILABILITY');
    const kind = result.status === 429 ? 'RATE_LIMIT' : result.error === 'request' ? 'TRANSPORT' : 'AVAILABILITY';
    return retry(operation, kind, result.retryAfterMs);
  }
  if (result.status === 408 || result.status >= 500 || result.error === 'request')
    return unknownCreate(prior, cap, 'AVAILABILITY', result.retryAfterMs);
  if (result.error === 'credential') {
    if (!await recordResend(fence)) return retry(operation, 'AVAILABILITY');
    return prior ? retry(operation, 'AUTHENTICATION') : writeFailure(operation, 'defect', emptyRecord(), 'AUTHENTICATION');
  }
  if (result.status < 200 || result.status >= 300) {
    if (prior || !definiteRefusal(result)) return unknownCreate(prior, cap, 'TRANSPORT');
    if (!await recordResend(fence)) return retry(operation, 'AVAILABILITY');
    return writeFailure(operation, 'providerRejected', emptyRecord(), 'PROVIDER_REJECTION');
  }
  if (result.error || result.status !== 201) return unknownCreate(prior, cap, 'PROTOCOL');
  const record = decodeRecord(input.recordType, parseJSON(result.body));
  if (!record) return unknownCreate(prior, cap, 'PROTOCOL');
  try { await fence.recordProviderId(String(record.id)); }
  catch (error) {
    // The provider already confirmed creation.
    if (!(error instanceof CheckpointError)) throw error;
  }
  return newMutationBranch('created', record);
}

function classifyWrite<Output>(
  operation: string, empty: Output, result: Exchange, hasNotFound = false,
): MutationAttempt<Output> | undefined {
  if (result.error === 'credential') return writeFailure(operation, 'defect', empty, 'AUTHENTICATION');
  if (result.error === 'request') return retry(operation, 'TRANSPORT');
  if (result.status === 429) return retry(operation, 'RATE_LIMIT', result.retryAfterMs);
  if (result.status === 408 || result.status >= 500) return retry(operation, 'AVAILABILITY', result.retryAfterMs);
  if (result.status >= 200 && result.status < 300) return undefined;
  if (!definiteRefusal(result)) return retry(operation, 'AVAILABILITY', result.retryAfterMs);
  if (hasNotFound && result.status === 404) return writeFailure(operation, 'notFound', empty, 'NOT_FOUND');
  return writeFailure(operation, 'providerRejected', empty, 'PROVIDER_REJECTION');
}

async function recordResend(fence: Fence): Promise<boolean> {
  try { await fence.recordCanResend(); }
  catch (error) {
    if (!(error instanceof CheckpointError)) throw error;
    return false;
  }
  return true;
}

function unknownCreate(prior: number, cap: number, kind: Failure['kind'], delay = 0): MutationAttempt<CRMRecord> {
  return prior + 1 < cap ? retry('createRecord', kind, delay) : uncertain(kind);
}

function uncertain(kind: Failure['kind']): MutationAttempt<CRMRecord> {
  return newMutationUncertain(emptyRecord(), failure('createRecord', kind));
}

function retry<Output>(operation: string, kind: Failure['kind'], delay = 0): MutationAttempt<Output> {
  return newMutationRetry(failure(operation, kind), delay);
}

function queryFailure<Output>(
  operation: string, branch: string, empty: Output, kind: Failure['kind'],
): QueryAttempt<Output> {
  return newQueryBranch(branch, empty, {}, failure(operation, kind));
}

function writeFailure<Output>(
  operation: string, branch: string, empty: Output, kind: Failure['kind'],
): MutationAttempt<Output> {
  return newMutationBranch(branch, empty, {}, failure(operation, kind));
}

function failure(operation: string, kind: Failure['kind']): Failure {
  return { operation, provider: 'insightly', kind, message: 'Insightly record operation could not be completed' };
}
