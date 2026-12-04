// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { SecretString, newMutationBranch, newMutationRetry, newQueryBranch, newQueryRetry, type Call, type CredentialProvider, type Failure, type Mutation, type MutationAttempt, type MutationDefinition, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, ProviderTransportError, ProviderStalledError, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { GetUserDefinition, GetUserByIDDefinition, TrackEventDefinition, SubscribeUserToListDefinition, UnsubscribeUserFromListDefinition, UpsertUserDefinition, DeleteUserDefinition } from './generated/definitions.js';
import type { Config, Credentials, UserIdentity, GetUserInput, DeleteUserInput, GetUserByIDInput, SubscribeUserToListInput, TrackEventInput, UnsubscribeUserFromListInput, UpsertUserInput, UserWriteResult } from './generated/models.js';

const defaultBaseURL = 'https://api.iterable.com/api';
const emptyUser = (): UserIdentity => ({ email: '', userId: '' });

/** Injectable provider sender for tests and local applications. */
export interface IterableClientOptions {
  /** Provider sender; omitted uses the SDK transport. */ send?: (request: ProviderRequest) => Promise<ProviderResponse>;
}

interface Exchange {
  status: number;
  body: Uint8Array;
  retryAfterMs: number;
  error?: 'credential' | 'request' | 'tooLarge' | 'interrupted';
}

/** Authenticated Iterable REST API client for user metadata. */
export class IterableClient {
  private readonly baseURL: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly send: (request: ProviderRequest) => Promise<ProviderResponse>;

  /** Validate provider configuration without contacting Iterable. */
  constructor(config: Config, private readonly credentials: CredentialProvider<Credentials>, options: IterableClientOptions = {}) {
    if (!config || !credentials) throw new TypeError('Iterable configuration and credentials are required');
    this.baseURL = validateBaseURL(config.baseUrl || defaultBaseURL);
    this.timeoutMs = config.timeoutMs || 15_000;
    this.maxResponseBytes = config.maxResponseBytes || 1_048_576;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0 ||
      !Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0)
      throw new TypeError('Iterable request limits must be positive integers');
    this.send = options.send ?? sendProviderRequest;
  }

  /** Bind the getUser Query. */ getUser(): GetUserOperation { return new GetUserOperation(this); }

  /** Bind the get user by id operation. */
  getUserByID(): GetUserByIDOperation { return new GetUserByIDOperation(this); }
  /** Bind the track event operation. */
  trackEvent(): TrackEventOperation { return new TrackEventOperation(this); }
  /** Bind the subscribe user to list operation. */
  subscribeUserToList(): SubscribeUserToListOperation { return new SubscribeUserToListOperation(this); }
  /** Bind the unsubscribe user from list operation. */
  unsubscribeUserFromList(): UnsubscribeUserFromListOperation { return new UnsubscribeUserFromListOperation(this); }
  /** Bind the upsert user operation. */
  upsertUser(): UpsertUserOperation { return new UpsertUserOperation(this); }
  /** Bind the delete user operation. */
  deleteUser(): DeleteUserOperation { return new DeleteUserOperation(this); }

  /** Resolve the API key and send one bounded user lookup. */
  async get(call: Call, email: string): Promise<Exchange> {
    return this.request(call, 'GET', '/users/' + encodeURIComponent(email));
  }

  /** Resolve the API key and send one bounded request. */
  async request(call: Call, method: 'GET' | 'POST' | 'DELETE', path: string, body?: Uint8Array): Promise<Exchange> {
    let apiKey: string;
    try {
      const credentials = await this.credentials.resolve(call, call.context.cancellationSignal);
      apiKey = credentials.apiKey instanceof SecretString ? credentials.apiKey.reveal() : '';
    } catch { return emptyExchange('credential'); }
    if (!apiKey || !isHeaderSafeCredential(apiKey)) return emptyExchange('credential');
    const request: ProviderRequest = {
      url: this.baseURL + path, method,
      headers: { Accept: 'application/json', 'Api-Key': apiKey, ...(body ? { 'Content-Type': 'application/json' } : {}) },
      ...(body ? { body } : {}),
      maxResponseBytes: this.maxResponseBytes, timeoutMs: this.timeoutMs,
      addressPolicy: this.baseURL.startsWith('https://') ? 'publicHTTPS' : 'privateNetworkHTTP',
      signal: call.context.cancellationSignal,
    };
    let response: ProviderResponse;
    let isTooLarge = false;
    try { response = await this.send(request); }
    catch (error) {
      if (error instanceof BodyTooLargeError && error.status !== undefined) {
        response = { status: error.status, headers: error.headers ?? {}, body: new Uint8Array() };
        isTooLarge = true;
      } else if ((error instanceof ProviderTransportError || error instanceof ProviderStalledError) && error.status !== undefined) {
        return { ...emptyExchange('interrupted'), status: error.status, retryAfterMs: parseRetryAfter(header(error.headers ?? {}, 'retry-after')) };
      } else return emptyExchange('request');
    }
    const retryAfterMs = parseRetryAfter(header(response.headers, 'retry-after'));
    if (isTooLarge || response.body.length > this.maxResponseBytes)
      return { status: response.status, body: new Uint8Array(), retryAfterMs, error: 'tooLarge' };
    return { status: response.status, body: response.body, retryAfterMs };
  }
}

