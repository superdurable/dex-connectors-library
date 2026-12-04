// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { SecretString, newQueryBranch, newQueryRetry, type Call, type CredentialProvider, type Failure, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, ProviderTransportError, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { SearchPartnersDefinition } from './generated/definitions.js';
import { decodeSignedInteger, parseJSONNumberTokens, type Config, type Credentials, type Partner,
  type PartnerSearchPage, type SearchPartnersInput } from './generated/models.js';

import * as management from './management.js';
import { callModel, prepareModelCall } from './transport.js';

const emptyPage = (): PartnerSearchPage => ({ partners: [] });

/** Injectable provider sender for tests and local applications. */
export interface OdooClientOptions {
  /** Provider sender; omitted uses the SDK transport. */ send?: (request: ProviderRequest) => Promise<ProviderResponse>;
}

/** One bounded Odoo response or sanitized transport outcome. */
export interface Exchange {
  status: number;
  body: Uint8Array;
  retryAfterMs: number;
  error?: 'credential' | 'request' | 'tooLarge' | 'read';
}

/** Authenticated client for bounded Odoo JSON-2 operations. */
export class OdooClient {
  private readonly baseURL: string;
  private readonly database: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly send: (request: ProviderRequest) => Promise<ProviderResponse>;

  /** Validate JSON-2 settings without contacting Odoo. */
  constructor(config: Config, private readonly credentials: CredentialProvider<Credentials>, options: OdooClientOptions = {}) {
    if (!config || !credentials) throw new TypeError('Odoo configuration and credentials are required');
    this.baseURL = validateBaseURL(config.baseUrl).replace(/\/$/, '');
    if (new URL(this.baseURL).pathname !== '/') throw new TypeError('Odoo base URL must be an origin without a path');
    this.database = config.database;
    if (!isHeaderSafeCredential(this.database) || this.database.length > 128) throw new TypeError('Odoo database name is invalid');
    this.timeoutMs = config.timeoutMs ?? 15_000;
    this.maxResponseBytes = config.maxResponseBytes ?? 1_048_576;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0 ||
      !Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0)
      throw new TypeError('Odoo request limits must be positive integers');
    this.send = options.send ?? sendProviderRequest;
  }

  /** Bind the searchPartners Query. */ searchPartners(): SearchPartnersOperation { return new SearchPartnersOperation(this); }

  /** Bind the listContacts operation. */
  listContacts(): management.ListContactsOperation { return new management.ListContactsOperation(this); }

  /** Bind the getContact operation. */
  getContact(): management.GetContactOperation { return new management.GetContactOperation(this); }

  /** Bind the createContact operation. */
  createContact(): management.CreateContactOperation { return new management.CreateContactOperation(this); }

  /** Bind the updateContact operation. */
  updateContact(): management.UpdateContactOperation { return new management.UpdateContactOperation(this); }

  /** Bind the deleteContact operation. */
  deleteContact(): management.DeleteContactOperation { return new management.DeleteContactOperation(this); }

  /** Bind the listOpportunities operation. */
  listOpportunities(): management.ListOpportunitiesOperation { return new management.ListOpportunitiesOperation(this); }

  /** Bind the getOpportunity operation. */
  getOpportunity(): management.GetOpportunityOperation { return new management.GetOpportunityOperation(this); }

  /** Bind the createOpportunity operation. */
  createOpportunity(): management.CreateOpportunityOperation { return new management.CreateOpportunityOperation(this); }

  /** Bind the updateOpportunity operation. */
  updateOpportunity(): management.UpdateOpportunityOperation { return new management.UpdateOpportunityOperation(this); }

  /** Bind the deleteOpportunity operation. */
  deleteOpportunity(): management.DeleteOpportunityOperation { return new management.DeleteOpportunityOperation(this); }

  /** Bind the listRecords operation. */
  listRecords(): management.ListRecordsOperation { return new management.ListRecordsOperation(this); }

  /** Bind the getRecord operation. */
  getRecord(): management.GetRecordOperation { return new management.GetRecordOperation(this); }

  /** Bind the createRecord operation. */
  createRecord(): management.CreateRecordOperation { return new management.CreateRecordOperation(this); }

  /** Bind the updateRecord operation. */
  updateRecord(): management.UpdateRecordOperation { return new management.UpdateRecordOperation(this); }

  /** Bind the deleteRecord operation. */
  deleteRecord(): management.DeleteRecordOperation { return new management.DeleteRecordOperation(this); }

  /** Resolve the API key and send one bounded JSON-2 search. */
  search(call: Call, body: Uint8Array): Promise<Exchange> {
    return this[callModel](call, 'res.partner', 'search_read', body);
  }

  /** Send one bounded JSON-2 request using the current call credentials. */
  async [callModel](call: Call, model: string, method: string, body: Uint8Array): Promise<Exchange> {
    const send = await this[prepareModelCall](call, model, method, body);
    return send ? send(call.context.cancellationSignal) : emptyExchange('credential');
  }

  /** Resolve credentials before the create fence claims a provider send. */
  async [prepareModelCall](
    call: Call, model: string, method: string, body: Uint8Array,
  ): Promise<((signal: AbortSignal) => Promise<Exchange>) | undefined> {
    let apiKey: string;
    try {
      const credentials = await this.credentials.resolve(call, call.context.cancellationSignal);
      apiKey = credentials.apiKey instanceof SecretString ? credentials.apiKey.reveal() : '';
    } catch { return undefined; }
    return isHeaderSafeCredential(apiKey)
      ? signal => this.sendModel(model, method, body, apiKey, signal)
      : undefined;
  }

  /** Send a JSON-2 request under the caller's cancellation signal. */
  private async sendModel(model: string, method: string, body: Uint8Array, apiKey: string, signal: AbortSignal): Promise<Exchange> {
    if (!/^[a-z][a-z0-9_.]{1,127}(?![\s\S])/u.test(model) || !['search_read', 'read', 'create', 'write', 'unlink'].includes(method))
      return emptyExchange('request');
    const request: ProviderRequest = {
      url: `${this.baseURL}/json/2/${model}/${method}`, method: 'POST',
      headers: { Authorization: `Bearer ${apiKey}`, 'X-Odoo-Database': this.database, 'Content-Type': 'application/json', Accept: 'application/json' },
      body, maxResponseBytes: this.maxResponseBytes, timeoutMs: this.timeoutMs,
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
        return { status: error.status, body: new Uint8Array(),
          retryAfterMs: parseRetryAfter(header(error.headers ?? {}, 'retry-after')), error: 'read' };
      } else return emptyExchange('request');
    }
    const retryAfterMs = parseRetryAfter(header(response.headers, 'retry-after'));
    if (isTooLarge || response.body.length > this.maxResponseBytes)
      return { status: response.status, body: new Uint8Array(), retryAfterMs, error: 'tooLarge' };
    return { status: response.status, body: response.body, retryAfterMs };
  }
}

