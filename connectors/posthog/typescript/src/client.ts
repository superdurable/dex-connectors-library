// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { createHash } from 'node:crypto';
import {
  ReauthorizationRequiredError, SecretString, newMutationBranch, newMutationRetry, newQueryBranch, newQueryRetry,
  type Call, type CredentialProvider, type Failure, type Mutation, type MutationAttempt,
  type Query, type QueryAttempt,
} from '@superdurable/connectors-sdk';
import { ConnectionNotSelectedError, CredentialBrokerRejectedError, ObjectNotFoundError } from '@superdurable/connectors-sdk/projectconfig';
import {
  BodyTooLargeError, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, validateBaseURL,
  type ProviderRequest, type ProviderResponse,
} from '@superdurable/connectors-sdk/providerhttp';
import { CaptureEventDefinition, ListInsightsDefinition, CreateAliasDefinition, IdentifyPersonDefinition, TrackPageViewDefinition, TrackScreenViewDefinition } from './generated/definitions.js';
import {
  isCredentialMaterialError,
  type CreateAliasInput, type IdentifyPersonInput, type TrackPageViewInput, type TrackScreenViewInput,
  type CaptureEventInput, type CapturedEvent, type Config, type Credentials, type InsightMetadata, type InsightsPage, type ListInsightsInput,
} from './generated/models.js';

const emptyEvent: CapturedEvent = { eventId: '', accepted: false };
const emptyPage: InsightsPage = { insights: [], hasMore: false, offset: 0, limit: 0 };

/** Injectable provider transport and clock for deterministic replay. */
export interface PostHogClientOptions {
  /** Provider sender; omitted uses the SDK's redirect-safe transport. */
  send?: (request: ProviderRequest) => Promise<ProviderResponse>;
  /** Clock for Retry-After dates. */
  now?: () => Date;
}

type Exchange = { response: ProviderResponse; tooLarge: boolean } | { transportFailure: true };

/** PostHog public capture and private insight API client. */
export class PostHogClient {
  /** Public event capture API base URL. */ readonly captureUrl: string;
  /** Private insight API base URL. */ readonly appUrl: string;
  /** Complete response bound in bytes. */ readonly maxResponseBytes: number;
  private readonly timeoutMs: number;
  private readonly credentials: CredentialProvider<Credentials>;
  private readonly send: (request: ProviderRequest) => Promise<ProviderResponse>;
  private readonly now: () => Date;

