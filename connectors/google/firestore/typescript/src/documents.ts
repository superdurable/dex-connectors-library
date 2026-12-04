// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { createHash } from 'node:crypto';
import { isDeepStrictEqual } from 'node:util';
import {
  definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, newQueryBranch, newQueryRetry,
  type Call, type Failure, type Mutation, type MutationAttempt, type MutationDefinition,
  type Query, type QueryAttempt, type QueryDefinition,
} from '@superdurable/connectors-sdk';
import {
  CheckpointError, DispatchNotAllowedError, InsufficientTimeError, newFence, type Fence,
} from '@superdurable/connectors-sdk/singledispatch';
import type { FirestoreClient, FirestoreExchange } from './client.js';
import { validCollectionID, validProjectID } from './operations.js';
import { compact, encodeObject, rawFields, rawItems } from './document_json.js';
import {
  GetDocumentDefinition,
  ListDocumentDetailsDefinition,
  CreateDocumentDefinition,
  PutDocumentDefinition,
  DeleteDocumentDefinition,
  RunDocumentQueryDefinition,
  ListRootCollectionsDefinition,
} from './generated/definitions.js';
import type {
  CollectionsPage,
  DocumentDetailsPage,
  FirestoreDocument,
  GetDocumentInput,
  ListDocumentsInput,
  ListRootCollectionsInput,
  QueriedDocuments,
  RunDocumentQueryInput,
  WriteDocumentInput,
} from './generated/models.js';

const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);
const emptyDocument = (): FirestoreDocument => ({ name: '' });
const emptyDetails = (): DocumentDetailsPage => ({ documents: [], nextPageToken: '' });
const emptyQuery = (): QueriedDocuments => ({ documents: [] });
const emptyCollections = (): CollectionsPage => ({ collectionIds: [], nextPageToken: '' });


/** Read one document and its Firestore fields. */
export class GetDocumentOperation implements Query<GetDocumentInput, FirestoreDocument> {
  /** Bind the provider client. */ constructor(private readonly client: FirestoreClient) {}
  /** Return the generated Query contract. */
  definition(): QueryDefinition { return GetDocumentDefinition; }
  /** Validate inputs and classify the provider reply. */
  async invoke(call: Call, input: GetDocumentInput): Promise<QueryAttempt<FirestoreDocument>> {
    const identity = documentIdentity(input);
    if (!identity) return queryDefect('getDocument', emptyDocument(), 'document identity is invalid');
    const response = await this.client.get(call, identity.path);
    if (response.status === 404 && !response.error)
      return newQueryBranch('notFound', emptyDocument(), {}, failure('getDocument', 'PROVIDER_REJECTION', 'document does not exist'));
    return queryResult('getDocument', emptyDocument(), response, 'found', body => decodeDocument(body, identity.name));
  }
}


/** Read one page of full documents. */
export class ListDocumentDetailsOperation implements Query<ListDocumentsInput, DocumentDetailsPage> {
  /** Bind the provider client. */ constructor(private readonly client: FirestoreClient) {}
  /** Return the generated Query contract. */
  definition(): QueryDefinition { return ListDocumentDetailsDefinition; }
  /** Validate inputs and classify the provider reply. */
  async invoke(call: Call, input: ListDocumentsInput): Promise<QueryAttempt<DocumentDetailsPage>> {
    const operation = 'listDocumentDetails';
    if (!validProjectID(input.projectId) || !validCollectionID(input.collectionId) || !validPage(input.pageSize, input.pageToken))
      return queryDefect(operation, emptyDetails(), 'document page input is invalid');
    const limit = input.pageSize || 100;
    const params = new URLSearchParams({ pageSize: String(limit) });
    if (input.pageToken) params.set('pageToken', input.pageToken);
    const response = await this.client.get(call, collectionPath(input.projectId, input.collectionId) + '?' + params);
    return queryResult(operation, emptyDetails(), response, 'listed', body => decodeDetails(body, input, limit));
  }
}


