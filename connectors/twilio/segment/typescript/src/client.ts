// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { SecretString, definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, type Mutation, type MutationAttempt, newQueryBranch, newQueryRetry, type Call, type CredentialProvider, type Failure, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, encodeQueryValues, isHeaderSafeCredential, ProviderStalledError, ProviderTransportError, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { CheckpointError, InsufficientTimeError, newFence } from '@superdurable/connectors-sdk/singledispatch';
import { CreateSourceDefinition, DeleteSourceDefinition, GetSourceDefinition, ListSourcesDefinition, UpdateSourceDefinition } from './generated/definitions.js';
import type { Config, Credentials, SourceProfile, GetSourceInput, CreateSourceInput, DeleteSourceInput, DeletedSource, ListSourcesInput, SourcePage, UpdateSourceInput } from './generated/models.js';

const defaultBaseURL = 'https://api.segmentapis.com';
const emptySource = (): SourceProfile => ({ id: '', slug: '', name: '' });

/** Injectable provider sender for tests and local applications. */
export interface SegmentClientOptions {
  /** Provider sender; omitted uses the SDK transport. */ send?: (request: ProviderRequest) => Promise<ProviderResponse>;
}

interface Exchange {
  status: number;
  body: Uint8Array;
  retryAfterMs: number;
  error?: 'credential' | 'request' | 'tooLarge' | 'interrupted';
}

/** Authenticated Segment REST API client for source metadata. */
export class SegmentClient {
  private readonly baseURL: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly send: (request: ProviderRequest) => Promise<ProviderResponse>;

  /** Validate provider configuration without contacting Segment. */
  constructor(config: Config, private readonly credentials: CredentialProvider<Credentials>, options: SegmentClientOptions = {}) {
    if (!config || !credentials) throw new TypeError('Segment configuration and credentials are required');
    this.baseURL = validateBaseURL(config.baseUrl || defaultBaseURL);
    this.timeoutMs = config.timeoutMs || 15_000;
    this.maxResponseBytes = config.maxResponseBytes || 1_048_576;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0 ||
      !Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0)
      throw new TypeError('Segment request limits must be positive integers');
    this.send = options.send ?? sendProviderRequest;
  }

  /** Bind the getSource Query. */ getSource(): GetSourceOperation { return new GetSourceOperation(this); }

  /** Bind the source listing Query. */
  listSources(): ListSourcesOperation { return new ListSourcesOperation(this); }
  /** Bind the fenced create Mutation. */
  createSource(): CreateSourceOperation { return new CreateSourceOperation(this); }
  /** Bind the field replacement Mutation. */
  updateSource(): UpdateSourceOperation { return new UpdateSourceOperation(this); }
  /** Bind the deletion Mutation. */
  deleteSource(): DeleteSourceOperation { return new DeleteSourceOperation(this); }

  /** Send one bounded source lookup by ID. */
  async get(call: Call, sourceID: string): Promise<Exchange> {
    return this.request(call, 'GET', `/sources/${encodeURIComponent(sourceID)}`);
  }

  /** Resolve a header-safe token for this attempt. */
  async resolveAPIKey(call: Call, signal: AbortSignal = call.context.cancellationSignal): Promise<string> {
    try {
      const credentials = await this.credentials.resolve(call, signal);
      const apiKey = credentials.apiKey instanceof SecretString ? credentials.apiKey.reveal() : '';
      return isHeaderSafeCredential(apiKey) ? apiKey : '';
    } catch { return ''; }
  }

  /** Send a bounded API request under the supplied cancellation signal. */
  async request(call: Call, method: string, path: string, body?: Uint8Array,
    signal: AbortSignal = call.context.cancellationSignal, suppliedKey?: string): Promise<Exchange> {
    const apiKey = suppliedKey ?? await this.resolveAPIKey(call, signal);
    if (!apiKey) return emptyExchange('credential');
    const request: ProviderRequest = {
      url: `${this.baseURL}${path}`, method,
      headers: { Accept: 'application/json', Authorization: `Bearer ${apiKey}`, ...(body === undefined ? {} : { 'Content-Type': 'application/json' }) },
      maxResponseBytes: this.maxResponseBytes, timeoutMs: this.timeoutMs,
      addressPolicy: this.baseURL.startsWith('https://') ? 'publicHTTPS' : 'privateNetworkHTTP',
      signal, ...(body === undefined ? {} : { body }),
    };
    let response: ProviderResponse;
    let isTooLarge = false;
    try { response = await this.send(request); }
    catch (error) {
      if (error instanceof BodyTooLargeError && error.status !== undefined) {
        response = { status: error.status, headers: error.headers ?? {}, body: new Uint8Array() };
        isTooLarge = true;
      } else if ((error instanceof ProviderTransportError || error instanceof ProviderStalledError) && error.status !== undefined) {
        return { status: error.status, body: new Uint8Array(), retryAfterMs: parseRetryAfter(header(error.headers ?? {}, 'retry-after')), error: 'interrupted' };
      } else return emptyExchange('request');
    }
    const retryAfterMs = parseRetryAfter(header(response.headers, 'retry-after'));
    if (isTooLarge || response.body.length > this.maxResponseBytes)
      return { status: response.status, body: new Uint8Array(), retryAfterMs, error: 'tooLarge' };
    return { status: response.status, body: response.body, retryAfterMs };
  }
}