  /** Validate configuration without contacting the provider. */
  constructor(config: Config, credentials: CredentialProvider<Credentials>, options: PostHogClientOptions = {}) {
    if (!config || !credentials) throw new TypeError('PostHog configuration and credential source are required');
    this.captureUrl = validateBaseURL(config.captureUrl || 'https://us.i.posthog.com');
    this.appUrl = validateBaseURL(config.appUrl || 'https://us.posthog.com');
    this.timeoutMs = config.timeoutMs || 15_000;
    this.maxResponseBytes = config.maxResponseBytes || 2_097_152;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0 ||
      !Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0)
      throw new TypeError('PostHog timeout and response limit must be positive integers');
    this.credentials = credentials;
    this.send = options.send ?? sendProviderRequest;
    this.now = options.now ?? (() => new Date());
  }

  /** Bind a deduplicated event Mutation. */
  captureEvent(): CaptureEventOperation { return new CaptureEventOperation(this); }
  /** Bind the createAlias Mutation. */
  createAlias(): CreateAliasOperation { return new CreateAliasOperation(this); }
  /** Bind the identifyPerson Mutation. */
  identifyPerson(): IdentifyPersonOperation { return new IdentifyPersonOperation(this); }
  /** Bind the trackPageView Mutation. */
  trackPageView(): TrackPageViewOperation { return new TrackPageViewOperation(this); }
  /** Bind the trackScreenView Mutation. */
  trackScreenView(): TrackScreenViewOperation { return new TrackScreenViewOperation(this); }
  /** Bind a bounded saved insight Query. */
  listInsights(): ListInsightsOperation { return new ListInsightsOperation(this); }

  /** Resolve a project token for an individual provider attempt. */
  async projectToken(call: Call): Promise<string | undefined> {
    const resolution = await this.resolveProjectToken(call);
    return 'token' in resolution ? resolution.token : undefined;
  }

  /** Resolve a project token, reporting whether a failure may clear on a later attempt. */
  async resolveProjectToken(call: Call): Promise<{ token: string } | { isTransient: boolean }> {
    let credentials: Credentials;
    try {
      credentials = await this.credentials.resolve(call, call.context.cancellationSignal);
    } catch (error) {
      return { isTransient: !isTerminalCredentialError(error) };
    }
    const token = credentials.projectToken instanceof SecretString ? credentials.projectToken.reveal() : '';
    return token && isHeaderSafeCredential(token) ? { token } : { isTransient: false };
  }

  /** Resolve a scoped personal API key for an individual provider attempt. */
  async personalApiKey(call: Call): Promise<string | undefined> {
    const resolution = await this.resolvePersonalApiKey(call);
    return 'key' in resolution ? resolution.key : undefined;
  }

  /** Resolve a personal API key, reporting whether a failure may clear on a later attempt. */
  async resolvePersonalApiKey(call: Call): Promise<{ key: string } | { isTransient: boolean }> {
    let credentials: Credentials;
    try {
      credentials = await this.credentials.resolve(call, call.context.cancellationSignal);
    } catch (error) {
      return { isTransient: !isTerminalCredentialError(error) };
    }
    let key: string | undefined;
    try { key = credentials.personalApiKey?.reveal(); } catch { /* A wrongly typed key is unusable material. */ }
    return key && isHeaderSafeCredential(key) ? { key } : { isTransient: false };
  }

  /** Send one bounded provider request, preserving response status on body overflow. */
  async exchange(call: Call, method: 'GET' | 'POST', url: string,
    headers: Record<string, string>, body?: Uint8Array): Promise<Exchange> {
    const request: ProviderRequest = {
      url, method, headers, maxResponseBytes: this.maxResponseBytes, timeoutMs: this.timeoutMs,
      addressPolicy: url.startsWith('https://') ? 'publicHTTPS' : 'privateNetworkHTTP',
      signal: call.context.cancellationSignal,
      ...(body ? { body } : {}),
    };
    try { return { response: await this.send(request), tooLarge: false }; }
    catch (error) {
      if (error instanceof BodyTooLargeError && error.status !== undefined)
        return { response: { status: error.status, headers: error.headers ?? {}, body: new Uint8Array() }, tooLarge: true };
      return { transportFailure: true };
    }
  }

  /** Parse the provider's Retry-After header in milliseconds. */
  retryAfter(response: ProviderResponse): number {
    const entry = Object.entries(response.headers).find(([key]) => key.toLowerCase() === 'retry-after')?.[1];
    return parseRetryAfter(Array.isArray(entry) ? entry[0] ?? '' : entry ?? '', this.now());
  }
}

class CaptureOperation {
  /** Bind the provider client. */
  constructor(protected readonly client: PostHogClient) {}

  /** Derive Go's UUID-shaped SHA-256 identity from the Dex call ID. */
  idempotencyKey(callId: string): string {
    const hex = createHash('sha256').update(callId, 'utf8').digest('hex').slice(0, 32);
    return `${hex.slice(0, 8)}-${hex.slice(8, 12)}-${hex.slice(12, 16)}-${hex.slice(16, 20)}-${hex.slice(20)}`;
  }
}

/** Send a stable PostHog capture event. */
export class CaptureEventOperation extends CaptureOperation implements Mutation<CaptureEventInput, CapturedEvent> {
  /** Return the generated Mutation contract. */
  definition() { return CaptureEventDefinition; }