/** Create a document at a new ID. */
export class CreateDocumentOperation implements Mutation<WriteDocumentInput, FirestoreDocument> {
  /** Bind the provider client. */ constructor(private readonly client: FirestoreClient) {}
  /** Return the generated Mutation contract. */
  definition(): MutationDefinition { return CreateDocumentDefinition; }
  /** Use the stable Dex call identity. */
  idempotencyKey(callId: string): string { return callId; }
  /** Validate inputs and classify the provider reply. */
  async invoke(call: Call, input: WriteDocumentInput): Promise<MutationAttempt<FirestoreDocument>> {
    const prepared = writeInput(input);
    if (!prepared) return writeBranch('createDocument', 'defect', 'VALIDATION', 'document creation input is invalid');
    const { identity, fields } = prepared;
    if (fields.has('dexRequestId'))
      return writeBranch('createDocument', 'defect', 'VALIDATION', 'document contains a reserved field');
    const marker = createHash('sha256').update(call.id).digest('hex').slice(0, 32);
    fields.set('dexRequestId', JSON.stringify({ stringValue: marker }));
    const payload = writePayload(fields);
    const definition = this.definition();
    const cap = call.maxSendsOverride ?? definitionMaxSends(definition);
    let fence: Fence;
    try { fence = newFence(call, definition.stepDefaults.executeMethodTimeoutMs ?? 30_000, { maxSends: cap }); }
    catch { return writeBranch('createDocument', 'defect', 'LOCAL_DEFECT', 'create dispatch fence failed'); }
    const decision = fence.decide();
    if (decision.kind === 'failClosed') return createRetry('document dispatch checkpoint is unreadable');
    if (decision.kind === 'readBackRequired' || decision.kind === 'readBackThenResendAllowed') {
      const reconciliation = await readBack(this.client, call, identity, fields);
      if (reconciliation.document) return created(reconciliation.document);
      if (decision.kind === 'readBackRequired') return uncertain();
      if (!reconciliation.absent) return createRetry('creation could not be confirmed');
    }
    const path = collectionPath(input.projectId, input.collectionId) + '?' + new URLSearchParams({ documentId: input.documentId });
    const prior = decision.priorSendUpperBound ?? 0;
    let response: FirestoreExchange;
    try { response = await fence.dispatch(signal => this.client.request(call, 'POST', path, payload, signal)); }
    catch (error) {
      if (error instanceof CheckpointError || error instanceof DispatchNotAllowedError || error instanceof InsufficientTimeError ||
        error instanceof AggregateError && error.errors.some(cause => cause instanceof InsufficientTimeError))
        return createRetry('create was not dispatched');
      throw error;
    }
    return resolveCreate(this.client, call, identity, fields, fence, prior, cap, response);
  }
}


/** Replace the fields at a document ID. */
export class PutDocumentOperation implements Mutation<WriteDocumentInput, FirestoreDocument> {
  /** Bind the provider client. */ constructor(private readonly client: FirestoreClient) {}
  /** Return the generated Mutation contract. */
  definition(): MutationDefinition { return PutDocumentDefinition; }
  /** Use the stable Dex call identity. */
  idempotencyKey(callId: string): string { return callId; }
  /** Validate inputs and classify the provider reply. */
  async invoke(call: Call, input: WriteDocumentInput): Promise<MutationAttempt<FirestoreDocument>> {
    const operation = 'putDocument';
    const prepared = writeInput(input);
    if (!prepared) return writeBranch(operation, 'defect', 'VALIDATION', 'document replacement input is invalid');
    const { identity, fields } = prepared;
    const response = await this.client.request(call, 'PATCH', identity.path, writePayload(fields));
    const failed = safeWriteFailure(operation, response);
    if (failed) return failed;
    try { return newMutationBranch('written', decodeDocument(Buffer.from(response.body).toString(), identity.name)); }
    catch { return writeRetry(operation, 'PROTOCOL', 'Firestore returned an invalid document'); }
  }
}


