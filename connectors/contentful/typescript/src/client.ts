// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { SecretString, newQueryBranch, newQueryRetry, type Call, type CredentialProvider, type Failure, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, MaxErrorBodyBytes, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { GetAssetDefinition, ListAssetsDefinition, GetContentTypeDefinition, ListContentTypesDefinition, GetSpaceDefinition, ListLocalesDefinition, GetEntryDefinition, ListEntriesDefinition } from './generated/definitions.js';
import { decodeSignedInteger, parseJSONNumberTokens } from './generated/models.js';
import type { ContentfulPageInput, ContentfulReadOutput, GetAssetInput, GetContentTypeInput, GetSpaceInput, Config, Credentials, GetEntryInput, GetEntryOutput, ListEntriesInput, ListEntriesOutput } from './generated/models.js';

const invalidIdentifierCharacter = /[^A-Za-z0-9_-]/;
const emptyOutput = { data: null };

/** Injectable request sender for deterministic provider tests. */
export type ContentfulRequestSender = (request: ProviderRequest) => Promise<ProviderResponse>;

/** Optional constructor dependencies; production uses the Connector SDK transport. */
export interface ContentfulClientOptions {
  /** Provider HTTP sender. */ send?: ContentfulRequestSender;
}

interface ProviderOutcome {
  body?: Uint8Array;
  branch?: string;
  failure?: Failure;
  retry?: boolean;
  retryAfterMs?: number;
}

/** Authenticated Contentful client with call-time credential resolution. */
export class ContentfulClient {
  private readonly baseUrl: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly sendRequest: ContentfulRequestSender;

