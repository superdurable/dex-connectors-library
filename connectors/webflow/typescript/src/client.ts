// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { newQueryBranch, newQueryRetry, SecretString, type Call, type CredentialProvider, type Failure, type QueryAttempt } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import type { ListCollectionsInput, ListCollectionsOutput, GetCollectionInput, GetCollectionOutput, Config, Credentials, GetCollectionItemInput, GetCollectionItemOutput, ListCollectionItemsInput, ListCollectionItemsOutput } from './generated/models.js';
import { ListCollectionsDefinition, GetCollectionDefinition, ListLiveCollectionItemsDefinition, GetLiveCollectionItemDefinition, GetCollectionItemDefinition, ListCollectionItemsDefinition } from './generated/definitions.js';

const objectID = /^[0-9a-fA-F]{24}$/;
const emptyOutput = { data: null };
const defaultBaseURL = 'https://api.webflow.com/v2';

/** Injectable HTTP sender for provider tests. */
export type WebflowRequestSender = (request: ProviderRequest) => Promise<ProviderResponse>;
/** Dependencies for deterministic provider calls. */
export interface WebflowClientOptions { /** HTTP sender; defaults to the SDK transport. */ send?: WebflowRequestSender; }

/** Webflow CMS client with immutable settings and per-call credentials. */
export class WebflowClient {
  private readonly baseURL: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly credentials: CredentialProvider<Credentials>;
  private readonly send: WebflowRequestSender;

  /** Validate settings without contacting Webflow. */
  constructor(config: Config, credentials: CredentialProvider<Credentials>, options: WebflowClientOptions = {}) {
    if (!credentials) throw new TypeError('Webflow credential source is required');
    this.baseURL = validateBaseURL(config.baseUrl || defaultBaseURL).replace(/\/+$/, '');
    this.timeoutMs = config.timeoutMs || 15_000;
    this.maxResponseBytes = config.maxResponseBytes || 2_097_152;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs < 0) throw new TypeError('Webflow timeout is invalid');
    if (!Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes < 0) throw new TypeError('Webflow response limit is invalid');
    this.credentials = credentials;
    this.send = options.send ?? sendProviderRequest;
  }

  /** Bind the list query. */ listCollectionItems() { return new ListCollectionItemsOperation(this); }
  /** Bind the item query. */ getCollectionItem() { return new GetCollectionItemOperation(this); }

  /** Bind the listCollections query. */
  listCollections() { return new ListCollectionsOperation(this); }

  /** Bind the getCollection query. */
  getCollection() { return new GetCollectionOperation(this); }

  /** Bind the listLiveCollectionItems query. */
  listLiveCollectionItems() { return new ListLiveCollectionItemsOperation(this); }

  /** Bind the getLiveCollectionItem query. */
  getLiveCollectionItem() { return new GetLiveCollectionItemOperation(this); }

  /** Send one provider request and classify its response. */
  async request(call: Call, operation: string, path: string, hasNotFound: boolean): Promise<{ body: Uint8Array } | { attempt: QueryAttempt<{ data: unknown | null }> }> {
    let token: string;
    try {
      const resolved = await this.credentials.resolve(call, call.context.cancellationSignal);
      token = resolved.siteToken instanceof SecretString ? resolved.siteToken.reveal() : '';
    } catch { return { attempt: failed(operation, 'defect', 'AUTHENTICATION', 'connection credentials are unavailable') }; }
    if (!token || !isHeaderSafeCredential(token)) return { attempt: failed(operation, 'defect', 'AUTHENTICATION', 'connection credential is invalid') };
    try {
      const response = await this.send({ url: this.baseURL + path, method: 'GET',
        headers: { Accept: 'application/json', 'User-Agent': 'superdurable-webflow/0.1', Authorization: `Bearer ${token}` },
        timeoutMs: this.timeoutMs, maxResponseBytes: Math.max(this.maxResponseBytes, 65_536),
        addressPolicy: 'privateNetworkHTTP', signal: call.context.cancellationSignal });
      return classifyResponse(operation, response.status, response.body, response.headers['retry-after'], hasNotFound, this.maxResponseBytes);
    } catch (error) {
      if (error instanceof BodyTooLargeError) {
        if (error.status !== undefined && error.status !== 200) return classifyResponse(operation, error.status, new Uint8Array(), error.headers?.['retry-after'], hasNotFound, this.maxResponseBytes);
        return { attempt: failed(operation, 'invalidResponse', 'RESPONSE_TOO_LARGE', 'provider response exceeded the configured limit') };
      }
      return { attempt: newQueryRetry(failure(operation, 'AVAILABILITY', 'provider request failed')) };
    }
  }
}