/** Delete a document at a known ID. */
export class DeleteDocumentOperation implements Mutation<GetDocumentInput, FirestoreDocument> {
  /** Bind the provider client. */ constructor(private readonly client: FirestoreClient) {}
  /** Return the generated Mutation contract. */
  definition(): MutationDefinition { return DeleteDocumentDefinition; }
  /** Use the stable Dex call identity. */
  idempotencyKey(callId: string): string { return callId; }
  /** Validate inputs and classify the provider reply. */
  async invoke(call: Call, input: GetDocumentInput): Promise<MutationAttempt<FirestoreDocument>> {
    const operation = 'deleteDocument';
    const identity = documentIdentity(input);
    if (!identity) return writeBranch(operation, 'defect', 'VALIDATION', 'document identity is invalid');
    const response = await this.client.request(call, 'DELETE', identity.path);
    if (!response.error && (response.status === 204 || response.status === 404 && definiteRefusal(response)))
      return newMutationBranch('deleted', { name: identity.name });
    const failed = safeWriteFailure(operation, response);
    if (failed) return failed;
    try {
      if (rawFields(Buffer.from(response.body).toString()).size) throw new TypeError('unexpected deletion body');
    } catch {
      return writeRetry(operation, 'PROTOCOL', 'Firestore returned an unconfirmed deletion response');
    }
    return newMutationBranch('deleted', { name: identity.name });
  }
}


/** Run a structured query with a bounded result limit. */
export class RunDocumentQueryOperation implements Query<RunDocumentQueryInput, QueriedDocuments> {
  /** Bind the provider client. */ constructor(private readonly client: FirestoreClient) {}
  /** Return the generated Query contract. */
  definition(): QueryDefinition { return RunDocumentQueryDefinition; }
  /** Validate inputs and classify the provider reply. */
  async invoke(call: Call, input: RunDocumentQueryInput): Promise<QueryAttempt<QueriedDocuments>> {
    const operation = 'runDocumentQuery';
    if (!validProjectID(input.projectId) || !wellFormedSize(input.structuredQueryJson, 65536))
      return queryDefect(operation, emptyQuery(), 'query input is invalid');
    let query: Map<string, string>;
    try { query = rawFields(input.structuredQueryJson); }
    catch { return queryDefect(operation, emptyQuery(), 'structured query requires a limit'); }
    const rawLimit = query.get('limit') ?? '';
    const limit = Number(rawLimit);
    if (!/^[0-9]+$/.test(rawLimit) || limit < 1 || limit > 100)
      return queryDefect(operation, emptyQuery(), 'query limit must be 1 through 100');
    const body = encodeObject(new Map([['structuredQuery', encodeObject(query)]]));
    const response = await this.client.request(call, 'POST', documentsPath(input.projectId) + ':runQuery', body);
    return queryResult(operation, emptyQuery(), response, 'queried', source => decodeQuery(source, input.projectId, limit));
  }
}


/** List a page of top-level collection IDs. */
export class ListRootCollectionsOperation implements Query<ListRootCollectionsInput, CollectionsPage> {
  /** Bind the provider client. */ constructor(private readonly client: FirestoreClient) {}
  /** Return the generated Query contract. */
  definition(): QueryDefinition { return ListRootCollectionsDefinition; }
  /** Validate inputs and classify the provider reply. */
  async invoke(call: Call, input: ListRootCollectionsInput): Promise<QueryAttempt<CollectionsPage>> {
    const operation = 'listRootCollections';
    if (!validProjectID(input.projectId) || !validPage(input.pageSize, input.pageToken))
      return queryDefect(operation, emptyCollections(), 'collection listing input is invalid');
    const limit = input.pageSize || 100;
    const payload = JSON.stringify({ pageSize: limit, ...(input.pageToken ? { pageToken: input.pageToken } : {}) });
    const response = await this.client.request(call, 'POST', documentsPath(input.projectId) + ':listCollectionIds', payload);
    return queryResult(operation, emptyCollections(), response, 'listed', body => decodeCollections(body, limit));
  }
}

interface DocumentIdentity { path: string; name: string }
interface FailureDecision { branch?: string; failure: Failure; delay?: number }

