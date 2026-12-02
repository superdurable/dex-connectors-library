// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { SecretString, definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, newQueryBranch, newQueryRetry, type Call, type CredentialProvider, type Failure, type Mutation, type MutationAttempt, type MutationDefinition, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, ProviderTransportError, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { CheckpointError, DispatchNotAllowedError, InsufficientTimeError, newFence, type Fence } from '@superdurable/connectors-sdk/singledispatch';
import { GetKeyDefinition, SetKeyDefinition, DeleteKeyDefinition, ListKeysDefinition, GetListLengthDefinition, GetInfoDefinition, PushListItemDefinition, PublishMessageDefinition } from './generated/definitions.js';
import type { Config, Credentials, GetKeyInput, KeyLookup, DatabaseInfo, DeleteKeyInput, GetInfoInput, GetListLengthInput, KeyDeletion, KeyList, KeyWrite, ListKeysInput, ListLength, ListPush, MessagePublication, PublishMessageInput, PushListItemInput, SetKeyInput } from './generated/models.js';

const emptyLookup = (): KeyLookup => ({ key: '', value: '', exists: false });
/** Injectable provider sender for tests and local applications. */
export interface UpstashRedisClientOptions {
  /** Provider sender; omitted uses the SDK transport. */ send?: (request: ProviderRequest) => Promise<ProviderResponse>;
}
interface Exchange { status: number; body: Uint8Array; retryAfterMs: number; error?: 'credential' | 'request' | 'interrupted' | 'tooLarge' }

/** Authenticated Upstash Redis REST client for bounded commands. */
export class UpstashRedisClient {
  private readonly baseURL: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly send: (request: ProviderRequest) => Promise<ProviderResponse>;

  /** Validate the database REST URL and limits without contacting Upstash. */
  constructor(config: Config, private readonly credentials: CredentialProvider<Credentials>, options: UpstashRedisClientOptions = {}) {
    if (!config || !credentials) throw new TypeError('Upstash configuration and credentials are required');
    this.baseURL = validateBaseURL(config.baseUrl).replace(/\/+$/, '');
    this.timeoutMs = config.timeoutMs || 15_000;
    this.maxResponseBytes = config.maxResponseBytes || 2_097_152;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0 || !Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0)
      throw new TypeError('Upstash request limits must be positive integers');
    this.send = options.send ?? sendProviderRequest;
  }

  /** Bind the getKey Query. */ getKey(): GetKeyOperation { return new GetKeyOperation(this); }

  /** Replace a Redis string with an optional absolute expiration. */
  setKey(): SetKeyOperation { return new SetKeyOperation(this); }
  /** Remove a Redis key and report whether it existed. */
  deleteKey(): DeleteKeyOperation { return new DeleteKeyOperation(this); }
  /** List Redis keys matching a glob pattern. */
  listKeys(): ListKeysOperation { return new ListKeysOperation(this); }
  /** Read the number of elements in a Redis list. */
  getListLength(): GetListLengthOperation { return new GetListLengthOperation(this); }
  /** Read the Redis INFO report. */
  getInfo(): GetInfoOperation { return new GetInfoOperation(this); }
  /** Push a string onto one end of a Redis list. */
  pushListItem(): PushListItemOperation { return new PushListItemOperation(this); }
  /** Publish a Redis message and return the subscriber count. */
  publishMessage(): PublishMessageOperation { return new PublishMessageOperation(this); }

  /** Send one bounded Redis GET command with a resolved token. */
  async readKey(call: Call, key: string): Promise<Exchange> {
    return this.command(call, ['GET', key]);
  }

  /** Execute one bounded Redis REST command using the call or dispatch signal. */
  async command(call: Call, args: readonly (string | number)[], signal = call.context.cancellationSignal): Promise<Exchange> {
    let token: string;
    try {
      const credentials = await this.credentials.resolve(call, call.context.cancellationSignal);
      token = credentials.restToken instanceof SecretString ? credentials.restToken.reveal() : '';
    } catch { return emptyExchange('credential'); }
    if (!token || !isHeaderSafeCredential(token)) return emptyExchange('credential');
    const request: ProviderRequest = {
      url: `${this.baseURL}/`, method: 'POST',
      headers: { Accept: 'application/json', 'Content-Type': 'application/json', Authorization: `Bearer ${token}` },
      body: Buffer.from(JSON.stringify(args)),
      maxResponseBytes: this.maxResponseBytes, timeoutMs: this.timeoutMs,
      addressPolicy: this.baseURL.startsWith('https://') ? 'publicHTTPS' : 'privateNetworkHTTP',
      signal,
    };
    let response: ProviderResponse;
    let isTooLarge = false;
    try { response = await this.send(request); }
    catch (error) {
      if (error instanceof BodyTooLargeError && error.status !== undefined) {
        response = { status: error.status, headers: error.headers ?? {}, body: new Uint8Array() };
        isTooLarge = true;
      } else if (error instanceof ProviderTransportError && error.status !== undefined) {
        return { status: error.status, body: new Uint8Array(), retryAfterMs: parseRetryAfter(header(error.headers ?? {}, 'retry-after')), error: 'interrupted' };
      } else return emptyExchange('request');
    }
    const retryAfterMs = parseRetryAfter(header(response.headers, 'retry-after'));
    if (isTooLarge || response.body.length > this.maxResponseBytes)
      return { status: response.status, body: new Uint8Array(), retryAfterMs, error: 'tooLarge' };
    if (Buffer.from(response.body).includes(token)) return { ...emptyExchange('credential'), status: response.status, retryAfterMs };
    return { status: response.status, body: response.body, retryAfterMs };
  }
}

