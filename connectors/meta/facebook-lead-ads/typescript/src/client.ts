// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { SecretString, newQueryBranch, newQueryRetry, type Call, type CredentialProvider, type Failure, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { GetLeadDefinition, ListLeadFormsDefinition, ListLeadsDefinition } from './generated/definitions.js';
import type { Config, Credentials, GetLeadInput, LeadFormMetadata, LeadFormsPage, LeadMetadata, ListLeadFormsInput, ListLeadsInput, LeadsPage } from './generated/models.js';

const emptyPage = (): LeadFormsPage => ({ forms: [], nextCursor: '' });
const emptyLead = (): LeadMetadata => ({ id: '', formId: '', adId: '', createdTime: '' });
const numericID = /^[0-9]{1,40}(?![\s\S])/;

/** Optional provider transport for local tests and examples. */
export interface FacebookLeadAdsClientOptions {
  /** One bounded provider request sender. */ send?: (request: ProviderRequest) => Promise<ProviderResponse>;
}

interface ProviderOutcome {
  body?: Uint8Array;
  branch?: string;
  failure?: Failure;
  retry?: boolean;
  retryAfterMs?: number;
}

/** Authenticated Meta client with call-time Page token resolution. */
export class FacebookLeadAdsClient {
  private readonly baseUrl: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly sendRequest: (request: ProviderRequest) => Promise<ProviderResponse>;

  /** Validate configuration without contacting Meta. */
  constructor(config: Config, private readonly credentials: CredentialProvider<Credentials>, options: FacebookLeadAdsClientOptions = {}) {
    if (!credentials) throw new TypeError('Facebook Lead Ads credential source is required');
    this.baseUrl = validateBaseURL(config.baseUrl || 'https://graph.facebook.com/v25.0');
    this.timeoutMs = config.timeoutMs || 15_000;
    this.maxResponseBytes = config.maxResponseBytes || 1_048_576;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0) throw new TypeError('Meta timeout is invalid');
    if (!Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0) throw new TypeError('Meta response limit is invalid');
    this.sendRequest = options.send ?? sendProviderRequest;
  }

  /** Bind the listLeads Query. */
  listLeads(): ListLeadsOperation { return new ListLeadsOperation(this); }

  /** Bind the Page form Query. */ listLeadForms(): ListLeadFormsOperation { return new ListLeadFormsOperation(this); }
  /** Bind the lead identity Query. */ getLead(): GetLeadOperation { return new GetLeadOperation(this); }

  /** Fetch one provider response and classify transport and HTTP failures. */
  async exchange(call: Call, operation: string, path: string): Promise<ProviderOutcome> {
    let accessToken: string;
    try {
      const resolved = await this.credentials.resolve(call, call.context.cancellationSignal);
      accessToken = resolved.pageAccessToken instanceof SecretString ? resolved.pageAccessToken.reveal() : '';
    } catch { return { branch: 'defect', failure: failure(operation, 'AUTHENTICATION', 'connection credentials are unavailable or invalid') }; }
    if (!accessToken || !isHeaderSafeCredential(accessToken)) return { branch: 'defect', failure: failure(operation, 'AUTHENTICATION', 'connection credentials are unavailable or invalid') };
    const request: ProviderRequest = {
      url: `${this.baseUrl}${path}`, method: 'GET',
      headers: { Accept: 'application/json', Authorization: `Bearer ${accessToken}`, 'User-Agent': 'Dex Connector (https://superdurable.io)' },
      maxResponseBytes: this.maxResponseBytes, timeoutMs: this.timeoutMs,
      addressPolicy: this.baseUrl.startsWith('https://') ? 'publicHTTPS' : 'privateNetworkHTTP',
      signal: call.context.cancellationSignal,
    };
    let response: ProviderResponse;
    try { response = await this.sendRequest(request); }
    catch (error) {
      if (error instanceof BodyTooLargeError && error.status !== undefined) {
        response = { status: error.status, headers: error.headers ?? {}, body: new Uint8Array() };
        if (response.status === 200) return { branch: 'invalidResponse', failure: failure(operation, 'RESPONSE_TOO_LARGE', 'Meta response exceeded the configured limit') };
      } else return { retry: true, failure: failure(operation, 'TRANSPORT', 'Meta request failed') };
    }
    const status = response.status;
    const retryAfter = parseRetryAfter(headerValue(response.headers['retry-after']));
    const oversized = response.body.byteLength > this.maxResponseBytes;
    if (!oversized && containsAccessToken(response.body, accessToken)) return { branch: 'defect', failure: failure(operation, 'AUTHENTICATION', 'connection credentials are unavailable or invalid') };
    if (status === 429) return { retry: true, retryAfterMs: retryAfter, failure: failure(operation, 'RATE_LIMIT', 'Meta rate limited the request') };
    if (status === 408 || status >= 500) return { retry: true, retryAfterMs: retryAfter, failure: failure(operation, 'AVAILABILITY', 'Meta is temporarily unavailable') };
    const graphError = status >= 400 && !oversized ? decodeGraphError(response.body) : undefined;
    if (graphError?.isThrottled) return { retry: true, retryAfterMs: retryAfter, failure: failure(operation, 'RATE_LIMIT', 'Meta rate limited the request') };
    if (graphError?.isTransient) return { retry: true, retryAfterMs: retryAfter, failure: failure(operation, 'AVAILABILITY', 'Meta reported a transient error') };
    if (status === 404) return { branch: 'notFound', failure: failure(operation, 'NOT_FOUND', 'Meta did not find the resource') };
    if (status !== 200) return { branch: 'providerRejected', failure: failure(operation, 'PROVIDER_REJECTION', `Meta rejected HTTP ${status}`) };
    if (oversized) return { branch: 'invalidResponse', failure: failure(operation, 'RESPONSE_TOO_LARGE', 'Meta response exceeded the configured limit') };
    return { body: response.body };
  }
}

