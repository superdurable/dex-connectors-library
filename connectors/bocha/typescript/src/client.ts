// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { SecretString, newQueryBranch, newQueryRetry, type Call, type CredentialProvider, type Failure, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, parseRetryAfter, sendProviderRequest, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { SearchWebDefinition } from './generated/definitions.js';
import type { Config, Credentials, SearchWebInput, SearchWebOutput, WebResult } from './generated/models.js';

/** Optional HTTP transport for local provider tests. */
export interface BochaClientOptions { send?: (request: ProviderRequest) => Promise<ProviderResponse>; }

/** Resolve Bocha credentials for each billed web search. */
export class BochaClient {
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly send: (request: ProviderRequest) => Promise<ProviderResponse>;

  /** Validate connection settings without contacting Bocha. */
  constructor(config: Config, private readonly credentials: CredentialProvider<Credentials>, options: BochaClientOptions = {}) {
    if (!config || !credentials) throw new TypeError('Bocha configuration and credentials are required');
    this.timeoutMs = config.timeoutMs || 15_000;
    this.maxResponseBytes = config.maxResponseBytes || 1_048_576;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0 || !Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0 || this.maxResponseBytes > 16 * 1024 * 1024) throw new TypeError('Bocha request limits are invalid');
    this.send = options.send ?? sendProviderRequest;
  }

  /** Bind the public web search Query. */ searchWeb(): SearchWebOperation { return new SearchWebOperation(this); }

  /** Send one bounded web search request. */
  async getSearchResults(call: Call, query: string): Promise<{ response?: ProviderResponse; attempt?: QueryAttempt<SearchWebOutput>; error?: 'credential' | 'transport' | 'tooLarge'; retryAfterMs: number }> {
    let apiKey = '';
    try { const credential = await this.credentials.resolve(call, call.context.cancellationSignal); apiKey = credential.apiKey instanceof SecretString ? credential.apiKey.reveal() : ''; }
    catch { return { error: 'credential', retryAfterMs: 0 }; }
    if (!apiKey || apiKey.length > 1024 || /[^\x21-\x7e]/.test(apiKey)) return { error: 'credential', retryAfterMs: 0 };
    const request: ProviderRequest = { url: 'https://api.bochaai.com/v1/web-search', method: 'POST', headers: { Accept: 'application/json', Authorization: 'Bearer ' + apiKey, 'Content-Type': 'application/json' }, body: new TextEncoder().encode(JSON.stringify({ query, count: 5, summary: false })), timeoutMs: this.timeoutMs, maxResponseBytes: this.maxResponseBytes, addressPolicy: 'publicHTTPS', signal: call.context.cancellationSignal };
    let response: ProviderResponse;
    try { response = await this.send(request); }
    catch (error) {
      if (error instanceof BodyTooLargeError && error.status !== undefined) return { response: { status: error.status, headers: error.headers ?? {}, body: new Uint8Array() }, error: 'tooLarge', retryAfterMs: 0 };
      return { error: 'transport', retryAfterMs: 0 };
    }
    const retryAfterMs = parseRetryAfter(header(response.headers, 'retry-after'));
    if (response.body.length > this.maxResponseBytes) return { response, error: 'tooLarge', retryAfterMs };
    if (response.status !== 200) return { response, retryAfterMs };
    const attempt = decodeSearchResponse(response.body, apiKey);
    if (attempt.kind === 'branch' && attempt.branch === 'defect') return { error: 'credential', retryAfterMs };
    return { response, attempt, retryAfterMs };
  }
}

/** Search public web pages and return at most five results. */
export class SearchWebOperation implements Query<SearchWebInput, SearchWebOutput> {
  /** Bind the provider client. */ constructor(private readonly client: BochaClient) {}
  /** Return the generated Query definition. */ definition(): QueryDefinition { return SearchWebDefinition; }
  /** Classify one provider response using the Go connector contract. */
  async invoke(call: Call, input: SearchWebInput): Promise<QueryAttempt<SearchWebOutput>> {
    if (!input || typeof input.query !== 'string' || /[\uD800-\uDFFF]/u.test(input.query) || /^\p{White_Space}*$/u.test(input.query) || [...input.query].length > 256) return branch('defect', 'VALIDATION');
    const exchange = await this.client.getSearchResults(call, input.query);
    if (exchange.error === 'credential') return branch('defect', 'AUTHENTICATION');
    if (exchange.error === 'transport' || !exchange.response) return retry('AVAILABILITY');
    const { status } = exchange.response;
    if (status === 429) return retry('RATE_LIMIT', exchange.retryAfterMs);
    if (status === 408 || status >= 500) return retry('AVAILABILITY', exchange.retryAfterMs);
    if (status !== 200) return branch('providerRejected', status === 401 ? 'AUTHENTICATION' : status === 403 ? 'AUTHORIZATION' : 'PROVIDER_REJECTION');
    if (exchange.error === 'tooLarge') return branch('invalidResponse', 'RESPONSE_TOO_LARGE');
    return exchange.attempt ?? decodeSearchResponse(exchange.response.body);
  }
}