function failure(operation: string, kind: Failure['kind'], message: string): Failure {
  return { kind, provider: 'google-firestore', operation, message };
}

function queryDefect<Output>(operation: string, empty: Output, message: string): QueryAttempt<Output> {
  return newQueryBranch('defect', empty, {}, failure(operation, 'VALIDATION', message));
}

function queryResult<Output>(
  operation: string, empty: Output, response: FirestoreExchange, success: string, parse: (body: string) => Output,
): QueryAttempt<Output> {
  const failed = classify(operation, response);
  if (failed) return failed.branch ? newQueryBranch(failed.branch, empty, {}, failed.failure) :
    newQueryRetry(failed.failure, failed.delay);
  try { return newQueryBranch(success, parse(Buffer.from(response.body).toString())); }
  catch { return newQueryBranch('invalidResponse', empty, {}, failure(operation, 'PROTOCOL', 'Firestore returned invalid JSON')); }
}

function classify(operation: string, response: FirestoreExchange): FailureDecision | undefined {
  if (response.error === 'credential') return response.status ?
    { failure: failure(operation, 'AVAILABILITY', 'Firestore response cannot be confirmed') } :
    { branch: 'defect', failure: failure(operation, 'AUTHENTICATION', 'connection credentials are unavailable') };
  if (response.error === 'tooLarge')
    return { branch: 'invalidResponse', failure: failure(operation, 'RESPONSE_TOO_LARGE', 'Firestore response exceeded the limit') };
  if (response.error) return { failure: failure(operation, 'TRANSPORT', 'Firestore request failed') };
  if (response.status === 429)
    return { failure: failure(operation, 'RATE_LIMIT', 'Firestore rate limited the request'), delay: response.retryAfterMs };
  if (response.status === 408 || response.status >= 500)
    return { failure: failure(operation, 'AVAILABILITY', 'Firestore is temporarily unavailable'), delay: response.retryAfterMs };
  if (response.status !== 200)
    return { branch: 'providerRejected', failure: failure(operation, 'PROVIDER_REJECTION', `Firestore rejected HTTP ${response.status}`) };
  return undefined;
}

function writeBranch(operation: string, branch: string, kind: Failure['kind'], message: string): MutationAttempt<FirestoreDocument> {
  return newMutationBranch(branch, emptyDocument(), {}, failure(operation, kind, message));
}

function writeRetry(operation: string, kind: Failure['kind'], message: string, delay = 0): MutationAttempt<FirestoreDocument> {
  return newMutationRetry(failure(operation, kind, message), delay);
}

function safeWriteFailure(operation: string, response: FirestoreExchange): MutationAttempt<FirestoreDocument> | undefined {
  if (response.status !== 200 && !response.error && !definiteRefusal(response))
    return writeRetry(operation, 'AVAILABILITY', 'document response does not prove refusal', response.retryAfterMs);
  const failed = classify(operation, response);
  if (!failed) return undefined;
  return !failed.branch || failed.branch === 'invalidResponse' ? newMutationRetry(failed.failure, failed.delay) :
    newMutationBranch(failed.branch, emptyDocument(), {}, failed.failure);
}

