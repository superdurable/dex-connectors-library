// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { SecretString, newMutationBranch, newMutationRetry, newQueryBranch, newQueryRetry, type Call, type CredentialProvider, type Failure, type Mutation, type MutationAttempt, type MutationDefinition, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, encodeQueryValues, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { z } from 'zod';
import { QueryChartDefinition, GetActiveUserCountsDefinition, GetUserActivityDefinition, UnsetUserPropertyDefinition, TrackEventDefinition, IdentifyUserDefinition, SearchUsersDefinition } from './generated/definitions.js';
import type { Config, Credentials, ActiveUserCounts, ActiveUserCountsInput, ChartResult, GetUserActivityInput, IdentifiedUser, IdentifyUserInput, QueryChartInput, SearchUsersInput, TrackEventInput, TrackedEvent, UnsetUserPropertyInput, UserActivity, UserSearchPage } from './generated/models.js';

const emptyUsers = (): UserSearchPage => ({ user: '', userIDs: [], matchType: '' });

/** Injectable provider sender for tests and local applications. */
export interface AmplitudeClientOptions {
  /** Provider sender; omitted uses the SDK transport. */ send?: (request: ProviderRequest) => Promise<ProviderResponse>;
}

interface Exchange {
  status: number;
  body: Uint8Array;
  retryAfterMs: number;
  error?: 'credential' | 'request' | 'tooLarge' | 'credentialEcho';
}

/** Authenticated Amplitude Dashboard and ingestion API client. */
export class AmplitudeClient {
  private readonly transport: AmplitudeTransport;

  /** Validate provider configuration without contacting Amplitude. */
  constructor(config: Config, credentials: CredentialProvider<Credentials>, options: AmplitudeClientOptions = {}) {
    this.transport = new AmplitudeTransport(config, credentials, options);
  }

  /** Bind the queryChart operation. */
  queryChart(): QueryChartOperation { return new QueryChartOperation(this.transport); }

  /** Bind the getActiveUserCounts operation. */
  getActiveUserCounts(): GetActiveUserCountsOperation { return new GetActiveUserCountsOperation(this.transport); }

  /** Bind the getUserActivity operation. */
  getUserActivity(): GetUserActivityOperation { return new GetUserActivityOperation(this.transport); }

  /** Bind the unsetUserProperty operation. */
  unsetUserProperty(): UnsetUserPropertyOperation { return new UnsetUserPropertyOperation(this.transport); }

  /** Bind the trackEvent operation. */
  trackEvent(): TrackEventOperation { return new TrackEventOperation(this.transport); }

  /** Bind the identifyUser operation. */
  identifyUser(): IdentifyUserOperation { return new IdentifyUserOperation(this.transport); }

  /** Bind the searchUsers Query. */ searchUsers(): SearchUsersOperation { return new SearchUsersOperation(this); }

  /** Resolve credentials and send one bounded user search. */
  async get(call: Call, user: string): Promise<Exchange> {
    return this.transport.getDashboard(call, '/api/2/usersearch', { user: [user] });
  }

}

class AmplitudeTransport {
  private readonly baseURL: string;
  private readonly ingestionURL: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly send: (request: ProviderRequest) => Promise<ProviderResponse>;