/** Read one Page of form IDs, names, and statuses without questions. */
export class ListLeadFormsOperation implements Query<ListLeadFormsInput, LeadFormsPage> {
  /** Bind the provider client. */ constructor(private readonly client: FacebookLeadAdsClient) {}
  /** Return the manifest-generated contract. */ definition(): QueryDefinition { return ListLeadFormsDefinition; }
  /** Read one form page or select a Go-compatible optional branch. */
  async invoke(call: Call, input: ListLeadFormsInput): Promise<QueryAttempt<LeadFormsPage>> {
    if (!input || typeof input.pageId !== 'string' || !numericID.test(input.pageId) || (input.after !== undefined && (typeof input.after !== 'string' || Buffer.byteLength(input.after) > 4096 || /[\r\n\0]/.test(input.after)))) {
      return terminal('listLeadForms', 'defect', 'VALIDATION', 'Page ID or cursor is invalid', emptyPage());
    }
    const query = new URLSearchParams({ fields: 'id,name,status', limit: '100' });
    if (input.after) query.set('after', input.after);
    const result = await this.client.exchange(call, 'listLeadForms', `/${input.pageId}/leadgen_forms?${query}`);
    if (result.retry) return newQueryRetry(result.failure!, result.retryAfterMs);
    if (result.failure) return newQueryBranch(result.branch!, emptyPage(), {}, result.failure);
    const document = parseJSON(result.body!);
    if (!isObject(document) || !Array.isArray(document.data) || document.data.length > 100) return invalid('listLeadForms', emptyPage());
    const paging = document.paging ?? {};
    if (!isObject(paging)) return invalid('listLeadForms', emptyPage());
    const cursors = paging.cursors ?? {};
    if (!isObject(cursors)) return invalid('listLeadForms', emptyPage());
    const after = cursors.after ?? '';
    if (typeof after !== 'string' || Buffer.byteLength(after) > 4096) return invalid('listLeadForms', emptyPage());
    const forms: LeadFormMetadata[] = [];
    for (const item of document.data) {
      if (!isObject(item) || typeof item.id !== 'string' || !numericID.test(item.id) || typeof item.name !== 'string' || !item.name || (item.status != null && typeof item.status !== 'string')) return invalid('listLeadForms', emptyPage());
      forms.push({ id: item.id, name: item.name, status: item.status as string | undefined ?? '' });
    }
    return newQueryBranch('listed', { forms, nextCursor: after });
  }
}