/** Read one Redis string value, distinguishing an absent key. */
export class GetKeyOperation implements Query<GetKeyInput, KeyLookup> {
  /** Bind the provider client. */ constructor(private readonly client: UpstashRedisClient) {}
  /** Return the generated Query contract. */ definition(): QueryDefinition { return GetKeyDefinition; }
  /** Classify provider outcomes consistently with the Go implementation. */
  async invoke(call: Call, input: GetKeyInput): Promise<QueryAttempt<KeyLookup>> {
    if (!input || typeof input.key !== 'string' || !input.key || Buffer.byteLength(input.key) > 512 || input.key.includes('\0'))
      return terminal('defect', 'VALIDATION', 'Redis key is invalid');
    const exchange = await this.client.readKey(call, input.key);
    if (exchange.error === 'credential') return terminal('defect', 'AUTHENTICATION', 'Upstash token is unavailable or invalid');
    if (exchange.error === 'request') return retry('TRANSPORT', 'Upstash request failed');
    if (exchange.status === 429) return retry('RATE_LIMIT', 'Upstash rate limited the request', exchange.retryAfterMs);
    if (exchange.status === 408 || exchange.status >= 500) return retry('AVAILABILITY', 'Upstash is temporarily unavailable', exchange.retryAfterMs);
    if (exchange.error === 'interrupted' && exchange.status === 200) return retry('TRANSPORT', 'Upstash response was interrupted');
    if (exchange.status !== 200) return terminal('providerRejected', 'PROVIDER_REJECTION', `Upstash rejected HTTP ${exchange.status}`);
    if (exchange.error === 'tooLarge') return terminal('invalidResponse', 'RESPONSE_TOO_LARGE', 'Upstash response exceeded the configured limit');
    let decoded: unknown;
    try { decoded = JSON.parse(Buffer.from(exchange.body).toString('utf8')) as unknown; }
    catch { return terminal('invalidResponse', 'PROTOCOL', 'Upstash returned invalid JSON'); }
    if (!isObject(decoded) || Object.keys(decoded).length !== 1) return terminal('invalidResponse', 'PROTOCOL', 'Upstash returned invalid JSON');
    if (typeof decoded.error === 'string') return terminal('providerRejected', 'PROVIDER_REJECTION', 'Upstash rejected the GET command');
    if (!Object.hasOwn(decoded, 'result') || (decoded.result !== null && typeof decoded.result !== 'string'))
      return terminal('invalidResponse', 'PROTOCOL', 'Upstash returned invalid JSON');
    if (decoded.result === null) return newQueryBranch('missing', { key: input.key, value: '', exists: false });
    return newQueryBranch('found', { key: input.key, value: decoded.result as string, exists: true });
  }
}
function isObject(value: unknown): value is Record<string, unknown> { return typeof value === 'object' && value !== null && !Array.isArray(value); }
function emptyExchange(error: NonNullable<Exchange['error']>): Exchange { return { status: 0, body: new Uint8Array(), retryAfterMs: 0, error }; }
function failure(kind: Failure['kind'], message: string): Failure { return { provider: 'upstash-redis', operation: 'getKey', kind, message }; }
function terminal(branch: string, kind: Failure['kind'], message: string): QueryAttempt<KeyLookup> { return newQueryBranch(branch, emptyLookup(), {}, failure(kind, message)); }
function retry(kind: Failure['kind'], message: string, delay = 0): QueryAttempt<KeyLookup> { return newQueryRetry(failure(kind, message), delay); }
function header(headers: ProviderResponse['headers'], name: string): string {
  const entry = Object.entries(headers).find(([key]) => key.toLowerCase() === name.toLowerCase())?.[1];
  return Array.isArray(entry) ? entry[0] ?? '' : entry ?? '';
}