/** Read one user's ID, name, and status. */
export class GetUserOperation implements Query<GetUserInput, UserIdentity> {
  /** Bind the provider client. */ constructor(private readonly client: IterableClient) {}
  /** Return the generated Query contract. */ definition(): QueryDefinition { return GetUserDefinition; }
  /** Classify provider outcomes consistently with the Go implementation. */
  async invoke(call: Call, input: GetUserInput): Promise<QueryAttempt<UserIdentity>> {
    if (!isValidEmail(input?.email))
      return terminal('defect', 'VALIDATION', 'email must be 1–256 printable characters with @');
    const exchange = await this.client.get(call, input.email);
    const failed = classifyRead(exchange, 'getUser');
    if (failed) return failed;
    const userIdentity = decodeUser(exchange.body, input.email);
    if (userIdentity === null) return terminal('notFound', 'NOT_FOUND', 'Iterable did not expose the user');
    if (!userIdentity) return terminal('invalidResponse', 'PROTOCOL', 'Iterable returned invalid user JSON');
    return newQueryBranch('found', userIdentity);
  }
}

function isValidEmail(value: unknown): value is string {
  if (typeof value !== 'string' || !value || !value.includes('@') || !boundedText(value)) return false;
  for (const character of value) {
    const codePoint = character.codePointAt(0) ?? 0;
    if (codePoint < 32 || (codePoint >= 127 && codePoint <= 159) || /\s/u.test(character) || '/?#'.includes(character)) return false;
  }
  return true;
}
function emptyExchange(error: NonNullable<Exchange['error']>): Exchange { return { status: 0, body: new Uint8Array(), retryAfterMs: 0, error }; }
function failure(kind: Failure['kind'], message: string, operation = 'getUser'): Failure { return { provider: 'iterable', operation, kind, message }; }
function terminal(branch: string, kind: Failure['kind'], message: string, operation = 'getUser'): QueryAttempt<UserIdentity> { return newQueryBranch(branch, emptyUser(), {}, failure(kind, message, operation)); }
function retry(kind: Failure['kind'], message: string, delay = 0, operation = 'getUser'): QueryAttempt<UserIdentity> { return newQueryRetry(failure(kind, message, operation), delay); }
function header(headers: ProviderResponse['headers'], name: string): string {
  const entry = Object.entries(headers).find(([key]) => key.toLowerCase() === name.toLowerCase())?.[1];
  return Array.isArray(entry) ? entry[0] ?? '' : entry ?? '';
}
function isObject(value: unknown): value is Record<string, unknown> { return typeof value === 'object' && value !== null && !Array.isArray(value); }
/** Treat an absent, null, or empty user as not found (null); Iterable may answer unknown emails with 200 {}. */
function decodeUser(body: Uint8Array, email: string): UserIdentity | null | undefined {
  let raw: unknown;
  try { raw = JSON.parse(Buffer.from(body).toString('utf8')) as unknown; } catch { return undefined; }
  if (raw === null) return null;
  if (!isObject(raw)) return undefined;
  const user = raw.user;
  if (user === undefined || user === null || (isObject(user) && Object.keys(user).length === 0)) return null;
  if (!isObject(user)) return undefined;
  if (!isValidEmail(user.email) || user.email.toLowerCase() !== email.toLowerCase() ||
    (user.userId !== undefined && typeof user.userId !== 'string')) return undefined;
  return { email: user.email, userId: typeof user.userId === 'string' ? user.userId : '' };
}