function header(headers: ProviderResponse['headers'], name: string): string { const value = Object.entries(headers).find(([key]) => key.toLowerCase() === name)?.[1]; return Array.isArray(value) ? value[0] ?? '' : value ?? ''; }
function failure(kind: Failure['kind']): Failure { return { provider: 'bocha', operation: 'searchWeb', kind, message: 'Bocha web search failed' }; }
function branch(name: string, kind: Failure['kind']): QueryAttempt<SearchWebOutput> { return newQueryBranch(name, { results: [] }, {}, failure(kind)); }
function retry(kind: Failure['kind'], delay = 0): QueryAttempt<SearchWebOutput> { return newQueryRetry(failure(kind), delay); }

function decodeSearchResponse(body: Uint8Array, apiKey?: string): QueryAttempt<SearchWebOutput> {
  let wire: unknown;
  try {
    wire = JSON.parse(
      new TextDecoder().decode(body),
      (key, value: unknown, context?: { source?: string }) => {
        if (key.toLowerCase() === 'code' && typeof value === 'number') {
          const source = context?.source ?? '';
          return source.length <= 20 && /^-?(?:0|[1-9][0-9]*)$/.test(source) ? BigInt(source) : undefined;
        }
        if (value !== null && typeof value === 'object' && !Array.isArray(value)) {
          return Object.fromEntries(
            Object.entries(value).map(([name, field]) => [name.toLowerCase(), field]),
          );
        }
        return value;
      },
    );
  } catch {
    return branch('invalidResponse', 'PROTOCOL');
  }
  if (!isRecord(wire) || typeof wire.code !== 'bigint' || BigInt.asIntN(64, wire.code) !== wire.code)
    return branch('invalidResponse', 'PROTOCOL');
  const data = wire.data;
  if (data != null && !isRecord(data)) return branch('invalidResponse', 'PROTOCOL');
  const collection = data?.webpages;
  if (collection != null && !isRecord(collection)) return branch('invalidResponse', 'PROTOCOL');
  const pages = collection?.value;
  if (
    pages != null &&
    (!Array.isArray(pages) ||
      pages.some(
        (page) =>
          page != null &&
          (!isRecord(page) ||
            ['name', 'url', 'snippet'].some((key) => page[key] != null && typeof page[key] !== 'string')),
      ))
  )
    return branch('invalidResponse', 'PROTOCOL');
  if (wire.code !== 200n) return branch('providerRejected', 'PROVIDER_REJECTION');
  if (!Array.isArray(pages) || pages.length > 50) return branch('invalidResponse', 'PROTOCOL');
  const results: WebResult[] = [];
  for (const page of pages.slice(0, 5)) {
    if (
      !isRecord(page) ||
      typeof page.name !== 'string' ||
      !page.name ||
      Buffer.byteLength(page.name) > 500 ||
      typeof page.url !== 'string'
    )
      return branch('invalidResponse', 'PROTOCOL');
    const snippet = page.snippet ?? '';
    if (typeof snippet !== 'string' || Buffer.byteLength(snippet) > 2000)
      return branch('invalidResponse', 'PROTOCOL');
    if (!validResultURL(page.url)) return branch('invalidResponse', 'PROTOCOL');
    if (apiKey && [page.name, page.url, snippet].some((field) => field.includes(apiKey)))
      return branch('defect', 'AUTHENTICATION');
    results.push({ title: page.name, url: page.url, snippet });
  }
  return newQueryBranch('found', { results });
}
function isRecord(value: unknown): value is Record<string, unknown> {
  return value !== null && typeof value === 'object' && !Array.isArray(value);
}

function validResultURL(value: string): boolean {
  const parts = /^https:\/\/([^/?#]+)([^?#]*)(?:\?[^#]*)?(?:#(.*))?$/iu.exec(value);
  if (!parts || [...value].some(c => c.charCodeAt(0) < 32 || c.charCodeAt(0) === 127)) return false;
  const [, authority, path, fragment] = parts;
  if (!authority || authority.includes('@')) return false;
  if ([authority, path, fragment].some(part => part && /%(?![\da-f]{2})/iu.test(part))) return false;
  // Go accepts numeric ports outside the range supported by the WHATWG parser.
  const host = authority.replace(/:\d*$/u, '');
  try {
    return Boolean(new URL('https://' + host).hostname);
  } catch {
    return false;
  }
}