/** Read one Source's ID, slug, and display name. */
export class GetSourceOperation implements Query<GetSourceInput, SourceProfile> {
  /** Bind the provider client. */ constructor(private readonly client: SegmentClient) {}
  /** Return the generated Query contract. */ definition(): QueryDefinition { return GetSourceDefinition; }
  /** Classify provider outcomes consistently with the Go implementation. */
  async invoke(call: Call, input: GetSourceInput): Promise<QueryAttempt<SourceProfile>> {
    if (!isValidSourceID(input?.sourceId))
      return terminal('defect', 'VALIDATION', 'sourceId must contain 1–255 URL-safe characters');
    const exchange = await this.client.get(call, input.sourceId);
    if (exchange.error === 'credential') return terminal('defect', 'AUTHENTICATION', 'Segment credentials are unavailable or invalid');
    if (exchange.error === 'request') return retry('TRANSPORT', 'Segment request failed');
    if (exchange.status === 429) return retry('RATE_LIMIT', 'Segment rate limited the request', exchange.retryAfterMs);
    if (exchange.status === 408 || exchange.status >= 500) return retry('AVAILABILITY', 'Segment is temporarily unavailable', exchange.retryAfterMs);
    if (exchange.status === 404) return terminal('notFound', 'NOT_FOUND', 'Segment did not expose the source');
    if (exchange.status !== 200) return terminal('providerRejected', 'PROVIDER_REJECTION', `Segment rejected HTTP ${exchange.status}`);
    if (exchange.error === 'tooLarge') return terminal('invalidResponse', 'RESPONSE_TOO_LARGE', 'Segment response exceeded the configured limit');
    if (exchange.error) return retry('TRANSPORT', 'Segment response was interrupted');
    const sourceProfile = decodeSource(exchange.body, input.sourceId);
    if (!sourceProfile) return terminal('invalidResponse', 'PROTOCOL', 'Segment returned invalid source JSON');
    return newQueryBranch('found', sourceProfile);
  }
}

function isValidSourceID(value: unknown): value is string {
  return typeof value === 'string' && value.length > 0 && value.length <= 255 && /^[A-Za-z0-9_-]+$/.test(value);
}
function emptyExchange(error: NonNullable<Exchange['error']>): Exchange { return { status: 0, body: new Uint8Array(), retryAfterMs: 0, error }; }
function failure(kind: Failure['kind'], message: string): Failure { return { provider: 'segment', operation: 'getSource', kind, message }; }
function terminal(branch: string, kind: Failure['kind'], message: string): QueryAttempt<SourceProfile> { return newQueryBranch(branch, emptySource(), {}, failure(kind, message)); }
function retry(kind: Failure['kind'], message: string, delay = 0): QueryAttempt<SourceProfile> { return newQueryRetry(failure(kind, message), delay); }
function header(headers: ProviderResponse['headers'], name: string): string {
  const entry = Object.entries(headers).find(([key]) => key.toLowerCase() === name.toLowerCase())?.[1];
  return Array.isArray(entry) ? entry[0] ?? '' : entry ?? '';
}
function isObject(value: unknown): value is Record<string, unknown> { return typeof value === 'object' && value !== null && !Array.isArray(value); }
function decodeSource(body: Uint8Array, sourceID: string): SourceProfile | undefined {
  const source = sourceProfile(responseData(body)?.source);
  return source?.id === sourceID ? source : undefined;
}