/** List one staged CMS collection page. */
export class ListCollectionItemsOperation {
  protected readonly pathSuffix: string = '';
  protected readonly incomplete: string = 'provider returned an incomplete response';
  /** Bind the client. */ constructor(private readonly client: WebflowClient) {}
  /** Return the manifest operation. */ definition() { return ListCollectionItemsDefinition; }
  /** Validate input and invoke Webflow. */
  async invoke(call: Call, input: ListCollectionItemsInput): Promise<QueryAttempt<ListCollectionItemsOutput>> {
    const operation = this.definition().operation.operationId;
    if (!objectID.test(input.collectionId) || !Number.isSafeInteger(input.limit ?? 0) || (input.limit ?? 0) < 0 || (input.limit ?? 0) > 100 || !Number.isSafeInteger(input.offset ?? 0) || (input.offset ?? 0) < 0)
      return failed(operation, 'defect', 'VALIDATION', 'invalid collection ID, limit, or offset');
    const query = new URLSearchParams();
    if (input.limit) query.set('limit', String(input.limit));
    if (input.offset) query.set('offset', String(input.offset));
    const suffix = query.size ? `?${query.toString()}` : '';
    const result = await this.client.request(call, operation, `/collections/${input.collectionId}/items${this.pathSuffix}${suffix}`, false);
    if ('attempt' in result) return result.attempt;
    return decodeResponse(operation, 'listed', 'items', result.body, this.incomplete);
  }
}

/** Read published Webflow CMS item list data. */
export class ListLiveCollectionItemsOperation extends ListCollectionItemsOperation {
  protected override readonly pathSuffix = '/live';
  protected override readonly incomplete = 'provider returned an incomplete item list';
  /** Return the live-content manifest operation. */
  override definition() { return ListLiveCollectionItemsDefinition; }
}

/** Read one staged CMS collection item. */
export class GetCollectionItemOperation {
  protected readonly pathSuffix: string = '';
  protected readonly incomplete: string = 'provider returned an incomplete response';
  /** Bind the client. */ constructor(private readonly client: WebflowClient) {}
  /** Return the manifest operation. */ definition() { return GetCollectionItemDefinition; }
  /** Validate input and invoke Webflow. */
  async invoke(call: Call, input: GetCollectionItemInput): Promise<QueryAttempt<GetCollectionItemOutput>> {
    const operation = this.definition().operation.operationId;
    if (!objectID.test(input.collectionId) || !objectID.test(input.itemId)) return failed(operation, 'defect', 'VALIDATION', 'collection and item IDs must be 24 hexadecimal characters');
    const result = await this.client.request(call, operation, `/collections/${input.collectionId}/items/${input.itemId}${this.pathSuffix}`, true);
    if ('attempt' in result) return result.attempt;
    return decodeResponse(operation, 'found', 'id', result.body, this.incomplete);
  }
}

/** Read published Webflow CMS item data. */
export class GetLiveCollectionItemOperation extends GetCollectionItemOperation {
  protected override readonly pathSuffix = '/live';
  protected override readonly incomplete = 'provider returned an incomplete item';
  /** Return the live-content manifest operation. */
  override definition() { return GetLiveCollectionItemDefinition; }
}