const emptyWrite: KeyWrite = { key: '' };
const emptyDeletion: KeyDeletion = { key: '', existed: false };
const emptyKeys: KeyList = { keys: [] };
const emptyLength: ListLength = { key: '', length: 0 };
const emptyInfo: DatabaseInfo = { report: '' };
const emptyPush: ListPush = { key: '', length: 0 };
const emptyPublication: MessagePublication = { channel: '', subscribers: 0 };

type Document = Record<string, unknown>;
type Command = readonly (string | number)[];
const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);

/** Replace a Redis string with an optional absolute expiration. */
export class SetKeyOperation implements Mutation<SetKeyInput, KeyWrite> {
  /** Bind the provider client. */ constructor(private readonly client: UpstashRedisClient) {}
  /** Return the safe Mutation contract. */ definition(): MutationDefinition { return SetKeyDefinition; }
  /** Keep the call identity stable across attempts. */ idempotencyKey(callId: string): string { return callId; }

  /** Send SET with EXAT only when a positive timestamp is given. */
  async invoke(call: Call, input: SetKeyInput): Promise<MutationAttempt<KeyWrite>> {
    const operation = 'setKey';
    const expiration = input.expireAtUnixSeconds ?? 0;
    if (!validKey(input.key) || !isValidUTF8(input.value) || !Number.isSafeInteger(expiration) || expiration < 0) {
      return mutationFailure(operation, emptyWrite, 'defect', 'VALIDATION', 'Redis key, value, or lifetime is invalid');
    }
    const args: (string | number)[] = ['SET', input.key, input.value];
    if (expiration > 0) args.push('EXAT', expiration);
    return safeMutation(this.client, call, operation, args, 'set', emptyWrite, value => {
      if (value !== 'OK') throw new TypeError('Upstash did not confirm SET');
      return { key: input.key };
    });
  }
}

/** Remove a Redis key and report whether it existed at dispatch. */
export class DeleteKeyOperation implements Mutation<DeleteKeyInput, KeyDeletion> {
  /** Bind the provider client. */ constructor(private readonly client: UpstashRedisClient) {}
  /** Return the safe Mutation contract. */ definition(): MutationDefinition { return DeleteKeyDefinition; }
  /** Keep the call identity stable across attempts. */ idempotencyKey(callId: string): string { return callId; }

  /** Dispatch DEL for one exact key. */
  async invoke(call: Call, input: DeleteKeyInput): Promise<MutationAttempt<KeyDeletion>> {
    const operation = 'deleteKey';
    if (!validKey(input.key)) return mutationFailure(operation, emptyDeletion, 'defect', 'VALIDATION', 'Redis key is invalid');
    return safeMutation(this.client, call, operation, ['DEL', input.key], 'deleted', emptyDeletion,
      value => ({ key: input.key, existed: redisInteger(value, 0, 1) === 1 }));
  }
}

/** List Redis keys matching a glob pattern. */
export class ListKeysOperation implements Query<ListKeysInput, KeyList> {
  /** Bind the provider client. */ constructor(private readonly client: UpstashRedisClient) {}
  /** Return the Query contract. */ definition(): QueryDefinition { return ListKeysDefinition; }