/** Read a user by their stable Iterable ID. */
export class GetUserByIDOperation implements Query<GetUserByIDInput, UserIdentity> {
  /** Bind the provider client. */ constructor(private readonly client: IterableClient) {}
  /** Return the generated Query contract. */ definition(): QueryDefinition { return GetUserByIDDefinition; }

  /** Validate input and classify Iterable's response. */
  async invoke(call: Call, input: GetUserByIDInput): Promise<QueryAttempt<UserIdentity>> {
    const operation = 'getUserByID';
    if (!isValidUserID(input.userId))
      return terminal('defect', 'VALIDATION', 'user ID must be path-safe', operation);
    const exchange = await this.client.request(call, 'GET', userPath('', input.userId));
    if (exchange.error === 'interrupted')
      return retry('TRANSPORT', 'Iterable response was interrupted', 0, operation);
    const failed = classifyRead(exchange, operation);
    if (failed) return failed;
    const user = document(exchange.body)?.user;
    if (!isObject(user) || user.userId !== input.userId || !isValidEmail(user.email))
      return terminal('invalidResponse', 'PROTOCOL', 'Iterable returned invalid user JSON', operation);
    return newQueryBranch('found', { email: user.email, userId: input.userId });
  }
}


/** Track a custom event for one user. */
export class TrackEventOperation implements Mutation<TrackEventInput, UserWriteResult> {
  /** Bind the provider client. */ constructor(private readonly client: IterableClient) {}
  /** Return the generated Mutation contract. */ definition(): MutationDefinition { return TrackEventDefinition; }
  /** Keep the stable Dex identity across retries. */ idempotencyKey(callId: string): string { return callId; }

  /** Validate input and classify Iterable's response. */
  async invoke(call: Call, input: TrackEventInput): Promise<MutationAttempt<UserWriteResult>> {
    const operation = 'trackEvent';
    const createdAt = input.createdAt ?? 0;
    const campaignId = input.campaignId ?? 0;
    if (!isValidSelection(input) || !input.eventName.trim() || !boundedText(input.eventName) ||
      !nonnegative(createdAt) || !nonnegative(campaignId)) return invalidWrite(operation);
    const body = {
      ...identity(input), id: call.idempotencyKey ?? '', eventName: input.eventName,
      ...propertyFields(input.dataFields), ...(createdAt ? { createdAt } : {}),
      ...(campaignId ? { campaignId } : {}),
    };
    return submit(this.client, call, operation, '/events/track', body, 'tracked');
  }
}


/** Subscribe one user to a static list. */
export class SubscribeUserToListOperation implements Mutation<SubscribeUserToListInput, UserWriteResult> {
  /** Bind the provider client. */ constructor(private readonly client: IterableClient) {}
  /** Return the generated Mutation contract. */ definition(): MutationDefinition { return SubscribeUserToListDefinition; }
  /** Keep the stable Dex identity across retries. */ idempotencyKey(callId: string): string { return callId; }

