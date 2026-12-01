// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { SecretString, newQueryBranch, newQueryRetry, type Call, type CredentialProvider, type Failure, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import {
  GetAdDefinition, GetInsightsDefinition, ListAdSetsDefinition, ListAdsDefinition, ListCampaignsDefinition,
} from './generated/definitions.js';
import type {
  AdMetadata, Config, Credentials, GetAdInput, GetInsightsInput, InsightMetrics, InsightsPage,
  ListMarketingObjectsInput, MarketingObjectsPage,
} from './generated/models.js';

const emptyAd = (): AdMetadata => ({ id: '', name: '', status: '', effectiveStatus: '' });
const numericID = /^[0-9]{1,40}$/;
const objectID = /^(?:act_)?[0-9]{1,40}$/;
const datePreset = /^[a-z0-9_]{1,40}$/;
const cursor = /^[A-Za-z0-9_+=/-]{1,1000}$/;
const date = /^[0-9]{4}-[0-9]{2}-[0-9]{2}$/;
const count = /^[0-9]+$/;
const amount = /^[0-9]+(?:\.[0-9]+)?$/;
const adFields = 'id,name,status,effective_status';
const insightFields = 'account_id,campaign_id,adset_id,ad_id,date_start,date_stop,impressions,clicks,spend';

/** Optional provider transport for local tests and examples. */
export interface MetaAdsInsightsClientOptions {
  /** One bounded provider request sender. */ send?: (request: ProviderRequest) => Promise<ProviderResponse>;
}

interface ProviderOutcome {
  body?: Uint8Array;
  document?: unknown;
  branch?: string;
  failure?: Failure;
  retry?: boolean;
  retryAfterMs?: number;
}

/** Authenticated Marketing API client with call-time token resolution. */
export class MetaAdsInsightsClient {
  private readonly baseUrl: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly sendRequest: (request: ProviderRequest) => Promise<ProviderResponse>;

  /** Validate configuration without contacting Meta. */
  constructor(config: Config, private readonly credentials: CredentialProvider<Credentials>, options: MetaAdsInsightsClientOptions = {}) {
    if (!credentials) throw new TypeError('Meta Ads Insights credential source is required');
    this.baseUrl = validateBaseURL(config.baseUrl || 'https://graph.facebook.com/v25.0');
    this.timeoutMs = config.timeoutMs || 15_000;
    this.maxResponseBytes = config.maxResponseBytes || 1_048_576;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0) throw new TypeError('Meta timeout is invalid');
    if (!Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0) throw new TypeError('Meta response limit is invalid');
    this.sendRequest = options.send ?? sendProviderRequest;
  }

  /** Bind the ad Query. */ getAd(): GetAdOperation { return new GetAdOperation(this); }
  /** Bind the ads collection Query. */ listAds(): ListAdsOperation { return new ListAdsOperation(this); }
  /** Bind the ad sets collection Query. */ listAdSets(): ListAdSetsOperation { return new ListAdSetsOperation(this); }
  /** Bind the campaigns collection Query. */ listCampaigns(): ListCampaignsOperation { return new ListCampaignsOperation(this); }
  /** Bind the performance insights Query. */ getInsights(): GetInsightsOperation { return new GetInsightsOperation(this); }

  /** Fetch one provider response and classify transport and HTTP failures. */
  async exchange(call: Call, operation: string, path: string): Promise<ProviderOutcome> {
    let accessToken: string;
    try {
      const resolved = await this.credentials.resolve(call, call.context.cancellationSignal);
      accessToken = resolved.userAccessToken instanceof SecretString ? resolved.userAccessToken.reveal() : '';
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
    if (Buffer.from(response.body).includes(accessToken)) return { branch: 'defect', failure: failure(operation, 'AUTHENTICATION', 'connection credentials are unavailable or invalid') };
    if (status === 429) return { retry: true, retryAfterMs: retryAfter, failure: failure(operation, 'RATE_LIMIT', 'Meta rate limited the request') };
    if (status === 408 || status >= 500) return { retry: true, retryAfterMs: retryAfter, failure: failure(operation, 'AVAILABILITY', 'Meta is temporarily unavailable') };
    const graphError = status >= 400 ? decodeGraphError(response.body) : undefined;
    if (graphError?.isThrottled) return { retry: true, retryAfterMs: retryAfter, failure: failure(operation, 'RATE_LIMIT', 'Meta rate limited the request') };
    if (graphError?.isTransient) return { retry: true, retryAfterMs: retryAfter, failure: failure(operation, 'AVAILABILITY', 'Meta reported a transient error') };
    if (status === 404) return { branch: 'notFound', failure: failure(operation, 'NOT_FOUND', 'Meta did not find the resource') };
    if (status !== 200) return { branch: 'providerRejected', failure: failure(operation, 'PROVIDER_REJECTION', `Meta rejected HTTP ${status}`) };
    if (response.body.length > this.maxResponseBytes) return { branch: 'invalidResponse', failure: failure(operation, 'RESPONSE_TOO_LARGE', 'Meta response exceeded the configured limit') };
    const document = parseJSON(response.body);
    if (reflectsToken(document, accessToken))
      return { branch: 'defect', failure: failure(operation, 'AUTHENTICATION', 'connection credentials are unavailable or invalid') };
    return { body: response.body, document };
  }
}