/** Read a site collection list. */
export class ListCollectionsOperation {
  /** Bind the Webflow client. */
  constructor(private readonly client: WebflowClient) {}
  /** Return the manifest operation. */
  definition() { return ListCollectionsDefinition; }
  /** Validate the identifier and perform the read. */
  async invoke(call: Call, input: ListCollectionsInput): Promise<QueryAttempt<ListCollectionsOutput>> {
    const operation = 'listCollections';
    if (!objectID.test(input.siteId)) return failed(operation, 'defect', 'VALIDATION', 'site ID must be 24 hexadecimal characters');
    const result = await this.client.request(call, operation, `/sites/${input.siteId}/collections`, true);
    if ('attempt' in result) return result.attempt;
    return decodeResponse(operation, 'listed', 'collections', result.body, 'provider returned an incomplete collection list');
  }
}

/** Read one CMS collection schema. */
export class GetCollectionOperation {
  /** Bind the Webflow client. */
  constructor(private readonly client: WebflowClient) {}
  /** Return the manifest operation. */
  definition() { return GetCollectionDefinition; }
  /** Validate the identifier and perform the read. */
  async invoke(call: Call, input: GetCollectionInput): Promise<QueryAttempt<GetCollectionOutput>> {
    const operation = 'getCollection';
    if (!objectID.test(input.collectionId)) return failed(operation, 'defect', 'VALIDATION', 'collection ID must be 24 hexadecimal characters');
    const result = await this.client.request(call, operation, `/collections/${input.collectionId}`, true);
    if ('attempt' in result) return result.attempt;
    return decodeResponse(operation, 'found', 'id', result.body, 'provider returned an incomplete collection');
  }
}

function classifyResponse(operation: string, status: number, body: Uint8Array, retryAfter: string | string[] | undefined, hasNotFound: boolean, maxResponseBytes: number): { body: Uint8Array } | { attempt: QueryAttempt<{ data: unknown | null }> } {
  if (status === 429 || status === 408 || status === 409 || status >= 500) return { attempt: newQueryRetry(failure(operation, status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY', 'provider is temporarily unavailable'), parseRetryAfter(Array.isArray(retryAfter) ? retryAfter[0] ?? '' : retryAfter ?? '')) };
  if (status === 404 && hasNotFound) return { attempt: failed(operation, 'notFound', 'NOT_FOUND', 'resource was not found') };
  if (status !== 200) return { attempt: failed(operation, 'providerRejected', status === 401 ? 'AUTHENTICATION' : status === 403 ? 'AUTHORIZATION' : status === 400 || status === 422 ? 'VALIDATION' : 'PROVIDER_REJECTION', `provider rejected the request with HTTP ${status}`) };
  if (body.length > maxResponseBytes) return { attempt: failed(operation, 'invalidResponse', 'RESPONSE_TOO_LARGE', 'provider response exceeded the configured limit') };
  return { body };
}
function decodeResponse(operation: string, branch: string, shape: 'items' | 'id' | 'collections', body: Uint8Array, incomplete: string): QueryAttempt<{ data: unknown | null }> {
  let decoded: unknown;
  try { decoded = parseProviderJSON(Buffer.from(body).toString('utf8')); }
  catch { return failed(operation, 'invalidResponse', 'PROTOCOL', 'provider returned malformed JSON'); }
  const value = decoded && typeof decoded === 'object' ? (decoded as Record<string, unknown>)[shape] : undefined;
  if (value == null || (shape === 'items' && !Array.isArray(value)) || (shape === 'id' && (typeof value !== 'string' || !value)))
    return failed(operation, 'invalidResponse', 'PROTOCOL', incomplete);
  return newQueryBranch(branch, { data: decoded }, {});
}
function parseProviderJSON(value: string): unknown {
  const rawJSON = (JSON as typeof JSON & { rawJSON(text: string): unknown }).rawJSON;
  return JSON.parse(value, (_key, parsedValue: unknown, context?: { source?: string }) =>
    typeof parsedValue === 'number' && context?.source ? rawJSON(context.source) : parsedValue) as unknown;
}
function failure(operation: string, kind: Failure['kind'], message: string): Failure { return { kind, provider: 'webflow', operation, message }; }
function failed(operation: string, branch: string, kind: Failure['kind'], message: string): QueryAttempt<{ data: unknown | null }> { return newQueryBranch(branch, emptyOutput, {}, failure(operation, kind, message)); }