/** Read one page of public Source identities. */
export class ListSourcesOperation implements Query<ListSourcesInput, SourcePage> {
  /** Bind the provider client. */
  constructor(private readonly client: SegmentClient) {}
  /** Return the manifest Query contract. */
  definition() { return ListSourcesDefinition; }
  /** List a bounded page while preserving the opaque provider cursor. */
  async invoke(call: Call, input: ListSourcesInput): Promise<QueryAttempt<SourcePage>> {
    const operation = 'listSources';
    const empty: SourcePage = { sources: [], currentCursor: '', totalEntries: 0 };
    const count = input.count ?? 0;
    const cursor = input.cursor ?? '';
    if (!Number.isSafeInteger(count) || count < 0 || count > 1000 || Buffer.byteLength(cursor) > 512 || /[\r\n]/.test(cursor)) {
      return newQueryBranch('defect', empty, {}, managementFailure(operation, 'VALIDATION', 'source pagination is invalid'));
    }
    const params = encodeQueryValues({
      'pagination.count': count ? [String(count)] : [],
      'pagination.cursor': cursor ? [cursor] : [],
    });
    const exchange = await this.client.request(call, 'GET', '/sources' + (params ? '?' + params : ''));
    const retry = retryReason(operation, exchange);
    if (retry) return newQueryRetry(retry, exchange.retryAfterMs);
    if (exchange.error === 'credential') return newQueryBranch('defect', empty, {}, credentialFailure(operation));
    if (exchange.status !== 200) return newQueryBranch('providerRejected', empty, {}, managementFailure(operation, 'PROVIDER_REJECTION', 'Segment rejected the source list'));
    if (exchange.error === 'tooLarge') return newQueryBranch('invalidResponse', empty, {}, managementFailure(operation, 'RESPONSE_TOO_LARGE', 'Segment source list exceeded the limit'));
    if (exchange.error) return newQueryRetry(managementFailure(operation, 'TRANSPORT', 'Segment response was interrupted'));
    const page = sourcePage(exchange.body);
    if (!page) return newQueryBranch('invalidResponse', empty, {}, managementFailure(operation, 'PROTOCOL', 'Segment returned invalid source list JSON'));
    return newQueryBranch('listed', page);
  }
}

/** Create a Source with a durable cap on possible sends. */
export class CreateSourceOperation implements Mutation<CreateSourceInput, SourceProfile> {
  /** Bind the provider client. */
  constructor(private readonly client: SegmentClient) {}
  /** Return the manifest Mutation contract. */
  definition() { return CreateSourceDefinition; }
  /** Use the stable Dex call ID for checkpoint correlation. */
  idempotencyKey(callId: string): string { return callId; }
  /** Claim a create attempt and confirm the returned public Source. */
  async invoke(call: Call, input: CreateSourceInput): Promise<MutationAttempt<SourceProfile>> {
    const operation = 'createSource';
    const empty = emptySource();
    if (!isValidSourceID(input.slug) || !isValidSourceID(input.metadataId) || typeof input.enabled !== 'boolean') {
      return mutationFailure(operation, 'defect', empty, 'VALIDATION', 'source slug or metadata ID is invalid');
    }
    const maxSends = call.maxSendsOverride ?? definitionMaxSends(CreateSourceDefinition);
    let fence: ReturnType<typeof newFence>;
    try { fence = newFence(call, CreateSourceDefinition.stepDefaults?.executeMethodTimeoutMs ?? 0, { maxSends }); }
    catch { return mutationFailure(operation, 'defect', empty, 'LOCAL_DEFECT', 'source dispatch fence is unavailable'); }

    const decision = fence.decide();
    if (decision.kind === 'failClosed') return createRetry('AVAILABILITY', 'create checkpoint unavailable');
    if (decision.kind === 'readBackRequired') return unknownCreate(false, 'TRANSPORT', 'an earlier source creation may have succeeded');
    const priorSends = decision.priorSendUpperBound ?? 0;
    const canResend = priorSends + 1 < maxSends;
    const apiKey = await this.client.resolveAPIKey(call);
    if (!apiKey) {
      if (priorSends) return createRetry('AUTHENTICATION', 'earlier creation cannot be confirmed without credentials');
      try { await fence.recordNotSent(); }
      catch { return createRetry('AVAILABILITY', 'source no-send checkpoint failed'); }
      return newMutationBranch('defect', empty, {}, credentialFailure(operation));
    }
    const body = Buffer.from(JSON.stringify({ slug: input.slug, metadataId: input.metadataId, enabled: input.enabled }));
    let exchange: Exchange;
    try {
      exchange = await fence.dispatch(signal => this.client.request(call, 'POST', '/sources', body, signal, apiKey));
    } catch (error) {
      if (error instanceof CheckpointError || error instanceof InsufficientTimeError ||
        error instanceof AggregateError && error.errors.some(cause => cause instanceof InsufficientTimeError)) {
        return createRetry('AVAILABILITY', 'source dispatch checkpoint is unavailable');
      }
      return unknownCreate(canResend, 'TRANSPORT', 'Segment source creation outcome is unknown');
    }
    if (exchange.status === 429 || exchange.status === 503) {
      try { await fence.recordCanResend(); }
      catch { return createRetry('AVAILABILITY', 'source resend checkpoint is unavailable'); }
      const kind = exchange.status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY';
      return createRetry(kind, 'Segment temporarily rejected source creation', exchange.retryAfterMs);
    }
    if (exchange.error || exchange.status === 408 || exchange.status >= 500) {
      return unknownCreate(canResend, 'TRANSPORT', 'Segment source creation outcome is unknown');
    }
    if (exchange.status !== 200 && exchange.status !== 201) {
      if (priorSends === 0 && isDefiniteRefusal(exchange)) {
        try { await fence.recordCanResend(); }
        catch { return createRetry('AVAILABILITY', 'source refusal checkpoint is unavailable'); }
        return mutationFailure(operation, 'providerRejected', empty, 'PROVIDER_REJECTION', 'Segment rejected source creation');
      }
      return unknownCreate(canResend, 'AVAILABILITY', 'Segment source creation outcome is unknown', exchange.retryAfterMs);
    }
    const profile = sourceProfile(responseData(exchange.body)?.source);
    if (!profile || profile.slug !== input.slug) return unknownCreate(canResend, 'PROTOCOL', 'Segment returned invalid created source JSON');
    try { await fence.recordProviderId(profile.id); }
    catch { return createRetry('AVAILABILITY', 'source result checkpoint is unavailable'); }
    return newMutationBranch('created', profile, { providerObjectId: profile.id });
  }
}