  /** Use the wildcard pattern for a blank input. */
  async invoke(call: Call, input: ListKeysInput): Promise<QueryAttempt<KeyList>> {
    const operation = 'listKeys';
    const pattern = input.pattern || '*';
    if (!validKey(pattern)) return queryFailure(operation, emptyKeys, 'defect', 'VALIDATION', 'Redis pattern is invalid');
    return query(this.client, call, operation, ['KEYS', pattern], 'listed', emptyKeys, value => {
      if (!Array.isArray(value)) throw new TypeError('Upstash returned a non-array KEYS result');
      return { keys: value.map(redisString) };
    });
  }
}

/** Read the number of elements in a Redis list. */
export class GetListLengthOperation implements Query<GetListLengthInput, ListLength> {
  /** Bind the provider client. */ constructor(private readonly client: UpstashRedisClient) {}
  /** Return the Query contract. */ definition(): QueryDefinition { return GetListLengthDefinition; }

  /** Run LLEN and return zero for a missing list. */
  async invoke(call: Call, input: GetListLengthInput): Promise<QueryAttempt<ListLength>> {
    const operation = 'getListLength';
    if (!validKey(input.key)) return queryFailure(operation, emptyLength, 'defect', 'VALIDATION', 'Redis key is invalid');
    return query(this.client, call, operation, ['LLEN', input.key], 'found', emptyLength,
      value => ({ key: input.key, length: redisInteger(value) }));
  }
}

/** Read the bounded Redis INFO report. */
export class GetInfoOperation implements Query<GetInfoInput, DatabaseInfo> {
  /** Bind the provider client. */ constructor(private readonly client: UpstashRedisClient) {}
  /** Return the Query contract. */ definition(): QueryDefinition { return GetInfoDefinition; }

  /** Run INFO and return the report text. */
  async invoke(call: Call, input: GetInfoInput): Promise<QueryAttempt<DatabaseInfo>> {
    const operation = 'getInfo';
    if (!isObject(input)) return queryFailure(operation, emptyInfo, 'defect', 'VALIDATION', 'Redis INFO input is invalid');
    return query(this.client, call, operation, ['INFO'], 'found', emptyInfo, value => ({ report: redisString(value) }));
  }
}

/** Push a string onto a Redis list with a bounded number of sends. */
export class PushListItemOperation implements Mutation<PushListItemInput, ListPush> {
  /** Bind the provider client. */ constructor(private readonly client: UpstashRedisClient) {}
  /** Return the limited Mutation contract. */ definition(): MutationDefinition { return PushListItemDefinition; }
  /** Identify one logical push across attempts. */ idempotencyKey(callId: string): string { return callId; }

  /** Push to the right by default or to the left when selected. */
  async invoke(call: Call, input: PushListItemInput): Promise<MutationAttempt<ListPush>> {
    const operation = 'pushListItem';
    if (!validKey(input.key) || !isValidUTF8(input.value) || !['', 'left', 'right'].includes(input.direction)) {
      return mutationFailure(operation, emptyPush, 'defect', 'VALIDATION', 'Redis key, value, or direction is invalid');
    }
    const command = input.direction === 'left' ? 'LPUSH' : 'RPUSH';
    return limitedMutation(this.client, call, this.definition(), operation, [command, input.key, input.value],
      'pushed', emptyPush, value => ({ key: input.key, length: redisInteger(value, 1) }));
  }
}

/** Publish one Redis message with a bounded number of sends. */
export class PublishMessageOperation implements Mutation<PublishMessageInput, MessagePublication> {
  /** Bind the provider client. */ constructor(private readonly client: UpstashRedisClient) {}
  /** Return the limited Mutation contract. */ definition(): MutationDefinition { return PublishMessageDefinition; }
  /** Identify one logical publication across attempts. */ idempotencyKey(callId: string): string { return callId; }

  /** Publish to the exact channel and return the subscriber count. */
  async invoke(call: Call, input: PublishMessageInput): Promise<MutationAttempt<MessagePublication>> {
    const operation = 'publishMessage';
    if (!validKey(input.channel) || !isValidUTF8(input.message)) {
      return mutationFailure(operation, emptyPublication, 'defect', 'VALIDATION', 'Redis channel or message is invalid');
    }
    return limitedMutation(this.client, call, this.definition(), operation, ['PUBLISH', input.channel, input.message],
      'published', emptyPublication, value => ({ channel: input.channel, subscribers: redisInteger(value) }));
  }
}

