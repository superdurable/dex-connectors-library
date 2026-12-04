// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { Buffer } from 'node:buffer';
import {
  definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, newQueryBranch, newQueryRetry,
  type Call, type MutationAttempt, type MutationDefinition, type QueryAttempt,
  type QueryDefinition,
} from '@superdurable/connectors-sdk';
import { CheckpointError, InsufficientTimeError, newFence } from '@superdurable/connectors-sdk/singledispatch';
import { SalesforceClient, goQuery, isAPIName, isRecordID, salesforceFailure, type SalesforceOutcome } from './client.js';
import {
  CreateRecordDefinition, DeleteRecordDefinition, GetRecordDefinition, QueryRecordsDefinition, UpdateRecordDefinition,
  UpsertRecordByExternalIDDefinition,
} from './definitions.js';
import type {
  CreateRecordInput, CreateRecordOutput, Credentials, DeleteRecordInput, DeleteRecordOutput, GetRecordInput, QueryRecordsInput, QueryRecordsOutput, Record as SalesforceRecord,
  UpdateRecordInput, UpdateRecordOutput, UpsertRecordByExternalIDInput,
  UpsertRecordByExternalIDOutput,
} from './models.js';
import { renderSOQL } from './soql.js';

const locatorPattern = /^[A-Za-z0-9]{15,18}-[0-9]{1,10}$/;

function emptyRecord(): SalesforceRecord { return { type: '', fields: {} }; }
function emptyPage(): QueryRecordsOutput { return { records: [], totalSize: 0, isDone: false }; }

function isObject(value: unknown): value is Record<string, unknown> {
  return value !== null && typeof value === 'object' && !Array.isArray(value);
}

function parseExactJSON(body: Uint8Array): unknown {
  const text = Buffer.from(body).toString('utf8');
  if (Buffer.from(text).length !== body.length) throw new TypeError('invalid UTF-8 response');
  return JSON.parse(text, function (_key: string, value: unknown, ...additional: unknown[]) {
    if (typeof value !== 'number') return value;
    const context = additional[0] as { source?: string } | undefined;
    const rawJSON = JSON as unknown as { rawJSON?: (source: string) => unknown };
    if (!context?.source || !rawJSON.rawJSON) throw new TypeError(`response field ${_key || '<root>'} cannot be preserved exactly`);
    return rawJSON.rawJSON(context.source);
  }) as unknown;
}

function strictInteger(value: unknown, fieldName: string): number {
  const raw = typeof value === 'number' ? String(value) : JSON.stringify(value);
  if (!/^-?(?:0|[1-9][0-9]*)$/.test(raw ?? '')) throw new TypeError(`${fieldName} is not an integer`);
  const parsed = Number(raw);
  if (!Number.isSafeInteger(parsed)) throw new TypeError(`${fieldName} cannot be represented exactly`);
  return parsed;
}

function decodeRecord(value: unknown): SalesforceRecord {
  if (!isObject(value) || !isObject(value.attributes) || typeof value.attributes.type !== 'string')
    throw new TypeError('record attributes lack a valid sObject type');
  const type = value.attributes.type;
  if (!isAPIName(type) && type !== 'AggregateResult') throw new TypeError('record attributes lack a valid sObject type');
  const fields: Record<string, unknown> = {};
  for (const [key, item] of Object.entries(value)) if (key !== 'attributes') fields[key] = item;
  const id = fields.Id;
  if (id !== undefined && id !== null && (typeof id !== 'string' || !isRecordID(id))) throw new TypeError('record Id is invalid');
  return { type, ...(id ? { id } : {}), fields };
}