/** Replace supplied public Source fields. */
export class UpdateSourceOperation implements Mutation<UpdateSourceInput, SourceProfile> {
  /** Bind the provider client. */
  constructor(private readonly client: SegmentClient) {}
  /** Return the manifest Mutation contract. */
  definition() { return UpdateSourceDefinition; }
  /** Use the stable Dex call ID for the repeat-safe patch. */
  idempotencyKey(callId: string): string { return callId; }
  /** Preserve explicit empty names and false enabled values in the patch. */
  async invoke(call: Call, input: UpdateSourceInput): Promise<MutationAttempt<SourceProfile>> {
    const operation = 'updateSource';
    const empty = emptySource();
    if (!isValidSourceID(input.sourceId) || (input.name == null && input.enabled == null) ||
      (input.name != null && (typeof input.name !== 'string' || Buffer.byteLength(input.name) > 255)) ||
      (input.enabled != null && typeof input.enabled !== 'boolean')) {
      return mutationFailure(operation, 'defect', empty, 'VALIDATION', 'source ID or update fields are invalid');
    }
    const body = Buffer.from(JSON.stringify({
      ...(input.name == null ? {} : { name: input.name }),
      ...(input.enabled == null ? {} : { enabled: input.enabled }),
    }));
    const exchange = await this.client.request(call, 'PATCH', `/sources/${input.sourceId}`, body);
    const retry = retryReason(operation, exchange);
    if (retry) return newMutationRetry(retry, exchange.retryAfterMs);
    if (exchange.error === 'credential') return newMutationBranch('defect', empty, {}, credentialFailure(operation));
    if (exchange.status !== 200) {
      if (isDefiniteRefusal(exchange)) {
        if (exchange.status === 404) return mutationFailure(operation, 'notFound', empty, 'NOT_FOUND', 'Segment did not expose the source');
        return mutationFailure(operation, 'providerRejected', empty, 'PROVIDER_REJECTION', 'Segment rejected the source update');
      }
      return newMutationRetry(managementFailure(operation, 'AVAILABILITY', 'Segment source update outcome is unknown'), exchange.retryAfterMs);
    }
    if (exchange.error) return newMutationRetry(managementFailure(operation, 'TRANSPORT', 'Segment update response was interrupted'));
    const profile = decodeSource(exchange.body, input.sourceId);
    if (!profile) return newMutationRetry(managementFailure(operation, 'PROTOCOL', 'Segment returned invalid source JSON'));
    return newMutationBranch('updated', profile);
  }
}