  constructor(config: Config, private readonly credentials: CredentialProvider<Credentials>, options: AmplitudeClientOptions) {
    if (!config || !credentials) throw new TypeError('Amplitude configuration and credentials are required');
    this.baseURL = validateBaseURL(config.baseUrl ?? 'https://amplitude.com').replace(/\/$/, '');
    this.ingestionURL = new Map([
      ['https://amplitude.com', 'https://api2.amplitude.com'],
      ['https://analytics.eu.amplitude.com', 'https://api.eu.amplitude.com'],
    ]).get(this.baseURL) ?? this.baseURL;
    this.timeoutMs = config.timeoutMs ?? 15_000;
    this.maxResponseBytes = config.maxResponseBytes ?? 1_048_576;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0 ||
      !Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0)
      throw new TypeError('Amplitude request limits must be positive integers');
    this.send = options.send ?? sendProviderRequest;
  }

  /** Resolve credentials and send a bounded Dashboard request. */
  async getDashboard(call: Call, path: string, parameters: Record<string, string[]>): Promise<Exchange> {
    const keys = await this.resolveKeys(call);
    if (!keys || !isHeaderSafeCredential(keys.apiKey) || !isHeaderSafeCredential(keys.secretKey) || keys.apiKey.includes(':'))
      return emptyExchange('credential');
    const authorization = Buffer.from(`${keys.apiKey}:${keys.secretKey}`).toString('base64');
    const query = encodeQueryValues(parameters);
    const exchange = await this.sendRequest(call, 'GET', this.baseURL + path + (query ? '?' + query : ''), {
      Authorization: `Basic ${authorization}`,
    });
    const body = Buffer.from(exchange.body);
    if (body.includes(keys.apiKey) || body.includes(keys.secretKey))
      return { ...exchange, body: new Uint8Array(), error: 'credentialEcho' };
    return exchange;
  }

  /** Send one bounded ingestion request to the configured region. */
  async postIngestion(call: Call, path: string, contentType: string, body: Uint8Array): Promise<Exchange> {
    return this.sendRequest(call, 'POST', this.ingestionURL + path, { 'Content-Type': contentType }, body);
  }

  /** Resolve the API key used by the ingestion endpoints. */
  async ingestionKey(call: Call): Promise<string | undefined> {
    const keys = await this.resolveKeys(call);
    return keys && isHeaderSafeCredential(keys.apiKey) ? keys.apiKey : undefined;
  }

  private async resolveKeys(call: Call): Promise<{ apiKey: string; secretKey: string } | undefined> {
    try {
      const credentials = await this.credentials.resolve(call, call.context.cancellationSignal);
      const apiKey = credentials.apiKey instanceof SecretString ? credentials.apiKey.reveal() : '';
      const secretKey = credentials.secretKey instanceof SecretString ? credentials.secretKey.reveal() : '';
      return apiKey && secretKey ? { apiKey, secretKey } : undefined;
    } catch { return undefined; }
  }

  private async sendRequest(call: Call, method: string, url: string, headers: Record<string, string>, body?: Uint8Array): Promise<Exchange> {
    const request: ProviderRequest = {
      url, method, headers: { Accept: 'application/json', ...headers },
      ...(body === undefined ? {} : { body }),
      maxResponseBytes: this.maxResponseBytes, timeoutMs: this.timeoutMs,
      addressPolicy: url.startsWith('https://') ? 'publicHTTPS' : 'privateNetworkHTTP',
      signal: call.context.cancellationSignal,
    };
    let response: ProviderResponse;
    let isTooLarge = false;
    try { response = await this.send(request); }
    catch (error) {
      if (error instanceof BodyTooLargeError && error.status !== undefined) {
        response = { status: error.status, headers: error.headers ?? {}, body: new Uint8Array() };
        isTooLarge = true;
      } else return emptyExchange('request');
    }
    const retryAfterMs = parseRetryAfter(header(response.headers, 'retry-after'));
    if (isTooLarge || response.body.length > this.maxResponseBytes)
      return { status: response.status, body: new Uint8Array(), retryAfterMs, error: 'tooLarge' };
    return { status: response.status, body: response.body, retryAfterMs };
  }
}