function validateRawFieldValue(value: unknown, fieldName: string): void {
  if (typeof value === 'number' && (!Number.isFinite(value) || Number.isInteger(value) && !Number.isSafeInteger(value)))
    throw new TypeError(`field ${fieldName} has an unrepresentable JSON number`);
  if (typeof value === 'bigint' || typeof value === 'function' || typeof value === 'symbol' || value === undefined)
    throw new TypeError(`field ${fieldName} must hold one JSON value`);
  if (Array.isArray(value)) value.forEach(item => validateRawFieldValue(item, fieldName));
  else if (isObject(value)) Object.values(value).forEach(item => validateRawFieldValue(item, fieldName));
}

function encodeFields(fields: Record<string, unknown | null> | null, excluded = ''): Uint8Array {
  const values = fields ?? {};
  if (Object.keys(values).length > 500) throw new TypeError('fields must hold at most 500 field values');
  const seen = new Set<string>();
  const ordered: Record<string, unknown> = {};
  for (const name of Object.keys(values).sort((left, right) => Buffer.compare(Buffer.from(left), Buffer.from(right)))) {
    if (!isAPIName(name)) throw new TypeError('fields keys must be field API names such as LastName');
    const lower = name.toLowerCase();
    if (lower === 'id' || lower === 'attributes' || seen.has(lower))
      throw new TypeError('fields must not set Id or attributes or repeat a field API name');
    if (excluded && lower === excluded.toLowerCase()) throw new TypeError(`fields must not set ${excluded}, which the request path already names`);
    seen.add(lower);
    validateRawFieldValue(values[name], name);
    ordered[name] = values[name];
  }
  const body = Buffer.from(JSON.stringify(ordered));
  if (body.length > 1 << 20) throw new TypeError('fields exceed the 1 MiB request limit');
  return body;
}

/** Decode one 200 query page as the Go connector does, keeping every field value exact; throws for an invalid page. */
export function decodeQueryPage(client: SalesforceClient, status: number, body: Uint8Array): QueryRecordsOutput {
  const document = parseExactJSON(body);
  if (status !== 200 || !isObject(document) || typeof document.done !== 'boolean') throw new TypeError('query shape');
  const totalSize = strictInteger(document.totalSize, 'totalSize');
  if (totalSize < 0) throw new TypeError('totalSize is negative');
  const records = document.records == null ? [] : document.records;
  if (!Array.isArray(records)) throw new TypeError('records are invalid');
  let cursor = '';
  if (!document.done) {
    const prefix = client.dataPath('query') + '/';
    if (typeof document.nextRecordsUrl !== 'string' || !document.nextRecordsUrl.startsWith(prefix) || !locatorPattern.test(document.nextRecordsUrl.slice(prefix.length)))
      throw new TypeError('nextRecordsUrl is invalid');
    cursor = document.nextRecordsUrl;
  }
  return { records: records.map(decodeRecord), totalSize, isDone: document.done, ...(cursor ? { nextRecordsCursor: cursor } : {}) };
}

function queryOutcome<T>(client: SalesforceClient, call: Call, outcome: SalesforceOutcome, empty: T, routes: Record<string, string> = {}): QueryAttempt<T> {
  const branch = routes[outcome.route] ?? outcome.route;
  if (branch === 'retry') return newQueryRetry(outcome.failure, outcome.retryAfterMs);
  return newQueryBranch(branch, empty, client.receipt(call, '', outcome.apiUsage), outcome.failure);
}

/** Statuses that prove Salesforce refused a write; any other failure leaves the write unknown. */
const definiteRefusalStatuses: ReadonlySet<number> = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);

function mutationOutcome<T>(client: SalesforceClient, call: Call, outcome: SalesforceOutcome, empty: T, routes: Record<string, string> = {}): MutationAttempt<T> {
  const branch = routes[outcome.route] ?? outcome.route;
  // Both writes are repeat-safe, so a status that does not prove a refusal, such as 409, is retried.
  const isUnknownStatus = outcome.status !== undefined && !definiteRefusalStatuses.has(outcome.status);
  if (branch === 'retry' || isUnknownStatus) return newMutationRetry(outcome.failure, outcome.retryAfterMs);
  return newMutationBranch(branch, empty, client.receipt(call, '', outcome.apiUsage), outcome.failure);
}