  /** Validate, submit, and classify one event with a stable timestamp. */
  async invoke(call: Call, input: CaptureEventInput): Promise<MutationAttempt<CapturedEvent>> {
    if (!input || !validText(input.event, 256) || (input.properties != null && !validProperties(input.properties))) {
      return eventFailure('captureEvent', 'defect', 'VALIDATION', 'event or event properties are invalid');
    }
    return capture(this.client, call, 'captureEvent', input.event, input.distinctId, input.timestamp, input.properties);
  }
}

/** Submit the PostHog createAlias event with a stable UUID. */
export class CreateAliasOperation extends CaptureOperation implements Mutation<CreateAliasInput, CapturedEvent> {
  /** Return the generated Mutation contract. */
  definition() { return CreateAliasDefinition; }

  /** Validate the operation input and send one provider attempt. */
  async invoke(call: Call, input: CreateAliasInput): Promise<MutationAttempt<CapturedEvent>> {
    if (!input || !validText(input.alias, 512) || input.alias === input.distinctId) {
      return eventFailure('createAlias', 'defect', 'VALIDATION', 'alias is invalid or equals the distinct ID');
    }
    return capture(this.client, call, 'createAlias', '$create_alias', input.distinctId, input.timestamp, { 'alias': input.alias });
  }
}

/** Submit the PostHog identifyPerson event with a stable UUID. */
export class IdentifyPersonOperation extends CaptureOperation implements Mutation<IdentifyPersonInput, CapturedEvent> {
  /** Return the generated Mutation contract. */
  definition() { return IdentifyPersonDefinition; }

  /** Validate the operation input and send one provider attempt. */
  async invoke(call: Call, input: IdentifyPersonInput): Promise<MutationAttempt<CapturedEvent>> {
    if (!input || !input.properties || !validProperties(input.properties) || Object.keys(input.properties).length < 1 || Object.keys(input.properties).length > 100) {
      return eventFailure('identifyPerson', 'defect', 'VALIDATION', 'person properties are empty or invalid');
    }
    return capture(this.client, call, 'identifyPerson', '$identify', input.distinctId, input.timestamp, { '$set': input.properties });
  }
}

/** Submit the PostHog trackPageView event with a stable UUID. */
export class TrackPageViewOperation extends CaptureOperation implements Mutation<TrackPageViewInput, CapturedEvent> {
  /** Return the generated Mutation contract. */
  definition() { return TrackPageViewDefinition; }

  /** Validate the operation input and send one provider attempt. */
  async invoke(call: Call, input: TrackPageViewInput): Promise<MutationAttempt<CapturedEvent>> {
    if (!input || !validPageURL(input.url)) {
      return eventFailure('trackPageView', 'defect', 'VALIDATION', 'page URL must be HTTPS without credentials, query, or fragment');
    }
    return capture(this.client, call, 'trackPageView', '$pageview', input.distinctId, input.timestamp, { '$current_url': input.url });
  }
}

/** Submit the PostHog trackScreenView event with a stable UUID. */
export class TrackScreenViewOperation extends CaptureOperation implements Mutation<TrackScreenViewInput, CapturedEvent> {
  /** Return the generated Mutation contract. */
  definition() { return TrackScreenViewDefinition; }

  /** Validate the operation input and send one provider attempt. */
  async invoke(call: Call, input: TrackScreenViewInput): Promise<MutationAttempt<CapturedEvent>> {
    if (!input || !validText(input.name, 256)) {
      return eventFailure('trackScreenView', 'defect', 'VALIDATION', 'screen name is invalid');
    }
    return capture(this.client, call, 'trackScreenView', '$screen', input.distinctId, input.timestamp, { '$screen_name': input.name });
  }
}