/** Read one lead's identity without answer fields. */
export class GetLeadOperation implements Query<GetLeadInput, LeadMetadata> {
  /** Bind the provider client. */ constructor(private readonly client: FacebookLeadAdsClient) {}
  /** Return the manifest-generated contract. */ definition(): QueryDefinition { return GetLeadDefinition; }
  /** Read lead metadata or select a Go-compatible optional branch. */
  async invoke(call: Call, input: GetLeadInput): Promise<QueryAttempt<LeadMetadata>> {
    if (!input || typeof input.leadId !== 'string' || !numericID.test(input.leadId)) return terminal('getLead', 'defect', 'VALIDATION', 'lead ID must be numeric', emptyLead());
    const query = new URLSearchParams({ fields: 'id,created_time,form_id,ad_id' });
    const result = await this.client.exchange(call, 'getLead', `/${input.leadId}?${query}`);
    if (result.retry) return newQueryRetry(result.failure!, result.retryAfterMs);
    if (result.failure) return newQueryBranch(result.branch!, emptyLead(), {}, result.failure);
    const document = parseJSON(result.body!);
    if (!isObject(document) || typeof document.id !== 'string' || !numericID.test(document.id) || typeof document.form_id !== 'string' || !numericID.test(document.form_id) || typeof document.created_time !== 'string' || !document.created_time || (document.ad_id != null && (typeof document.ad_id !== 'string' || (document.ad_id && !numericID.test(document.ad_id))))) return invalid('getLead', emptyLead());
    return newQueryBranch('found', { id: document.id, formId: document.form_id, adId: document.ad_id as string | undefined ?? '', createdTime: document.created_time });
  }
}

/** Read one page of lead identities from a single Meta form. */
export class ListLeadsOperation implements Query<ListLeadsInput, LeadsPage> {
  /** Bind the authenticated Graph API client. */
  constructor(private readonly client: FacebookLeadAdsClient) {}
  /** Return the manifest-generated listLeads contract. */
  definition(): QueryDefinition { return ListLeadsDefinition; }
  /** Fetch identity fields and return the opaque continuation cursor. */
  async invoke(call: Call, input: ListLeadsInput): Promise<QueryAttempt<LeadsPage>> {
    const empty: LeadsPage = { leads: [], nextCursor: '' };
    const after = input?.after ?? '';
    if (!input || typeof input.formId !== 'string' || !numericID.test(input.formId)
        || typeof after !== 'string' || Buffer.byteLength(after) > 4096 || /[\r\n\0]/.test(after))
      return terminal('listLeads', 'defect', 'VALIDATION', 'form ID or cursor is invalid', empty);
    const query = new URLSearchParams({ fields: 'id,created_time,form_id,ad_id', limit: '100' });
    if (after) query.set('after', after);
    const result = await this.client.exchange(call, 'listLeads', `/${input.formId}/leads?${query}`);
    if (result.retry) return newQueryRetry(result.failure!, result.retryAfterMs);
    if (result.failure) return newQueryBranch(result.branch!, empty, {}, result.failure);
    const page = parseJSON(result.body!);
    if (!isObject(page) || !Array.isArray(page.data) || page.data.length > 100) return invalid('listLeads', empty);
    if (page.paging != null && !isObject(page.paging)) return invalid('listLeads', empty);
    const cursors = page.paging?.cursors;
    if (cursors != null && !isObject(cursors)) return invalid('listLeads', empty);
    const nextCursor = cursors?.after ?? '';
    if (typeof nextCursor !== 'string' || Buffer.byteLength(nextCursor) > 4096) return invalid('listLeads', empty);
    const leads: LeadMetadata[] = [];
    for (const row of page.data) {
      if (!isObject(row) || typeof row.id !== 'string' || !numericID.test(row.id) || row.form_id !== input.formId
          || typeof row.created_time !== 'string' || !row.created_time) return invalid('listLeads', empty);
      const adId = row.ad_id ?? '';
      if (typeof adId !== 'string' || (adId && !numericID.test(adId))) return invalid('listLeads', empty);
      leads.push({ id: row.id, formId: input.formId, adId, createdTime: row.created_time });
    }
    return newQueryBranch('listed', { leads, nextCursor });
  }
}