/** One SOQL query page or cursor continuation. */
export class QueryRecordsOperation {
  /** Bind the shared Salesforce REST client. */
  constructor(private readonly client: SalesforceClient) {}
  /** Stable generated operation definition. */
  definition(): QueryDefinition { return QueryRecordsDefinition; }
  /** Validate input, execute one request, and decode the page. */
  async invoke(call: Call, input: QueryRecordsInput): Promise<QueryAttempt<QueryRecordsOutput>> {
    const empty = emptyPage();
    let batchSize: number;
    let path: string;
    let query: Record<string, string> | undefined;
    try {
      batchSize = input.batchSize || this.client.queryBatchSize;
      if (!Number.isSafeInteger(batchSize) || batchSize < 200 || batchSize > 2000)
        throw new TypeError('batchSize must be zero or from 200 to 2000');
      if (input.nextRecordsCursor) {
        if (input.soql?.trim() || input.bindings && Object.keys(input.bindings).length)
          throw new TypeError('set soql or nextRecordsCursor, not both');
        const prefix = this.client.dataPath('query') + '/';
        const locator = input.nextRecordsCursor.startsWith(prefix) ? input.nextRecordsCursor.slice(prefix.length) : '';
        if (!locatorPattern.test(locator)) throw new TypeError('nextRecordsCursor must be a cursor returned by queryRecords for this apiVersion');
        path = this.client.dataPath('query', locator);
      } else {
        const statement = renderSOQL(input.soql ?? '', input.bindings ?? {});
        query = { q: statement };
        if (Buffer.byteLength(goQuery(query)) > 15000) throw new TypeError('soql is too long for one Salesforce REST request');
        path = this.client.dataPath('query');
      }
    } catch (error) {
      return newQueryBranch('defect', empty, {}, salesforceFailure('queryRecords', 'VALIDATION', error instanceof Error ? error.message : 'invalid query'));
    }
    const credentials = await this.client.resolve(call, 'queryRecords');
    if ('route' in credentials) return queryOutcome(this.client, call, credentials, empty);
    const response = await this.client.exchange(call, credentials, 'queryRecords', { method: 'GET', path, ...(query ? { query } : {}), batchSize });
    if ('route' in response) return queryOutcome(this.client, call, response, empty, { notFound: 'providerRejected', requestRejected: 'queryRejected' });
    const receipt = this.client.receipt(call, '', response.apiUsage);
    let output: QueryRecordsOutput;
    try {
      output = decodeQueryPage(this.client, response.status, response.body);
    } catch {
      return newQueryBranch('invalidResponse', empty, receipt, salesforceFailure('queryRecords', 'PROTOCOL', 'Salesforce returned an invalid query page'));
    }
    if (output.totalSize === 0 && output.records?.length === 0 && output.isDone)
      return newQueryBranch('notFound', output, receipt, salesforceFailure('queryRecords', 'NOT_FOUND', 'no record matched the query'));
    return newQueryBranch('found', output, receipt);
  }
}

