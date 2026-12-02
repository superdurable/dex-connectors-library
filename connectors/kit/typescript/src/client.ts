// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { SecretString, newQueryBranch, newQueryRetry, type Call, type CredentialProvider, type Failure, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, ProviderStalledError, ProviderTransportError, encodeQueryValues, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { UpsertSubscriberOperation, ListTagsOperation, CreateTagOperation, TagSubscriberOperation, RemoveTagFromSubscriberOperation, ListCustomFieldsOperation, CreateCustomFieldOperation, UpdateCustomFieldOperation, DeleteCustomFieldOperation, ListFormsOperation, ListFormSubscribersOperation, AddSubscriberToFormOperation, ListSequencesOperation, ListSequenceSubscribersOperation, AddSubscriberToSequenceOperation, ListTagSubscribersOperation } from './management.js';
import { decodeSignedInteger, parseJSONNumberTokens, type SignedInteger } from './generated/models.js';
import { GetSubscriberDefinition, ListSubscribersDefinition } from './generated/definitions.js';
import type { Config, SubscriberMetadata, SubscribersPage, Credentials, GetSubscriberInput, ListSubscribersInput } from './generated/models.js';

const emptySubscribers = (): SubscribersPage => ({ subscribers: [], hasNextPage: false, nextCursor: '', perPage: 0 });
const emptySubscriber = (): SubscriberMetadata => ({ id: 0, emailAddress: '', firstName: '', state: '' });

/** Optional transport dependency for provider tests and local Dex examples. */
export interface KitClientOptions {
  /** One bounded provider request sender. */ send?: (request: ProviderRequest) => Promise<ProviderResponse>;
}

interface ProviderOutcome {
  body?: Uint8Array;
  branch?: string;
  failure?: Failure;
  retry?: boolean;
  retryAfterMs?: number;
}

/** Bounded transport result for one Kit API request. */
export interface Exchange {
  /** HTTP response status, or zero before headers arrive. */ status: number;
  /** Complete, bounded provider body. */ body: Uint8Array;
  /** Provider retry delay in milliseconds. */ retryAfterMs: number;
  /** Sanitized transport or response failure. */ error?: 'credential' | 'request' | 'tooLarge' | 'interrupted' | 'echoedCredential';
}

/** Authenticated Kit API v4 client with call-time API Key resolution. */
export class KitClient {
  private readonly baseUrl: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly sendRequest: (request: ProviderRequest) => Promise<ProviderResponse>;