async function query<Output>(
  client: UpstashRedisClient, call: Call, operation: string, args: Command, success: string,
  empty: Output, decode: (value: unknown) => Output,
): Promise<QueryAttempt<Output>> {
  const response = await client.command(call, args);
  if (response.error === 'credential') return queryFailure(operation, empty, 'defect', 'AUTHENTICATION', 'Upstash token is unavailable');
  const retryKind = transientStatus(response.status);
  if (retryKind) return newQueryRetry(commandFailure(operation, retryKind), response.retryAfterMs);
  if (response.error && response.error !== 'tooLarge') return newQueryRetry(commandFailure(operation, 'TRANSPORT'));
  if (response.status !== 200) return queryFailure(operation, empty, 'providerRejected', 'PROVIDER_REJECTION', `Upstash rejected HTTP ${response.status}`);
  if (response.error === 'tooLarge') return queryFailure(operation, empty, 'invalidResponse', 'RESPONSE_TOO_LARGE', 'Upstash response exceeded the configured limit');
  const document = parseDocument(response.body);
  if (isRejection(document)) return queryFailure(operation, empty, 'providerRejected', 'PROVIDER_REJECTION', 'Upstash rejected the Redis command');
  try { return newQueryBranch(success, decode(result(document))); }
  catch { return queryFailure(operation, empty, 'invalidResponse', 'PROTOCOL', 'Upstash returned an invalid Redis result'); }
}

async function safeMutation<Output>(
  client: UpstashRedisClient, call: Call, operation: string, args: Command, success: string,
  empty: Output, decode: (value: unknown) => Output,
): Promise<MutationAttempt<Output>> {
  const response = await client.command(call, args);
  if (response.error === 'credential') {
    if (response.status) return mutationRetry(operation, 'PROTOCOL');
    return mutationFailure(operation, empty, 'defect', 'AUTHENTICATION', 'Upstash token is unavailable');
  }
  const retryKind = transientStatus(response.status);
  if (retryKind) return mutationRetry(operation, retryKind, response.retryAfterMs);
  if (response.error && response.error !== 'tooLarge') return mutationRetry(operation, 'TRANSPORT');
  const document = parseDocument(response.body);
  if (response.status !== 200) {
    if (refusalStatuses.has(response.status) && isRejection(document)) {
      return mutationFailure(operation, empty, 'providerRejected', 'PROVIDER_REJECTION', `Upstash rejected HTTP ${response.status}`);
    }
    return mutationRetry(operation, 'AVAILABILITY', response.retryAfterMs);
  }
  if (response.error === 'tooLarge') return mutationRetry(operation, 'RESPONSE_TOO_LARGE');
  if (isRejection(document)) return mutationFailure(operation, empty, 'providerRejected', 'PROVIDER_REJECTION', 'Upstash rejected the Redis command');
  return mutationResult(operation, success, document, decode);
}