  /** Validate configuration without contacting the provider. */
  constructor(config: Config, private readonly credentials: CredentialProvider<Credentials>, options: ContentfulClientOptions = {}) {
    if (!credentials) throw new TypeError('contentful credential source is required');
    this.baseUrl = validateBaseURL(config.baseUrl || 'https://cdn.contentful.com');
    this.timeoutMs = config.timeoutMs || 15_000;
    this.maxResponseBytes = config.maxResponseBytes || 2_097_152;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs < 0) throw new TypeError('contentful timeout is invalid');
    if (!Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes < 0) throw new TypeError('contentful maxResponseBytes is invalid');
    this.sendRequest = options.send ?? sendProviderRequest;
  }

  /** Bind the getEntry Query. */ getEntry(): GetEntryOperation { return new GetEntryOperation(this); }
  /** Bind the listEntries Query. */ listEntries(): ListEntriesOperation { return new ListEntriesOperation(this); }

  /** Read a published asset. */ getAsset(): GetAssetOperation { return new GetAssetOperation(this); }
  /** List one page of published assets. */ listAssets(): ListAssetsOperation { return new ListAssetsOperation(this); }
  /** Read a published content type. */ getContentType(): GetContentTypeOperation { return new GetContentTypeOperation(this); }
  /** List one page of content types. */ listContentTypes(): ListContentTypesOperation { return new ListContentTypesOperation(this); }
  /** Read the space metadata. */ getSpace(): GetSpaceOperation { return new GetSpaceOperation(this); }
  /** List one page of environment locales. */ listLocales(): ListLocalesOperation { return new ListLocalesOperation(this); }

  /** Send one bounded request and classify its provider outcome. */
  async exchange(call: Call, operation: string, path: string, hasNotFound: boolean): Promise<ProviderOutcome> {
    let token: string;
    try {
      const resolved = await this.credentials.resolve(call, call.context.cancellationSignal);
      token = resolved.deliveryToken instanceof SecretString ? resolved.deliveryToken.reveal() : '';
    } catch { return { branch: 'defect', failure: failure(operation, 'AUTHENTICATION', 'connection credentials are unavailable') }; }
    if (!token || !isHeaderSafeCredential(token)) return { branch: 'defect', failure: failure(operation, 'AUTHENTICATION', 'connection credential is invalid') };
    const request: ProviderRequest = {
      url: `${this.baseUrl}${path}`, method: 'GET',
      headers: { Accept: 'application/json', 'User-Agent': 'superdurable-contentful/0.1', Authorization: `Bearer ${token}` },
      maxResponseBytes: Math.max(this.maxResponseBytes, MaxErrorBodyBytes), timeoutMs: this.timeoutMs,
      addressPolicy: this.baseUrl === 'https://cdn.contentful.com' ? 'publicHTTPS' : 'privateNetworkHTTP',
      signal: call.context.cancellationSignal,
    };
    let response: ProviderResponse;
    try { response = await this.sendRequest(request); }
    catch (error) {
      if (error instanceof BodyTooLargeError && error.status !== undefined) {
        response = { status: error.status, headers: error.headers ?? {}, body: new Uint8Array() };
        if (response.status === 200) return { branch: 'invalidResponse', failure: failure(operation, 'RESPONSE_TOO_LARGE', 'provider response exceeded the configured limit') };
      } else return { retry: true, failure: failure(operation, 'AVAILABILITY', 'provider request failed') };
    }
    const status = response.status;
    if (status === 429 || status === 408 || status === 409 || status >= 500) {
      const retryAfter = response.headers['retry-after'];
      return { retry: true, retryAfterMs: parseRetryAfter(Array.isArray(retryAfter) ? retryAfter[0] ?? '' : retryAfter ?? ''),
        failure: failure(operation, status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY', 'provider is temporarily unavailable') };
    }
    if (status === 404 && hasNotFound) return { branch: 'notFound', failure: failure(operation, 'NOT_FOUND', 'resource was not found') };
    if (status !== 200) {
      const kind = status === 401 ? 'AUTHENTICATION' : status === 403 ? 'AUTHORIZATION' : status === 400 || status === 422 ? 'VALIDATION' : 'PROVIDER_REJECTION';
      return { branch: 'providerRejected', failure: failure(operation, kind, `provider rejected the request with HTTP ${status}`) };
    }
    if (response.body.length > this.maxResponseBytes) return { branch: 'invalidResponse', failure: failure(operation, 'RESPONSE_TOO_LARGE', 'provider response exceeded the configured limit') };
    try { JSON.parse(Buffer.from(response.body).toString('utf8')); }
    catch { return { branch: 'invalidResponse', failure: failure(operation, 'PROTOCOL', 'provider returned malformed JSON') }; }
    if (containsDeliveryToken(response.body, token)) return { branch: 'defect', failure: failure(operation, 'AUTHENTICATION', 'provider returned the connection credential') };
    return { body: response.body };
  }
}

function failure(operation: string, kind: Failure['kind'], message: string): Failure { return { provider: 'contentful', operation, kind, message }; }
function terminal(operation: string, branch: string, kind: Failure['kind'], message: string): QueryAttempt<{ data: null }> {
  return newQueryBranch(branch, emptyOutput, {}, failure(operation, kind, message));
}
function isObject(value: unknown): value is Record<string, unknown> { return typeof value === 'object' && value !== null && !Array.isArray(value) && !(JSON as typeof JSON & { isRawJSON(value: unknown): boolean }).isRawJSON(value); }
function isIdentifier(value: unknown): value is string { return typeof value === 'string' && value.length > 0 && !invalidIdentifierCharacter.test(value); }

function pagination(input: ContentfulPageInput): string | undefined {
  try {
    const limit = decodeSignedInteger(input.limit ?? 0);
    const skip = decodeSignedInteger(input.skip ?? 0);
    if (typeof limit !== 'number' || limit < 0 || limit > 1000) return undefined;
    const offset = typeof skip === 'number' ? String(skip) : skip.rawJSON;
    if (offset.startsWith('-')) return undefined;
    const query = new URLSearchParams();
    if (limit) query.set('limit', String(limit));
    if (offset !== '0') query.set('skip', offset);
    return query.size ? `?${query}` : '';
  } catch {
    return undefined;
  }
}

async function readDeliveryResource(client: ContentfulClient, call: Call, operation: string, path: string, collection: boolean): Promise<QueryAttempt<ContentfulReadOutput>> {
  const result = await client.exchange(call, operation, path, !collection);
  if (result.retry) return newQueryRetry(result.failure!, result.retryAfterMs);
  if (result.failure) return newQueryBranch(result.branch!, emptyOutput, {}, result.failure);
  const data = parseJSONNumberTokens(Buffer.from(result.body!).toString('utf8'));
  if (!isObject(data) || !(collection ? Array.isArray(data.items) : isObject(data.sys))) {
    return terminal(operation, 'invalidResponse', 'PROTOCOL', 'provider returned an incomplete response');
  }
  return newQueryBranch(collection ? 'listed' : 'found', { data });
}

/** Read a published entry. */
export class GetEntryOperation implements Query<GetEntryInput, GetEntryOutput> {
  /** Bind an authenticated provider client. */
  constructor(private readonly client: ContentfulClient) {}
  /** Return the manifest operation definition. */
  definition(): QueryDefinition { return GetEntryDefinition; }
  /** Validate the selection and read the provider resource. */
  async invoke(call: Call, input: GetEntryInput): Promise<QueryAttempt<GetEntryOutput>> {
    if (!input || !isIdentifier(input.spaceId) || !isIdentifier(input.environmentId) || !isIdentifier(input.entryId)) return terminal('getEntry', 'defect', 'VALIDATION', 'invalid delivery resource selection');
    return readDeliveryResource(this.client, call, 'getEntry', `/spaces/${input.spaceId}/environments/${input.environmentId}/entries/${input.entryId}`, false);
  }
}

/** List one page of published entries. */
export class ListEntriesOperation implements Query<ListEntriesInput, ListEntriesOutput> {
  /** Bind an authenticated provider client. */
  constructor(private readonly client: ContentfulClient) {}
  /** Return the manifest operation definition. */
  definition(): QueryDefinition { return ListEntriesDefinition; }
  /** Validate the selection and read the provider resource. */
  async invoke(call: Call, input: ListEntriesInput): Promise<QueryAttempt<ListEntriesOutput>> {
    if (!input || !isIdentifier(input.spaceId) || !isIdentifier(input.environmentId)) return terminal('listEntries', 'defect', 'VALIDATION', 'invalid delivery resource selection');
    const suffix = pagination(input);
    if (suffix === undefined) return terminal('listEntries', 'defect', 'VALIDATION', 'invalid delivery pagination');
    return readDeliveryResource(this.client, call, 'listEntries', `/spaces/${input.spaceId}/environments/${input.environmentId}/entries${suffix}`, true);
  }
}

/** Read a published asset. */
export class GetAssetOperation implements Query<GetAssetInput, ContentfulReadOutput> {
  /** Bind an authenticated provider client. */
  constructor(private readonly client: ContentfulClient) {}
  /** Return the manifest operation definition. */
  definition(): QueryDefinition { return GetAssetDefinition; }
  /** Validate the selection and read the provider resource. */
  async invoke(call: Call, input: GetAssetInput): Promise<QueryAttempt<ContentfulReadOutput>> {
    if (!input || !isIdentifier(input.spaceId) || !isIdentifier(input.environmentId) || !isIdentifier(input.assetId)) return terminal('getAsset', 'defect', 'VALIDATION', 'invalid delivery resource selection');
    return readDeliveryResource(this.client, call, 'getAsset', `/spaces/${input.spaceId}/environments/${input.environmentId}/assets/${input.assetId}`, false);
  }
}

/** List one page of published assets. */
export class ListAssetsOperation implements Query<ContentfulPageInput, ContentfulReadOutput> {
  /** Bind an authenticated provider client. */
  constructor(private readonly client: ContentfulClient) {}
  /** Return the manifest operation definition. */
  definition(): QueryDefinition { return ListAssetsDefinition; }
  /** Validate the selection and read the provider resource. */
  async invoke(call: Call, input: ContentfulPageInput): Promise<QueryAttempt<ContentfulReadOutput>> {
    if (!input || !isIdentifier(input.spaceId) || !isIdentifier(input.environmentId)) return terminal('listAssets', 'defect', 'VALIDATION', 'invalid delivery resource selection');
    const suffix = pagination(input);
    if (suffix === undefined) return terminal('listAssets', 'defect', 'VALIDATION', 'invalid delivery pagination');
    return readDeliveryResource(this.client, call, 'listAssets', `/spaces/${input.spaceId}/environments/${input.environmentId}/assets${suffix}`, true);
  }
}

/** Read a published content type. */
export class GetContentTypeOperation implements Query<GetContentTypeInput, ContentfulReadOutput> {
  /** Bind an authenticated provider client. */
  constructor(private readonly client: ContentfulClient) {}
  /** Return the manifest operation definition. */
  definition(): QueryDefinition { return GetContentTypeDefinition; }
  /** Validate the selection and read the provider resource. */
  async invoke(call: Call, input: GetContentTypeInput): Promise<QueryAttempt<ContentfulReadOutput>> {
    if (!input || !isIdentifier(input.spaceId) || !isIdentifier(input.environmentId) || !isIdentifier(input.contentTypeId)) return terminal('getContentType', 'defect', 'VALIDATION', 'invalid delivery resource selection');
    return readDeliveryResource(this.client, call, 'getContentType', `/spaces/${input.spaceId}/environments/${input.environmentId}/content_types/${input.contentTypeId}`, false);
  }
}

/** List one page of content types. */
export class ListContentTypesOperation implements Query<ContentfulPageInput, ContentfulReadOutput> {
  /** Bind an authenticated provider client. */
  constructor(private readonly client: ContentfulClient) {}
  /** Return the manifest operation definition. */
  definition(): QueryDefinition { return ListContentTypesDefinition; }
  /** Validate the selection and read the provider resource. */
  async invoke(call: Call, input: ContentfulPageInput): Promise<QueryAttempt<ContentfulReadOutput>> {
    if (!input || !isIdentifier(input.spaceId) || !isIdentifier(input.environmentId)) return terminal('listContentTypes', 'defect', 'VALIDATION', 'invalid delivery resource selection');
    const suffix = pagination(input);
    if (suffix === undefined) return terminal('listContentTypes', 'defect', 'VALIDATION', 'invalid delivery pagination');
    return readDeliveryResource(this.client, call, 'listContentTypes', `/spaces/${input.spaceId}/environments/${input.environmentId}/content_types${suffix}`, true);
  }
}

/** Read the space metadata. */
export class GetSpaceOperation implements Query<GetSpaceInput, ContentfulReadOutput> {
  /** Bind an authenticated provider client. */
  constructor(private readonly client: ContentfulClient) {}
  /** Return the manifest operation definition. */
  definition(): QueryDefinition { return GetSpaceDefinition; }
  /** Validate the selection and read the provider resource. */
  async invoke(call: Call, input: GetSpaceInput): Promise<QueryAttempt<ContentfulReadOutput>> {
    if (!input || !isIdentifier(input.spaceId)) return terminal('getSpace', 'defect', 'VALIDATION', 'invalid delivery resource selection');
    return readDeliveryResource(this.client, call, 'getSpace', `/spaces/${input.spaceId}`, false);
  }
}

/** List one page of environment locales. */
export class ListLocalesOperation implements Query<ContentfulPageInput, ContentfulReadOutput> {
  /** Bind an authenticated provider client. */
  constructor(private readonly client: ContentfulClient) {}
  /** Return the manifest operation definition. */
  definition(): QueryDefinition { return ListLocalesDefinition; }
  /** Validate the selection and read the provider resource. */
  async invoke(call: Call, input: ContentfulPageInput): Promise<QueryAttempt<ContentfulReadOutput>> {
    if (!input || !isIdentifier(input.spaceId) || !isIdentifier(input.environmentId)) return terminal('listLocales', 'defect', 'VALIDATION', 'invalid delivery resource selection');
    const suffix = pagination(input);
    if (suffix === undefined) return terminal('listLocales', 'defect', 'VALIDATION', 'invalid delivery pagination');
    return readDeliveryResource(this.client, call, 'listLocales', `/spaces/${input.spaceId}/environments/${input.environmentId}/locales${suffix}`, true);
  }
}

function containsDeliveryToken(body: Uint8Array, token: string): boolean {
  const bytes = Buffer.from(body);
  if (bytes.includes(token)) return true;
  if (!bytes.includes(0x5c)) return false;
  let document: unknown;
  try { document = JSON.parse(bytes.toString('utf8')); }
  catch { return false; }
  const pending: unknown[] = [document];
  while (pending.length) {
    const value = pending.pop();
    if (typeof value === 'string' && value.includes(token)) return true;
    if (value !== null && typeof value === 'object') {
      for (const [name, field] of Object.entries(value)) {
        if (name.includes(token)) return true;
        pending.push(field);
      }
    }
  }
  return false;
}
