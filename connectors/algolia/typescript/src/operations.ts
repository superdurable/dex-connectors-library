// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { newMutationBranch, newMutationRetry, newQueryBranch, newQueryRetry, zeroReceipt, type Call, type Failure, type Mutation, type MutationAttempt, type Query, type QueryAttempt } from '@superdurable/connectors-sdk';
import type { AlgoliaResponse, Client } from './client.js';
import { DeleteObjectDefinition, GetObjectDefinition, ListIndicesDefinition, PartialUpdateObjectDefinition, SaveObjectDefinition, SearchDefinition } from './generated/definitions.js';
import {
  ListIndicesInputSchema, ObjectInputSchema, PartialUpdateObjectInputSchema, SaveObjectInputSchema, SearchInputSchema,
  type IndexPage, type IndexSummary, type ListIndicesInput, type ObjectInput, type ObjectRecord,
  type PartialUpdateObjectInput, type SavedObject, type SaveObjectInput, type SearchInput, type SearchPage,
} from './generated/models.js';

const emptyPage: SearchPage = { nbHits: 0, hits: [] };
const emptySavedObject: SavedObject = { objectID: '', taskID: 0 };
function failure(operation: string, kind: Failure['kind'], message: string): Failure { return { kind, provider: 'algolia', operation, message }; }
function validPathPart(value: string): boolean { return value.trim() !== '' && !/[/?&#]/.test(value); }
function rejectionKind(status: number): Failure['kind'] { return status === 401 ? 'AUTHENTICATION' : status === 403 ? 'AUTHORIZATION' : 'PROVIDER_REJECTION'; }
function encodePathPart(value: string): string { return encodeURIComponent(value).replace(/[!'()*]/g, character => `%${character.charCodeAt(0).toString(16).toUpperCase()}`).replace(/%24/g, '$').replace(/%26/g, '&').replace(/%2B/g, '+').replace(/%3A/g, ':').replace(/%3D/g, '=').replace(/%40/g, '@'); }

/** Query one Algolia index and return a bounded hit page. */
export class SearchOperation implements Query<SearchInput, SearchPage> {
  /** Bind the validated client. */
  constructor(private readonly client: Client) { if (!client) throw new TypeError('Algolia client is required'); }
  /** Return stable manifest metadata. */
  definition() { return SearchDefinition; }
  /** Validate and dispatch one search attempt. */
  async invoke(call: Call, input: SearchInput): Promise<QueryAttempt<SearchPage>> {
    if (!SearchInputSchema.safeParse(input).success || !validPathPart(input.indexName) || (input.hitsPerPage ?? 0) < 0 || (input.hitsPerPage ?? 0) > 1000) {
      return newQueryBranch('defect', emptyPage, zeroReceipt(), failure('search', 'VALIDATION', 'indexName or hitsPerPage is invalid'));
    }
    const params = new URLSearchParams({ query: input.query ?? '' });
    if (input.hitsPerPage) params.set('hitsPerPage', String(input.hitsPerPage));
    params.sort();
    const response = await this.client.send(call, 'POST', `/indexes/${encodePathPart(input.indexName)}/query`, Buffer.from(JSON.stringify({ params: params.toString() })));
    if (response.kind === 'retry') return newQueryRetry(failure('search', response.failureKind, response.message), response.retryAfterMs);
    if (response.kind === 'failure') return newQueryBranch(response.failureKind === 'AUTHENTICATION' || response.failureKind === 'LOCAL_DEFECT' ? 'defect' : 'invalidResponse', emptyPage, zeroReceipt(), failure('search', response.failureKind, response.message));
    if (response.status !== 200) return newQueryBranch('providerRejected', emptyPage, zeroReceipt(), failure('search', rejectionKind(response.status), `Algolia rejected search with HTTP ${response.status}`));
    let page: unknown;
    try { page = JSON.parse(Buffer.from(response.body).toString('utf8')) as unknown; }
    catch { return newQueryBranch('invalidResponse', emptyPage, zeroReceipt(), failure('search', 'PROTOCOL', 'Algolia returned an invalid search page')); }
    if (!isSearchPage(page)) return newQueryBranch('invalidResponse', emptyPage, zeroReceipt(), failure('search', 'PROTOCOL', 'Algolia returned an invalid search page'));
    const value: SearchPage = { nbHits: page.nbHits ?? 0, hits: page.hits?.map(hit => ({ objectID: hit.objectID, ...(typeof hit.name === 'string' && hit.name !== '' ? { name: hit.name } : {}) })) ?? null };
    return newQueryBranch('searched', value, zeroReceipt());
  }
}

/** Replace a complete Algolia record by its stable object ID. */
export class SaveObjectOperation implements Mutation<SaveObjectInput, SavedObject> {
  /** Bind the validated client. */
  constructor(private readonly client: Client) { if (!client) throw new TypeError('Algolia client is required'); }
  /** Return stable manifest metadata. */
  definition() { return SaveObjectDefinition; }
  /** Use the Dex call identity while absolute replacement makes replay safe. */
  idempotencyKey(callId: string): string { return callId; }
  /** Validate and dispatch one replacement attempt. */
  async invoke(call: Call, input: SaveObjectInput): Promise<MutationAttempt<SavedObject>> {
    if (!SaveObjectInputSchema.safeParse(input).success || !validPathPart(input.indexName) || !validPathPart(input.objectID) || input.attributes === null) {
      return newMutationBranch('defect', emptySavedObject, zeroReceipt(), failure('saveObject', 'VALIDATION', 'indexName, objectID, and attributes are required'));
    }
    if (Object.hasOwn(input.attributes, 'objectID')) return newMutationBranch('defect', emptySavedObject, zeroReceipt(), failure('saveObject', 'VALIDATION', 'objectID belongs in its dedicated field'));
    if (Object.keys(input.attributes).some(key => !key.trim())) return newMutationBranch('defect', emptySavedObject, zeroReceipt(), failure('saveObject', 'VALIDATION', 'attribute names must be nonblank'));
    const body = encodeAttributes({ ...input.attributes, objectID: input.objectID });
    if (body.length > 1 << 20) return invalidMutation('saveObject', 'record payload is invalid or too large');
    const response = await this.client.send(call, 'PUT', objectPath(input), body);
    return taskAttempt(call, response, 'saveObject', input.objectID, 'saved', 'record replacement');
  }
}

function isSearchPage(value: unknown): value is SearchPage {
  if (!value || typeof value !== 'object') return false;
  const page = value as Record<string, unknown>;
  const count = page.nbHits;
  return (count == null || (typeof count === 'number' && Number.isSafeInteger(count) && count >= 0)) && Array.isArray(page.hits) && page.hits.every(hit => hit && typeof hit === 'object' && typeof hit.objectID === 'string' && hit.objectID !== '' && (hit.name === undefined || hit.name === null || typeof hit.name === 'string'));
}

/** Retrieve one record's public identity and display name. */
export class GetObjectOperation implements Query<ObjectInput, ObjectRecord> {
  /** Bind the validated client. */
  constructor(private readonly client: Client) { if (!client) throw new TypeError('Algolia client is required'); }
  /** Return stable manifest metadata. */
  definition() { return GetObjectDefinition; }
  /** Retrieve once, selecting missing when Algolia returns HTTP 404. */
  async invoke(call: Call, input: ObjectInput): Promise<QueryAttempt<ObjectRecord>> {
    const operation = 'getObject';
    const empty: ObjectRecord = { objectID: '' };
    if (!validObjectInput(input)) {
      return newQueryBranch('defect', empty, zeroReceipt(), failure(operation, 'VALIDATION', 'indexName and objectID are required'));
    }
    const response = await this.client.send(call, 'GET', objectPath(input));
    if (response.kind === 'response' && response.status === 404) return newQueryBranch('missing', empty, zeroReceipt());
    if (response.kind !== 'response' || response.status !== 200) return queryFailure(response, operation, 'record retrieval', empty);
    const record = objectBody(response.body);
    if (record.objectID !== input.objectID || (record.name != null && typeof record.name !== 'string')) {
      return newQueryBranch('invalidResponse', empty, zeroReceipt(), failure(operation, 'PROTOCOL', 'Algolia returned an invalid record'));
    }
    return newQueryBranch('found', { objectID: input.objectID, ...(record.name ? { name: record.name } : {}) }, zeroReceipt());
  }
}

/** List one bounded page of index names and record counts. */
export class ListIndicesOperation implements Query<ListIndicesInput, IndexPage> {
  /** Bind the validated client. */
  constructor(private readonly client: Client) { if (!client) throw new TypeError('Algolia client is required'); }
  /** Return stable manifest metadata. */
  definition() { return ListIndicesDefinition; }
  /** List one page; zero page size uses Algolia's configured default. */
  async invoke(call: Call, input: ListIndicesInput): Promise<QueryAttempt<IndexPage>> {
    const operation = 'listIndices';
    const empty: IndexPage = { items: [], nbPages: 0 };
    if (!ListIndicesInputSchema.safeParse(input).success || input.page < 0 || (input.hitsPerPage ?? 0) < 0 || (input.hitsPerPage ?? 0) > 1000) {
      return newQueryBranch('defect', empty, zeroReceipt(), failure(operation, 'VALIDATION', 'page or hitsPerPage is invalid'));
    }
    const params = new URLSearchParams({ page: String(input.page) });
    if (input.hitsPerPage) params.set('hitsPerPage', String(input.hitsPerPage));
    params.sort();
    const response = await this.client.send(call, 'GET', `/indexes?${params}`);
    if (response.kind !== 'response' || response.status !== 200) return queryFailure(response, operation, 'index listing', empty);
    const page = objectBody(response.body);
    const nbPages = page.nbPages ?? 0;
    if (!Array.isArray(page.items) || !isNonnegativeInteger(nbPages)) {
      return newQueryBranch('invalidResponse', empty, zeroReceipt(), failure(operation, 'PROTOCOL', 'Algolia returned an invalid index page'));
    }
    const items: IndexSummary[] = [];
    for (const item of page.items as unknown[]) {
      const summary = asObject(item);
      const entries = summary.entries ?? 0;
      if (typeof summary.name !== 'string' || !summary.name || !isNonnegativeInteger(entries)) {
        return newQueryBranch('invalidResponse', empty, zeroReceipt(), failure(operation, 'PROTOCOL', 'Algolia returned an invalid index'));
      }
      items.push({ name: summary.name, entries });
    }
    return newQueryBranch('listed', { items, nbPages }, zeroReceipt());
  }
}

/** Set absolute string attributes on an existing record. */
export class PartialUpdateObjectOperation implements Mutation<PartialUpdateObjectInput, SavedObject> {
  /** Bind the validated client. */
  constructor(private readonly client: Client) { if (!client) throw new TypeError('Algolia client is required'); }
  /** Return stable manifest metadata. */
  definition() { return PartialUpdateObjectDefinition; }
  /** Use the Dex call identity; setting the same values again is safe. */
  idempotencyKey(callId: string): string { return callId; }
  /** Queue an update without creating a missing record. */
  async invoke(call: Call, input: PartialUpdateObjectInput): Promise<MutationAttempt<SavedObject>> {
    const operation = 'partialUpdateObject';
    const attributes = input.attributes;
    if (!PartialUpdateObjectInputSchema.safeParse(input).success || !validPathPart(input.indexName) || !validPathPart(input.objectID) || !attributes || Object.keys(attributes).length === 0) {
      return invalidMutation(operation, 'indexName, objectID, and attributes are required');
    }
    if (Object.hasOwn(attributes, 'objectID')) return invalidMutation(operation, 'objectID belongs in its dedicated field');
    if (Object.keys(attributes).some(key => !key.trim())) return invalidMutation(operation, 'attribute names must be nonblank');
    const body = encodeAttributes(attributes);
    if (body.length > 1 << 20) return invalidMutation(operation, 'attribute payload is invalid or too large');
    const response = await this.client.send(call, 'POST', objectPath(input) + '/partial?createIfNotExists=false', body);
    return taskAttempt(call, response, operation, input.objectID, 'updated', 'attribute update');
  }
}

/** Queue removal of a record by its stable object ID. */
export class DeleteObjectOperation implements Mutation<ObjectInput, SavedObject> {
  /** Bind the validated client. */
  constructor(private readonly client: Client) { if (!client) throw new TypeError('Algolia client is required'); }
  /** Return stable manifest metadata. */
  definition() { return DeleteObjectDefinition; }
  /** Use the Dex call identity; repeated removal reaches the same final state. */
  idempotencyKey(callId: string): string { return callId; }
  /** Queue deletion once and return the input ID with Algolia's task ID. */
  async invoke(call: Call, input: ObjectInput): Promise<MutationAttempt<SavedObject>> {
    const operation = 'deleteObject';
    if (!validObjectInput(input)) return invalidMutation(operation, 'indexName and objectID are required');
    const response = await this.client.send(call, 'DELETE', objectPath(input));
    return taskAttempt(call, response, operation, input.objectID, 'deleted', 'record deletion');
  }
}

function queryFailure<Output>(response: AlgoliaResponse, operation: string, action: string, empty: Output): QueryAttempt<Output> {
  if (response.kind === 'retry') return newQueryRetry(failure(operation, response.failureKind, response.message), response.retryAfterMs);
  if (response.kind === 'failure') {
    const branch = response.failureKind === 'RESPONSE_TOO_LARGE' ? 'invalidResponse' : 'defect';
    return newQueryBranch(branch, empty, zeroReceipt(), failure(operation, response.failureKind, response.message));
  }
  return newQueryBranch('providerRejected', empty, zeroReceipt(), failure(operation, rejectionKind(response.status), `Algolia rejected ${action} with HTTP ${response.status}`));
}

function taskAttempt(call: Call, response: AlgoliaResponse, operation: string, objectID: string, branch: string, action: string): MutationAttempt<SavedObject> {
  const firstAttempt = (call.context.attempt ?? 1) === 1;
  if (response.kind === 'retry') return newMutationRetry(failure(operation, response.failureKind, response.message), response.retryAfterMs);
  if (response.kind === 'failure') {
    const result = failure(operation, response.failureKind, response.message);
    if (firstAttempt && response.failureKind !== 'RESPONSE_TOO_LARGE') return newMutationBranch('defect', emptySavedObject, zeroReceipt(), result);
    return newMutationRetry(result);
  }
  const record = objectBody(response.body);
  if (response.status !== 200) {
    if (firstAttempt && isDefiniteRefusal(response.status, record)) {
      return newMutationBranch('providerRejected', emptySavedObject, zeroReceipt(), failure(operation, rejectionKind(response.status), `Algolia rejected ${action} with HTTP ${response.status}`));
    }
    if (operation === 'saveObject') {
      return newMutationRetry(failure(operation, 'AVAILABILITY', `Algolia answered record replacement with HTTP ${response.status}; outcome unknown`));
    }
    return newMutationRetry(failure(operation, 'TRANSPORT', `Algolia ${action} outcome is unknown`));
  }
  const isDeletion = operation === 'deleteObject';
  const hasMatchingId = record.objectID === objectID || (isDeletion && (record.objectID ?? '') === '');
  if (!hasMatchingId || !isNonnegativeInteger(record.taskID) || record.taskID === 0) {
    return newMutationRetry(failure(operation, 'PROTOCOL', `Algolia returned an invalid ${isDeletion ? 'deletion' : 'indexing'} task`));
  }
  return newMutationBranch(branch, { objectID, taskID: record.taskID }, zeroReceipt());
}

function isDefiniteRefusal(status: number, record: Record<string, unknown>): boolean {
  return [400, 401, 403, 404, 411, 413, 414, 415, 422].includes(status) &&
    typeof record.message === 'string' && record.message !== '' && record.status === status &&
    (record.taskID ?? 0) === 0 && (record.objectID ?? '') === '';
}

function invalidMutation(operation: string, message: string): MutationAttempt<SavedObject> {
  return newMutationBranch('defect', emptySavedObject, zeroReceipt(), failure(operation, 'VALIDATION', message));
}

function validObjectInput(input: ObjectInput): boolean {
  return ObjectInputSchema.safeParse(input).success && validPathPart(input.indexName) && validPathPart(input.objectID);
}

function objectPath(input: ObjectInput): string {
  return `/indexes/${encodePathPart(input.indexName)}/${encodePathPart(input.objectID)}`;
}

function encodeAttributes(attributes: Record<string, string>): Uint8Array {
  const encoded = JSON.stringify(attributes).replace(/[<>&\u2028\u2029]/g, character =>
    `\\u${character.charCodeAt(0).toString(16).padStart(4, '0')}`);
  return Buffer.from(encoded);
}

function objectBody(body: Uint8Array): Record<string, unknown> {
  try { return asObject(JSON.parse(Buffer.from(body).toString('utf8'))); }
  catch { return {}; }
}

function asObject(value: unknown): Record<string, unknown> {
  return value !== null && typeof value === 'object' && !Array.isArray(value) ? value as Record<string, unknown> : {};
}

function isNonnegativeInteger(value: unknown): value is number {
  return typeof value === 'number' && Number.isSafeInteger(value) && value >= 0;
}
