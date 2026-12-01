// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  newQueryBranch,
  newQueryRetry,
  type Call,
  type Failure,
  type Query,
  type QueryAttempt,
  type QueryDefinition,
} from '@superdurable/connectors-sdk';
import type { SearchConsoleClient } from './client.js';
import {
  GetSiteDefinition,
  InspectURLDefinition,
  QuerySearchAnalyticsDefinition,
} from './generated/definitions.js';
import type {
  GetSiteInput,
  Site,
  InspectURLInput,
  IndexStatusResult,
  URLInspectionResult,
  QuerySearchAnalyticsInput,
  SearchAnalyticsRow,
  SearchAnalyticsResult,
} from './models.js';

interface ReadRequest {
  path: string;
  payload?: Record<string, unknown>;
  inspection?: boolean;
}
type Document = Record<string, unknown>;
function object(value: unknown): Document {
  if (!value || typeof value !== 'object' || Array.isArray(value))
    throw new TypeError('Expected a Search Console resource');
  return value as Document;
}
function text(value: unknown): string {
  if (value == null) return '';
  if (typeof value !== 'string') throw new TypeError('Expected a string');
  return value;
}
function validURL(value: string): boolean {
  if (
    typeof value !== 'string' ||
    !/^https?:\/\//i.test(value) ||
    Array.from(value).some((character) => character.charCodeAt(0) < 32 || character.charCodeAt(0) === 127) ||
    /%(?![0-9a-f]{2})/i.test(value)
  )
    return false;
  try {
    const url = new URL(value);
    return !!url.hostname && !url.username && !url.password && !url.search && !url.hash;
  } catch {
    return false;
  }
}
function sitePath(site: string): string {
  if (
    typeof site !== 'string' ||
    (!/^sc-domain:[a-z0-9][a-z0-9.-]{1,252}$/i.test(site) && !(site.endsWith('/') && validURL(site)))
  )
    throw new TypeError('Invalid property URL');
  const escaped = encodeURIComponent(site)
    .replace(/[!'()*]/g, (c) => '%' + c.charCodeAt(0).toString(16).toUpperCase())
    .replace(/%(?:3A|24|26|3D|2B|40)/gi, (c) => decodeURIComponent(c));
  return '/webmasters/v3/sites/' + escaped;
}
function validDate(day: string): boolean {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(day)) return false;
  const date = new Date(day + 'T00:00:00Z');
  return Number.isFinite(date.getTime()) && date.toISOString().slice(0, 10) === day;
}

abstract class SearchConsoleRead<I, O> implements Query<I, O> {
  constructor(private readonly client: SearchConsoleClient) {}
  abstract definition(): QueryDefinition;
  protected abstract readonly success: string;
  protected abstract request(input: I): ReadRequest;
  protected abstract decode(input: I, document: Document): O;
  protected abstract empty(): O;

  /** Execute one bounded read, respecting Google's retry delay and the manifest branches. */
  async invoke(call: Call, input: I): Promise<QueryAttempt<O>> {
    const failure = (kind: Failure['kind'], message: string, operation: string): Failure => ({
      kind,
      message,
      provider: 'google-search-console',
      operation,
    });
    const failed = (branch: string, kind: Failure['kind'], message: string) =>
      newQueryBranch(branch, this.empty(), {}, failure(kind, message, 'read'));
    const retry = (kind: Failure['kind'], delay: number) =>
      newQueryRetry<O>(
        failure(kind, 'Search Console temporarily unavailable', this.definition().operation.operationId),
        delay,
      );
    let request: ReadRequest;
    try {
      request = this.request(input);
    } catch {
      return failed('defect', 'VALIDATION', 'Invalid Search Console input');
    }
    const exchange = await this.client.request(call, request.path, request.payload, request.inspection);
    if (exchange.error === 'credential')
      return failed('defect', 'AUTHENTICATION', 'Connection credentials unavailable');
    if (exchange.status === 429) return retry('RATE_LIMIT', exchange.retryAfterMs);
    if (exchange.status === 408 || exchange.status >= 500)
      return retry('AVAILABILITY', exchange.retryAfterMs);
    if (exchange.error === 'tooLarge')
      return failed('invalidResponse', 'RESPONSE_TOO_LARGE', 'Response exceeds the configured limit');
    if (exchange.error) return retry('TRANSPORT', 0);
    if (exchange.status === 404) return failed('notFound', 'NOT_FOUND', 'Resource not found');
    if (exchange.status !== 200)
      return failed('providerRejected', 'PROVIDER_REJECTION', 'Google rejected the request');
    try {
      return newQueryBranch(
        this.success,
        this.decode(input, object(JSON.parse(Buffer.from(exchange.body).toString('utf8')))),
      );
    } catch {
      return failed('invalidResponse', 'PROTOCOL', 'Invalid Search Console response');
    }
  }
}

/** Read an accessible property's identity and permission. */
export class GetSiteOperation extends SearchConsoleRead<GetSiteInput, Site> {
  protected readonly success = 'found';
  /** Return the generated property Query contract. */
  definition() {
    return GetSiteDefinition;
  }
  protected request(input: GetSiteInput) {
    return { path: sitePath(input.siteUrl) };
  }
  protected empty() {
    return { siteUrl: '', permissionLevel: '' };
  }
  protected decode(input: GetSiteInput, document: Document) {
    const permissionLevel = text(document.permissionLevel);
    if (
      document.siteUrl !== input.siteUrl ||
      !['siteOwner', 'siteFullUser', 'siteRestrictedUser', 'siteUnverifiedUser'].includes(permissionLevel)
    )
      throw new TypeError('Invalid property metadata');
    return { siteUrl: input.siteUrl, permissionLevel };
  }
}

/** Inspect indexed status using the independently configured inspection endpoint. */
export class InspectURLOperation extends SearchConsoleRead<InspectURLInput, URLInspectionResult> {
  protected readonly success = 'inspected';
  /** Return the generated URL inspection contract. */
  definition() {
    return InspectURLDefinition;
  }
  protected empty() {
    return { indexStatusResult: {} };
  }
  protected request(input: InspectURLInput) {
    sitePath(input.siteUrl);
    if (
      !validURL(input.inspectionUrl) ||
      (input.languageCode && !/^[A-Za-z]{2,3}(-[A-Za-z0-9]{2,8})*$/.test(input.languageCode))
    )
      throw new TypeError('Invalid inspection URL or language');
    const payload = {
      siteUrl: input.siteUrl,
      inspectionUrl: input.inspectionUrl,
      ...(input.languageCode ? { languageCode: input.languageCode } : {}),
    };
    return { path: '/v1/urlInspection/index:inspect', inspection: true, payload };
  }
  protected decode(_input: InspectURLInput, document: Document) {
    const node = object(object(document.inspectionResult).indexStatusResult);
    const indexStatusResult: IndexStatusResult = {};
    for (const key of [
      'verdict',
      'coverageState',
      'indexingState',
      'pageFetchState',
      'lastCrawlTime',
      'googleCanonical',
      'userCanonical',
    ] as const) {
      const value = text(node[key]);
      if (value) indexStatusResult[key] = value;
    }
    if (!indexStatusResult.verdict) throw new TypeError('Missing inspection verdict');
    return { indexStatusResult };
  }
}

const dimensions = new Set([
  'date',
  'hour',
  'query',
  'page',
  'country',
  'device',
  'searchAppearance',
  'brandedClassification',
]);
const searchTypes = new Set(['web', 'image', 'video', 'news', 'discover', 'googleNews', 'webMultimodal']);
/** Read grouped search performance for an inclusive range of Pacific dates. */
export class QuerySearchAnalyticsOperation extends SearchConsoleRead<
  QuerySearchAnalyticsInput,
  SearchAnalyticsResult
> {
  protected readonly success = 'queried';
  /** Return the generated analytics Query contract. */
  definition() {
    return QuerySearchAnalyticsDefinition;
  }
  protected empty() {
    return { rows: [] };
  }
  protected request(input: QuerySearchAnalyticsInput) {
    const path = sitePath(input.siteUrl) + '/searchAnalytics/query';
    const { rowLimit = 0, startRow = 0, type = '', dimensions: groups = [] } = input;
    if (
      !validDate(input.startDate) ||
      !validDate(input.endDate) ||
      input.startDate > input.endDate ||
      !Number.isSafeInteger(rowLimit) ||
      rowLimit < 0 ||
      rowLimit > 25000 ||
      !Number.isSafeInteger(startRow) ||
      startRow < 0 ||
      (type && !searchTypes.has(type)) ||
      !Array.isArray(groups) ||
      groups.some((g) => !dimensions.has(g)) ||
      new Set(groups).size !== groups.length
    )
      throw new TypeError('Invalid analytics range or dimensions');
    return {
      path,
      payload: {
        startDate: input.startDate,
        endDate: input.endDate,
        ...(rowLimit ? { rowLimit } : {}),
        ...(startRow ? { startRow } : {}),
        ...(type ? { type } : {}),
        ...(groups.length ? { dimensions: groups } : {}),
      },
    };
  }
  protected decode(_input: QuerySearchAnalyticsInput, document: Document) {
    const items = document.rows ?? [];
    if (!Array.isArray(items) || items.length > 25000) throw new TypeError('Invalid analytics row list');
    const rows = items.map((item: unknown): SearchAnalyticsRow => {
      const node = object(item);
      const row: SearchAnalyticsRow = { clicks: 0, impressions: 0, ctr: 0, position: 0 };
      const keys = node.keys ?? [];
      if (!Array.isArray(keys) || keys.some((k) => typeof k !== 'string'))
        throw new TypeError('Invalid dimension keys');
      if (keys.length) row.keys = keys;
      for (const key of ['clicks', 'impressions', 'ctr', 'position'] as const) {
        const value = node[key] ?? 0;
        if (typeof value !== 'number' || !Number.isFinite(value) || value < 0 || (key === 'ctr' && value > 1))
          throw new TypeError('Invalid search metric');
        row[key] = value;
      }
      return row;
    });
    const responseAggregationType = text(document.responseAggregationType);
    return { rows, ...(responseAggregationType ? { responseAggregationType } : {}) };
  }
}