async function capture(client: PostHogClient, call: Call, operation: string, event: string,
  distinctId: string, eventTimestamp: string, properties: Record<string, unknown> | null | undefined): Promise<MutationAttempt<CapturedEvent>> {
  if (!validText(distinctId, 512) || call.idempotencyKey?.length !== 36) {
    return eventFailure(operation, 'defect', 'VALIDATION', 'distinct ID or stable call identity is invalid');
  }
  const timestamp = canonicalTimestamp(eventTimestamp);
  if (!timestamp) return eventFailure(operation, 'defect', 'VALIDATION', 'timestamp must be an RFC3339 instant');
  const resolution = await client.resolveProjectToken(call);
  if (!('token' in resolution)) {
    if (operation === 'captureEvent' && resolution.isTransient) return eventRetry(operation, 'AVAILABILITY', 'PostHog project token is temporarily unavailable');
    return eventFailure(operation, 'defect', 'AUTHENTICATION', 'PostHog project token is unavailable or invalid');
  }
  const token = resolution.token;
  let body: Uint8Array;
  try {
    const document = JSON.stringify({ token, event, distinct_id: distinctId, timestamp, uuid: call.idempotencyKey,
      ...(properties && Object.keys(properties).length ? { properties } : {}) });
    body = Buffer.from(document.replace(/[<>&\u2028\u2029]/g, character =>
      `\\u${character.charCodeAt(0).toString(16).padStart(4, '0')}`));
  } catch { return eventFailure(operation, 'defect', 'VALIDATION', 'event payload exceeds the limit'); }
  if (body.byteLength > 1 << 20) return eventFailure(operation, 'defect', 'VALIDATION', 'event payload exceeds the limit');
  const exchange = await client.exchange(call, 'POST', `${client.captureUrl}/i/v0/e/`,
    { Accept: 'application/json', 'Content-Type': 'application/json' }, body);
  if ('transportFailure' in exchange) return eventRetry(operation, 'TRANSPORT', 'PostHog capture response is unavailable');
  const { response, tooLarge } = exchange;
  const retryAfter = client.retryAfter(response);
  if (response.status === 429) return eventRetry(operation, 'RATE_LIMIT', 'PostHog rate limited capture', retryAfter);
  if (response.status === 408 || response.status >= 500) return eventRetry(operation, 'AVAILABILITY', 'PostHog capture is temporarily unavailable', retryAfter);
  if (response.status !== 200) {
    if (definiteRefusalStatuses.has(response.status) && (operation === 'captureEvent' ||
      (!tooLarge && response.body.byteLength <= client.maxResponseBytes && hasRefusalEvidence(response.body)))) {
      return eventFailure(operation, 'providerRejected', rejectionKind(response.status), `PostHog rejected capture with HTTP ${response.status}`);
    }
    return eventRetry(operation, 'AVAILABILITY', `PostHog capture outcome is unknown after HTTP ${response.status}`, retryAfter);
  }
  if (tooLarge || response.body.byteLength > client.maxResponseBytes)
    return eventRetry(operation, 'RESPONSE_TOO_LARGE', 'PostHog capture confirmation exceeded the limit');
  let answer: unknown;
  try { answer = JSON.parse(Buffer.from(response.body).toString('utf8')); }
  catch { return eventRetry(operation, 'PROTOCOL', 'PostHog capture confirmation is unusable'); }
  if (!isRecord(answer) || answer.status !== 'Ok') return eventRetry(operation, 'PROTOCOL', 'PostHog capture confirmation is unusable');
  if (answer.quota_limited !== undefined && answer.quota_limited !== null &&
    JSON.stringify(answer.quota_limited) !== '[]' && JSON.stringify(answer.quota_limited) !== '{}')
    return eventFailure(operation, 'quotaLimited', 'PROVIDER_REJECTION', 'PostHog reported an event quota limit');
  return newMutationBranch('accepted', { eventId: call.idempotencyKey, accepted: true });
}