/** Read one ad's identity and delivery status. */
export class GetAdOperation implements Query<GetAdInput, AdMetadata> {
  /** Bind the provider client. */ constructor(private readonly client: MetaAdsInsightsClient) {}
  /** Return the manifest-generated contract. */ definition(): QueryDefinition { return GetAdDefinition; }
  /** Classify ad lookups consistently with Go. */
  async invoke(call: Call, input: GetAdInput): Promise<QueryAttempt<AdMetadata>> {
    if (!input || !matches(numericID, input.adId))
      return terminal('getAd', 'defect', 'VALIDATION', 'ad ID is invalid', emptyAd());
    const query = new URLSearchParams({ fields: adFields });
    const result = await this.client.exchange(call, 'getAd', `/${input.adId}?${query}`);
    if (result.retry) return newQueryRetry(result.failure!, result.retryAfterMs);
    if (result.failure) return newQueryBranch(result.branch!, emptyAd(), {}, result.failure);
    const ad = projectAd(result.document, input.adId);
    if (!ad) return invalid('getAd', emptyAd());
    return newQueryBranch('found', ad);
  }
}

function projectAd(value: unknown, requestedID: string): AdMetadata | undefined {
  if (!isObject(value) || value.id !== requestedID) return undefined;
  const name = value.name;
  const status = value.status;
  const effectiveStatus = value.effective_status;
  if (typeof name !== 'string' || !name || typeof status !== 'string' || !status || typeof effectiveStatus !== 'string' || !effectiveStatus) return undefined;
  return { id: requestedID, name, status, effectiveStatus };
}

function failure(operation: string, kind: Failure['kind'], message: string): Failure { return { provider: 'meta-ads-insights', operation, kind, message }; }
function terminal<Output>(operation: string, branch: string, kind: Failure['kind'], message: string, empty: Output): QueryAttempt<Output> { return newQueryBranch(branch, empty, {}, failure(operation, kind, message)); }
function invalid<Output>(operation: string, empty: Output): QueryAttempt<Output> { return terminal(operation, 'invalidResponse', 'PROTOCOL', 'Meta returned invalid JSON', empty); }
/** Decode Meta's Graph API error envelope; undefined means the body is not one. */
function decodeGraphError(body: Uint8Array): { isThrottled: boolean; isTransient: boolean } | undefined {
  const document = parseJSON(body);
  if (!isObject(document) || !isObject(document.error)) return undefined;
  const code = document.error.code ?? 0;
  const isTransient = document.error.is_transient ?? false;
  if (!Number.isSafeInteger(code) || typeof isTransient !== 'boolean') return undefined;
  const numericCode = code as number;
  // Meta documents these rate-limit codes, which Graph returns with HTTP 4xx.
  const isThrottled = [4, 17, 32, 341, 613].includes(numericCode) || (numericCode >= 80_000 && numericCode <= 80_014);
  return { isThrottled, isTransient };
}
function isObject(value: unknown): value is Record<string, unknown> { return typeof value === 'object' && value !== null && !Array.isArray(value); }
function parseJSON(body: Uint8Array): unknown { try { return JSON.parse(new TextDecoder('utf-8', { fatal: true }).decode(body)) as unknown; } catch { return undefined; } }
function headerValue(value: string | string[] | undefined): string { return Array.isArray(value) ? value[0] ?? '' : value ?? ''; }

abstract class ListMarketingObjectsOperation implements Query<ListMarketingObjectsInput, MarketingObjectsPage> {
  protected abstract readonly collection: string;
  protected abstract readonly contract: QueryDefinition;

  /** Bind the Meta client used for each provider attempt. */
  constructor(private readonly client: MetaAdsInsightsClient) {}

  /** Return the manifest-generated collection Query contract. */
  definition(): QueryDefinition { return this.contract; }

  /** Return one ordered page and an opaque cursor for the next page. */
  async invoke(call: Call, input: ListMarketingObjectsInput): Promise<QueryAttempt<MarketingObjectsPage>> {
    const operation = this.contract.operation.operationId;
    const empty: MarketingObjectsPage = { objects: [], nextCursor: '' };
    if (!input || !matches(numericID, input.accountId) || !validLimit(input.limit) || !optionalMatch(cursor, input.after))
      return terminal(operation, 'defect', 'VALIDATION', 'ad account ID, limit, or cursor is invalid', empty);
    const query = pageQuery(adFields, input.limit, input.after);
    const result = await this.client.exchange(call, operation, `/act_${input.accountId}/${this.collection}?${query}`);
    if (result.retry) return newQueryRetry(result.failure!, result.retryAfterMs);
    if (result.failure) return newQueryBranch(result.branch!, empty, {}, result.failure);
    try {
      const { rows, nextCursor } = readPage(result.document);
      const objects = rows.map(row => {
        const identity = row.id;
        const ad = matches(numericID, identity) ? projectAd(row, identity) : undefined;
        if (!ad) throw new TypeError('invalid Meta collection metadata');
        return ad;
      });
      return newQueryBranch('listed', { objects, nextCursor });
    } catch {
      return invalid(operation, empty);
    }
  }
}