/** Search project users by Amplitude or external identity. */
export class SearchUsersOperation implements Query<SearchUsersInput, UserSearchPage> {
  /** Bind the provider client. */ constructor(private readonly client: AmplitudeClient) {}
  /** Return the generated Query definition. */ definition(): QueryDefinition { return SearchUsersDefinition; }
  /** Classify provider outcomes consistently with Go. */
  async invoke(call: Call, input: SearchUsersInput): Promise<QueryAttempt<UserSearchPage>> {
    if (!isValidUserSearch(input?.user))
      return terminal('defect', 'VALIDATION', 'user must contain 1–256 printable characters');
    const exchange = await this.client.get(call, input.user);
    if (exchange.error === 'credential') return terminal('defect', 'AUTHENTICATION', 'Amplitude credentials are unavailable or invalid');
    if (exchange.error === 'request') return retry('TRANSPORT', 'Amplitude request failed');
    if (exchange.status === 429) return retry('RATE_LIMIT', 'Amplitude rate limited the request', exchange.retryAfterMs);
    if (exchange.status === 408 || exchange.status >= 500) return retry('AVAILABILITY', 'Amplitude is temporarily unavailable', exchange.retryAfterMs);
    if (exchange.status !== 200) return terminal('providerRejected', 'PROVIDER_REJECTION', `Amplitude rejected HTTP ${exchange.status}`);
    if (exchange.error === 'tooLarge') return terminal('invalidResponse', 'RESPONSE_TOO_LARGE', 'Amplitude response exceeded the configured limit');
    if (exchange.error === 'credentialEcho') return terminal('invalidResponse', 'PROTOCOL', 'Amplitude response contained credentials');
    const users = decodeUsers(exchange.body, input.user);
    if (!users) return terminal('invalidResponse', 'PROTOCOL', 'Amplitude returned invalid user-search JSON');
    return newQueryBranch('searched', users);
  }
}

function isValidUserSearch(value: unknown): value is string {
  return typeof value === 'string' && value.length > 0 && value.trim() === value &&
    new TextEncoder().encode(value).length <= 256 &&
    [...value].every(character => character.codePointAt(0)! >= 0x20 && character.codePointAt(0)! !== 0x7f) &&
    !/(?:[\uD800-\uDBFF](?![\uDC00-\uDFFF])|(?<![\uD800-\uDBFF])[\uDC00-\uDFFF])/.test(value);
}
function emptyExchange(error: NonNullable<Exchange['error']>): Exchange { return { status: 0, body: new Uint8Array(), retryAfterMs: 0, error }; }
function failure(kind: Failure['kind'], message: string): Failure { return { provider: 'amplitude', operation: 'searchUsers', kind, message }; }
function terminal(branch: string, kind: Failure['kind'], message: string): QueryAttempt<UserSearchPage> { return newQueryBranch(branch, emptyUsers(), {}, failure(kind, message)); }
function retry(kind: Failure['kind'], message: string, delay = 0): QueryAttempt<UserSearchPage> { return newQueryRetry(failure(kind, message), delay); }
function header(headers: ProviderResponse['headers'], name: string): string {
  const entry = Object.entries(headers).find(([key]) => key.toLowerCase() === name.toLowerCase())?.[1];
  return Array.isArray(entry) ? entry[0] ?? '' : entry ?? '';
}
function isObject(value: unknown): value is Record<string, unknown> { return typeof value === 'object' && value !== null && !Array.isArray(value); }
function decodeUsers(body: Uint8Array, user: string): UserSearchPage | undefined {
  let raw: unknown;
  try { raw = JSON.parse(new TextDecoder('utf-8', { fatal: true }).decode(body)) as unknown; } catch { return undefined; }
  if (!isObject(raw) || !Array.isArray(raw.matches) || typeof raw.type !== 'string' || !raw.type) return undefined;
  const userIDs: string[] = [];
  for (const match of raw.matches) {
    if (!isObject(match) || typeof match.user_id !== 'string' || !match.user_id) return undefined;
    userIDs.push(match.user_id);
  }
  return { user, userIDs, matchType: raw.type };
}

/** Read a saved Amplitude chart's data. */
export class QueryChartOperation implements Query<QueryChartInput, ChartResult> {
  /** Bind the provider client. */ constructor(private readonly client: AmplitudeTransport) {}
  /** Return the saved chart Query definition. */ definition(): QueryDefinition { return QueryChartDefinition; }
  /** Return the compact data object or array. */
  async invoke(call: Call, input: QueryChartInput): Promise<QueryAttempt<ChartResult>> {
    const operation = 'queryChart';
    const zero: ChartResult = { chartID: '', dataJSON: '' };
    if (!/^[A-Za-z0-9_-]{1,128}$/.test(input.chartID))
      return queryBranch(operation, zero, 'defect', 'VALIDATION');
    const exchange = await this.client.getDashboard(call, `/api/3/chart/${input.chartID}/query`, {});
    const failure = dashboardFailure(operation, zero, exchange, true);
    if (failure) return failure;
    const dataJSON = chartData(exchange.body);
    return dataJSON === undefined ? queryBranch(operation, zero, 'invalidResponse', 'PROTOCOL') :
      newQueryBranch('found', { chartID: input.chartID, dataJSON });
  }
}