/** List saved insight IDs and names for one PostHog project. */
export class ListInsightsOperation implements Query<ListInsightsInput, InsightsPage> {
  /** Bind the provider client. */ constructor(private readonly client: PostHogClient) {}
  /** Return the generated Query contract. */ definition() { return ListInsightsDefinition; }
  /** Validate, request, and classify one bounded insight page. */
  async invoke(call: Call, input: ListInsightsInput): Promise<QueryAttempt<InsightsPage>> {
    const offset = input?.offset ?? 0;
    if (!input || !Number.isSafeInteger(input.projectId) || input.projectId <= 0 ||
      !Number.isSafeInteger(offset) || offset < 0 ||
      !Number.isSafeInteger(input.limit ?? 0) || (input.limit ?? 0) < 0 || (input.limit ?? 0) > 100)
      return pageFailure('defect', 'VALIDATION', 'project ID, offset, or limit is invalid');
    const limit = input.limit || 20;
    const resolution = await this.client.resolvePersonalApiKey(call);
    if (!('key' in resolution)) {
      if (resolution.isTransient) return pageRetry('AVAILABILITY', 'PostHog personal API key is temporarily unavailable');
      return pageFailure('defect', 'AUTHENTICATION', 'PostHog personal API key is unavailable or invalid');
    }
    const key = resolution.key;
    const url = `${this.client.appUrl}/api/projects/${input.projectId}/insights/?limit=${limit}&offset=${offset}`;
    const exchange = await this.client.exchange(call, 'GET', url,
      { Accept: 'application/json', Authorization: `Bearer ${key}` });
    if ('transportFailure' in exchange) return pageRetry('TRANSPORT', 'PostHog insight response is unavailable');
    const { response, tooLarge } = exchange;
    const retryAfter = this.client.retryAfter(response);
    if (response.status === 429) return pageRetry('RATE_LIMIT', 'PostHog rate limited insight listing', retryAfter);
    if (response.status === 408 || response.status >= 500)
      return pageRetry('AVAILABILITY', 'PostHog insight listing is temporarily unavailable', retryAfter);
    if (response.status !== 200) return pageFailure('providerRejected', rejectionKind(response.status),
      `PostHog rejected insight listing with HTTP ${response.status}`);
    if (tooLarge || response.body.byteLength > this.client.maxResponseBytes)
      return pageFailure('invalidResponse', 'RESPONSE_TOO_LARGE', 'PostHog insight page exceeded the limit');
    let answer: unknown;
    try { answer = JSON.parse(Buffer.from(response.body).toString('utf8')); }
    catch { return pageFailure('invalidResponse', 'PROTOCOL', 'PostHog returned an invalid insight page'); }
    const page = decodePage(answer, offset, limit);
    if (!page) return pageFailure('invalidResponse', 'PROTOCOL', 'PostHog returned an invalid insight page');
    return newQueryBranch('listed', page);
  }
}

function validText(value: unknown, byteLimit: number): value is string {
  return typeof value === 'string' && !!value.trim() && !/[\uD800-\uDFFF]/u.test(value) &&
    Buffer.byteLength(value) <= byteLimit;
}

function validProperties(value: unknown): value is Record<string, string> {
  return isRecord(value) && Object.entries(value).every(([name, item]) =>
    validText(name, 128) && !name.startsWith('$') && !['token', 'api_key', 'password', 'secret'].includes(name.toLowerCase()) &&
    typeof item === 'string' && !/[\uD800-\uDFFF]/u.test(item) && Buffer.byteLength(item) <= 4096);
}

