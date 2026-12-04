// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  definitionMaxSends, newMutationUncertain, newMutationBranch, newMutationRetry, newQueryBranch, newQueryRetry, ReauthorizationRequiredError,
  type Call, type CredentialProvider, type Failure, type Mutation, type MutationAttempt,
  type Query, type QueryAttempt,
} from '@superdurable/connectors-sdk';
import { ConnectionNotSelectedError, CredentialBrokerRejectedError, ObjectNotFoundError } from '@superdurable/connectors-sdk/projectconfig';
import {
  isHeaderSafeCredential, BodyTooLargeError, ProviderTransportError, parseRetryAfter, sendProviderRequest, validateBaseURL,
  type ProviderRequest, type ProviderResponse,
} from '@superdurable/connectors-sdk/providerhttp';
import { newFence } from '@superdurable/connectors-sdk/singledispatch';
import { CreateIndexDefinition, DeleteIndexDefinition, GetIndexDefinition, ListIndicesDefinition, GetDocumentDefinition, CreateDocumentDefinition, UpdateDocumentDefinition, DeleteDocumentDefinition, IndexDocumentDefinition, SearchDocumentsDefinition } from './generated/definitions.js';
import {
  type CreateDocumentInput, type GetDocumentInput, type IndexDetails, type IndexList, type IndexNameInput, type IndexResult, type ListIndicesInput, type RetrievedDocument, type UpdateDocumentInput,
  isCredentialMaterialError,
  type Config, type Credentials, type DeleteDocumentInput, type DeletedDocument, type IndexDocumentInput,
  type IndexedDocument, type SearchDocumentsInput, type SearchHit, type SearchPage,
} from './generated/models.js';

const indexPattern = /^[a-z0-9.][a-z0-9._-]*$/;
const emptyIndexed: IndexedDocument = { index: '', id: '' };
const emptyDeleted: DeletedDocument = { index: '', id: '', wasDeleted: false };
const emptyPage: SearchPage = { total: 0, relation: '', hits: [] };

/** Injectable HTTP sender and clock for provider replay. */
export interface ElasticsearchClientOptions {
  /** Provider sender; omitted uses the SDK's redirect-safe transport. */
  send?: (request: ProviderRequest) => Promise<ProviderResponse>;
  /** Clock for Retry-After dates. */
  now?: () => Date;
}

/** One bounded provider outcome without credential-bearing request data. */
export interface ElasticsearchExchange {
  /** HTTP status, or zero without a response. */ status: number;
  /** Complete bounded response body. */ body: Uint8Array;
  /** Retry-After delay in milliseconds. */ retryAfterMs: number;
  /** Safe transport or response classification. */ error?: 'request' | 'tooLarge';
}

/** Elasticsearch REST client with call-time Basic credentials. */
export class ElasticsearchClient {
  /** Validated cluster URL without a trailing slash. */ readonly clusterUrl: string;
  /** Maximum complete document request size in bytes. */ readonly maxDocumentBytes: number;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly credentials: CredentialProvider<Credentials>;
  private readonly send: (request: ProviderRequest) => Promise<ProviderResponse>;
  private readonly now: () => Date;

  /** Validate cluster settings without contacting Elasticsearch. */
  constructor(config: Config, credentials: CredentialProvider<Credentials>, options: ElasticsearchClientOptions = {}) {
    if (!config || !credentials) throw new TypeError('Elasticsearch configuration and credentials are required');
    this.clusterUrl = validateBaseURL(config.clusterUrl);
    this.timeoutMs = config.timeoutMs ?? 15_000;
    this.maxResponseBytes = config.maxResponseBytes ?? 4_194_304;
    this.maxDocumentBytes = config.maxDocumentBytes ?? 1_048_576;
    if (![this.timeoutMs, this.maxResponseBytes, this.maxDocumentBytes].every(value =>
      Number.isSafeInteger(value) && value > 0))
      throw new TypeError('Elasticsearch request limits must be positive integers');
    this.credentials = credentials;
    this.send = options.send ?? sendProviderRequest;
    this.now = options.now ?? (() => new Date());
  }

  /** Bind the absolute replacement Mutation. */ indexDocument(): IndexDocumentOperation {
    return new IndexDocumentOperation(this);
  }
  /** Bind the stable-ID deletion Mutation. */ deleteDocument(): DeleteDocumentOperation {
    return new DeleteDocumentOperation(this);
  }
  /** Bind the bounded search Query. */ searchDocuments(): SearchDocumentsOperation {
    return new SearchDocumentsOperation(this);
  }