function failure(operation: string, kind: Failure['kind'], message: string): Failure { return { provider: 'facebook-lead-ads', operation, kind, message }; }
function terminal<Output>(operation: string, branch: string, kind: Failure['kind'], message: string, empty: Output): QueryAttempt<Output> { return newQueryBranch(branch, empty, {}, failure(operation, kind, message)); }
function invalid<Output>(operation: string, empty: Output): QueryAttempt<Output> { return terminal(operation, 'invalidResponse', 'PROTOCOL', 'Meta returned invalid JSON', empty); }
/** Decode Meta's Graph API error envelope; undefined means the body is not one. */
function decodeGraphError(body: Uint8Array): { isThrottled: boolean; isTransient: boolean } | undefined {
  const document = parseJSON(body);
  if (!isObject(document) || !isObject(document.error)) return undefined;
  const code = document.error.code ?? 0n;
  const isTransient = document.error.is_transient ?? false;
  if (typeof code !== 'bigint' || code < -(1n << 63n) || code >= (1n << 63n) || typeof isTransient !== 'boolean') return undefined;
  const numericCode = Number(code);
  // Meta documents these rate-limit codes, which Graph returns with HTTP 4xx.
  const isThrottled = [4, 17, 32, 341, 613].includes(numericCode) || (numericCode >= 80_000 && numericCode <= 80_014);
  return { isThrottled, isTransient };
}
function isObject(value: unknown): value is Record<string, unknown> { return typeof value === 'object' && value !== null && !Array.isArray(value); }
function parseJSON(body: Uint8Array): unknown {
  try {
    return JSON.parse(Buffer.from(body).toString('utf8'), (key, value: unknown, context?: { source?: string }) => {
      // Go accepts only integer tokens in Graph error codes, even when a decimal has an integral value.
      if (key.toLowerCase() === 'code' && typeof value === 'number' && context?.source
          && context.source.length <= 20 && /^-?[0-9]+$/.test(context.source)) return BigInt(context.source);
      if (!isObject(value)) return value;
      return Object.fromEntries(Object.entries(value).map(([name, field]) => [name.toLowerCase().replaceAll('ſ','s'), field]));
    });
  } catch { return undefined; }
}
function headerValue(value: string | string[] | undefined): string { return Array.isArray(value) ? value[0] ?? '' : value ?? ''; }

function containsAccessToken(body: Uint8Array, token: string): boolean {
  const bytes = Buffer.from(body);
  if (bytes.includes(token)) return true;
  if (!bytes.includes(0x5c)) return false;
  const text = bytes.toString('utf8');
  let start = text.indexOf('"');
  while (start >= 0) {
    let end = start + 1;
    for (; end < text.length; end++) {
      if (text[end] === '\\') end++;
      else if (text[end] === '"') break;
    }
    if (end >= text.length) return false;
    try {
      if ((JSON.parse(text.slice(start, end + 1)) as string).includes(token)) return true;
    } catch { return false; }
    start = text.indexOf('"', end + 1);
  }
  return false;
}