/** Read one Salesforce record by ID. */
export class GetRecordOperation {
  /** Bind the shared Salesforce REST client. */
  constructor(private readonly client: SalesforceClient) {}
  /** Stable generated operation definition. */
  definition(): QueryDefinition { return GetRecordDefinition; }
  /** Validate the field selection and decode one record. */
  async invoke(call: Call, input: GetRecordInput): Promise<QueryAttempt<SalesforceRecord>> {
    const empty = emptyRecord();
    const fields = input.fields ?? [];
    if (!isAPIName(input.sObjectType) || !isRecordID(input.recordId) || fields.length < 1 || fields.length > 200 || fields.some(field => !isAPIName(field)) || new Set(fields.map(field => field.toLowerCase())).size !== fields.length)
      return newQueryBranch('defect', empty, {}, salesforceFailure('getRecord', 'VALIDATION', 'record selection is invalid'));
    const credentials = await this.client.resolve(call, 'getRecord');
    if ('route' in credentials) return queryOutcome(this.client, call, credentials, empty);
    const response = await this.client.exchange(call, credentials, 'getRecord', {
      method: 'GET', path: this.client.dataPath('sobjects', input.sObjectType, input.recordId),
      query: { fields: fields.join(',') },
    });
    if ('route' in response) return queryOutcome(this.client, call, response, empty, { requestRejected: 'providerRejected' });
    const receipt = this.client.receipt(call, input.recordId, response.apiUsage);
    let record: SalesforceRecord;
    try {
      record = decodeRecord(parseExactJSON(response.body));
      if (response.status !== 200 || record.type.toLowerCase() !== input.sObjectType.toLowerCase() || record.id && record.id.slice(0, 15) !== input.recordId.slice(0, 15))
        throw new TypeError('record identity differs');
    } catch {
      return newQueryBranch('invalidResponse', empty, receipt, salesforceFailure('getRecord', 'PROTOCOL', 'Salesforce returned an invalid record'));
    }
    if (!record.id) record = { ...record, id: input.recordId };
    return newQueryBranch('found', record, this.client.receipt(call, record.id, response.apiUsage));
  }
}

/** Upsert one record by a unique external ID value. */
export class UpsertRecordByExternalIDOperation {
  /** Bind the shared Salesforce REST client. */
  constructor(private readonly client: SalesforceClient) {}
  /** Stable generated operation definition. */
  definition(): MutationDefinition { return UpsertRecordByExternalIDDefinition; }
  /** Derive a stable receipt key without sending it to Salesforce. */
  idempotencyKey(callID: string, input: UpsertRecordByExternalIDInput): string { void input; return callID; }
  /** Send a repeatable PATCH and classify every definite outcome. */
  async invoke(call: Call, input: UpsertRecordByExternalIDInput): Promise<MutationAttempt<UpsertRecordByExternalIDOutput>> {
    const empty: UpsertRecordByExternalIDOutput = {};
    const value = input.externalIdValue;
    if (!isAPIName(input.sObjectType) || !isAPIName(input.externalIdField) || input.externalIdField.toLowerCase() === 'id' || !value || value.trim() !== value || [...value].length > 255 || value === '.' || value === '..' || /\p{Cc}/u.test(value))
      return newMutationBranch('defect', empty, {}, salesforceFailure('upsertRecordByExternalId', 'VALIDATION', 'external ID selection is invalid'));
    let body: Uint8Array;
    try { body = encodeFields(input.fields, input.externalIdField); }
    catch (error) { return newMutationBranch('defect', empty, {}, salesforceFailure('upsertRecordByExternalId', 'VALIDATION', error instanceof Error ? error.message : 'invalid fields')); }
    const credentials = await this.client.resolve(call, 'upsertRecordByExternalId');
    if ('route' in credentials) return mutationOutcome(this.client, call, credentials, empty);
    const response = await this.client.exchange(call, credentials, 'upsertRecordByExternalId', {
      method: 'PATCH', path: this.client.dataPath('sobjects', input.sObjectType, input.externalIdField, value),
      body, duplicateRetry: true, oversizedRoute: 'retry',
    });
    if ('route' in response) return mutationOutcome(this.client, call, response, {
      ...(response.providerErrors.length ? { providerErrors: response.providerErrors } : {}),
    }, { notFound: 'providerRejected', requestRejected: 'recordRejected' });
    const receipt = this.client.receipt(call, '', response.apiUsage);
    if (response.status === 300) {
      let matchingRecordIds: string[] = [];
      try {
        const paths = JSON.parse(Buffer.from(response.body).toString('utf8')) as unknown;
        if (Array.isArray(paths)) matchingRecordIds = paths.filter((path): path is string => typeof path === 'string')
          .map(path => path.split('/').filter(Boolean).at(-1) ?? '').filter(isRecordID);
      } catch { /* A malformed 300 still conclusively means multiple matches. */ }
      return newMutationBranch('multipleMatches', matchingRecordIds.length ? { matchingRecordIds } : {}, receipt,
        salesforceFailure('upsertRecordByExternalId', 'CONFLICT', 'more than one record carries the external ID value'));
    }
    try {
      const document = JSON.parse(Buffer.from(response.body).toString('utf8')) as unknown;
      if (!isObject(document) || document.success !== true || typeof document.created !== 'boolean' || typeof document.id !== 'string' || !isRecordID(document.id))
        throw new TypeError('upsert result is invalid');
      const output: UpsertRecordByExternalIDOutput = { id: document.id, ...(document.created ? { isCreated: true } : {}) };
      return newMutationBranch('upserted', output, this.client.receipt(call, document.id, response.apiUsage));
    } catch {
      return newMutationRetry(salesforceFailure('upsertRecordByExternalId', 'PROTOCOL', 'Salesforce returned an unreadable upsert result'));
    }
  }
}