function validPageURL(value: unknown): value is string {
  if (typeof value !== 'string' || Buffer.byteLength(value) > 2048 || value !== value.trim() ||
      !/^https:\/\/[^/]+/.test(value)) return false;
  try {
    const url = new URL(value);
    const authority = value.slice('https://'.length).split(/[/?#]/, 1)[0];
    return !!url.hostname && !authority?.includes('@') && !url.search && !url.hash;
  } catch { return false; }
}

function hasRefusalEvidence(body: Uint8Array): boolean {
  let answer: unknown;
  try { answer = JSON.parse(Buffer.from(body).toString('utf8')); }
  catch { return false; }
  if (!isRecord(answer)) return false;
  const fields = [answer.error, answer.detail, answer.message];
  return fields.every(value => value == null || typeof value === 'string') &&
    fields.some(value => typeof value === 'string' && !!value.trim());
}

function canonicalTimestamp(value: string): string | undefined {
  if (typeof value !== 'string') return undefined;
  const match = /^(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)(?:[.,](\d+))?(Z|[+-]\d\d:\d\d)$/.exec(value);
  if (!match) return undefined;
  const local = match[1];
  const offset = match[3];
  if (!local || !offset) return undefined;
  const localMilliseconds = Date.parse(local + 'Z');
  const milliseconds = Date.parse(local + offset);
  if (!Number.isFinite(localMilliseconds) || !Number.isFinite(milliseconds) ||
      new Date(localMilliseconds).toISOString().slice(0, 19) !== local) return undefined;
  const fraction = (match[2] ?? '').slice(0, 9).replace(/0+$/, '');
  const utc = new Date(milliseconds).toISOString().replace(/\.000Z$/, '');
  if (!fraction && utc === '0001-01-01T00:00:00') return undefined;
  return utc + (fraction ? `.${fraction}` : '') + 'Z';
}

function decodePage(value: unknown, offset: number, limit: number): InsightsPage | undefined {
  if (!isRecord(value) || !Array.isArray(value.results) || value.results.length > limit ||
    (value.next !== undefined && value.next !== null && typeof value.next !== 'string')) return undefined;
  const insights: InsightMetadata[] = [];
  for (const raw of value.results) {
    if (!isRecord(raw) || !Number.isSafeInteger(raw.id) || (raw.id as number) <= 0 ||
      (raw.name !== undefined && raw.name !== null && typeof raw.name !== 'string')) return undefined;
    insights.push({ id: raw.id as number, name: typeof raw.name === 'string' ? raw.name : '' });
  }
  return { insights, hasMore: !!value.next, offset, limit };
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === 'object' && value !== null && !Array.isArray(value);
}
const definiteRefusalStatuses: ReadonlySet<number> = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);

/** Report a resolve failure no later attempt clears; every other resolve error is transient. */
function isTerminalCredentialError(error: unknown): boolean {
  return error instanceof ReauthorizationRequiredError || error instanceof ObjectNotFoundError
    || error instanceof ConnectionNotSelectedError || error instanceof CredentialBrokerRejectedError
    || isCredentialMaterialError(error);
}

function rejectionKind(status: number): Failure['kind'] {
  return status === 401 ? 'AUTHENTICATION' : status === 403 ? 'AUTHORIZATION' : 'PROVIDER_REJECTION';
}
function failure(operation: string, kind: Failure['kind'], message: string): Failure {
  return { kind, provider: 'posthog', operation, message };
}
function eventFailure(operation: string, branch: string, kind: Failure['kind'], message: string): MutationAttempt<CapturedEvent> {
  return newMutationBranch(branch, emptyEvent, {}, failure(operation, kind, message));
}
function eventRetry(operation: string, kind: Failure['kind'], message: string, after = 0): MutationAttempt<CapturedEvent> {
  return newMutationRetry(failure(operation, kind, message), after);
}
function pageFailure(branch: string, kind: Failure['kind'], message: string): QueryAttempt<InsightsPage> {
  return newQueryBranch(branch, emptyPage, {}, failure('listInsights', kind, message));
}
function pageRetry(kind: Failure['kind'], message: string, after = 0): QueryAttempt<InsightsPage> {
  return newQueryRetry(failure('listInsights', kind, message), after);
}