async function resolveCreate(
  client: FirestoreClient, call: Call, identity: DocumentIdentity, fields: Map<string, string>, fence: Fence,
  prior: number, cap: number, response: FirestoreExchange,
): Promise<MutationAttempt<FirestoreDocument>> {
  const atCap = prior + 1 >= cap;
  if (response.error === 'credential') {
    if (prior || response.status) return atCap ? uncertain() : createRetry('credentials became unavailable after a possible send');
    return createRetry('credential checkpoint is unavailable');
  }
  if (response.status === 429 || response.status === 503) {
    if (!await recordResend(fence)) return createRetry('create checkpoint failed');
    return writeRetry('createDocument', 'RATE_LIMIT', 'Firestore deferred creation', response.retryAfterMs);
  }
  if (response.status === 409) {
    const reconciliation = await readBack(client, call, identity, fields);
    if (reconciliation.document) return created(reconciliation.document);
    if (atCap) return uncertain();
    return createRetry('creation could not be confirmed after conflict',
      errorStatus(response, 'ALREADY_EXISTS') ? response.retryAfterMs : 0);
  }
  if (response.error || response.status >= 500 || response.status === 408)
    return atCap ? uncertain() : createRetry('creation outcome is unknown', response.retryAfterMs);
  if (response.status !== 200) {
    if (!definiteRefusal(response)) return atCap ? uncertain() : createRetry('document response does not prove refusal', response.retryAfterMs);
    if (prior) return uncertain();
    if (!await recordResend(fence)) return createRetry('refusal checkpoint is unavailable');
    return writeBranch('createDocument', 'providerRejected', 'PROVIDER_REJECTION', `Firestore rejected HTTP ${response.status}`);
  }
  try { return created(decodeDocument(Buffer.from(response.body).toString(), identity.name)); }
  catch { return writeRetry('createDocument', 'PROTOCOL', 'Firestore returned an invalid create response'); }
}

function createRetry(message: string, delay = 0): MutationAttempt<FirestoreDocument> {
  return writeRetry('createDocument', 'AVAILABILITY', message, delay);
}

function uncertain(): MutationAttempt<FirestoreDocument> {
  return newMutationUncertain(emptyDocument(), failure('createDocument', 'TRANSPORT', 'document creation could not be confirmed after the send cap'));
}

function created(document: FirestoreDocument): MutationAttempt<FirestoreDocument> {
  const fields = rawFields(document.fieldsJson ?? '{}');
  fields.delete('dexRequestId');
  return newMutationBranch('created', { name: document.name, fieldsJson: encodeObject(fields) });
}

async function recordResend(fence: Fence): Promise<boolean> {
  try { await fence.recordCanResend(); }
  catch (error) {
    if (error instanceof CheckpointError) return false;
    throw error;
  }
  return true;
}

async function readBack(
  client: FirestoreClient, call: Call, identity: DocumentIdentity, expected: ReadonlyMap<string, string>,
): Promise<{ document?: FirestoreDocument; absent?: true }> {
  const response = await client.get(call, identity.path);
  if (response.status === 404 && !response.error) return { absent: true };
  if (response.status !== 200 || response.error) return {};
  try {
    const document = decodeDocument(Buffer.from(response.body).toString(), identity.name);
    const actual: unknown = JSON.parse(document.fieldsJson ?? '{}');
    const wanted: unknown = JSON.parse(encodeObject(expected));
    return isDeepStrictEqual(actual, wanted) ? { document } : {};
  } catch { return {}; }
}

function definiteRefusal(response: FirestoreExchange): boolean {
  return refusalStatuses.has(response.status) && errorStatus(response);
}

function errorStatus(response: FirestoreExchange, requiredStatus = ''): boolean {
  try {
    const fields = rawFields(Buffer.from(response.body).toString());
    if ((fields.get('name') ?? 'null') !== 'null') return false;
    const error = rawFields(fields.get('error') ?? 'null');
    const message = stringField(error, 'message');
    const status = stringField(error, 'status');
    return error.get('code') === String(response.status) && !!message && !!status &&
      (!requiredStatus || status === requiredStatus);
  } catch { return false; }
}

function validPage(size = 0, token = ''): boolean {
  return Number.isInteger(size) && size >= 0 && size <= 100 && Buffer.byteLength(token) <= 4096 &&
    !/[\r\n]/.test(token) && Buffer.from(token).toString() === token;
}

function wellFormedSize(value: string, maximum: number): boolean {
  return value.length > 0 && Buffer.byteLength(value) <= maximum && Buffer.from(value).toString() === value;
}

function validDocumentID(value: string): boolean {
  return wellFormedSize(value, 1500) && !value.includes('/') && [...value].every(character => {
    const code = character.codePointAt(0) ?? 0;
    return code >= 0x20 && code !== 0x7f;
  });
}