async function limitedMutation<Output>(
  client: UpstashRedisClient, call: Call, definition: MutationDefinition, operation: string, args: Command,
  success: string, empty: Output, decode: (value: unknown) => Output,
): Promise<MutationAttempt<Output>> {
  let fence: Fence;
  try { fence = newFence(call, 30_000, { maxSends: call.maxSendsOverride ?? definitionMaxSends(definition) }); }
  catch { return mutationFailure(operation, empty, 'defect', 'LOCAL_DEFECT', 'Redis dispatch fence could not be initialized'); }
  const decision = fence.decide();
  if (decision.kind === 'failClosed') return mutationRetry(operation, 'AVAILABILITY');
  if (decision.kind === 'readBackRequired') {
    return newMutationUncertain(empty, commandFailure(operation, 'TRANSPORT', 'Redis command may have taken effect but could not be confirmed'));
  }
  let response: Exchange;
  try { response = await fence.dispatch(signal => client.command(call, args, signal)); }
  catch (error) {
    if (!(error instanceof CheckpointError || error instanceof DispatchNotAllowedError || error instanceof InsufficientTimeError ||
          error instanceof AggregateError || error instanceof Error && error.name === 'TimeoutError')) throw error;
    return mutationRetry(operation, 'AVAILABILITY');
  }
  if (response.status === 429 || response.status === 503) {
    try { await fence.recordCanResend(); }
    catch { return mutationRetry(operation, 'AVAILABILITY'); }
    return mutationRetry(operation, response.status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY', response.retryAfterMs);
  }
  if (response.error || response.status === 408 || response.status >= 500) {
    return mutationRetry(operation, 'AVAILABILITY', response.retryAfterMs);
  }
  const document = parseDocument(response.body);
  const refused = response.status === 200 ? isRejection(document) : isDefiniteHTTPRefusal(response.status, document);
  if (refused) {
    if (decision.priorSendUpperBound) return mutationRetry(operation, 'AVAILABILITY');
    try { await fence.recordCanResend(); }
    catch { return mutationRetry(operation, 'AVAILABILITY'); }
    return mutationFailure(operation, empty, 'providerRejected', 'PROVIDER_REJECTION', 'Upstash rejected the Redis command');
  }
  if (response.status !== 200) return mutationRetry(operation, 'AVAILABILITY');
  return mutationResult(operation, success, document, decode);
}

function mutationResult<Output>(operation: string, success: string, document: Document, decode: (value: unknown) => Output): MutationAttempt<Output> {
  try { return newMutationBranch(success, decode(result(document))); }
  catch { return mutationRetry(operation, 'PROTOCOL'); }
}

function transientStatus(status: number): Failure['kind'] | undefined {
  if (status === 429) return 'RATE_LIMIT';
  if (status === 408 || status >= 500) return 'AVAILABILITY';
  return undefined;
}

function parseDocument(bytes: Uint8Array): Document {
  try {
    const document: unknown = JSON.parse(Buffer.from(bytes).toString('utf8'));
    return isObject(document) ? document : {};
  } catch { return {}; }
}

function result(document: Document): unknown {
  if (!Object.hasOwn(document, 'result') || Object.keys(document).length !== 1) throw new TypeError('Upstash omitted the command result');
  return document.result;
}

function isRejection(document: Document): boolean {
  return Object.keys(document).length === 1 && typeof document.error === 'string' && !!document.error.trim();
}

function isDefiniteHTTPRefusal(status: number, document: Document): boolean {
  if (!refusalStatuses.has(status)) return false;
  const fields = new Map(Object.entries(document).map(([key, value]) => [key.toLowerCase(), value]));
  const message = fields.get('error');
  return typeof message === 'string' && !!message.trim() && !fields.has('id') && !fields.has('result');
}

function validKey(value: string): boolean {
  return !!value && !value.includes('\0') && isValidUTF8(value) && Buffer.byteLength(value) <= 512;
}

function isValidUTF8(value: string): boolean {
  return !/[\uD800-\uDFFF]/u.test(value);
}

function redisInteger(value: unknown, minimum = 0, maximum = Number.MAX_SAFE_INTEGER): number {
  const number = value === null ? 0 : value;
  if (typeof number !== 'number' || !Number.isSafeInteger(number) || number < minimum || number > maximum) {
    throw new TypeError('Upstash returned an invalid Redis integer');
  }
  return number;
}

function redisString(value: unknown): string {
  if (value === null) return '';
  if (typeof value !== 'string') throw new TypeError('Upstash returned a non-string Redis result');
  return value;
}

function commandFailure(operation: string, kind: Failure['kind'], message = 'Upstash command could not be completed'): Failure {
  return { provider: 'upstash-redis', operation, kind, message };
}

function queryFailure<Output>(operation: string, value: Output, branch: string, kind: Failure['kind'], message: string): QueryAttempt<Output> {
  return newQueryBranch(branch, value, {}, commandFailure(operation, kind, message));
}

function mutationFailure<Output>(operation: string, value: Output, branch: string, kind: Failure['kind'], message: string): MutationAttempt<Output> {
  return newMutationBranch(branch, value, {}, commandFailure(operation, kind, message));
}

function mutationRetry<Output>(operation: string, kind: Failure['kind'], delay = 0): MutationAttempt<Output> {
  return newMutationRetry(commandFailure(operation, kind), delay);
}