  /** Bind the createIndex operation to this cluster. */
  createIndex(): CreateIndexOperation { return new CreateIndexOperation(this); }
  /** Bind the deleteIndex operation to this cluster. */
  deleteIndex(): DeleteIndexOperation { return new DeleteIndexOperation(this); }
  /** Bind the getIndex operation to this cluster. */
  getIndex(): GetIndexOperation { return new GetIndexOperation(this); }
  /** Bind the listIndices operation to this cluster. */
  listIndices(): ListIndicesOperation { return new ListIndicesOperation(this); }
  /** Bind the getDocument operation to this cluster. */
  getDocument(): GetDocumentOperation { return new GetDocumentOperation(this); }
  /** Bind the createDocument operation to this cluster. */
  createDocument(): CreateDocumentOperation { return new CreateDocumentOperation(this); }
  /** Bind the updateDocument operation to this cluster. */
  updateDocument(): UpdateDocumentOperation { return new UpdateDocumentOperation(this); }

  /** Resolve Basic authorization without returning credentials in failures. */
  async authorization(call: Call): Promise<string | undefined> {
    return (await this.resolveAuthorization(call)) ?? undefined;
  }

  /** Return null for a transient credential failure and undefined for a terminal or invalid one. */
  private async resolveAuthorization(call: Call): Promise<string | null | undefined> {
    let credentials: Credentials;
    try { credentials = await this.credentials.resolve(call, call.context.cancellationSignal); }
    catch (error) { return isTerminalCredentialError(error) ? undefined : null; }
    try {
      const username = credentials.username;
      const password = credentials.password.reveal();
      if (!username || /[:\r\n\0]/.test(username) || Buffer.from(username).toString() !== username || !isHeaderSafeCredential(password)) return undefined;
      return `Basic ${Buffer.from(`${username}:${password}`).toString('base64')}`;
    } catch { return undefined; }
  }

  /** Send one bounded request without automatic redirects. */
  async exchange(call: Call, method: 'GET' | 'PUT' | 'DELETE' | 'POST', url: string,
    headers: Record<string, string>, body?: Uint8Array, signal?: AbortSignal): Promise<ElasticsearchExchange> {
    const request: ProviderRequest = {
      url, method, headers, maxResponseBytes: this.maxResponseBytes, timeoutMs: this.timeoutMs,
      addressPolicy: url.startsWith('https://') ? 'publicHTTPS' : 'privateNetworkHTTP',
      signal: signal ?? call.context.cancellationSignal,
      ...(body ? { body } : {}),
    };
    try {
      const response = await this.send(request);
      return { status: response.status, body: response.body,
        retryAfterMs: this.retryAfter(response.headers) };
    } catch (error) {
      if (error instanceof BodyTooLargeError)
        return { status: error.status ?? 0, body: new Uint8Array(),
          retryAfterMs: this.retryAfter(error.headers ?? {}), error: 'tooLarge' };
      if (error instanceof ProviderTransportError)
        return { status: 0, body: new Uint8Array(), retryAfterMs: 0, error: 'request' };
      return { status: 0, body: new Uint8Array(), retryAfterMs: 0, error: 'request' };
    }
  }

  private retryAfter(headers: ProviderResponse['headers']): number {
    const value = Object.entries(headers).find(([name]) => name.toLowerCase() === 'retry-after')?.[1];
    return parseRetryAfter(Array.isArray(value) ? value[0] ?? '' : value ?? '', this.now());
  }
}

/** Fully replace one document under a stable caller-selected ID. */
export class IndexDocumentOperation implements Mutation<IndexDocumentInput, IndexedDocument> {
  /** Bind the provider client. */ constructor(private readonly client: ElasticsearchClient) {}
  /** Return the generated Mutation contract. */ definition() { return IndexDocumentDefinition; }
  /** Use stable Dex call identity; absolute PUT is safe to retry. */
  idempotencyKey(callId: string): string { return callId; }