/** Delete a Source by stable ID. */
export class DeleteSourceOperation implements Mutation<DeleteSourceInput, DeletedSource> {
  /** Bind the provider client. */
  constructor(private readonly client: SegmentClient) {}
  /** Return the manifest Mutation contract. */
  definition() { return DeleteSourceDefinition; }
  /** Use the stable Dex call ID for repeat-safe deletion. */
  idempotencyKey(callId: string): string { return callId; }
  /** Confirm a successful deletion or explicit absence. */
  async invoke(call: Call, input: DeleteSourceInput): Promise<MutationAttempt<DeletedSource>> {
    const operation = 'deleteSource';
    const empty: DeletedSource = { sourceId: '' };
    if (!isValidSourceID(input.sourceId)) return mutationFailure(operation, 'defect', empty, 'VALIDATION', 'source ID is invalid');
    const exchange = await this.client.request(call, 'DELETE', `/sources/${input.sourceId}`);
    const retry = retryReason(operation, exchange);
    if (retry) return newMutationRetry(retry, exchange.retryAfterMs);
    if (exchange.error === 'credential') return newMutationBranch('defect', empty, {}, credentialFailure(operation));
    if (isDefiniteRefusal(exchange)) {
      if (exchange.status === 404) return newMutationBranch('deleted', { sourceId: input.sourceId });
      return mutationFailure(operation, 'providerRejected', empty, 'PROVIDER_REJECTION', 'Segment rejected the source deletion');
    }
    if (isDeleteSuccess(exchange)) return newMutationBranch('deleted', { sourceId: input.sourceId });
    return newMutationRetry(managementFailure(operation, 'AVAILABILITY', 'Segment source delete outcome is unknown'), exchange.retryAfterMs);
  }
}

function managementFailure(operation: string, kind: Failure['kind'], message: string): Failure {
  return { provider: 'segment', operation, kind, message };
}

function credentialFailure(operation: string): Failure {
  return managementFailure(operation, 'AUTHENTICATION', 'Segment credentials are unavailable or invalid');
}

function mutationFailure<Output>(operation: string, branch: string, value: Output, kind: Failure['kind'], message: string): MutationAttempt<Output> {
  return newMutationBranch(branch, value, {}, managementFailure(operation, kind, message));
}

function createRetry(kind: Failure['kind'], message: string, delay = 0): MutationAttempt<SourceProfile> {
  return newMutationRetry(managementFailure('createSource', kind, message), delay);
}

function unknownCreate(canResend: boolean, kind: Failure['kind'], message: string, delay = 0): MutationAttempt<SourceProfile> {
  if (canResend) return createRetry(kind, message, delay);
  return newMutationUncertain(emptySource(), managementFailure('createSource', kind, message));
}

function retryReason(operation: string, exchange: Exchange): Failure | undefined {
  if (exchange.error === 'request') return managementFailure(operation, 'TRANSPORT', 'Segment request failed');
  if (exchange.status === 429) return managementFailure(operation, 'RATE_LIMIT', 'Segment rate limited the request');
  if (exchange.status === 408 || exchange.status >= 500) return managementFailure(operation, 'AVAILABILITY', 'Segment is temporarily unavailable');
}

const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);

function isDefiniteRefusal(exchange: Exchange): boolean {
  if (exchange.error || !refusalStatuses.has(exchange.status)) return false;
  const document = decodeJSON(exchange.body);
  return isObject(document) && typeof document.message === 'string' && !!document.message && !Object.hasOwn(document, 'data');
}

function isDeleteSuccess(exchange: Exchange): boolean {
  if (exchange.error) return false;
  if (exchange.status === 204) return exchange.body.byteLength === 0;
  return exchange.status === 200 && responseData(exchange.body)?.status === 'SUCCESS';
}

function decodeJSON(body: Uint8Array): unknown {
  try { return JSON.parse(Buffer.from(body).toString('utf8')) as unknown; }
  catch { return undefined; }
}

function responseData(body: Uint8Array): Record<string, unknown> | undefined {
  const answer = decodeJSON(body);
  return isObject(answer) && isObject(answer.data) ? answer.data : undefined;
}

function sourceProfile(value: unknown): SourceProfile | undefined {
  if (!isObject(value) || !isValidSourceID(value.id) || typeof value.slug !== 'string' || !value.slug.trim() ||
    typeof value.name !== 'string') return undefined;
  return { id: value.id, slug: value.slug, name: value.name };
}

function sourcePage(body: Uint8Array): SourcePage | undefined {
  const data = responseData(body);
  if (!data || !Array.isArray(data.sources) || (data.pagination != null && !isObject(data.pagination))) return undefined;
  const currentCursor = data.pagination?.current ?? '';
  const totalEntries = data.pagination?.totalEntries ?? 0;
  if (typeof currentCursor !== 'string' || typeof totalEntries !== 'number' || !Number.isSafeInteger(totalEntries) || totalEntries < 0) return undefined;
  const sources: SourceProfile[] = [];
  for (const value of data.sources) {
    const profile = sourceProfile(value);
    if (!profile) return undefined;
    sources.push(profile);
  }
  return { sources, currentCursor, totalEntries };
}
