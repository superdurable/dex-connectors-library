// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { SecretString, newQueryBranch, newQueryRetry, type Call, type CredentialProvider, type Failure, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { DescribeDomainDefinition } from './generated/definitions.js';
import type { Config, Credentials, DescribeDomainInput, DomainDetail } from './generated/models.js';

/** Optional HTTP transport for local provider tests. */
export interface BaishanCloudClientOptions { send?: (request: ProviderRequest) => Promise<ProviderResponse>; }

/** Resolve BaishanCloud credentials for each CDN domain query. */
export class BaishanCloudClient {
  private readonly baseURL: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly send: (request: ProviderRequest) => Promise<ProviderResponse>;

  /** Validate connection settings without contacting BaishanCloud. */
  constructor(config: Config, private readonly credentials: CredentialProvider<Credentials>, options: BaishanCloudClientOptions = {}) {
    if (!config || !credentials) throw new TypeError('BaishanCloud configuration and credentials are required');
    this.baseURL = validateBaseURL(config.baseUrl || 'https://cdn.api.baishan.com');
    this.timeoutMs = config.timeoutMs || 15_000;
    this.maxResponseBytes = config.maxResponseBytes || 1_048_576;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0 || !Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0) throw new TypeError('BaishanCloud request limits are invalid');
    this.send = options.send ?? sendProviderRequest;
  }

  /** Bind the CDN domain detail Query. */ describeDomain(): DescribeDomainOperation { return new DescribeDomainOperation(this); }

  /** Send one bounded CDN domain request. */
  async getDomain(call: Call, domain: string): Promise<{ response?: ProviderResponse; error?: 'credential' | 'transport' | 'tooLarge'; retryAfterMs: number }> {
    let token = '';
    try { const credential = await this.credentials.resolve(call, call.context.cancellationSignal); token = credential.token instanceof SecretString ? credential.token.reveal() : ''; }
    catch { return { error: 'credential', retryAfterMs: 0 }; }
    if (!token || token.length > 512 || /[^\x21-\x7e]/.test(token)) return { error: 'credential', retryAfterMs: 0 };
    const query = new URLSearchParams({ domains: domain, token });
    const request: ProviderRequest = { url: this.baseURL + '/v2/domain?' + query.toString(), method: 'GET', headers: { Accept: 'application/json' }, timeoutMs: this.timeoutMs, maxResponseBytes: this.maxResponseBytes, addressPolicy: this.baseURL.startsWith('https://') ? 'publicHTTPS' : 'privateNetworkHTTP', signal: call.context.cancellationSignal };
    let response: ProviderResponse;
    try { response = await this.send(request); }
    catch (error) {
      if (error instanceof BodyTooLargeError && error.status !== undefined) {
        const headers = error.headers ?? {};
        return { response: { status: error.status, headers, body: new Uint8Array() }, error: 'tooLarge', retryAfterMs: retryDelay(headers) };
      }
      return { error: 'transport', retryAfterMs: 0 };
    }
    return { response, error: response.body.length > this.maxResponseBytes ? 'tooLarge' : undefined, retryAfterMs: retryDelay(response.headers) };
  }
}

