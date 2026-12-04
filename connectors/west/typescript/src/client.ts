// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { decodeDomainPage } from './domain_page_text.js';
import { createHash } from 'node:crypto';
import { SecretString, newQueryBranch, newQueryRetry, type Call, type CredentialProvider, type Failure, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, parseRetryAfter, sendProviderRequest, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { ListDomainsDefinition } from './generated/definitions.js';
import type { Config, Credentials, ListDomainsInput, ListDomainsOutput } from './generated/models.js';

const empty: ListDomainsOutput = { domains: [], page: 0, totalPages: 0, total: 0 };
/** Optional provider transport and clock for deterministic verification. */
export interface WestClientOptions {
  /** Send one provider request. */ send?: (request: ProviderRequest) => Promise<ProviderResponse>;
  /** Supply the current time for the reseller token. */ now?: () => Date;
}
/** Read a West.cn reseller domain page using the current credential pair. */
export class WestClient {
  private readonly baseUrl: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly send: (request: ProviderRequest) => Promise<ProviderResponse>;
  private readonly now: () => Date;
  /** Validate endpoint and request bounds without contacting West.cn. */
  constructor(config: Config, private readonly credentials: CredentialProvider<Credentials>, options: WestClientOptions = {}) {
    if (!config || !credentials) throw new TypeError('West configuration and credential source are required');
    this.baseUrl = (config.baseUrl || 'https://api.west.cn').replace(/\/$/, '');
    const endpoint = new URL(this.baseUrl);
    if (endpoint.protocol !== 'https:' || endpoint.pathname !== '/' || endpoint.search || endpoint.hash || endpoint.username || endpoint.password) throw new TypeError('West base URL must be an HTTPS origin');
    this.timeoutMs = config.timeoutMs ?? 10_000;
    this.maxResponseBytes = config.maxResponseBytes ?? 2_097_152;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0 || !Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0 || this.maxResponseBytes > (16 << 20)) throw new TypeError('West request bounds are invalid');
    this.send = options.send ?? sendProviderRequest;
    this.now = options.now ?? (() => new Date());
  }
  /** Bind the domain-page Query. */ listDomains(): ListDomainsOperation { return new ListDomainsOperation(this); }
  /** Sign and read one domain page. */
  async request(call: Call, input: ListDomainsInput): Promise<QueryAttempt<ListDomainsOutput>> {
    let credentials: Credentials;
    try { credentials = await this.credentials.resolve(call, call.context.cancellationSignal); }
    catch { return branch('defect', 'AUTHENTICATION'); }
    const username = credentials.username;
    const password = credentials.apiPassword instanceof SecretString ? credentials.apiPassword.reveal() : '';
    if (typeof username !== 'string' || !validPart(username) || !validPart(password)) return branch('defect', 'AUTHENTICATION');
    const page = input.page || 1;
    const limit = input.limit || 20;
    if (!Number.isInteger(page) || page < 1 || page > 1_000_000 || !Number.isInteger(limit) || limit < 1 || limit > 100) return branch('defect', 'VALIDATION');
    const timestamp = String(this.now().getTime());
    const token = createHash('md5').update(`${username}${password}${timestamp}`).digest('hex');
    const query = new URLSearchParams({ act: 'getdomains', username, time: timestamp, token, page: String(page), limit: String(limit) });
    const request: ProviderRequest = { url: `${this.baseUrl}/api/v2/domain/?${query}`, method: 'GET', headers: { Accept: 'application/json' }, timeoutMs: this.timeoutMs, maxResponseBytes: this.maxResponseBytes, addressPolicy: 'publicHTTPS', signal: call.context.cancellationSignal };
    let response: ProviderResponse;
    try { response = await this.send(request); }
    catch (error) {
      if (error instanceof BodyTooLargeError) {
        return retryStatus(error.status, error.headers ?? {}) ?? branch('invalidResponse', 'RESPONSE_TOO_LARGE');
      }
      return retry('AVAILABILITY');
    }
    const temporary = retryStatus(response.status, response.headers);
    if (temporary) return temporary;
    if (response.body.length > this.maxResponseBytes) return branch('invalidResponse', 'RESPONSE_TOO_LARGE');
    if (response.status !== 200) return branch('providerRejected', response.status === 401 ? 'AUTHENTICATION' : response.status === 403 ? 'AUTHORIZATION' : 'PROVIDER_REJECTION');
    try {
      return domainPage(response.body, limit);
    } catch {
      return branch('invalidResponse', 'PROTOCOL');
    }
  }
}
/** Read a single reseller domain page. */
export class ListDomainsOperation implements Query<ListDomainsInput, ListDomainsOutput> {
  /** Bind one validated client. */ constructor(private readonly client: WestClient) {}
  /** Return the generated Query contract. */ definition(): QueryDefinition { return ListDomainsDefinition; }
  /** Invoke one safe provider read. */ invoke(call: Call, input: ListDomainsInput): Promise<QueryAttempt<ListDomainsOutput>> { return this.client.request(call, input); }
}
function domainPage(body: Uint8Array, limit: number): QueryAttempt<ListDomainsOutput> {
  const decoded = decodeDomainPage(body);
  const wire = fields(JSON.parse(decoded, (_key: string, value: unknown, context?: {source?: string}) => {
    if (typeof value !== 'number' || !context?.source) return value;
    if (!/^-?\d+$/.test(context.source)) return NaN;
    const integer = BigInt(context.source);
    return integer < -(1n << 63n) || integer >= 1n << 63n ? NaN : value;
  }));
  if (wire.result == null) throw new Error('missing result');
  const result = integer(wire.result);
  const data = fields(wire.data);
  const page = integer(data.pageno), totalPages = integer(data.totalpages), total = integer(data.total);
  const items: unknown = data.items ?? [];
  if (!Array.isArray(items)) throw new Error('invalid domain page');
  const domains = items.map((item: unknown) => {
    const row = fields(item);
    const name = row.domain ?? '', expiresAt = row.expdate ?? '';
    if (typeof name !== 'string' || typeof expiresAt !== 'string') throw new Error('invalid domain record');
    return {name, expiresAt};
  });
  if (result !== 200) return branch('providerRejected', 'PROVIDER_REJECTION');
  if (wire.data == null || domains.length > limit || Math.min(page, totalPages, total) < 0 ||
      domains.some(d => !d.name || Buffer.byteLength(d.name) > 253 || hasEdgeSpace(d.name) ||
        !d.expiresAt || Buffer.byteLength(d.expiresAt) > 64)) throw new Error('invalid domain page');
  return newQueryBranch('listed', { domains, page, totalPages, total });
}
function fields(value: unknown): Record<string, unknown> {
  if (value == null) return {};
  if (typeof value !== 'object' || Array.isArray(value)) throw new Error('invalid provider object');
  return Object.fromEntries(Object.entries(value).map(([k,v]) => [k.toLowerCase().replace(/ſ/g,'s'),v]));
}
function integer(value: unknown): number {
  if (value == null) return 0;
  if (typeof value !== 'number' || !Number.isInteger(value)) throw new Error('invalid provider integer');
  return value;
}
function hasEdgeSpace(value: string): boolean { return /^\p{White_Space}|\p{White_Space}$/u.test(value); }
function validPart(value: string): boolean { return Boolean(value) && Buffer.byteLength(value) <= 512 && !hasEdgeSpace(value) && [...value].every(character => character.charCodeAt(0) > 0x20 && character.charCodeAt(0) !== 0x7f); }
function retryStatus(status: number | undefined, headers: ProviderResponse['headers']): QueryAttempt<ListDomainsOutput> | undefined {
  if (status === undefined || (status !== 408 && status !== 429 && status < 500)) return undefined;
  const header = Object.entries(headers).find(([name]) => name.toLowerCase() === 'retry-after')?.[1];
  const delay = parseRetryAfter(Array.isArray(header) ? header[0] ?? '' : header ?? '');
  return retry(status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY', delay);
}
function failure(kind: Failure['kind']): Failure { return { provider: 'west', operation: 'listDomains', kind, message: 'West domain request failed' }; }
function branch(name: string, kind: Failure['kind']): QueryAttempt<ListDomainsOutput> { return newQueryBranch(name, empty, {}, failure(kind)); }
function retry(kind: Failure['kind'], delay = 0): QueryAttempt<ListDomainsOutput> { return newQueryRetry(failure(kind), delay); }