  /** Validate input and classify Iterable's response. */
  async invoke(call: Call, input: SubscribeUserToListInput): Promise<MutationAttempt<UserWriteResult>> {
    const operation = 'subscribeUserToList';
    if (!positive(input.listId) || !isValidSelection(input)) return invalidWrite(operation);
    const body = { listId: input.listId, subscribers: [identity(input)] };
    return submit(this.client, call, operation, '/lists/subscribe', body, 'subscribed', true);
  }
}


/** Remove one user from a static list. */
export class UnsubscribeUserFromListOperation implements Mutation<UnsubscribeUserFromListInput, UserWriteResult> {
  /** Bind the provider client. */ constructor(private readonly client: IterableClient) {}
  /** Return the generated Mutation contract. */ definition(): MutationDefinition { return UnsubscribeUserFromListDefinition; }
  /** Keep the stable Dex identity across retries. */ idempotencyKey(callId: string): string { return callId; }

  /** Validate input and classify Iterable's response. */
  async invoke(call: Call, input: UnsubscribeUserFromListInput): Promise<MutationAttempt<UserWriteResult>> {
    const operation = 'unsubscribeUserFromList';
    const campaignId = input.campaignId ?? 0;
    if (!positive(input.listId) || !isValidSelection(input) || !nonnegative(campaignId)) return invalidWrite(operation);
    const body = {
      listId: input.listId, subscribers: [identity(input)],
      ...(campaignId ? { campaignId } : {}), ...(input.channelUnsubscribe ? { channelUnsubscribe: true } : {}),
    };
    return submit(this.client, call, operation, '/lists/unsubscribe', body, 'unsubscribed', true);
  }
}


/** Create or update a profile by one identity. */
export class UpsertUserOperation implements Mutation<UpsertUserInput, UserWriteResult> {
  /** Bind the provider client. */ constructor(private readonly client: IterableClient) {}
  /** Return the generated Mutation contract. */ definition(): MutationDefinition { return UpsertUserDefinition; }
  /** Keep the stable Dex identity across retries. */ idempotencyKey(callId: string): string { return callId; }

  /** Validate input and classify Iterable's response. */
  async invoke(call: Call, input: UpsertUserInput): Promise<MutationAttempt<UserWriteResult>> {
    const operation = 'upsertUser';
    if (!isValidSelection(input)) return invalidWrite(operation);
    const body = { ...identity(input), ...propertyFields(input.dataFields) };
    return submit(this.client, call, operation, '/users/update', body, 'updated');
  }
}


/** Delete a user by one identity. */
export class DeleteUserOperation implements Mutation<DeleteUserInput, UserWriteResult> {
  /** Bind the provider client. */ constructor(private readonly client: IterableClient) {}
  /** Return the generated Mutation contract. */ definition(): MutationDefinition { return DeleteUserDefinition; }
  /** Keep the stable Dex identity across retries. */ idempotencyKey(callId: string): string { return callId; }

  /** Validate input and classify Iterable's response. */
  async invoke(call: Call, input: DeleteUserInput): Promise<MutationAttempt<UserWriteResult>> {
    const operation = 'deleteUser';
    if (!isValidSelection(input)) return invalidWrite(operation);
    const response = await this.client.request(call, 'DELETE', userPath(input.email ?? '', input.userId ?? ''));
    return classifyWrite(response, operation, 'deleted');
  }
}

function classifyRead(exchange: Exchange, operation: string): QueryAttempt<UserIdentity> | undefined {
  if (exchange.error === 'credential') return terminal('defect', 'AUTHENTICATION', 'Iterable credentials are unavailable or invalid', operation);
  if (exchange.error === 'request') return retry('TRANSPORT', 'Iterable request failed', 0, operation);
  if (exchange.status === 429) return retry('RATE_LIMIT', 'Iterable rate limited the request', exchange.retryAfterMs, operation);
  if (exchange.status === 408 || exchange.status >= 500) return retry('AVAILABILITY', 'Iterable is temporarily unavailable', exchange.retryAfterMs, operation);
  if (exchange.status === 404) return terminal('notFound', 'NOT_FOUND', 'Iterable did not expose the user', operation);
  if (exchange.status !== 200) return terminal('providerRejected', 'PROVIDER_REJECTION', `Iterable rejected HTTP ${exchange.status}`, operation);
  if (exchange.error === 'tooLarge') return terminal('invalidResponse', 'RESPONSE_TOO_LARGE', 'Iterable response exceeded the configured limit', operation);
  if (exchange.error) return retry('TRANSPORT', 'Iterable response was interrupted', 0, operation);
  return undefined;
}

