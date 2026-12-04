// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { SecretString, newQueryBranch, newQueryRetry, type Call, type CredentialProvider, type Failure, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { ListQuotasDefinition } from './generated/definitions.js';
import type { Config, Credentials, ListQuotasInput, QuotaPage } from './generated/models.js';

/** Optional provider sender and clock for deterministic tests. */
export interface ZhihuClientOptions {
  /** Send one bounded provider request. */ send?: (request: ProviderRequest) => Promise<ProviderResponse>;
  /** Return the current time for signed or retry requests. */ now?: () => Date;
}

/** Read Zhihu provider data through Dex Queries. */
export class ZhihuClient {
  private readonly baseUrl: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly send: (request: ProviderRequest) => Promise<ProviderResponse>;
  private readonly now: () => Date;
  /** Validate immutable provider settings. */
  constructor(config: Config, private readonly credentials: CredentialProvider<Credentials>, options: ZhihuClientOptions = {}) {
    if (!config || !credentials) throw new TypeError('Zhihu configuration and credentials are required');
    this.baseUrl = validateBaseURL(config.baseUrl || 'https://developer.zhihu.com');
    this.timeoutMs = config.timeoutMs === 0 ? 15000 : config.timeoutMs ?? 15000;
    this.maxResponseBytes = config.maxResponseBytes === 0 ? 1048576 : config.maxResponseBytes ?? 1048576;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0 || !Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0) throw new TypeError('Zhihu request limits are invalid');
    this.send = options.send ?? sendProviderRequest;
    this.now = options.now ?? (() => new Date());
  }
  /** Bind the provider Query. */ listQuotas(): ListQuotasOperation { return new ListQuotasOperation(this); }
  /** Execute one provider request and classify its outcome. */
  async invoke(call: Call, _input: ListQuotasInput): Promise<QueryAttempt<QuotaPage>> {
    void _input;
    let credentials: Credentials;
    try { credentials = await this.credentials.resolve(call, call.context.cancellationSignal); }
    catch { return branch('defect', 'AUTHENTICATION'); }
    const secret = credentials.accessSecret instanceof SecretString ? credentials.accessSecret.reveal() : '';
    if (!isHeaderSafe(secret) || secret.length > 2048 || secret.toLowerCase().startsWith('bearer ')) return branch('defect', 'AUTHENTICATION');
    const request: ProviderRequest = { url: this.baseUrl + '/api/v1/quota', method: 'GET', headers: { Accept: 'application/json', Authorization: 'Bearer ' + secret, 'X-Request-Timestamp': String(Math.floor(this.now().getTime() / 1000)) }, timeoutMs: this.timeoutMs, maxResponseBytes: this.maxResponseBytes, addressPolicy: this.baseUrl.startsWith('https:') ? 'publicHTTPS' : 'privateNetworkHTTP', signal: call.context.cancellationSignal };
    let response: ProviderResponse;
    let tooLarge = false;
    try { response = await this.send(request); }
    catch (error) {
      if (!(error instanceof BodyTooLargeError) || error.status === undefined) return retry('AVAILABILITY');
      tooLarge = true;
      response = { status: error.status, headers: error.headers ?? {}, body: new Uint8Array() };
    }
    const { status, body } = response;
    const retryHeader = Object.entries(response.headers).find(([key]) => key.toLowerCase() === 'retry-after')?.[1];
    const delay = parseRetryAfter(Array.isArray(retryHeader) ? retryHeader[0] ?? '' : retryHeader ?? '', this.now());
    if (status === 429) return retry('RATE_LIMIT', delay);
    if (status === 408 || status >= 500) return retry('AVAILABILITY', delay);
    if (tooLarge || body.length > this.maxResponseBytes) return branch('invalidResponse', 'RESPONSE_TOO_LARGE');
    if (status !== 200) return branch('providerRejected', status === 401 ? 'AUTHENTICATION' : status === 403 ? 'AUTHORIZATION' : status === 400 || status === 404 ? 'VALIDATION' : 'PROVIDER_REJECTION');
    let wire: unknown;
    try { wire = JSON.parse(new TextDecoder().decode(body), decodeProviderField); }
    catch { return branch('invalidResponse', 'PROTOCOL'); }
    if (!isRecord(wire) || !isInt64(wire.code)) return branch('invalidResponse', 'PROTOCOL');
    if (wire.data != null && (!Array.isArray(wire.data) || !wire.data.every(hasQuotaFieldTypes))) return branch('invalidResponse', 'PROTOCOL');
    if (wire.code === 30001n) return retry('RATE_LIMIT', delay);
    if (wire.code === 90001n) return retry('AVAILABILITY', delay);
    if (wire.code === 20001n) return branch('providerRejected', 'AUTHENTICATION');
    if (wire.code === 10001n) return branch('providerRejected', 'VALIDATION');
    if (wire.code !== 0n) return branch('providerRejected', 'PROVIDER_REJECTION');
    if (!Array.isArray(wire.data) || wire.data.length > 100) return branch('invalidResponse', 'PROTOCOL');
    const quotas: NonNullable<QuotaPage['quotas']> = [];
    for (const entry of wire.data) {
      if (!isRecord(entry) || typeof entry.apiid !== 'string' || !entry.apiid || typeof entry.apiname !== 'string' || !entry.apiname ||
          !isQuotaCount(entry.totalquota) || !isQuotaCount(entry.totalused) || !isQuotaCount(entry.remainingquota)) return branch('invalidResponse', 'PROTOCOL');
      quotas.push({ apiId: entry.apiid, apiName: entry.apiname, totalQuota: Number(entry.totalquota), totalUsed: Number(entry.totalused), remainingQuota: Number(entry.remainingquota) });
    }
    return newQueryBranch('listed', { quotas });
  }
}