/** Update selected Salesforce record fields by ID. */
export class UpdateRecordOperation {
  /** Bind the shared Salesforce REST client. */
  constructor(private readonly client: SalesforceClient) {}
  /** Stable generated operation definition. */
  definition(): MutationDefinition { return UpdateRecordDefinition; }
  /** Derive a stable receipt key for a convergent field update. */
  idempotencyKey(callID: string, input: UpdateRecordInput): string { void input; return callID; }
  /** Send a repeatable PATCH and classify every definite outcome. */
  async invoke(call: Call, input: UpdateRecordInput): Promise<MutationAttempt<UpdateRecordOutput>> {
    const empty: UpdateRecordOutput = {};
    if (!isAPIName(input.sObjectType) || !isRecordID(input.recordId) || !input.fields || !Object.keys(input.fields).length)
      return newMutationBranch('defect', empty, {}, salesforceFailure('updateRecord', 'VALIDATION', 'record update selection is invalid'));
    let body: Uint8Array;
    try { body = encodeFields(input.fields); }
    catch (error) { return newMutationBranch('defect', empty, {}, salesforceFailure('updateRecord', 'VALIDATION', error instanceof Error ? error.message : 'invalid fields')); }
    const credentials = await this.client.resolve(call, 'updateRecord');
    if ('route' in credentials) return mutationOutcome(this.client, call, credentials, empty);
    const response = await this.client.exchange(call, credentials, 'updateRecord', {
      method: 'PATCH', path: this.client.dataPath('sobjects', input.sObjectType, input.recordId),
      body, oversizedRoute: 'retry',
    });
    if ('route' in response) return mutationOutcome(this.client, call, response, {
      ...(response.providerErrors.length ? { providerErrors: response.providerErrors } : {}),
    }, { requestRejected: 'recordRejected' });
    const receipt = this.client.receipt(call, input.recordId, response.apiUsage);
    // A 300 is defined only for external ID paths, so for a record ID it is unknown; repeating is safe.
    if (response.status === 300) return newMutationRetry(salesforceFailure('updateRecord', 'PROTOCOL', 'Salesforce returned multiple choices for a record ID'));
    return newMutationBranch('updated', { id: input.recordId }, receipt);
  }
}

/** Create one Salesforce record with a durable send cap and ID-based recovery. */
export class CreateRecordOperation {
  /** Bind the shared Salesforce REST client. */
  constructor(private readonly client: SalesforceClient) {}
  /** Return the manifest create definition. */
  definition(): MutationDefinition { return CreateRecordDefinition; }
  /** Use the stable call ID for the create receipt. */
  idempotencyKey(callId: string): string { return callId; }