/** Search company partners by Odoo ilike name pattern. */
export class SearchPartnersOperation implements Query<SearchPartnersInput, PartnerSearchPage> {
  /** Bind one Odoo client. */ constructor(private readonly client: OdooClient) {}
  /** Return the generated Query contract. */ definition(): QueryDefinition { return SearchPartnersDefinition; }
  /** Search once and classify provider outcomes consistently with Go. */
  async invoke(call: Call, input: SearchPartnersInput): Promise<QueryAttempt<PartnerSearchPage>> {
    if (!isValidNamePattern(input?.namePattern) || !Number.isSafeInteger(input.limit ?? 0) || (input.limit ?? 0) < 0 || (input.limit ?? 0) > 100)
      return terminal('defect', 'VALIDATION', 'name pattern or limit is invalid');
    const limit = input.limit || 20;
    const body = Buffer.from(JSON.stringify({ domain: [['is_company', '=', true], ['name', 'ilike', input.namePattern]], fields: ['id', 'name'], limit }));
    const exchange = await this.client.search(call, body);
    if (exchange.error === 'credential') return terminal('defect', 'AUTHENTICATION', 'Odoo API key is unavailable or invalid');
    if (exchange.error === 'request') return retry('TRANSPORT', 'Odoo request failed');
    if (exchange.status === 429) return retry('RATE_LIMIT', 'Odoo rate limited the request', exchange.retryAfterMs);
    if (exchange.status === 408 || exchange.status >= 500) return retry('AVAILABILITY', 'Odoo is temporarily unavailable', exchange.retryAfterMs);
    if (exchange.status !== 200) return terminal('providerRejected', 'PROVIDER_REJECTION', `Odoo rejected HTTP ${exchange.status}`);
    if (exchange.error === 'tooLarge') return terminal('invalidResponse', 'RESPONSE_TOO_LARGE', 'Odoo response exceeded the configured limit');
    if (exchange.error === 'read') return retry('TRANSPORT', 'Odoo response was interrupted');
    const page = decodePartners(exchange.body, limit);
    if (!page) return terminal('invalidResponse', 'PROTOCOL', 'Odoo returned invalid partner data');
    return newQueryBranch('found', page);
  }
}

function isValidNamePattern(value: unknown): value is string {
  return typeof value === 'string' && value.length > 0 && value.trim() === value &&
    new TextEncoder().encode(value).length <= 256 && ![0, 10, 13].some(code => value.includes(String.fromCharCode(code))) &&
    !/(?:[\uD800-\uDBFF](?![\uDC00-\uDFFF])|(?<![\uD800-\uDBFF])[\uDC00-\uDFFF])/.test(value);
}
function emptyExchange(error: NonNullable<Exchange['error']>): Exchange { return { status: 0, body: new Uint8Array(), retryAfterMs: 0, error }; }
function failure(kind: Failure['kind'], message: string): Failure { return { provider: 'odoo', operation: 'searchPartners', kind, message }; }
function terminal(branch: string, kind: Failure['kind'], message: string): QueryAttempt<PartnerSearchPage> { return newQueryBranch(branch, emptyPage(), {}, failure(kind, message)); }
function retry(kind: Failure['kind'], message: string, delay = 0): QueryAttempt<PartnerSearchPage> { return newQueryRetry(failure(kind, message), delay); }
function header(headers: ProviderResponse['headers'], name: string): string {
  const entry = Object.entries(headers).find(([key]) => key.toLowerCase() === name)?.[1];
  return Array.isArray(entry) ? entry[0] ?? '' : entry ?? '';
}
function isObject(value: unknown): value is Record<string, unknown> { return typeof value === 'object' && value !== null && !Array.isArray(value); }
function decodePartners(body: Uint8Array, limit: number): PartnerSearchPage | undefined {
  try {
    const raw = parseJSONNumberTokens(new TextDecoder('utf-8', { fatal: true }).decode(body));
    if (!Array.isArray(raw) || raw.length > limit) return undefined;
    const partners: Partner[] = [];
    for (const item of raw) {
      if (!isObject(item) || typeof item.name !== 'string' || !item.name) return undefined;
      const id = decodeSignedInteger(item.id);
      if (typeof id === 'number' ? id <= 0 : id.rawJSON.startsWith('-')) return undefined;
      partners.push({ id, name: item.name });
    }
    return { partners };
  } catch { return undefined; }
}