  /** Retry unconfirmed responses with the same absolute document source. */
  async invoke(call: Call, input: IndexDocumentInput): Promise<MutationAttempt<IndexedDocument>> {
    if (!input || !validIndex(input.index) || !validDocumentID(input.documentId) || !isRecord(input.source))
      return indexFailure('defect', 'VALIDATION');
    let body: Uint8Array;
    try { body = Buffer.from(JSON.stringify(input.source)); }
    catch { return indexFailure('defect', 'VALIDATION'); }
    if (body.byteLength > this.client.maxDocumentBytes) return indexFailure('defect', 'VALIDATION');
    const authorization = await this.client['resolveAuthorization'](call);
    if (authorization === null) return indexRetry('AVAILABILITY');
    if (!authorization) return indexFailure('defect', 'AUTHENTICATION');
    const exchange = await this.client.exchange(call, 'PUT', documentURL(this.client.clusterUrl, input.index, input.documentId),
      { Accept: 'application/json', 'Content-Type': 'application/json', Authorization: authorization }, body);
    const retry = documentRetry<IndexedDocument>(exchange, 'indexDocument');
    if (retry) return retry;
    if (exchange.status === 200 || exchange.status === 201) {
      const result = parseJSON(exchange.body);
      if (!isRecord(result) || result._index !== input.index || result._id !== input.documentId ||
        (result.result !== 'created' && result.result !== 'updated')) return indexRetry('PROTOCOL');
      return newMutationBranch('indexed', { index: input.index, id: input.documentId });
    }
    if (!isDefiniteRefusal(exchange)) return indexRetry('AVAILABILITY');
    return indexFailure('providerRejected', rejectionKind(exchange.status));
  }
}

/** Ensure one stable document ID is absent. */
export class DeleteDocumentOperation implements Mutation<DeleteDocumentInput, DeletedDocument> {
  /** Bind the provider client. */ constructor(private readonly client: ElasticsearchClient) {}
  /** Return the generated Mutation contract. */ definition() { return DeleteDocumentDefinition; }
  /** Use stable Dex call identity; repeating DELETE is safe. */
  idempotencyKey(callId: string): string { return callId; }

  /** Treat both deleted and already absent as success. */
  async invoke(call: Call, input: DeleteDocumentInput): Promise<MutationAttempt<DeletedDocument>> {
    if (!input || !validIndex(input.index) || !validDocumentID(input.documentId))
      return deleteFailure('defect', 'VALIDATION');
    const authorization = await this.client['resolveAuthorization'](call);
    if (authorization === null) return deleteRetry('AVAILABILITY');
    if (!authorization) return deleteFailure('defect', 'AUTHENTICATION');
    const exchange = await this.client.exchange(call, 'DELETE', documentURL(this.client.clusterUrl, input.index, input.documentId),
      { Accept: 'application/json', Authorization: authorization });
    const retry = documentRetry<DeletedDocument>(exchange, 'deleteDocument');
    if (retry) return retry;
    if (exchange.status === 200 || exchange.status === 404) {
      const result = parseJSON(exchange.body);
      if (!isRecord(result)) return deleteRetry('PROTOCOL');
      const error = result.error;
      if (exchange.status === 404 && isRecord(error) && error.type === 'index_not_found_exception')
        return deleteFailure('indexNotFound', 'NOT_FOUND');
      if (result._index !== input.index || result._id !== input.documentId ||
        (result.result !== 'deleted' && result.result !== 'not_found')) return deleteRetry('PROTOCOL');
      return newMutationBranch('absent', {
        index: input.index, id: input.documentId, wasDeleted: result.result === 'deleted',
      });
    }
    if (!isDefiniteRefusal(exchange)) return deleteRetry('AVAILABILITY');
    return deleteFailure('providerRejected', rejectionKind(exchange.status));
  }
}

/** Search one Elasticsearch index with bounded query-string pagination. */
export class SearchDocumentsOperation implements Query<SearchDocumentsInput, SearchPage> {
  /** Bind the provider client. */ constructor(private readonly client: ElasticsearchClient) {}
  /** Return the generated Query contract. */ definition() { return SearchDocumentsDefinition; }