/** Read active or new user count series for a date range. */
export class GetActiveUserCountsOperation implements Query<ActiveUserCountsInput, ActiveUserCounts> {
  /** Bind the provider client. */ constructor(private readonly client: AmplitudeTransport) {}
  /** Return the user counts Query definition. */ definition(): QueryDefinition { return GetActiveUserCountsDefinition; }
  /** Validate the date range and return the provider count series. */
  async invoke(call: Call, input: ActiveUserCountsInput): Promise<QueryAttempt<ActiveUserCounts>> {
    const operation = 'getActiveUserCounts';
    const zero: ActiveUserCounts = { startDate: '', endDate: '', metric: '', intervalDays: 0, dates: [], series: [] };
    const metric = input.metric || 'active';
    const interval = input.intervalDays || 1;
    const span = parseDate(input.endDate, false) - parseDate(input.startDate, false);
    if (!(span >= 0 && span <= 366 * 86_400_000) || !['active', 'new'].includes(metric) || ![1, 7, 30].includes(interval))
      return queryBranch(operation, zero, 'defect', 'VALIDATION');
    const exchange = await this.client.getDashboard(call, '/api/2/users', {
      start: [input.startDate], end: [input.endDate], m: [metric], i: [String(interval)],
    });
    const failure = dashboardFailure(operation, zero, exchange);
    if (failure) return failure;
    const result = countSeriesSchema.safeParse(decodeJSON(exchange.body));
    if (!result.success) return queryBranch(operation, zero, 'invalidResponse', 'PROTOCOL');
    const { xValues: dates, series } = result.data.data;
    if (series.some(row => (row?.length ?? 0) !== dates.length))
      return queryBranch(operation, zero, 'invalidResponse', 'PROTOCOL');
    return newQueryBranch('counted', {
      startDate: input.startDate, endDate: input.endDate, metric, intervalDays: interval, dates,
      series: series.map(row => row?.map(count => count ?? 0) ?? []),
    });
  }
}

/** Read bounded activity counts and event names for an Amplitude user. */
export class GetUserActivityOperation implements Query<GetUserActivityInput, UserActivity> {
  /** Bind the provider client. */ constructor(private readonly client: AmplitudeTransport) {}
  /** Return the user activity Query definition. */ definition(): QueryDefinition { return GetUserActivityDefinition; }
  /** Validate the page selection and return an activity summary. */
  async invoke(call: Call, input: GetUserActivityInput): Promise<QueryAttempt<UserActivity>> {
    const operation = 'getUserActivity';
    const zero: UserActivity = { amplitudeID: '', userID: '', eventCount: 0, sessionCount: 0, returnedEvents: 0 };
    const limit = input.limit || 100;
    const offset = input.offset ?? 0;
    const direction = input.direction || 'latest';
    const digits = input.amplitudeID.replace(/^0+/, '');
    if (!/^[0-9]+$/.test(input.amplitudeID) || !digits || digits.length > 20 ||
      BigInt(digits) > 2n ** 64n - 1n || !Number.isInteger(limit) || limit < 1 || limit > 1000 ||
      !Number.isInteger(offset) || offset < 0 || offset > 1_000_000 || !['latest', 'earliest'].includes(direction))
      return queryBranch(operation, zero, 'defect', 'VALIDATION');
    const exchange = await this.client.getDashboard(call, '/api/2/useractivity', {
      user: [input.amplitudeID], offset: [String(offset)], limit: [String(limit)], direction: [direction],
    });
    const failure = dashboardFailure(operation, zero, exchange, true);
    if (failure) return failure;
    const result = activitySchema.safeParse(decodeJSON(exchange.body));
    if (!result.success) return queryBranch(operation, zero, 'invalidResponse', 'PROTOCOL');
    const { userData, events } = result.data;
    return newQueryBranch('found', {
      amplitudeID: input.amplitudeID, userID: userData.user_id ?? '', eventCount: userData.num_events ?? 0,
      sessionCount: userData.num_sessions ?? 0, returnedEvents: events.length,
      ...(events.length ? { eventTypes: events.map(event => event.event_type) } : {}),
    });
  }
}