  /** Validate account configuration without contacting Kit. */
  constructor(config: Config, private readonly credentials: CredentialProvider<Credentials>, options: KitClientOptions = {}) {
    if (!credentials) throw new TypeError('Kit credential source is required');
    this.baseUrl = validateBaseURL(config.baseUrl || 'https://api.kit.com/v4').replace(/\/+$/, '');
    this.timeoutMs = config.timeoutMs || 15_000;
    this.maxResponseBytes = config.maxResponseBytes || 1_048_576;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0) throw new TypeError('Kit timeout is invalid');
    if (!Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0) throw new TypeError('Kit response limit is invalid');
    this.sendRequest = options.send ?? sendProviderRequest;
  }

  /** Bind the subscriber page Query. */ listSubscribers(): ListSubscribersOperation { return new ListSubscribersOperation(this); }
  /** Bind the subscriber metadata Query. */ getSubscriber(): GetSubscriberOperation { return new GetSubscriberOperation(this); }

  /** Create or update a subscriber by email address. */
  upsertSubscriber(): UpsertSubscriberOperation { return new UpsertSubscriberOperation(this); }

  /** List one cursor page of tag IDs and names. */
  listTags(): ListTagsOperation { return new ListTagsOperation(this); }

  /** Create a tag, reusing a case-insensitive name match. */
  createTag(): CreateTagOperation { return new CreateTagOperation(this); }

  /** Attach an existing tag to an existing subscriber. */
  tagSubscriber(): TagSubscriberOperation { return new TagSubscriberOperation(this); }

  /** Remove one tag from a subscriber. */
  removeTagFromSubscriber(): RemoveTagFromSubscriberOperation { return new RemoveTagFromSubscriberOperation(this); }

  /** List one cursor page of subscriber custom fields. */
  listCustomFields(): ListCustomFieldsOperation { return new ListCustomFieldsOperation(this); }

  /** Create or reuse a custom field by unique label. */
  createCustomField(): CreateCustomFieldOperation { return new CreateCustomFieldOperation(this); }

  /** Replace a custom field's label. */
  updateCustomField(): UpdateCustomFieldOperation { return new UpdateCustomFieldOperation(this); }

  /** Delete a custom field and its subscriber values. */
  deleteCustomField(): DeleteCustomFieldOperation { return new DeleteCustomFieldOperation(this); }

  /** List one cursor page of Kit forms and landing pages. */
  listForms(): ListFormsOperation { return new ListFormsOperation(this); }

  /** List one cursor page of a form's subscribers. */
  listFormSubscribers(): ListFormSubscribersOperation { return new ListFormSubscribersOperation(this); }

  /** Add an existing subscriber to a form with a referrer URL. */
  addSubscriberToForm(): AddSubscriberToFormOperation { return new AddSubscriberToFormOperation(this); }

  /** List one cursor page of Kit email sequences. */
  listSequences(): ListSequencesOperation { return new ListSequencesOperation(this); }

  /** List one cursor page of a sequence's subscribers. */
  listSequenceSubscribers(): ListSequenceSubscribersOperation { return new ListSequenceSubscribersOperation(this); }

  /** Add an existing subscriber to a sequence with bounded sends. */
  addSubscriberToSequence(): AddSubscriberToSequenceOperation { return new AddSubscriberToSequenceOperation(this); }

  /** List one cursor page of subscribers who have a tag. */
  listTagSubscribers(): ListTagSubscribersOperation { return new ListTagSubscribersOperation(this); }

  /** Send one read and classify transport, HTTP, and response-size outcomes. */
  async exchange(call: Call, operation: string, path: string, hasNotFound: boolean): Promise<ProviderOutcome> {
    const result = await this.request(call, 'GET', path);
    if (result.error === 'credential')
      return { branch: 'defect', failure: failure(operation, 'AUTHENTICATION', 'connection credentials are unavailable or invalid') };
    if (result.error === 'request')
      return { retry: true, failure: failure(operation, 'TRANSPORT', 'Kit request failed') };
    if (result.status === 429)
      return { retry: true, retryAfterMs: result.retryAfterMs, failure: failure(operation, 'RATE_LIMIT', 'Kit rate limited the request') };
    if (result.status === 408 || result.status >= 500)
      return { retry: true, retryAfterMs: result.retryAfterMs, failure: failure(operation, 'AVAILABILITY', 'Kit is temporarily unavailable') };
    if (result.status === 404 && hasNotFound)
      return { branch: 'notFound', failure: failure(operation, 'NOT_FOUND', 'Kit did not find the resource') };
    if (result.status !== 200)
      return { branch: 'providerRejected', failure: failure(operation, 'PROVIDER_REJECTION', `Kit rejected HTTP ${result.status}`) };
    if (result.error === 'tooLarge')
      return { branch: 'invalidResponse', failure: failure(operation, 'RESPONSE_TOO_LARGE', 'Kit response exceeded the configured limit') };
    if (result.error === 'echoedCredential')
      return { branch: 'invalidResponse', failure: failure(operation, 'PROTOCOL', 'Kit returned invalid JSON') };
    if (result.error)
      return { retry: true, failure: failure(operation, 'TRANSPORT', 'Kit response was interrupted') };
    return { body: result.body };
  }

  /** Resolve the API key and send one bounded provider request. */
  async request(call: Call, method: string, path: string, payload?: string,
    signal = call.context.cancellationSignal): Promise<Exchange> {
    let apiKey: string;
    try {
      const resolved = await this.credentials.resolve(call, signal);
      apiKey = resolved.apiKey instanceof SecretString ? resolved.apiKey.reveal() : '';
    } catch { return failedExchange('credential'); }
    if (!apiKey || !isHeaderSafeCredential(apiKey)) return failedExchange('credential');
    const request: ProviderRequest = {
      url: this.baseUrl + path, method,
      headers: {
        Accept: 'application/json', 'X-Kit-Api-Key': apiKey,
        ...(payload !== undefined ? { 'Content-Type': 'application/json' } : {}),
      },
      ...(payload !== undefined ? { body: Buffer.from(payload) } : {}),
      maxResponseBytes: this.maxResponseBytes, timeoutMs: this.timeoutMs,
      addressPolicy: this.baseUrl.startsWith('https://') ? 'publicHTTPS' : 'privateNetworkHTTP',
      signal,
    };
    let response: ProviderResponse;
    try { response = await this.sendRequest(request); }
    catch (error) {
      if (error instanceof BodyTooLargeError && error.status !== undefined)
        return { ...failedExchange('tooLarge'), status: error.status, retryAfterMs: retryDelay(error.headers ?? {}) };
      if ((error instanceof ProviderTransportError || error instanceof ProviderStalledError) && error.status !== undefined)
        return { ...failedExchange('interrupted'), status: error.status, retryAfterMs: retryDelay(error.headers ?? {}) };
      return failedExchange('request');
    }
    const retryAfterMs = retryDelay(response.headers);
    if (response.body.length > this.maxResponseBytes)
      return { ...failedExchange('tooLarge'), status: response.status, retryAfterMs };
    if (Buffer.from(response.body).includes(apiKey))
      return { ...failedExchange('echoedCredential'), status: response.status, retryAfterMs };
    return { status: response.status, body: response.body, retryAfterMs };
  }
}