  /** Reject partial results and retry timed-out or shard-failed searches. */
  async invoke(call: Call, input: SearchDocumentsInput): Promise<QueryAttempt<SearchPage>> {
    const size = input?.size || 10;
    const from = input?.from ?? 0;
    if (!input || !validIndex(input.index) || typeof input.query !== 'string' || !input.query.trim() ||
      Buffer.byteLength(input.query) > 4096 || !Number.isSafeInteger(size) || size < 1 || size > 100 ||
      !Number.isSafeInteger(from) || from < 0 || from + size > 10_000)
      return searchFailure('defect', 'VALIDATION');
    const authorization = await this.client['resolveAuthorization'](call);
    if (authorization === null) return searchRetry('AVAILABILITY');
    if (!authorization) return searchFailure('defect', 'AUTHENTICATION');
    const query = new URLSearchParams({ q: input.query, size: String(size), from: String(from),
      allow_partial_search_results: 'false' });
    const exchange = await this.client.exchange(call, 'GET',
      `${this.client.clusterUrl}/${input.index}/_search?${query}`,
      { Accept: 'application/json', Authorization: authorization });
    if (exchange.error === 'request') return searchRetry('AVAILABILITY');
    if (exchange.status === 429) return searchRetry('RATE_LIMIT', exchange.retryAfterMs);
    if (exchange.status === 408 || exchange.status === 409 || exchange.status >= 500)
      return searchRetry('AVAILABILITY', exchange.retryAfterMs);
    if (exchange.status === 404) return searchFailure('indexNotFound', 'NOT_FOUND');
    if (exchange.status !== 200) return searchFailure('providerRejected', rejectionKind(exchange.status));
    if (exchange.error === 'tooLarge') return searchFailure('invalidResponse', 'RESPONSE_TOO_LARGE');
    const body = parseJSON(exchange.body);
    if (!isRecord(body) || typeof body.timed_out !== 'boolean' || !isRecord(body._shards))
      return searchFailure('invalidResponse', 'PROTOCOL');
    if (body.timed_out || (typeof body._shards.failed === 'number' && body._shards.failed > 0))
      return searchRetry('AVAILABILITY');
    const hitsRoot = body.hits;
    const total = isRecord(hitsRoot) ? hitsRoot.total : undefined;
    const hits = isRecord(hitsRoot) ? hitsRoot.hits : undefined;
    if (!isRecord(total) || !Number.isSafeInteger(total.value) || (total.value as number) < 0 ||
      (total.relation !== 'eq' && total.relation !== 'gte') || !Array.isArray(hits))
      return searchFailure('invalidResponse', 'PROTOCOL');
    const parsedHits: SearchHit[] = [];
    for (const hit of hits) {
      if (!isRecord(hit) || typeof hit._index !== 'string' || !hit._index ||
        typeof hit._id !== 'string' || !hit._id || !Object.hasOwn(hit, '_source') ||
        (hit._score !== undefined && hit._score !== null && typeof hit._score !== 'number'))
        return searchFailure('invalidResponse', 'PROTOCOL');
      parsedHits.push({ index: hit._index, id: hit._id, source: hit._source,
        ...(typeof hit._score === 'number' ? { score: hit._score } : {}) });
    }
    return newQueryBranch('found', { total: total.value as number, relation: total.relation, hits: parsedHits });
  }
}