/** Describe one CDN domain without origin or cache configuration. */
export class DescribeDomainOperation implements Query<DescribeDomainInput, DomainDetail> {
  /** Bind the provider client. */ constructor(private readonly client: BaishanCloudClient) {}
  /** Return the generated Query definition. */ definition(): QueryDefinition { return DescribeDomainDefinition; }
  /** Classify one provider response using the Go connector contract. */
  async invoke(call: Call, input: DescribeDomainInput): Promise<QueryAttempt<DomainDetail>> {
    if (!input || typeof input.domain !== 'string') return branch('defect', 'VALIDATION');
    const domain = input.domain.replace(/^\p{White_Space}+|\p{White_Space}+$/gu, '').toLowerCase();
    if (domain.length > 253 || !/^[a-z0-9](?:[a-z0-9-]*[a-z0-9])?(?:\.[a-z0-9](?:[a-z0-9-]*[a-z0-9])?)+$/.test(domain)) return branch('defect', 'VALIDATION');
    const exchange = await this.client.getDomain(call, domain);
    if (exchange.error === 'credential') return branch('defect', 'AUTHENTICATION');
    if (exchange.error === 'transport' || !exchange.response) return retry('AVAILABILITY');
    const { status, body } = exchange.response;
    if (status === 429) return retry('RATE_LIMIT', exchange.retryAfterMs);
    if (status === 408 || status >= 500) return retry('AVAILABILITY', exchange.retryAfterMs);
    if (exchange.error === 'tooLarge') return branch('invalidResponse', 'RESPONSE_TOO_LARGE');
    if (status !== 200) return branch('providerRejected', status === 401 ? 'AUTHENTICATION' : status === 403 ? 'AUTHORIZATION' : status === 400 || status === 404 ? 'VALIDATION' : 'PROVIDER_REJECTION');
    try {
      return decodeDomain(body, domain);
    } catch {
      return branch('invalidResponse', 'PROTOCOL');
    }
  }
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return value !== null && typeof value === 'object' && !Array.isArray(value);
}

function decodeDomain(body: Uint8Array, domain: string): QueryAttempt<DomainDetail> {
  const wire: unknown = JSON.parse(new TextDecoder('utf-8', { ignoreBOM: true }).decode(body),
    (_key: string, value: unknown, context?: { source?: string }) => {
      if (isRecord(value)) return Object.fromEntries(Object.entries(value).map(([name, item]) => [name.toLowerCase().replace(/ſ/g, 's'), item]));
      if (typeof value !== 'number' || !context?.source) return value;
      if (!/^-?\d+$/.test(context.source)) return NaN;
      const exact = BigInt(context.source);
      return exact < -(1n << 63n) || exact >= 1n << 63n ? NaN : value;
    });
  if (!isRecord(wire) || typeof wire.code !== 'number' || !Number.isInteger(wire.code)) throw new TypeError('Invalid domain response code');
  if (wire.data != null && !Array.isArray(wire.data)) throw new TypeError('Invalid domain list');
  const details = ((wire.data ?? []) as unknown[]).map(readDetail);
  if (wire.code !== 0) return branch('providerRejected', 'PROVIDER_REJECTION');
  if (wire.data == null || details.length > 1) throw new TypeError('Invalid domain list');
  if (details.length === 0) return branch('notFound', 'NOT_FOUND');
  const detail = details[0]!;
  if (!detail.id || detail.domain.toLowerCase().replace(/ſ/g, 's') !== domain || !detail.type || !detail.status || !detail.cname) throw new TypeError('Invalid domain detail');
  return newQueryBranch('found', detail);
}

function readDetail(row: unknown): DomainDetail {
  const item = row ?? {};
  if (!isRecord(item)) throw new TypeError('Invalid domain detail');
  function field(name: string): string {
    const value = (item as Record<string, unknown>)[name] ?? '';
    if (typeof value !== 'string') throw new TypeError('Invalid domain field');
    return value;
  }
  return { id: field('id'), domain: field('domain'), type: field('type'), status: field('status'), cname: field('cname') };
}

function retryDelay(headers: ProviderResponse['headers']): number {
  return parseRetryAfter(header(headers, 'retry-after')) || parseRetryAfter(header(headers, 'x-retry-after'));
}

function header(headers: ProviderResponse['headers'], name: string): string { const value = Object.entries(headers).find(([key]) => key.toLowerCase() === name)?.[1]; return Array.isArray(value) ? value[0] ?? '' : value ?? ''; }
function failure(kind: Failure['kind']): Failure { return { provider: 'baishancloud', operation: 'describeDomain', kind, message: 'BaishanCloud domain query failed' }; }
function branch(name: string, kind: Failure['kind']): QueryAttempt<DomainDetail> { return newQueryBranch(name, { id: '', domain: '', type: '', status: '', cname: '' }, {}, failure(kind)); }
function retry(kind: Failure['kind'], delay = 0): QueryAttempt<DomainDetail> { return newQueryRetry(failure(kind), delay); }