/** Upload analytics events with a stable provider insert ID. */
export class TrackEventOperation implements Mutation<TrackEventInput, TrackedEvent> {
  /** Bind the provider client. */ constructor(private readonly client: AmplitudeTransport) {}
  /** Return the event upload Mutation definition. */ definition(): MutationDefinition { return TrackEventDefinition; }
  /** Use the Dex call ID as the provider deduplication key. */ idempotencyKey(callId: string): string { return callId; }
  /** Upload one event and preserve the insert ID on retry. */
  async invoke(call: Call, input: TrackEventInput): Promise<MutationAttempt<TrackedEvent>> {
    const operation = 'trackEvent';
    const zero: TrackedEvent = { userID: '', eventType: '', insertID: '' };
    const properties = Object.entries(input.eventProperties ?? {});
    if (!isValidUserSearch(input.userID) || Buffer.byteLength(input.userID) < 5 || !isValidUserSearch(input.eventType) ||
      properties.some(([name, value]) => !isValidUserSearch(name) || !isValidPropertyValue(value)))
      return mutationBranch(operation, zero, 'defect', 'VALIDATION');
    const apiKey = await this.client.ingestionKey(call);
    if (apiKey === undefined) return ingestionAuthFailure(operation, zero, call);
    const insertID = call.idempotencyKey ?? '';
    const event = {
      user_id: input.userID, event_type: input.eventType, insert_id: insertID,
      ...(properties.length ? { event_properties: Object.fromEntries(properties) } : {}),
    };
    const payload = Buffer.from(encodeProviderJSON({ api_key: apiKey, events: [event] }));
    if (payload.length > 1024 * 1024) return mutationBranch(operation, zero, 'defect', 'VALIDATION');
    const exchange = await this.client.postIngestion(call, '/2/httpapi', 'application/json', payload);
    const failure = ingestionFailure(operation, zero, call, exchange);
    if (failure) return failure;
    const response = decodeJSON(exchange.body);
    if (!isObject(response) || response.code !== 200 || response.events_ingested !== 1)
      return newMutationRetry(operationFailure(operation, 'PROTOCOL'));
    return newMutationBranch('tracked', { userID: input.userID, eventType: input.eventType, insertID },
      receipt(call, insertID));
  }
}

/** Absolutely replace an Amplitude user property with a string value. */
export class IdentifyUserOperation implements Mutation<IdentifyUserInput, IdentifiedUser> {
  /** Bind the provider client. */ constructor(private readonly client: AmplitudeTransport) {}
  /** Return the property replacement Mutation definition. */ definition(): MutationDefinition { return IdentifyUserDefinition; }
  /** Use the Dex call ID to identify retries of the replacement. */ idempotencyKey(callId: string): string { return callId; }
  /** Set the named property, including to an empty string. */
  invoke(call: Call, input: IdentifyUserInput): Promise<MutationAttempt<IdentifiedUser>> {
    return updateProperty(this.client, call, input, '$set', input.propertyValue);
  }
}

/** Remove an Amplitude user property from future events. */
export class UnsetUserPropertyOperation implements Mutation<UnsetUserPropertyInput, IdentifiedUser> {
  /** Bind the provider client. */ constructor(private readonly client: AmplitudeTransport) {}
  /** Return the property removal Mutation definition. */ definition(): MutationDefinition { return UnsetUserPropertyDefinition; }
  /** Use the Dex call ID to identify retries of the removal. */ idempotencyKey(callId: string): string { return callId; }
  /** Remove the named property through the Identify API. */
  invoke(call: Call, input: UnsetUserPropertyInput): Promise<MutationAttempt<IdentifiedUser>> {
    return updateProperty(this.client, call, input, '$unset', '-');
  }
}