/** Read one page of ads on an account. */
export class ListAdsOperation extends ListMarketingObjectsOperation {
  protected readonly collection = 'ads';
  protected readonly contract = ListAdsDefinition;
}

/** Read one page of ad sets on an account. */
export class ListAdSetsOperation extends ListMarketingObjectsOperation {
  protected readonly collection = 'adsets';
  protected readonly contract = ListAdSetsDefinition;
}

/** Read one page of campaigns on an account. */
export class ListCampaignsOperation extends ListMarketingObjectsOperation {
  protected readonly collection = 'campaigns';
  protected readonly contract = ListCampaignsDefinition;
}

/** Read performance metrics for an account, campaign, ad set, or ad. */
export class GetInsightsOperation implements Query<GetInsightsInput, InsightsPage> {
  /** Bind the Meta client used for each provider attempt. */
  constructor(private readonly client: MetaAdsInsightsClient) {}

  /** Return the manifest-generated insights Query contract. */
  definition(): QueryDefinition { return GetInsightsDefinition; }

  /** Return one page with decimal metrics kept as their original text. */
  async invoke(call: Call, input: GetInsightsInput): Promise<QueryAttempt<InsightsPage>> {
    const operation = 'getInsights';
    const empty: InsightsPage = { rows: [], nextCursor: '' };
    if (!input || !matches(objectID, input.objectId) || !validLimit(input.limit) ||
      !optionalMatch(datePreset, input.datePreset) || !optionalMatch(cursor, input.after))
      return terminal(operation, 'defect', 'VALIDATION', 'ad object ID, date preset, limit, or cursor is invalid', empty);
    const query = pageQuery(insightFields, input.limit, input.after);
    if (input.datePreset) query.set('date_preset', input.datePreset);
    query.sort();
    const result = await this.client.exchange(call, operation, `/${input.objectId}/insights?${query}`);
    if (result.retry) return newQueryRetry(result.failure!, result.retryAfterMs);
    if (result.failure) return newQueryBranch(result.branch!, empty, {}, result.failure);
    try {
      const { rows, nextCursor } = readPage(result.document);
      return newQueryBranch('listed', { rows: rows.map(readMetrics), nextCursor });
    } catch {
      return invalid(operation, empty);
    }
  }
}

function matches(pattern: RegExp, value: unknown): value is string {
  return typeof value === 'string' && pattern.exec(value)?.[0] === value;
}

function optionalMatch(pattern: RegExp, value: unknown): boolean { return value === '' || matches(pattern, value); }

function validLimit(limit: number): boolean { return Number.isSafeInteger(limit) && limit >= 0 && limit <= 500; }

function pageQuery(fields: string, limit: number, after: string): URLSearchParams {
  const query = new URLSearchParams({ fields });
  if (limit) query.set('limit', String(limit));
  if (after) query.set('after', after);
  query.sort();
  return query;
}

function readPage(value: unknown): { rows: Record<string, unknown>[]; nextCursor: string } {
  if (!isObject(value) || !Array.isArray(value.data)) throw new TypeError('invalid Meta page data');
  const rows = value.data.map(asObject);
  const paging = value.paging == null ? {} : asObject(value.paging);
  const cursors = paging.cursors == null ? {} : asObject(paging.cursors);
  const after = text(cursors.after);
  if (!text(paging.next)) return { rows, nextCursor: '' };
  if (!matches(cursor, after)) throw new TypeError('invalid Meta next-page cursor');
  return { rows, nextCursor: after };
}

function asObject(value: unknown): Record<string, unknown> {
  if (!isObject(value)) throw new TypeError('invalid Meta object');
  return value;
}

function text(value: unknown): string {
  if (value == null) return '';
  if (typeof value !== 'string') throw new TypeError('invalid Meta text field');
  return value;
}

function readMetrics(row: Record<string, unknown>): InsightMetrics {
  const metrics = {
    accountId: text(row.account_id), campaignId: text(row.campaign_id),
    adSetId: text(row.adset_id), adId: text(row.ad_id), dateStart: text(row.date_start),
    dateStop: text(row.date_stop), impressions: text(row.impressions), clicks: text(row.clicks), spend: text(row.spend),
  };
  if (!metrics.accountId || !matches(date, metrics.dateStart) || !matches(date, metrics.dateStop) ||
      !matches(count, metrics.impressions) || !matches(count, metrics.clicks) || !matches(amount, metrics.spend))
    throw new TypeError('invalid Meta insights metrics');
  return metrics;
}

function reflectsToken(document: unknown, token: string): boolean {
  const values = [document];
  while (values.length) {
    const value = values.pop();
    if (typeof value === 'string' && value.includes(token)) return true;
    if (Array.isArray(value)) {
      for (const item of value) values.push(item);
    } else if (isObject(value)) {
      for (const item of Object.values(value)) values.push(item);
    }
  }
  return false;
}