  /** Validate fields, recover a saved record ID, or send a bounded POST. */
  async invoke(call: Call, input: CreateRecordInput): Promise<MutationAttempt<CreateRecordOutput>> {
    const operation = 'createRecord';
    let body: Uint8Array;
    try {
      if (!isAPIName(input.sObjectType) || !input.fields || !Object.keys(input.fields).length)
        throw new TypeError('sObjectType and nonempty fields are required');
      body = encodeFields(input.fields);
    } catch (error) {
      return newMutationBranch('defect', {}, {}, salesforceFailure(operation, 'VALIDATION', error instanceof Error ? error.message : 'invalid fields'));
    }
    const maxSends = definitionMaxSends(CreateRecordDefinition);
    let fence: ReturnType<typeof newFence>;
    try {
      fence = newFence(call, CreateRecordDefinition.stepDefaults.executeMethodTimeoutMs ?? 30_000, { maxSends });
    } catch {
      return newMutationBranch('defect', {}, {}, salesforceFailure(operation, 'LOCAL_DEFECT', 'Salesforce dispatch fence could not be built'));
    }
    const decision = fence.decide();
    if (decision.kind === 'failClosed') return createRetry('AVAILABILITY', 'Salesforce create checkpoint could not be trusted');
    const priorSends = decision.priorSendUpperBound ?? 0;
    const credentials = await this.client.resolve(call, operation);
    if ('route' in credentials) {
      if (priorSends) return this.uncertain(call, 'an earlier Salesforce create may have succeeded; credentials are unavailable');
      if (decision.kind === 'sendAllowed') {
        try { await fence.recordNotSent(); }
        catch { return createRetry('AVAILABILITY', 'Salesforce no-send checkpoint could not be recorded'); }
      }
      return mutationOutcome(this.client, call, credentials, {});
    }
    const savedId = decision.marker?.providerId;
    if (savedId) return this.readBack(call, credentials, input.sObjectType, savedId);
    if (decision.kind === 'readBackRequired') return this.uncertain(call, 'an earlier Salesforce create may have succeeded');

    const canResend = priorSends + 1 < (call.maxSendsOverride ?? maxSends);
    const path = this.client.dataPath('sobjects', input.sObjectType);
    let result: Awaited<ReturnType<SalesforceClient['exchange']>>;
    try {
      result = await fence.dispatch(dispatchSignal => this.client.exchange(
        call, credentials, operation, { method: 'POST', path, body, oversizedRoute: 'retry', dispatchSignal },
      ));
    } catch (error) {
      if (error instanceof CheckpointError || error instanceof InsufficientTimeError ||
          error instanceof AggregateError && error.errors.some(cause => cause instanceof InsufficientTimeError)) {
        return createRetry('AVAILABILITY', 'Salesforce create was not sent before its deadline');
      }
      return this.unknownCreate(call, canResend);
    }
    if ('route' in result) {
      if (result.status === 429 || result.status === 503 || result.isProvablyNotSent) {
        try { await fence.recordCanResend(); }
        catch { return createRetry('AVAILABILITY', 'Salesforce resend checkpoint could not be recorded'); }
        return newMutationRetry(result.failure, result.retryAfterMs);
      }
      if (!result.status || !definiteRefusalStatuses.has(result.status) || !result.providerErrors.length)
        return this.unknownCreate(call, canResend);
      try { await fence.recordCanResend(); }
      catch { return createRetry('AVAILABILITY', 'Salesforce refusal checkpoint could not be recorded'); }
      if (priorSends) return createRetry('TRANSPORT', 'an earlier Salesforce create may have succeeded');
      return mutationOutcome(this.client, call, result, { providerErrors: result.providerErrors }, {
        requestRejected: 'recordRejected', notFound: 'providerRejected',
      });
    }
    if (result.status < 200 || result.status >= 300) return this.unknownCreate(call, canResend);
    let recordId: string;
    try {
      const record = parseExactJSON(result.body);
      if (result.status !== 201 || !isObject(record) || record.success !== true || typeof record.id !== 'string' || !isRecordID(record.id))
        throw new TypeError('invalid create response');
      recordId = record.id;
    } catch {
      const message = 'Salesforce returned an invalid create response';
      return canResend ? createRetry('PROTOCOL', message) : this.uncertain(call, message);
    }
    try { await fence.recordProviderId(recordId); }
    catch { return createRetry('AVAILABILITY', 'Salesforce created a record but its checkpoint was unavailable'); }
    return newMutationBranch('created', { id: recordId }, this.client.receipt(call, recordId, result.apiUsage));
  }