function operationFailure(operation: string, kind: Failure['kind']): Failure {
  return { provider: 'amplitude', operation, kind, message: `Amplitude ${operation} failed: ${kind}` };
}

function queryBranch<Value>(operation: string, zero: Value, branch: string, kind: Failure['kind']): QueryAttempt<Value> {
  return newQueryBranch(branch, zero, {}, operationFailure(operation, kind));
}

function dashboardFailure<Value>(
  operation: string, zero: Value, exchange: Exchange, hasMissing = false,
): QueryAttempt<Value> | undefined {
  if (exchange.error === 'credential') return queryBranch(operation, zero, 'defect', 'AUTHENTICATION');
  if (exchange.error === 'request') return newQueryRetry(operationFailure(operation, 'TRANSPORT'));
  if (exchange.status === 429) return newQueryRetry(operationFailure(operation, 'RATE_LIMIT'), exchange.retryAfterMs);
  if (exchange.status === 408 || exchange.status >= 500)
    return newQueryRetry(operationFailure(operation, 'AVAILABILITY'), exchange.retryAfterMs);
  if (exchange.status === 404 && hasMissing) return newQueryBranch('missing', zero);
  if (exchange.status !== 200) return queryBranch(operation, zero, 'providerRejected', 'PROVIDER_REJECTION');
  if (exchange.error === 'tooLarge') return queryBranch(operation, zero, 'invalidResponse', 'RESPONSE_TOO_LARGE');
  if (exchange.error === 'credentialEcho') return queryBranch(operation, zero, 'invalidResponse', 'PROTOCOL');
  return undefined;
}

const utf8 = new TextDecoder('utf-8', { fatal: true });

function decodeJSON(body: Uint8Array): unknown {
  try { return JSON.parse(utf8.decode(body)) as unknown; } catch { return undefined; }
}

function chartData(body: Uint8Array): string | undefined {
  const document = decodeJSON(body);
  if (!isObject(document) || (!isObject(document.data) && !Array.isArray(document.data))) return undefined;
  // Preserve provider number and escape spellings when compacting valid JSON.
  const tokens = utf8.decode(body).match(/"(?:[^"\\]|\\.)*"|[{}[\]:,]|[^"{}[\]:, \t\r\n]+/g) ?? [];
  let depth = 0;
  let start = -1;
  let data: string | undefined;
  for (const [index, token] of tokens.entries()) {
    if (depth === 1 && token.startsWith('"') && tokens[index + 1] === ':' && JSON.parse(token) === 'data')
      start = index + 2;
    if (token === '{' || token === '[') depth++;
    if (token === '}' || token === ']') depth--;
    if (start >= 0 && index >= start && depth === 1 && (token === '}' || token === ']')) {
      data = tokens.slice(start, index + 1).join('');
      start = -1;
    }
  }
  return data;
}

function parseDate(value: string, separated: boolean): number {
  const match = (separated ? /^(\d{4})-(\d{2})-(\d{2})$/ : /^(\d{4})(\d{2})(\d{2})$/).exec(value);
  if (!match) return NaN;
  const date = new Date(`${match[1]}-${match[2]}-${match[3]}T00:00:00.000Z`);
  return Number.isNaN(date.getTime()) || date.toISOString().slice(0, 10) !== `${match[1]}-${match[2]}-${match[3]}` ?
    NaN : date.getTime();
}

const countSeriesSchema = z.object({ data: z.object({
  xValues: z.array(z.string().refine(value => !Number.isNaN(parseDate(value, true)))).max(366),
  series: z.array(z.array(z.number().nullable()).nullable()).max(100),
}) });

