// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { createHash } from 'node:crypto';
import {
  newMutationBranch,
  newMutationRetry,
  type Call,
  type Failure,
  type Mutation,
  type MutationAttempt,
  type MutationDefinition,
} from '@superdurable/connectors-sdk';
import {
  BodyTooLargeError,
  parseRetryAfter,
  sendProviderRequest,
  validateBaseURL,
  type ProviderRequest,
  type ProviderResponse,
} from '@superdurable/connectors-sdk/providerhttp';
import {
  SetUserPropertiesDefinition,
  SetAccountPropertiesDefinition,
  TrackEventDefinition,
} from './generated/definitions.js';
import type {
  Config,
  SetUserPropertiesInput,
  UserPropertiesResult,
  SetAccountPropertiesInput,
  AccountPropertiesResult,
  TrackEventInput,
  EventTracked,
} from './generated/models.js';

const defaultBaseURL = 'https://heapanalytics.com';
const emptyResult: UserPropertiesResult = { accepted: false };

/** Injectable provider sender for tests and local applications. */
export interface HeapClientOptions {
  /** Provider sender; omitted uses the SDK transport. */
  send?: (request: ProviderRequest) => Promise<ProviderResponse>;
}

/** Heap server-side API client for property updates and deduplicated events. */
export class HeapClient {
  private readonly baseURL: string;
  private readonly appID: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly send: (request: ProviderRequest) => Promise<ProviderResponse>;

  /** Validate provider configuration without contacting Heap. */
  constructor(config: Config, options: HeapClientOptions = {}) {
    if (!config || !isValidAppID(config.appId)) throw new TypeError('Heap appId must contain decimal digits');
    this.baseURL = validateBaseURL(config.baseUrl || defaultBaseURL);
    this.appID = config.appId;
    this.timeoutMs = config.timeoutMs || 15_000;
    this.maxResponseBytes = config.maxResponseBytes || 1_048_576;
    if (
      !Number.isSafeInteger(this.timeoutMs) ||
      this.timeoutMs <= 0 ||
      !Number.isSafeInteger(this.maxResponseBytes) ||
      this.maxResponseBytes <= 0
    )
      throw new TypeError('Heap request limits must be positive integers');
    this.send = options.send ?? sendProviderRequest;
  }

  /** Bind the property update Mutation. */
  setUserProperties(): SetUserPropertiesOperation {
    return new SetUserPropertiesOperation(this);
  }

  /** Bind absolute account-property updates. */
  setAccountProperties(): SetAccountPropertiesOperation {
    return new SetAccountPropertiesOperation(this);
  }

  /** Bind server-side event tracking. */
  trackEvent(): TrackEventOperation {
    return new TrackEventOperation(this);
  }

  /** Send one bounded Heap request. The default endpoint updates user properties. */
  async post(
    call: Call,
    body: Uint8Array,
    path:
      '/api/add_user_properties' | '/api/add_account_properties' | '/api/track' = '/api/add_user_properties',
  ): Promise<{ response: ProviderResponse; tooLarge: boolean } | undefined> {
    const request: ProviderRequest = {
      url: `${this.baseURL}${path}`,
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
      body,
      maxResponseBytes: this.maxResponseBytes,
      timeoutMs: this.timeoutMs,
      addressPolicy: this.baseURL.startsWith('https://') ? 'publicHTTPS' : 'privateNetworkHTTP',
      signal: call.context.cancellationSignal,
    };
    try {
      return { response: await this.send(request), tooLarge: false };
    } catch (error) {
      if (error instanceof BodyTooLargeError && error.status !== undefined)
        return {
          response: { status: error.status, headers: error.headers ?? {}, body: new Uint8Array() },
          tooLarge: true,
        };
      return undefined;
    }
  }

  /** Return the environment ID without credentials. */
  get appId(): string {
    return this.appID;
  }
  /** Return the configured response bound. */
  get responseLimit(): number {
    return this.maxResponseBytes;
  }
}

const definiteRefusalStatuses: ReadonlySet<number> = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);

function isValidAppID(value: unknown): value is string {
  return typeof value === 'string' && value.length > 0 && value.length <= 32 && /^[0-9]+$/.test(value);
}
function utf8Length(value: unknown): number | undefined {
  if (typeof value !== 'string') return undefined;
  for (let index = 0; index < value.length; index++) {
    const point = value.codePointAt(index);
    if (point === undefined || (point >= 0xd800 && point <= 0xdfff)) return undefined;
    if (point > 0xffff) index++;
  }
  return Buffer.byteLength(value, 'utf8');
}
function header(headers: ProviderResponse['headers'], name: string): string {
  const entry = Object.entries(headers).find(([key]) => key.toLowerCase() === name)?.[1];
  return Array.isArray(entry) ? (entry[0] ?? '') : (entry ?? '');
}

