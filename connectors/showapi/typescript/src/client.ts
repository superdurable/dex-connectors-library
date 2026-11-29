// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { SecretString, newQueryBranch, newQueryRetry, type Call, type CredentialProvider, type Failure, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { LookupAreaCodesDefinition } from './generated/definitions.js';
import type { Config, Credentials, LookupAreaCodesInput, AreaCodeMatches } from './generated/models.js';

const emptyOutput: AreaCodeMatches = { matches: [] };
/** Optional provider transport for deterministic tests. */
export interface ShowAPIClientOptions { /** Sender; production uses Connector SDK transport. */ send?: (request: ProviderRequest) => Promise<ProviderResponse>; }
/** Read provider data through one credentialed Query. */
export class ShowAPIClient {
  private readonly baseUrl: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly send: (request: ProviderRequest) => Promise<ProviderResponse>;
  /** Validate connector settings without contacting the provider. */
  constructor(config: Config, private readonly credentials: CredentialProvider<Credentials>, options: ShowAPIClientOptions = {}) {
    if (!config || !credentials) throw new TypeError('ShowAPI configuration and credential source are required');
    this.baseUrl = validateBaseURL(config.baseUrl ?? 'https://route.showapi.com');
    this.timeoutMs = config.timeoutMs ?? 15_000;
    this.maxResponseBytes = config.maxResponseBytes ?? 1_048_576;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0 || !Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0 || this.maxResponseBytes > (16 << 20)) throw new TypeError('ShowAPI request limits are invalid');
    this.send = options.send ?? sendProviderRequest;
  }
  /** Bind the read-only provider Query. */ lookupAreaCodes(): LookupAreaCodesOperation { return new LookupAreaCodesOperation(this); }
  /** Dispatch one bounded provider request. */
  async request(call: Call, input: LookupAreaCodesInput): Promise<{ response?: ProviderResponse; error?: 'credential' | 'transport' | 'tooLarge' | 'input'; retryAfterMs: number }> {
    const area = input.area?.replace(/^\p{White_Space}+|\p{White_Space}+$/gu, '');
    if (!area || [...area].length > 100 || /[\r\n]/.test(area)) return {error:'input', retryAfterMs:0};
    let credentials: Credentials;
    try { credentials = await this.credentials.resolve(call, call.context.cancellationSignal); }
    catch { return { error: 'credential', retryAfterMs: 0 }; }
    const key = credentials.appKey instanceof SecretString ? credentials.appKey.reveal() : '';
    if (!key || key.length > 512 || !/^[!-~]+$/.test(key)) return { error: 'credential', retryAfterMs: 0 };
    const request: ProviderRequest = { url: `${this.baseUrl}/9-3?appKey=${escapeFormValue(key)}`, method: 'POST', headers: { Accept: 'application/json', 'Content-Type': 'application/x-www-form-urlencoded' }, body: new TextEncoder().encode(`area=${escapeFormValue(area)}`), timeoutMs: this.timeoutMs, maxResponseBytes: this.maxResponseBytes, addressPolicy: this.baseUrl.startsWith('http://') ? 'privateNetworkHTTP' : 'publicHTTPS', signal: call.context.cancellationSignal };
    let response: ProviderResponse;
    try { response = await this.send(request); }
    catch (error) {
      if (error instanceof BodyTooLargeError && error.status !== undefined) return { response: { status: error.status, headers: error.headers ?? {}, body: new Uint8Array() }, error: 'tooLarge', retryAfterMs: retryDelay(error.headers ?? {}) };
      return { error: 'transport', retryAfterMs: 0 };
    }
    return {response, error: response.body.length > this.maxResponseBytes ? 'tooLarge' : undefined, retryAfterMs: retryDelay(response.headers)};
  }
}
/** Classify the provider response without storing credentials in Dex state. */
export class LookupAreaCodesOperation implements Query<LookupAreaCodesInput, AreaCodeMatches> {
  /** Bind one validated client. */ constructor(private readonly client: ShowAPIClient) {}
  /** Return the generated operation contract. */ definition(): QueryDefinition { return LookupAreaCodesDefinition; }
  /** Perform one safe read and classify its outcome. */
  async invoke(call: Call, input: LookupAreaCodesInput): Promise<QueryAttempt<AreaCodeMatches>> {
    const exchange = await this.client.request(call, input);
    if (exchange.error === 'credential') return branch('defect', 'AUTHENTICATION');
    if (exchange.error === 'input') return branch('defect', 'VALIDATION');
    if (exchange.error === 'transport' || !exchange.response) return retry('AVAILABILITY');
    const { status, body } = exchange.response;
    if (status === 429) return retry('RATE_LIMIT', exchange.retryAfterMs);
    if (status === 408 || status >= 500) return retry('AVAILABILITY', exchange.retryAfterMs);
    if (exchange.error === 'tooLarge') return branch('invalidResponse', 'RESPONSE_TOO_LARGE');
    if (status !== 200) return branch('providerRejected', status === 401 ? 'AUTHENTICATION' : status === 403 ? 'AUTHORIZATION' : status === 400 || status === 404 ? 'VALIDATION' : 'PROVIDER_REJECTION');
    try {
      return decodeMatches(body);
    } catch {
      return branch('invalidResponse', 'PROTOCOL');
    }
  }
}