const activitySchema = z.object({
  userData: z.object({ user_id: z.string().nullish(), num_events: z.int().nonnegative().nullish(),
    num_sessions: z.int().nonnegative().nullish() }),
  events: z.array(z.object({
    event_type: z.string().min(1).refine(value => Buffer.byteLength(value) <= 1024),
  })).max(5000),
});

async function updateProperty(
  client: AmplitudeTransport, call: Call, input: UnsetUserPropertyInput, action: '$set' | '$unset', value: string,
): Promise<MutationAttempt<IdentifiedUser>> {
  const operation = action === '$set' ? 'identifyUser' : 'unsetUserProperty';
  const zero: IdentifiedUser = { userID: '', propertyName: '' };
  if (!isValidUserSearch(input.userID) || !isValidUserSearch(input.propertyName) || !isValidPropertyValue(value))
    return mutationBranch(operation, zero, 'defect', 'VALIDATION');
  const apiKey = await client.ingestionKey(call);
  if (apiKey === undefined) return ingestionAuthFailure(operation, zero, call);
  const identification = encodeProviderJSON({
    user_id: input.userID, user_properties: { [action]: { [input.propertyName]: value } },
  });
  const form = encodeQueryValues({ api_key: [apiKey], identification: [identification] });
  const exchange = await client.postIngestion(call, '/identify', 'application/x-www-form-urlencoded', Buffer.from(form));
  const failure = ingestionFailure(operation, zero, call, exchange);
  if (failure) return failure;
  if (exchange.body.length) {
    const response = decodeJSON(exchange.body);
    if (!isObject(response) || response.code !== 200 || (response.error != null && response.error !== ''))
      return newMutationRetry(operationFailure(operation, 'PROTOCOL'));
  }
  return newMutationBranch(action === '$set' ? 'identified' : 'unset',
    { userID: input.userID, propertyName: input.propertyName }, receipt(call, input.userID));
}

function ingestionAuthFailure<Value>(operation: string, zero: Value, call: Call): MutationAttempt<Value> {
  return call.context.attempt > 1 ? newMutationRetry(operationFailure(operation, 'AUTHENTICATION')) :
    mutationBranch(operation, zero, 'defect', 'AUTHENTICATION');
}

function ingestionFailure<Value>(operation: string, zero: Value, call: Call, exchange: Exchange): MutationAttempt<Value> | undefined {
  if (exchange.error) return newMutationRetry(operationFailure(operation, 'TRANSPORT'), exchange.retryAfterMs);
  if (exchange.status === 429) return newMutationRetry(operationFailure(operation, 'RATE_LIMIT'), exchange.retryAfterMs);
  if (exchange.status === 408 || exchange.status >= 500)
    return newMutationRetry(operationFailure(operation, 'AVAILABILITY'), exchange.retryAfterMs);
  if (exchange.status === 200) return undefined;
  if (call.context.attempt <= 1 && [400, 401, 403, 404, 411, 413, 414, 415, 422].includes(exchange.status)) {
    const response = decodeJSON(exchange.body);
    if (isObject(response) && typeof response.error === 'string' && response.error &&
      (response.code ?? 0) === 0 && (response.events_ingested ?? 0) === 0)
      return mutationBranch(operation, zero, 'providerRejected', 'PROVIDER_REJECTION');
  }
  return newMutationRetry(operationFailure(operation, 'TRANSPORT'));
}

function mutationBranch<Value>(operation: string, zero: Value, branch: string, kind: Failure['kind']): MutationAttempt<Value> {
  return newMutationBranch(branch, zero, {}, operationFailure(operation, kind));
}

function receipt(call: Call, providerObjectId: string) {
  return { callId: call.id, idempotencyKey: call.idempotencyKey, provider: 'amplitude', providerObjectId };
}

function isValidPropertyValue(value: string): boolean {
  return Buffer.byteLength(value) <= 8192 && Buffer.from(value).toString() === value;
}

function encodeProviderJSON(value: object): string {
  return JSON.stringify(value).replace(/[<>&\u2028\u2029]/g,
    character => '\\u' + character.charCodeAt(0).toString(16).padStart(4, '0'));
}