/** List one cursor page of subscribers accessible to the API user. */
export class ListSubscribersOperation implements Query<ListSubscribersInput, SubscribersPage> {
  /** Bind the provider client. */ constructor(private readonly client: KitClient) {}
  /** Return the generated operation definition. */ definition(): QueryDefinition { return ListSubscribersDefinition; }
  /** Validate pagination and read subscriber metadata. */
  async invoke(call: Call, input: ListSubscribersInput): Promise<QueryAttempt<SubscribersPage>> {
    const after = input.after ?? '';
    const perPage = input.perPage || 20;
    if (typeof after !== 'string' || !isNonnegativeInteger(input.perPage ?? 0) || perPage > 1000 || Buffer.byteLength(after, 'utf8') > 2048 || !isValidUnicode(after)) return terminal('listSubscribers', 'defect', 'VALIDATION', 'cursor or perPage is invalid', emptySubscribers());
    const result = await this.client.exchange(call, 'listSubscribers', '/subscribers?' + pageQuery(after, perPage, true), false);
    if (result.retry) return newQueryRetry(result.failure!, result.retryAfterMs);
    if (result.failure) return newQueryBranch(result.branch!, emptySubscribers(), {}, result.failure);
    try { return newQueryBranch('listed', readSubscribersPage(parseProviderJSON(result.body!), perPage)); }
    catch { return invalid('listSubscribers', emptySubscribers()); }
  }
}

/** Read one subscriber without embedded custom fields. */
export class GetSubscriberOperation implements Query<GetSubscriberInput, SubscriberMetadata> {
  /** Bind the provider client. */ constructor(private readonly client: KitClient) {}
  /** Return the generated operation definition. */ definition(): QueryDefinition { return GetSubscriberDefinition; }
  /** Validate the subscriber ID and read its metadata. */
  async invoke(call: Call, input: GetSubscriberInput): Promise<QueryAttempt<SubscriberMetadata>> {
    const subscriberID = positiveID(input.subscriberId);
    if (subscriberID === undefined) return terminal('getSubscriber', 'defect', 'VALIDATION', 'subscriber ID must be positive', emptySubscriber());
    const result = await this.client.exchange(call, 'getSubscriber', `/subscribers/${subscriberID}`, true);
    if (result.retry) return newQueryRetry(result.failure!, result.retryAfterMs);
    if (result.failure) return newQueryBranch(result.branch!, emptySubscriber(), {}, result.failure);
    try { return newQueryBranch('found', readSubscriber(parseProviderJSON(result.body!))); }
    catch { return invalid('getSubscriber', emptySubscriber()); }
  }
}

function failure(operation: string, kind: Failure['kind'], message: string): Failure { return { provider: 'kit', operation, kind, message }; }
function terminal<Output>(operation: string, branch: string, kind: Failure['kind'], message: string, empty: Output): QueryAttempt<Output> { return newQueryBranch(branch, empty, {}, failure(operation, kind, message)); }
function invalid<Output>(operation: string, empty: Output): QueryAttempt<Output> { return terminal(operation, 'invalidResponse', 'PROTOCOL', 'Kit returned invalid JSON', empty); }
/** Require a Kit JSON object, excluding raw numeric tokens. */
export function kitObject(value: unknown): Record<string, unknown> {
  const nativeJSON = JSON as typeof JSON & { isRawJSON(value: unknown): boolean };
  if (typeof value !== 'object' || value === null || Array.isArray(value) || nativeJSON.isRawJSON(value))
    throw new TypeError('Kit response is missing an object');
  return value as Record<string, unknown>;
}