const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);
const providerWhitespace = /[\p{Z}\t\n\v\f\r\u0085]/u;

async function submit(
  client: IterableClient, call: Call, operation: string, path: string, data: object, success: string, membership = false,
): Promise<MutationAttempt<UserWriteResult>> {
  let body: Buffer;
  try {
    const serialized = JSON.stringify(data, (_key: string, value: unknown) => {
      if (typeof value === 'function' || typeof value === 'symbol' || value === undefined ||
        typeof value === 'number' && !Number.isFinite(value)) throw new TypeError('invalid JSON field');
      return value;
    });
    body = Buffer.from(serialized.replace(/[<>&\u2028\u2029]/gu,
      character => '\\u' + character.charCodeAt(0).toString(16).padStart(4, '0')));
  } catch { return invalidWrite(operation); }
  if (body.length > 65_536) return invalidWrite(operation);
  return classifyWrite(await client.request(call, 'POST', path, body), operation, success, membership);
}

function classifyWrite(
  response: Exchange, operation: string, success: string, membership = false,
): MutationAttempt<UserWriteResult> {
  if (response.error === 'credential')
    return writeBranch(operation, 'defect', 'AUTHENTICATION', 'Iterable credentials are unavailable');
  if (response.error === 'request' || response.error === 'interrupted')
    return writeRetry(operation, 'TRANSPORT', 'Iterable request or response was interrupted');
  if (response.status === 429)
    return writeRetry(operation, 'RATE_LIMIT', 'Iterable rate limited the request', response.retryAfterMs);
  if (response.status === 408 || response.status >= 500)
    return writeRetry(operation, 'AVAILABILITY', 'Iterable is temporarily unavailable', response.retryAfterMs);
  if (response.status !== 200) {
    if (!definiteRefusal(response.status, response.body))
      return writeRetry(operation, 'TRANSPORT', 'Iterable write outcome is unknown', response.retryAfterMs);
    if (operation === 'deleteUser' && response.status === 404)
      return writeBranch(operation, 'notFound', 'NOT_FOUND', 'Iterable did not find the user');
    return writeBranch(operation, 'providerRejected', 'PROVIDER_REJECTION', `Iterable rejected HTTP ${response.status}`);
  }
  if (response.error === 'tooLarge')
    return writeRetry(operation, 'RESPONSE_TOO_LARGE', 'Iterable write response exceeded the configured limit');
  if (!confirmed(document(response.body, membership), membership))
    return writeRetry(operation, 'PROTOCOL', 'Iterable write response did not confirm the result');
  return newMutationBranch(success, { accepted: true });
}

function confirmed(payload: Record<string, unknown> | undefined, membership: boolean): boolean {
  if (!payload) return false;
  if (!membership) return providerField(payload, 'code') === 'Success';
  return providerField(payload, 'successCount') === 1 && providerField(payload, 'failCount') === 0;
}

function providerField(payload: Record<string, unknown>, name: string): unknown {
  return Object.entries(payload).reverse().find(([key]) => key.toLowerCase() === name.toLowerCase())?.[1];
}

function definiteRefusal(status: number, body: Uint8Array): boolean {
  if (!refusalStatuses.has(status) || !document(body)) return false;
  const fields = rawFields(Buffer.from(body).toString('utf8'));
  return ['success', 'accepted'].every(key => fields.get(key) !== 'true') &&
    ['id', 'data'].every(key => [undefined, 'null', '{}'].includes(fields.get(key))) &&
    ['error', 'errors', 'message'].some(key => ![undefined, 'null', '""', '[]', '{}'].includes(fields.get(key)));
}