function escapeFormValue(value: string): string {
  return new URLSearchParams([['', value]]).toString().slice(1).replace(/\*/g, '%2A').replace(/%7E/g, '~');
}
function retryDelay(headers: ProviderResponse['headers']): number {
  const header = Object.entries(headers).find(([key]) => key.toLowerCase() === 'retry-after')?.[1];
  return parseRetryAfter(Array.isArray(header) ? header[0] ?? '' : header ?? '');
}
function fields(value: unknown): Record<string, unknown> {
  if (value == null) return {};
  if (typeof value !== 'object' || Array.isArray(value)) throw new Error('invalid ShowAPI object');
  return Object.fromEntries(Object.entries(value).map(([key, v]) => [key.toLowerCase().replace(/ſ/g, 's'), v]));
}
function code(value: unknown): number {
  if (typeof value !== 'number' || !Number.isInteger(value)) throw new Error('invalid ShowAPI code');
  return value;
}
function decodeMatches(body: Uint8Array): QueryAttempt<AreaCodeMatches> {
  const envelope = fields(JSON.parse(new TextDecoder('utf-8', {ignoreBOM:true}).decode(body),
    (_key: string, value: unknown, context?: {source?: string}) => {
      if (typeof value !== 'number' || !context?.source) return value;
      if (!/^-?\d+$/.test(context.source)) return NaN;
      const integer = BigInt(context.source);
      return integer < -(1n << 63n) || integer >= 1n << 63n ? NaN : value;
    }));
  const system = code(envelope.showapi_res_code);
  const data = fields(envelope.showapi_res_body);
  const business = data.ret_code == null ? undefined : code(data.ret_code);
  const list = data.list ?? [];
  if (!Array.isArray(list)) throw new Error('invalid ShowAPI list');
  const matches = list.map((row: unknown) => {
    const record = fields(row);
    const province = record.prov ?? '', area = record.area ?? '', areaCode = record.areacode ?? '';
    if (typeof province !== 'string' || typeof area !== 'string' || typeof areaCode !== 'string') throw new Error('invalid ShowAPI match');
    return {province, area, areaCode};
  });
  if (system !== 0) return branch('providerRejected', system === -1004 ? 'AUTHENTICATION' : 'PROVIDER_REJECTION');
  if (business === undefined) throw new Error('missing ShowAPI business code');
  if (business !== 0) return branch('providerRejected', 'PROVIDER_REJECTION');
  if (data.list == null || matches.length > 100 || matches.some(row => !row.area || !row.areaCode)) throw new Error('invalid ShowAPI matches');
  return newQueryBranch('found', {matches});
}
function failure(kind: Failure['kind']): Failure { return { provider: 'showapi', operation: 'lookupAreaCodes', kind, message: 'ShowAPI provider request failed' }; }
function branch(name: string, kind: Failure['kind']): QueryAttempt<AreaCodeMatches> { return newQueryBranch(name, emptyOutput, {}, failure(kind)); }
function retry(kind: Failure['kind'], delay = 0): QueryAttempt<AreaCodeMatches> { return newQueryRetry(failure(kind), delay); }