function segment(value: string): string {
  return encodeURIComponent(value).replace(/[!'()*]/g, character =>
    '%' + character.charCodeAt(0).toString(16).toUpperCase(),
  ).replace(/%(?:3A|40|26|3D|2B|24)/g, encoded => String.fromCharCode(parseInt(encoded.slice(1), 16)));
}

function documentsPath(project: string): string {
  return '/v1/projects/' + segment(project) + '/databases/(default)/documents';
}

function collectionPath(project: string, collection: string): string {
  return documentsPath(project) + '/' + segment(collection);
}

function namePrefix(project: string): string {
  return `projects/${project}/databases/(default)/documents/`;
}

function documentIdentity(input: GetDocumentInput): DocumentIdentity | undefined {
  if (!validProjectID(input.projectId) || !validCollectionID(input.collectionId) || !validDocumentID(input.documentId))
    return undefined;
  return {
    path: collectionPath(input.projectId, input.collectionId) + '/' + segment(input.documentId),
    name: namePrefix(input.projectId) + input.collectionId + '/' + input.documentId,
  };
}

function writeInput(input: WriteDocumentInput): { identity: DocumentIdentity; fields: Map<string, string> } | undefined {
  const identity = documentIdentity(input);
  if (!identity || !wellFormedSize(input.fieldsJson, 1048576)) return undefined;
  let fields: Map<string, string>;
  try { fields = rawFields(input.fieldsJson); } catch { return undefined; }
  if (!fields.size || [...fields].some(([name, value]) => !wellFormedSize(name, 1500) || !value.startsWith('{')))
    return undefined;
  return { identity, fields };
}

function writePayload(fields: ReadonlyMap<string, string>): string {
  return encodeObject(new Map([['fields', encodeObject(fields)]]));
}

function stringField(fields: ReadonlyMap<string, string>, name: string): string {
  const value: unknown = JSON.parse(fields.get(name) ?? 'null');
  if (value === null) return '';
  if (typeof value !== 'string') throw new TypeError('expected Firestore string field');
  return value;
}

function decodeDocument(body: string, expectedName = ''): FirestoreDocument {
  const raw = rawFields(body);
  const name = stringField(raw, 'name');
  const fields = raw.get('fields');
  if (!name || (expectedName && name !== expectedName) || !fields?.startsWith('{')) throw new TypeError('invalid document');
  return { name, fieldsJson: compact(fields) };
}

function decodeDetails(body: string, input: ListDocumentsInput, limit: number): DocumentDetailsPage {
  const raw = rawFields(body);
  const token = stringField(raw, 'nextPageToken');
  if (!validPage(limit, token)) throw new TypeError('invalid token');
  const prefix = namePrefix(input.projectId) + input.collectionId + '/';
  const documents = rawItems(raw.get('documents') ?? 'null', limit).map(item => {
    const document = decodeDocument(item);
    if (!document.name.startsWith(prefix) || !validDocumentID(document.name.slice(prefix.length)))
      throw new TypeError('document is outside the named collection');
    return document;
  });
  return { documents, nextPageToken: token };
}

function decodeQuery(body: string, project: string, limit: number): QueriedDocuments {
  const documents: FirestoreDocument[] = [];
  for (const item of rawItems(body, limit)) {
    const documentSource = rawFields(item).get('document');
    if (documentSource === undefined) continue;
    const document = decodeDocument(documentSource);
    if (!document.name.startsWith(namePrefix(project))) throw new TypeError('document is outside the named project');
    documents.push(document);
  }
  return { documents };
}

function decodeCollections(body: string, limit: number): CollectionsPage {
  const raw = rawFields(body);
  const token = stringField(raw, 'nextPageToken');
  const values: unknown = JSON.parse(raw.get('collectionIds') ?? 'null');
  const ids = values ?? [];
  if (!Array.isArray(ids) || ids.length > limit || !validPage(limit, token))
    throw new TypeError('invalid collection page');
  if (ids.some(id => typeof id !== 'string' || !validCollectionID(id)))
    throw new TypeError('invalid collection ID');
  return { collectionIds: ids as string[], nextPageToken: token };
}