/** Query adapter backed by a validated Zhihu client. */
export class ListQuotasOperation implements Query<ListQuotasInput, QuotaPage> {
  /** Bind the provider client. */ constructor(private readonly client: ZhihuClient) {}
  /** Return the generated Query definition. */ definition(): QueryDefinition { return ListQuotasDefinition; }
  /** Invoke the provider Query. */ invoke(call: Call, input: ListQuotasInput): Promise<QueryAttempt<QuotaPage>> { return this.client.invoke(call, input); }
}
function isRecord(value: unknown): value is Record<string, unknown> { return typeof value === 'object' && value !== null && !Array.isArray(value); }
function decodeProviderField(key: string, value: unknown, context?: { source?: string }): unknown {
  if (isRecord(value)) return Object.fromEntries(Object.entries(value).map(([name, field]) => [name.toLowerCase(), field]));
  if (typeof value === 'number' && ['code', 'totalquota', 'totalused', 'remainingquota'].includes(key.toLowerCase()) &&
      context?.source && /^-?\d{1,19}$/.test(context.source)) return BigInt(context.source);
  return value;
}
function isInt64(value: unknown): value is bigint {
  return typeof value === 'bigint' && value >= -(1n << 63n) && value < (1n << 63n);
}
function isQuotaCount(value: unknown): value is bigint {
  return isInt64(value) && value >= 0n && value <= BigInt(Number.MAX_SAFE_INTEGER);
}
function hasQuotaFieldTypes(entry: unknown): boolean {
  return entry === null || (isRecord(entry) &&
    ['apiid','apiname'].every(key => entry[key] == null || typeof entry[key] === 'string') &&
    ['totalquota','totalused','remainingquota'].every(key => entry[key] == null || isInt64(entry[key])));
}
function isHeaderSafe(value: string): boolean { return !!value && value.trim() === value && /^[!-~]+$/.test(value); }
function failure(kind: Failure['kind']): Failure { return { provider: 'zhihu', operation: 'listQuotas', kind, message: 'Zhihu query failed' }; }
function branch(name: string, kind: Failure['kind']): QueryAttempt<QuotaPage> { return newQueryBranch(name, { quotas: [] }, {}, failure(kind)); }
function retry(kind: Failure['kind'], delay = 0): QueryAttempt<QuotaPage> { return newQueryRetry(failure(kind), delay); }