function validIndex(index: unknown): index is string {
  return typeof index === 'string' && index.length <= 255 && indexPattern.test(index) && index !== '.' && index !== '..';
}
function validDocumentID(id: unknown): id is string {
  return typeof id === 'string' && !!id && Buffer.from(id).toString() === id && Buffer.byteLength(id) <= 512 && !/[\r\n\0]/.test(id);
}
function documentURL(clusterUrl: string, index: string, documentId: string): string {
  const segment = encodeURIComponent(documentId)
    .replace(/[!'()*]/g, character => '%' + character.charCodeAt(0).toString(16).toUpperCase())
    .replace(/%(24|26|2B|3A|3D|40)/g, escaped => decodeURIComponent(escaped));
  return `${clusterUrl}/${index}/_doc/${segment}`;
}
function parseJSON(body: Uint8Array): unknown {
  try { return JSON.parse(Buffer.from(body).toString('utf8')) as unknown; }
  catch { return undefined; }
}
function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === 'object' && value !== null && !Array.isArray(value);
}
function rejectionKind(status: number): Failure['kind'] {
  return status === 401 ? 'AUTHENTICATION' : status === 403 ? 'AUTHORIZATION' : 'PROVIDER_REJECTION';
}
function failure(operation: string, kind: Failure['kind']): Failure {
  return { kind, provider: 'elasticsearch', operation, message: 'Elasticsearch provider operation failed' };
}
function documentRetry<T>(exchange: ElasticsearchExchange, operation: string): MutationAttempt<T> | undefined {
  if (exchange.status === 429) return newMutationRetry(failure(operation, 'RATE_LIMIT'), exchange.retryAfterMs);
  if (exchange.status === 408 || exchange.status === 409 || exchange.status >= 500)
    return newMutationRetry(failure(operation, 'AVAILABILITY'), exchange.retryAfterMs);
  if (exchange.error === 'tooLarge') return newMutationRetry(failure(operation, 'RESPONSE_TOO_LARGE'));
  if (exchange.error) return newMutationRetry(failure(operation, 'TRANSPORT'));
  return undefined;
}
function indexFailure(branch: string, kind: Failure['kind']): MutationAttempt<IndexedDocument> {
  return newMutationBranch(branch, emptyIndexed, {}, failure('indexDocument', kind));
}
/** Report a credential failure that no later attempt resolves without a person. */
function isTerminalCredentialError(error: unknown): boolean {
  return isCredentialMaterialError(error) || error instanceof ReauthorizationRequiredError || error instanceof ObjectNotFoundError ||
    error instanceof ConnectionNotSelectedError || error instanceof CredentialBrokerRejectedError;
}

const refusalStatuses = [400, 401, 403, 404, 411, 413, 414, 415, 422];
function isDefiniteRefusal(exchange: ElasticsearchExchange): boolean {
  const body = parseJSON(exchange.body);
  return refusalStatuses.includes(exchange.status) && isRecord(body) && isRecord(body.error) &&
    typeof body.error.type === 'string' && body.error.type !== '' &&
    ['_id', '_index', 'result', 'acknowledged'].every(key => !Object.hasOwn(body, key));
}

function indexRetry(kind: Failure['kind']): MutationAttempt<IndexedDocument> {
  return newMutationRetry(failure('indexDocument', kind));
}
function deleteFailure(branch: string, kind: Failure['kind']): MutationAttempt<DeletedDocument> {
  return newMutationBranch(branch, emptyDeleted, {}, failure('deleteDocument', kind));
}
function deleteRetry(kind: Failure['kind']): MutationAttempt<DeletedDocument> {
  return newMutationRetry(failure('deleteDocument', kind));
}
function searchFailure(branch: string, kind: Failure['kind']): QueryAttempt<SearchPage> {
  return newQueryBranch(branch, emptyPage, {}, failure('searchDocuments', kind));
}
function searchRetry(kind: Failure['kind'], after = 0): QueryAttempt<SearchPage> {
  return newQueryRetry(failure('searchDocuments', kind), after);
}

type OperationExchange = ElasticsearchExchange & { credentialError?: 'invalid' | 'unavailable' };

async function exchangePath(
  client: ElasticsearchClient,
  call: Call,
  method: 'GET' | 'PUT' | 'DELETE' | 'POST',
  path: string,
  options: { body?: Uint8Array; documentRead?: boolean; signal?: AbortSignal } = {},
): Promise<OperationExchange> {
  const authorization = await client['resolveAuthorization'](call);
  if (!authorization)
    return {
      status: 0,
      body: new Uint8Array(),
      retryAfterMs: 0,
      credentialError: options.documentRead && authorization === null ? 'unavailable' : 'invalid',
    };
  const headers: Record<string, string> = { Accept: 'application/json', Authorization: authorization };
  if (options.body) headers['Content-Type'] = 'application/json';
  return client.exchange(call, method, client.clusterUrl + path, headers, options.body, options.signal);
}

interface Issue {
  kind: Failure['kind'];
  branch?: string;
  delay?: number;
}
function exchangeIssue(response: OperationExchange, read = false, documentRead = false): Issue | undefined {
  if (response.credentialError === 'invalid') return { kind: 'AUTHENTICATION', branch: 'defect' };
  if (response.credentialError) return { kind: 'AVAILABILITY' };
  if (response.status === 429) return { kind: 'RATE_LIMIT', delay: response.retryAfterMs };
  if (response.status === 408 || (documentRead && response.status === 409) || response.status >= 500)
    return { kind: 'AVAILABILITY', delay: response.retryAfterMs };
  if (response.error === 'tooLarge')
    return read ? { kind: 'RESPONSE_TOO_LARGE', branch: 'invalidResponse' } : { kind: 'RESPONSE_TOO_LARGE' };
  if (response.error) return { kind: 'TRANSPORT' };
  return undefined;
}
function mutationIssue<T>(operation: string, issue: Issue, empty: T): MutationAttempt<T> {
  const error = failure(operation, issue.kind);
  return issue.branch
    ? newMutationBranch(issue.branch, empty, {}, error)
    : newMutationRetry(error, issue.delay ?? 0);
}
function queryIssue<T>(operation: string, issue: Issue, empty: T): QueryAttempt<T> {
  const error = failure(operation, issue.kind);
  return issue.branch
    ? newQueryBranch(issue.branch, empty, {}, error)
    : newQueryRetry(error, issue.delay ?? 0);
}
function rejected(status: number): Issue {
  return { kind: rejectionKind(status), branch: 'providerRejected' };
}
function writeIssue(response: OperationExchange): Issue {
  return isDefiniteRefusal(response) ? rejected(response.status) : { kind: 'AVAILABILITY' };
}
const invalid: Issue = { kind: 'VALIDATION', branch: 'defect' };
const invalidResponse: Issue = { kind: 'PROTOCOL', branch: 'invalidResponse' };
function errorType(body: unknown): string {
  return isRecord(body) && isRecord(body.error) && typeof body.error.type === 'string' ? body.error.type : '';
}
function indexMetadata(response: OperationExchange): IndexDetails[] | undefined {
  const body = parseJSON(response.body);
  if (!isRecord(body)) return undefined;
  const entries: IndexDetails[] = [];
  for (const index of Object.keys(body).sort()) {
    const metadata = body[index];
    if (
      !validIndex(index) ||
      !isRecord(metadata) ||
      !['settings', 'aliases', 'mappings'].every((key) => Object.hasOwn(metadata, key))
    )
      return undefined;
    entries.push({ index, metadata });
  }
  return entries;
}
function sourceBytes(source: unknown, limit: number): Uint8Array | undefined {
  if (!isRecord(source)) return undefined;
  try {
    const bytes = Buffer.from(JSON.stringify(source));
    return bytes.length <= limit ? bytes : undefined;
  } catch {
    return undefined;
  }
}
function documentPath(index: string, id: string, action = '_doc'): string {
  return documentURL('', index, id).replace('/_doc/', '/' + action + '/');
}

/** Bind Elasticsearch createIndex to a named connection. */
export class CreateIndexOperation implements Mutation<IndexNameInput, IndexResult> {
  /** Bind the project-scoped client. */ constructor(private readonly client: ElasticsearchClient) {}
  /** Return the manifest-generated definition. */ definition() {
    return CreateIndexDefinition;
  }
  /** Use the stable Dex call identity for this write. */ idempotencyKey(callId: string): string {
    return callId;
  }
  /** Execute createIndex and classify the provider response. */
  async invoke(call: Call, input: IndexNameInput): Promise<MutationAttempt<IndexResult>> {
    const empty = { index: '' };
    if (!validIndex(input?.index)) return mutationIssue('createIndex', invalid, empty);
    const response = await exchangePath(this.client, call, 'PUT', '/' + input.index);
    const issue = exchangeIssue(response);
    if (issue) return mutationIssue('createIndex', issue, empty);
    const body = parseJSON(response.body);
    if (
      (response.status === 200 && isRecord(body) && body.acknowledged === true) ||
      (response.status === 400 && errorType(body) === 'resource_already_exists_exception')
    )
      return newMutationBranch('present', { index: input.index });
    return mutationIssue(
      'createIndex',
      response.status === 200 ? { kind: 'PROTOCOL' } : writeIssue(response),
      empty,
    );
  }
}

/** Bind Elasticsearch deleteIndex to a named connection. */
export class DeleteIndexOperation implements Mutation<IndexNameInput, IndexResult> {
  /** Bind the project-scoped client. */ constructor(private readonly client: ElasticsearchClient) {}
  /** Return the manifest-generated definition. */ definition() {
    return DeleteIndexDefinition;
  }
  /** Use the stable Dex call identity for this write. */ idempotencyKey(callId: string): string {
    return callId;
  }
  /** Execute deleteIndex and classify the provider response. */
  async invoke(call: Call, input: IndexNameInput): Promise<MutationAttempt<IndexResult>> {
    const empty = { index: '' };
    if (!validIndex(input?.index)) return mutationIssue('deleteIndex', invalid, empty);
    const response = await exchangePath(this.client, call, 'DELETE', '/' + input.index);
    const issue = exchangeIssue(response);
    if (issue) return mutationIssue('deleteIndex', issue, empty);
    const body = parseJSON(response.body);
    if (
      (response.status === 200 && isRecord(body) && body.acknowledged === true) ||
      (response.status === 404 && errorType(body) === 'index_not_found_exception')
    )
      return newMutationBranch('absent', { index: input.index });
    return mutationIssue(
      'deleteIndex',
      response.status === 200 ? { kind: 'PROTOCOL' } : writeIssue(response),
      empty,
    );
  }
}

/** Bind Elasticsearch getIndex to a named connection. */
export class GetIndexOperation implements Query<IndexNameInput, IndexDetails> {
  /** Bind the project-scoped client. */ constructor(private readonly client: ElasticsearchClient) {}
  /** Return the manifest-generated definition. */ definition() {
    return GetIndexDefinition;
  }
  /** Execute getIndex and classify the provider response. */
  async invoke(call: Call, input: IndexNameInput): Promise<QueryAttempt<IndexDetails>> {
    const empty: IndexDetails = { index: '', metadata: null };
    if (!validIndex(input?.index)) return queryIssue('getIndex', invalid, empty);
    const response = await exchangePath(this.client, call, 'GET', '/' + input.index);
    const issue = exchangeIssue(response, true);
    if (issue) return queryIssue('getIndex', issue, empty);
    if (response.status === 404)
      return queryIssue('getIndex', { kind: 'NOT_FOUND', branch: 'notFound' }, empty);
    if (response.status !== 200) return queryIssue('getIndex', rejected(response.status), empty);
    const indices = indexMetadata(response);
    if (!indices || indices.length !== 1 || indices[0]?.index !== input.index)
      return queryIssue('getIndex', invalidResponse, empty);
    return newQueryBranch('found', indices[0]);
  }
}

/** Bind Elasticsearch listIndices to a named connection. */
export class ListIndicesOperation implements Query<ListIndicesInput, IndexList> {
  /** Bind the project-scoped client. */ constructor(private readonly client: ElasticsearchClient) {}
  /** Return the manifest-generated definition. */ definition() {
    return ListIndicesDefinition;
  }
  /** Execute listIndices and classify the provider response. */
  async invoke(call: Call, _input: ListIndicesInput): Promise<QueryAttempt<IndexList>> {
    void _input;
    const empty: IndexList = { indices: [] };
    const response = await exchangePath(
      this.client,
      call,
      'GET',
      '/*?expand_wildcards=open,closed&allow_no_indices=true',
    );
    const issue = exchangeIssue(response, true);
    if (issue) return queryIssue('listIndices', issue, empty);
    if (response.status !== 200) return queryIssue('listIndices', rejected(response.status), empty);
    const indices = indexMetadata(response);
    if (!indices) return queryIssue('listIndices', invalidResponse, empty);
    return newQueryBranch('found', { indices });
  }
}

/** Bind Elasticsearch getDocument to a named connection. */
export class GetDocumentOperation implements Query<GetDocumentInput, RetrievedDocument> {
  /** Bind the project-scoped client. */ constructor(private readonly client: ElasticsearchClient) {}
  /** Return the manifest-generated definition. */ definition() {
    return GetDocumentDefinition;
  }
  /** Execute getDocument and classify the provider response. */
  async invoke(call: Call, input: GetDocumentInput): Promise<QueryAttempt<RetrievedDocument>> {
    const empty: RetrievedDocument = { index: '', id: '', source: null };
    if (!validIndex(input?.index) || !validDocumentID(input.documentId))
      return queryIssue('getDocument', invalid, empty);
    const response = await exchangePath(
      this.client,
      call,
      'GET',
      documentPath(input.index, input.documentId),
      { documentRead: true },
    );
    const issue = exchangeIssue(response, true, true);
    if (issue) return queryIssue('getDocument', issue, empty);
    if (response.status === 404)
      return queryIssue('getDocument', { kind: 'NOT_FOUND', branch: 'notFound' }, empty);
    if (response.status !== 200) return queryIssue('getDocument', rejected(response.status), empty);
    const body = parseJSON(response.body);
    if (
      !isRecord(body) ||
      body._index !== input.index ||
      body._id !== input.documentId ||
      body.found !== true ||
      !isRecord(body._source)
    )
      return queryIssue('getDocument', invalidResponse, empty);
    return newQueryBranch('found', { index: input.index, id: input.documentId, source: body._source });
  }
}

/** Bind Elasticsearch createDocument to a named connection. */
export class CreateDocumentOperation implements Mutation<CreateDocumentInput, IndexedDocument> {
  /** Bind the project-scoped client. */ constructor(private readonly client: ElasticsearchClient) {}
  /** Return the manifest-generated definition. */ definition() {
    return CreateDocumentDefinition;
  }
  /** Use the stable Dex call identity for this write. */ idempotencyKey(callId: string): string {
    return callId;
  }
  /** Execute createDocument and classify the provider response. */
  async invoke(call: Call, input: CreateDocumentInput): Promise<MutationAttempt<IndexedDocument>> {
    const source = sourceBytes(input?.source, this.client.maxDocumentBytes);
    if (!source || !validIndex(input?.index)) return mutationIssue('createDocument', invalid, emptyIndexed);
    const maximum = definitionMaxSends(CreateDocumentDefinition);
    let fence: ReturnType<typeof newFence>;
    try {
      fence = newFence(call, CreateDocumentDefinition.stepDefaults.executeMethodTimeoutMs ?? 30000, {
        maxSends: maximum,
      });
    } catch {
      return mutationIssue('createDocument', { kind: 'LOCAL_DEFECT', branch: 'defect' }, emptyIndexed);
    }
    const decision = fence.decide();
    if (decision.kind === 'failClosed') return createRetry();
    const documentId = decision.marker?.providerId;
    if (documentId) {
      const read = await exchangePath(this.client, call, 'GET', documentPath(input.index, documentId), {
        documentRead: true,
      });
      const issue = exchangeIssue(read, false, true);
      if (issue) return issue.branch ? createRetry() : mutationIssue('createDocument', issue, emptyIndexed);
      const body = parseJSON(read.body);
      if (
        read.status === 200 &&
        isRecord(body) &&
        body._index === input.index &&
        body._id === documentId &&
        body.found === true
      )
        return newMutationBranch('created', { index: input.index, id: documentId });
      if (read.status !== 404) return mutationIssue('createDocument', { kind: 'PROTOCOL' }, emptyIndexed);
    }
    if (decision.kind === 'readBackRequired') return createUncertain();
    let response: OperationExchange;
    try {
      response = await fence.dispatch((signal) =>
        exchangePath(this.client, call, 'POST', '/' + input.index + '/_doc', { body: source, signal }),
      );
    } catch {
      return createRetry();
    }
    const prior = decision.priorSendUpperBound ?? 0;
    const issue = exchangeIssue(response);
    if (issue) {
      if (response.credentialError && prior > 0)
        return newMutationRetry(failure('createDocument', issue.kind));
      if (response.credentialError || response.status === 429 || response.status === 503) {
        try {
          await fence.recordCanResend();
        } catch {
          return createRetry();
        }
      }
      return mutationIssue('createDocument', issue, emptyIndexed);
    }
    const body = parseJSON(response.body);
    if (response.status !== 201) {
      if (
        prior === 0 &&
        refusalStatuses.includes(response.status) &&
        isRecord(body) &&
        errorType(body) &&
        isRecord(body.error) &&
        typeof body.error.reason === 'string' &&
        body.error.reason !== '' &&
        (body._id ?? '') === ''
      ) {
        try {
          await fence.recordCanResend();
        } catch {
          return createRetry();
        }
        return mutationIssue('createDocument', rejected(response.status), emptyIndexed);
      }
      return prior + 1 >= (call.maxSendsOverride ?? maximum) ? createUncertain() : createRetry();
    }
    if (
      !isRecord(body) ||
      body._index !== input.index ||
      typeof body._id !== 'string' ||
      !validDocumentID(body._id) ||
      body.result !== 'created'
    )
      return mutationIssue('createDocument', { kind: 'PROTOCOL' }, emptyIndexed);
    try {
      await fence.recordProviderId(body._id);
    } catch {
      return createRetry();
    }
    return newMutationBranch('created', { index: input.index, id: body._id });
  }
}

/** Bind Elasticsearch updateDocument to a named connection. */
export class UpdateDocumentOperation implements Mutation<UpdateDocumentInput, IndexedDocument> {
  /** Bind the project-scoped client. */ constructor(private readonly client: ElasticsearchClient) {}
  /** Return the manifest-generated definition. */ definition() {
    return UpdateDocumentDefinition;
  }
  /** Use the stable Dex call identity for this write. */ idempotencyKey(callId: string): string {
    return callId;
  }
  /** Execute updateDocument and classify the provider response. */
  async invoke(call: Call, input: UpdateDocumentInput): Promise<MutationAttempt<IndexedDocument>> {
    const fields = sourceBytes(input?.fields, this.client.maxDocumentBytes);
    if (!fields || !validIndex(input?.index) || !validDocumentID(input.documentId))
      return mutationIssue('updateDocument', invalid, emptyIndexed);
    const body = Buffer.concat([Buffer.from('{"doc":'), fields, Buffer.from('}')]);
    const response = await exchangePath(
      this.client,
      call,
      'POST',
      documentPath(input.index, input.documentId, '_update'),
      { body },
    );
    const issue = exchangeIssue(response);
    if (issue) return mutationIssue('updateDocument', issue, emptyIndexed);
    if (response.status === 404 && isDefiniteRefusal(response))
      return mutationIssue('updateDocument', { kind: 'NOT_FOUND', branch: 'notFound' }, emptyIndexed);
    if (response.status !== 200) return mutationIssue('updateDocument', writeIssue(response), emptyIndexed);
    const wire = parseJSON(response.body);
    if (
      !isRecord(wire) ||
      wire._index !== input.index ||
      wire._id !== input.documentId ||
      (wire.result !== 'updated' && wire.result !== 'noop')
    )
      return mutationIssue('updateDocument', { kind: 'PROTOCOL' }, emptyIndexed);
    return newMutationBranch('updated', { index: input.index, id: input.documentId });
  }
}

function createRetry(): MutationAttempt<IndexedDocument> {
  return newMutationRetry(failure('createDocument', 'AVAILABILITY'));
}
function createUncertain(): MutationAttempt<IndexedDocument> {
  return newMutationUncertain(emptyIndexed, failure('createDocument', 'AVAILABILITY'), {});
}