  private async readBack(call: Call, credentials: Credentials, objectType: string, recordId: string): Promise<MutationAttempt<CreateRecordOutput>> {
    const response = await this.client.exchange(call, credentials, 'createRecord', {
      method: 'GET', path: this.client.dataPath('sobjects', objectType, recordId), query: { fields: 'Id' },
    });
    if ('route' in response || response.status !== 200)
      return this.uncertain(call, 'Salesforce could not confirm the previously created record');
    try {
      const record = decodeRecord(parseExactJSON(response.body));
      if (!record.id || record.id.slice(0, 15) !== recordId.slice(0, 15)) throw new TypeError('record identity differs');
    } catch {
      return this.uncertain(call, 'Salesforce returned an invalid created record');
    }
    return newMutationBranch('created', { id: recordId }, this.client.receipt(call, recordId, response.apiUsage));
  }

  private unknownCreate(call: Call, canResend: boolean): MutationAttempt<CreateRecordOutput> {
    return canResend
      ? createRetry('TRANSPORT', 'Salesforce create outcome is unknown')
      : this.uncertain(call, 'Salesforce create outcome could not be confirmed after bounded sends');
  }

  private uncertain(call: Call, message: string): MutationAttempt<CreateRecordOutput> {
    return newMutationUncertain({}, salesforceFailure('createRecord', 'TRANSPORT', message), this.client.receipt(call));
  }
}

/** Remove one Salesforce record by object type and record ID. */
export class DeleteRecordOperation {
  /** Bind the shared Salesforce REST client. */
  constructor(private readonly client: SalesforceClient) {}
  /** Return the manifest deletion definition. */
  definition(): MutationDefinition { return DeleteRecordDefinition; }
  /** Use the stable call ID for the deletion receipt. */
  idempotencyKey(callId: string): string { return callId; }

  /** Delete the record and confirm the 204 response. */
  async invoke(call: Call, input: DeleteRecordInput): Promise<MutationAttempt<DeleteRecordOutput>> {
    const operation = 'deleteRecord';
    if (!isAPIName(input.sObjectType) || !isRecordID(input.recordId))
      return newMutationBranch('defect', {}, {}, salesforceFailure(operation, 'VALIDATION', 'sObjectType or recordId is invalid'));
    const credentials = await this.client.resolve(call, operation);
    if ('route' in credentials) return mutationOutcome(this.client, call, credentials, {});
    const result = await this.client.exchange(call, credentials, operation, {
      method: 'DELETE', path: this.client.dataPath('sobjects', input.sObjectType, input.recordId), oversizedRoute: 'retry',
    });
    if ('route' in result) {
      if (result.status && !result.providerErrors.length) return newMutationRetry(result.failure, result.retryAfterMs);
      const output = result.providerErrors.length ? { providerErrors: result.providerErrors } : {};
      return mutationOutcome(this.client, call, result, output, { requestRejected: 'recordRejected' });
    }
    if (result.status !== 204) return newMutationRetry(salesforceFailure(operation, 'PROTOCOL', 'Salesforce returned an unexpected delete response'));
    return newMutationBranch('deleted', { id: input.recordId }, this.client.receipt(call, input.recordId, result.apiUsage));
  }
}

function createRetry(kind: Parameters<typeof salesforceFailure>[1], message: string): MutationAttempt<CreateRecordOutput> {
  return newMutationRetry(salesforceFailure('createRecord', kind, message));
}