function rawFields(json: string): Map<string, string> {
  // Go's refusal contract evaluates each field's original JSON spelling.
  const fields = new Map<string, string>();
  const tokens = /"(?:[^"\\]|\\.)*"|[^ \t\r\n,:{}[\]"]+|[:{},[\]]/gsu;
  let depth = 0;
  let key: string | undefined;
  let start: number | undefined;
  for (const token of json.matchAll(tokens)) {
    const text = token[0];
    if (depth === 1 && (text === ',' || text === '}')) {
      if (key !== undefined && start !== undefined) fields.set(key, json.slice(start, token.index).trim());
      key = start = undefined;
    } else if (depth === 1 && key === undefined) {
      key = JSON.parse(text) as string;
    } else if (depth === 1 && start === undefined && text !== ':') {
      start = token.index;
    }
    if (text === '{' || text === '[') depth++;
    if (text === '}' || text === ']') depth--;
  }
  return fields;
}

function document(body: Uint8Array, membership = false): Record<string, unknown> | undefined {
  try {
    const value: unknown = JSON.parse(Buffer.from(body).toString('utf8'),
      (key: string, field: unknown, context?: { source?: string }) => {
        if (membership && /^(successCount|failCount)$/iu.test(key) && typeof field === 'number' &&
          !/^-?\d+$/u.test(context?.source ?? '')) return Number.NaN;
        return field;
      });
    return isObject(value) ? value : undefined;
  } catch { return undefined; }
}

function invalidWrite(operation: string): MutationAttempt<UserWriteResult> {
  return writeBranch(operation, 'defect', 'VALIDATION', 'Iterable write input is invalid');
}

function writeBranch(operation: string, branch: string, kind: Failure['kind'], message: string): MutationAttempt<UserWriteResult> {
  return newMutationBranch(branch, { accepted: false }, {}, failure(kind, message, operation));
}

function writeRetry(operation: string, kind: Failure['kind'], message: string, delay = 0): MutationAttempt<UserWriteResult> {
  return newMutationRetry(failure(kind, message, operation), delay);
}

function userPath(email: string, userId: string): string {
  const prefix = userId ? '/users/byUserId/' : '/users/';
  const escaped = encodeURIComponent(userId || email).replace(/[!'()*]/g,
    char => '%' + char.charCodeAt(0).toString(16).toUpperCase(),
  ).replace(/%(?:3A|40|26|3D|2B|24)/g, char => String.fromCharCode(parseInt(char.slice(1), 16)));
  return prefix + escaped;
}

function identity(input: { email?: string; userId?: string }): { email: string } | { userId: string } {
  return input.email ? { email: input.email } : { userId: input.userId ?? '' };
}

function propertyFields(dataFields: Record<string, unknown> | null | undefined): { dataFields?: Record<string, unknown> } {
  return dataFields && Object.keys(dataFields).length ? { dataFields } : {};
}

function isValidSelection(input: { email?: string; userId?: string }): boolean {
  return (!input.userId && isValidEmail(input.email)) || (!input.email && isValidUserID(input.userId));
}

function isValidUserID(value: unknown): value is string {
  if (typeof value !== 'string' || !value || !boundedText(value) ||
    providerWhitespace.test(value[0] ?? '') || providerWhitespace.test(value.at(-1) ?? '')) return false;
  for (const character of value) {
    const code = character.codePointAt(0) ?? 0;
    if (code < 32 || code === 127 || '/?#'.includes(character)) return false;
  }
  return true;
}

function boundedText(value: string): boolean {
  return !/[\ud800-\udfff]/u.test(value) && Buffer.byteLength(value, 'utf8') <= 256;
}

function nonnegative(value: number): boolean { return Number.isSafeInteger(value) && value >= 0; }
function positive(value: number): boolean { return nonnegative(value) && value > 0; }