/** Return the positive signed 64-bit value as a decimal path component. */
export function positiveID(value: unknown): string | undefined {
  try {
    const id = decodeSignedInteger(value);
    const text = typeof id === 'number' ? String(id) : id.rawJSON;
    return BigInt(text) > 0n ? text : undefined;
  } catch { return undefined; }
}

function isNonnegativeInteger(value: unknown): value is number { return typeof value === 'number' && Number.isSafeInteger(value) && value >= 0; }
function isValidUnicode(value: string): boolean { try { encodeURIComponent(value); return true; } catch { return false; } }

/** Validate and retain exact provider IDs. */
export function exactProviderID(value: unknown): SignedInteger {
  const id = decodeSignedInteger(value);
  if (positiveID(id) === undefined) throw new TypeError('Kit returned an invalid ID');
  return id;
}

/** Project only nonempty required text fields. */
export function requiredText(value: unknown): string {
  if (typeof value !== 'string' || !value) throw new TypeError('Kit response is missing text');
  return value;
}

/** Go decodes a missing optional flag as false. */
export function optionalFlag(value: unknown): boolean {
  if (value === undefined || value === null) return false;
  if (typeof value !== 'boolean') throw new TypeError('Kit response contains an invalid flag');
  return value;
}

/** Read one subscriber acknowledgement without provider-only fields. */
export function readSubscriber(document: unknown): SubscriberMetadata {
  return subscriberMetadata(kitObject(document).subscriber);
}

function subscriberMetadata(value: unknown): SubscriberMetadata {
  const subscriber = kitObject(value);
  const firstName = subscriber.first_name ?? '';
  if (typeof firstName !== 'string') throw new TypeError('Kit subscriber name is invalid');
  return { id: exactProviderID(subscriber.id), emailAddress: requiredText(subscriber.email_address),
    firstName, state: requiredText(subscriber.state) };
}

/** Read the records and cursor used by a Kit list result. */
export function readPage<T>(value: unknown, field: string, decode: (item: unknown) => T) {
  const document = kitObject(value);
  const pagination = kitObject(document.pagination);
  const collection = document[field];
  if (!Array.isArray(collection)) throw new TypeError('Kit response is missing a page');
  const hasNextPage = optionalFlag(pagination.has_next_page);
  const cursor = pagination.end_cursor ?? '';
  if (typeof cursor !== 'string' || (hasNextPage && !cursor)) throw new TypeError('Kit cursor is invalid');
  return { items: collection.map(decode), hasNextPage, nextCursor: hasNextPage ? cursor : '' };
}

/** Read one subscriber page and retain the size requested by the caller. */
export function readSubscribersPage(value: unknown, perPage: number): SubscribersPage {
  const { items, hasNextPage, nextCursor } = readPage(value, 'subscribers', subscriberMetadata);
  return { subscribers: items, hasNextPage, nextCursor, perPage };
}

/** Validate exact page sizes and opaque cursors before encoding them. */
export function pageSize(after: string, size: SignedInteger): number | undefined {
  if (typeof after !== 'string' || !isNonnegativeInteger(size) || size > 1000 ||
    Buffer.byteLength(after, 'utf8') > 2048 || !isValidUnicode(after)) return undefined;
  return size || 20;
}

/** Encode the provider-facing cursor and page size. */
export function pageQuery(after: string, perPage: number, slim: boolean): string {
  return encodeQueryValues({ per_page: [String(perPage)], ...(after ? { after: [after] } : {}),
    ...(slim ? { slim: ['true'] } : {}) });
}

/** Decode JSON from a bounded provider response without rounding identifier tokens. */
export function parseProviderJSON(body: Uint8Array): unknown {
  return parseJSONNumberTokens(Buffer.from(body).toString('utf8'));
}

function failedExchange(error: NonNullable<Exchange['error']>): Exchange {
  return { status: 0, body: new Uint8Array(), retryAfterMs: 0, error };
}

function retryDelay(headers: ProviderResponse['headers']): number {
  const value = Object.entries(headers).find(([name]) => name.toLowerCase() === 'retry-after')?.[1];
  return parseRetryAfter(Array.isArray(value) ? value[0] ?? '' : value ?? '');
}