type OperationName = 'setUserProperties' | 'setAccountProperties' | 'trackEvent';

function validName(value: unknown, limit: number): value is string {
  const size = utf8Length(value);
  return (
    typeof value === 'string' && size !== undefined && size <= limit && /[^\p{White_Space}]/u.test(value)
  );
}
function validProperties(value: unknown, operation: OperationName): boolean {
  if (value == null) return operation === 'trackEvent';
  if (typeof value !== 'object' || Array.isArray(value)) return false;
  const entries = Object.entries(value);
  if (entries.length > 50 || (entries.length === 0 && operation !== 'trackEvent')) return false;
  return entries.every(([key, property]) => {
    const size = utf8Length(property);
    if (!validName(key, 1023) || size === undefined || size >= 1024) return false;
    if (operation === 'trackEvent') return !['user_id', 'session_id', 'screen_name'].includes(key);
    return operation !== 'setUserProperties' || key.toLowerCase() !== 'id';
  });
}
function validTimestamp(value: unknown): boolean {
  if (value === '' || value === undefined) return true;
  if (typeof value !== 'string') return false;
  const parts =
    /^([0-9]{4})-([0-9]{2})-([0-9]{2})T([0-9]{1,2}):([0-9]{2}):([0-9]{2})(?:[.,][0-9]+)?(?:Z|[+-]([0-9]{2}):([0-9]{2}))$/.exec(
      value,
    );
  if (!parts) return false;
  const year = Number(parts[1]),
    month = Number(parts[2]),
    day = Number(parts[3]);
  const leap = year % 4 === 0 && (year % 100 !== 0 || year % 400 === 0);
  const days = [31, leap ? 29 : 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
  return (
    day >= 1 &&
    day <= (days[month - 1] ?? 0) &&
    Number(parts[4]) < 24 &&
    Number(parts[5]) < 60 &&
    Number(parts[6]) < 60 &&
    Number(parts[7] ?? 0) <= 24 &&
    Number(parts[8] ?? 0) <= 60
  );
}
function definiteRefusal(body: Uint8Array): boolean {
  try {
    const error: unknown = JSON.parse(Buffer.from(body).toString('utf8'));
    if (!error || typeof error !== 'object' || Array.isArray(error)) return false;
    const entries = Object.entries(error);
    return (
      entries.length === 1 &&
      entries[0]![0].toLowerCase() === 'error' &&
      typeof entries[0]![1] === 'string' &&
      entries[0]![1].length > 0
    );
  } catch {
    return false;
  }
}

function failure(operation: OperationName, kind: Failure['kind'], message: string): Failure {
  return { provider: 'heap', operation, kind, message };
}
function invalid(operation: OperationName, message: string): MutationAttempt<UserPropertiesResult> {
  return newMutationBranch('defect', emptyResult, {}, failure(operation, 'VALIDATION', message));
}

async function sendAcceptance(
  client: HeapClient,
  call: Call,
  operation: OperationName,
  document: Record<string, unknown>,
): Promise<MutationAttempt<UserPropertiesResult>> {
  // Go applies HTML escaping before the payload size check.
  const serialized = JSON.stringify(document).replace(
    /[<>&\u2028\u2029]/g,
    (c) => '\\u' + c.charCodeAt(0).toString(16).padStart(4, '0'),
  );
  const body = Buffer.from(serialized);
  if (body.length > 65536) return invalid(operation, 'Heap payload exceeds the limit');
  const paths = {
    setUserProperties: '/api/add_user_properties',
    setAccountProperties: '/api/add_account_properties',
    trackEvent: '/api/track',
  } as const;
  const exchange = await client.post(call, body, paths[operation]);
  if (!exchange) return newMutationRetry(failure(operation, 'TRANSPORT', 'Heap response is unavailable'), 0);
  const { response, tooLarge } = exchange;
  const delay = parseRetryAfter(header(response.headers, 'retry-after'), new Date());
  if (response.status === 429)
    return newMutationRetry(failure(operation, 'RATE_LIMIT', 'Heap rate limited the request'), delay);
  if (response.status === 408 || response.status >= 500)
    return newMutationRetry(failure(operation, 'AVAILABILITY', 'Heap is temporarily unavailable'), delay);
  const exceeded = tooLarge || response.body.byteLength > client.responseLimit;
  if (response.status !== 200) {
    if (
      definiteRefusalStatuses.has(response.status) &&
      (operation === 'setUserProperties' || (!exceeded && definiteRefusal(response.body)))
    )
      return newMutationBranch(
        'providerRejected',
        emptyResult,
        {},
        failure(operation, 'PROVIDER_REJECTION', `Heap rejected HTTP ${response.status}`),
      );
    return newMutationRetry(failure(operation, 'AVAILABILITY', 'Heap write outcome is unknown'), delay);
  }
  if (exceeded)
    return newMutationRetry(
      failure(operation, 'RESPONSE_TOO_LARGE', 'Heap confirmation exceeded the limit'),
      0,
    );
  return newMutationBranch(operation === 'trackEvent' ? 'tracked' : 'accepted', { accepted: true });
}

/** Overwrite absolute string properties for a stable Heap user. */
export class SetUserPropertiesOperation implements Mutation<SetUserPropertiesInput, UserPropertiesResult> {
  /** Bind one Heap client. */ constructor(private readonly client: HeapClient) {}
  /** Return the generated Mutation contract. */ definition(): MutationDefinition {
    return SetUserPropertiesDefinition;
  }
  /** Derive a stable key from the Dex call ID. */
  idempotencyKey(callId: string): string {
    return createHash('sha256').update(callId).digest('hex');
  }
  /** Overwrite absolute string properties for a stable Heap user. */
  async invoke(call: Call, input: SetUserPropertiesInput): Promise<MutationAttempt<UserPropertiesResult>> {
    if (!input || !validName(input.identity, 255) || !validProperties(input.properties, 'setUserProperties'))
      return invalid('setUserProperties', 'Invalid Heap input');
    return sendAcceptance(this.client, call, 'setUserProperties', {
      app_id: this.client.appId,
      identity: input.identity,
      properties: input.properties,
    });
  }
}

/** Overwrite absolute string properties for a Heap account. */
export class SetAccountPropertiesOperation implements Mutation<
  SetAccountPropertiesInput,
  AccountPropertiesResult
> {
  /** Bind one Heap client. */ constructor(private readonly client: HeapClient) {}
  /** Return the generated Mutation contract. */ definition(): MutationDefinition {
    return SetAccountPropertiesDefinition;
  }
  /** Derive a stable key from the Dex call ID. */
  idempotencyKey(callId: string): string {
    return createHash('sha256').update(callId).digest('hex');
  }
  /** Overwrite absolute string properties for a Heap account. */
  async invoke(
    call: Call,
    input: SetAccountPropertiesInput,
  ): Promise<MutationAttempt<AccountPropertiesResult>> {
    if (
      !input ||
      !validName(input.accountId, 255) ||
      !validProperties(input.properties, 'setAccountProperties')
    )
      return invalid('setAccountProperties', 'Invalid Heap input');
    return sendAcceptance(this.client, call, 'setAccountProperties', {
      app_id: this.client.appId,
      account_id: input.accountId,
      properties: input.properties,
    });
  }
}

/** Track one event with a provider deduplication key stable across retries. */
export class TrackEventOperation implements Mutation<TrackEventInput, EventTracked> {
  /** Bind one Heap client. */ constructor(private readonly client: HeapClient) {}
  /** Return the generated Mutation contract. */ definition(): MutationDefinition {
    return TrackEventDefinition;
  }
  /** Derive a stable key from the Dex call ID. */
  idempotencyKey(callId: string): string {
    return createHash('sha256').update(callId).digest('hex');
  }
  /** Track one event with a provider deduplication key stable across retries. */
  async invoke(call: Call, input: TrackEventInput): Promise<MutationAttempt<EventTracked>> {
    if (
      !input ||
      !validName(input.identity, 255) ||
      !validProperties(input.properties, 'trackEvent') ||
      !validName(input.event, 1024) ||
      !validTimestamp(input.timestamp)
    )
      return invalid('trackEvent', 'Invalid Heap input');
    const document: Record<string, unknown> = {
      app_id: this.client.appId,
      identity: input.identity,
      event: input.event,
    };
    if (input.timestamp) document.timestamp = input.timestamp;
    if (input.properties && Object.keys(input.properties).length) document.properties = input.properties;
    document.idempotency_key = call.idempotencyKey ?? '';
    return sendAcceptance(this.client, call, 'trackEvent', document);
  }
}
