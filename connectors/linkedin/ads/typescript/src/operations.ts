// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { newQueryBranch, newQueryRetry, type Call, type Failure, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { ListAdAccountsDefinition, ListCampaignGroupsDefinition, ListCampaignsDefinition, ListCreativesDefinition, GetAdAccountDefinition, GetCampaignGroupDefinition, GetCampaignDefinition, GetCreativeDefinition } from './generated/definitions.js';
import type { AdAccountsPage, ListAdAccountsInput, AdAccount, Campaign, CampaignGroup, CampaignGroupsPage, CampaignsPage, Creative, CreativesPage, GetAdAccountInput, GetCampaignGroupInput, GetCampaignInput, GetCreativeInput, ListCampaignGroupsInput, ListCampaignsInput, ListCreativesInput } from './generated/models.js';
import type { AdsClient, AdsExchange } from './client.js';

const emptyPage = (): AdAccountsPage => ({ accounts: [], nextPageToken: '' });
const safePageToken = (token: string): boolean => token.length <= 1024 && [...token].every(character => {
  const code = character.codePointAt(0) ?? 0;
  return code >= 33 && code <= 126;
});

/** Read one cursor-based page of LinkedIn ad account identities. */
export class ListAdAccountsOperation implements Query<ListAdAccountsInput, AdAccountsPage> {
  /** Bind the provider client. */ constructor(private readonly client: AdsClient) {}
  /** Return the generated Query contract. */ definition(): QueryDefinition { return ListAdAccountsDefinition; }
  /** Fetch and validate one bounded ad account page. */
  async invoke(call: Call, input: ListAdAccountsInput): Promise<QueryAttempt<AdAccountsPage>> {
    if (!input || (input.pageSize !== undefined && (!Number.isSafeInteger(input.pageSize) || input.pageSize < 0 || input.pageSize > 1000)) ||
      (input.pageToken !== undefined && (typeof input.pageToken !== 'string' || !safePageToken(input.pageToken))))
      return branch('defect', 'VALIDATION', 'account page size or cursor is invalid');
    const pageSize = input.pageSize || 100;
    const query = new URLSearchParams({ q: 'search', pageSize: String(pageSize) });
    if (input.pageToken) query.set('pageToken', input.pageToken);
    const exchange = await this.client.get(call, `/rest/adAccounts?${query.toString()}`);
    const failed = classifyRead('listAdAccounts', emptyPage(), exchange);
    if (failed) return failed;
    const document = parseDocument(exchange.body);
    const elements = document?.elements;
    const metadata = document?.metadata ?? {};
    const nextPageToken = isObject(metadata) ? metadata.nextPageToken ?? '' : undefined;
    if (!Array.isArray(elements) || elements.length > pageSize || typeof nextPageToken !== 'string' || !safePageToken(nextPageToken))
      return branch('invalidResponse', 'PROTOCOL', 'LinkedIn Ads returned invalid account JSON');
    const accounts: AdAccountsPage['accounts'] = [];
    const seen = new Set<number>();
    for (const item of elements) {
      if (!isObject(item) || typeof item.id !== 'number' || !Number.isSafeInteger(item.id) || item.id <= 0 ||
        typeof item.name !== 'string' || !item.name.trim() || seen.has(item.id))
        return branch('invalidResponse', 'PROTOCOL', 'LinkedIn Ads returned invalid account JSON');
      seen.add(item.id);
      accounts.push({ id: String(item.id), name: item.name });
    }
    return newQueryBranch('listed', { accounts, nextPageToken });
  }
}

function classifyRead<Output>(
  operation: string, empty: Output, exchange: AdsExchange, lookup = false,
): QueryAttempt<Output> | undefined {
  if (exchange.error === 'credential')
    return queryBranch(operation, empty, 'defect', 'AUTHENTICATION', 'connection credentials are unavailable or invalid');
  if (exchange.error === 'refresh' || exchange.error === 'request')
    return queryRetry(operation, 'TRANSPORT', 'LinkedIn Ads request failed');
  if (exchange.status === 429)
    return queryRetry(operation, 'RATE_LIMIT', 'LinkedIn Ads rate limited the request', exchange.retryAfterMs);
  if (exchange.status === 408 || exchange.status >= 500)
    return queryRetry(operation, 'AVAILABILITY', 'LinkedIn Ads is temporarily unavailable', exchange.retryAfterMs);
  if (lookup && exchange.status === 404)
    return queryBranch(operation, empty, 'notFound', 'NOT_FOUND', 'LinkedIn Ads did not find the resource');
  if (lookup && exchange.status !== 200)
    return queryBranch(operation, empty, 'providerRejected', 'PROVIDER_REJECTION', `LinkedIn Ads rejected HTTP ${exchange.status}`);
  if (exchange.error === 'tooLarge')
    return queryBranch(operation, empty, 'invalidResponse', 'RESPONSE_TOO_LARGE', 'LinkedIn Ads response exceeded the configured limit');
  if (exchange.status !== 200)
    return queryBranch(operation, empty, 'providerRejected', 'PROVIDER_REJECTION', `LinkedIn Ads rejected HTTP ${exchange.status}`);
  return undefined;
}
function parseDocument(body: Uint8Array): Record<string, unknown> | undefined {
  try { const value: unknown = JSON.parse(Buffer.from(body).toString('utf8')); return isObject(value) ? value : undefined; }
  catch { return undefined; }
}
function isObject(value: unknown): value is Record<string, unknown> { return !!value && typeof value === 'object' && !Array.isArray(value); }
function branch(branchId: string, kind: Failure['kind'], message: string): QueryAttempt<AdAccountsPage> {
  return queryBranch('listAdAccounts', emptyPage(), branchId, kind, message);
}
function queryBranch<Output>(operation: string, empty: Output, branch: string, kind: Failure['kind'], message: string): QueryAttempt<Output> {
  return newQueryBranch(branch, empty, {}, { kind, provider: 'linkedin-ads', operation, message });
}
function queryRetry<Output>(operation: string, kind: Failure['kind'], message: string, delay = 0): QueryAttempt<Output> {
  return newQueryRetry({ kind, provider: 'linkedin-ads', operation, message }, delay);
}

const groupStatuses = new Set(['ACTIVE', 'ARCHIVED', 'CANCELED', 'DRAFT', 'PAUSED', 'PENDING_DELETION', 'REMOVED']);
const campaignStatuses = new Set([...groupStatuses, 'COMPLETED']);
const creativePrefix = 'urn:li:sponsoredCreative:';
const campaignPrefix = 'urn:li:sponsoredCampaign:';
const emptyAccount = (): AdAccount => ({ id: '', name: '' });
const emptyCampaign = (): Campaign => ({ ...emptyAccount(), status: '' });
const emptyCreative = (): Creative => ({ id: '', campaign: '', intendedStatus: '' });

/** List one page of campaign groups matching a status. */
export class ListCampaignGroupsOperation implements Query<ListCampaignGroupsInput, CampaignGroupsPage> {
  /** Bind the provider client. */ constructor(private readonly client: AdsClient) {}
  /** Return the generated campaign group Query contract. */ definition(): QueryDefinition { return ListCampaignGroupsDefinition; }
  /** Read one bounded group page from the account. */
  async invoke(call: Call, input: ListCampaignGroupsInput): Promise<QueryAttempt<CampaignGroupsPage>> {
    const operation = 'listCampaignGroups';
    const empty: CampaignGroupsPage = { groups: [], nextPageToken: '' };
    if (!validCampaignSearch(input, groupStatuses))
      return queryBranch(operation, empty, 'defect', 'VALIDATION', 'campaign-group search input is invalid');
    const size = input.pageSize || 100;
    const path = campaignSearchPath(input, 'adCampaignGroups', size);
    return await readPage(this.client, call, operation, path, size, empty, projectGroup,
      (groups, nextPageToken) => ({ groups, nextPageToken }));
  }
}

/** List one page of campaigns matching a status. */
export class ListCampaignsOperation implements Query<ListCampaignsInput, CampaignsPage> {
  /** Bind the provider client. */ constructor(private readonly client: AdsClient) {}
  /** Return the generated campaign Query contract. */ definition(): QueryDefinition { return ListCampaignsDefinition; }
  /** Read one bounded campaign page from the account. */
  async invoke(call: Call, input: ListCampaignsInput): Promise<QueryAttempt<CampaignsPage>> {
    const operation = 'listCampaigns';
    const empty: CampaignsPage = { campaigns: [], nextPageToken: '' };
    if (!validCampaignSearch(input, campaignStatuses))
      return queryBranch(operation, empty, 'defect', 'VALIDATION', 'campaign search input is invalid');
    const size = input.pageSize || 100;
    const path = campaignSearchPath(input, 'adCampaigns', size);
    return await readPage(this.client, call, operation, path, size, empty, projectCampaign,
      (campaigns, nextPageToken) => ({ campaigns, nextPageToken }));
  }
}

/** List one page of creatives associated with a campaign. */
export class ListCreativesOperation implements Query<ListCreativesInput, CreativesPage> {
  /** Bind the provider client. */ constructor(private readonly client: AdsClient) {}
  /** Return the generated creative finder Query contract. */ definition(): QueryDefinition { return ListCreativesDefinition; }
  /** Send one bounded Rest.li FINDER request. */
  async invoke(call: Call, input: ListCreativesInput): Promise<QueryAttempt<CreativesPage>> {
    const operation = 'listCreatives';
    const empty: CreativesPage = { creatives: [], nextPageToken: '' };
    if (!decimalID(input.accountId) || !decimalID(input.campaignId) || !validPage(input, 100))
      return queryBranch(operation, empty, 'defect', 'VALIDATION', 'creative search input is invalid');
    const size = input.pageSize || 100;
    const path = pagePath(`/rest/adAccounts/${input.accountId}/creatives`, {
      q: 'criteria', campaigns: `List(${campaignPrefix}${input.campaignId})`,
    }, size, input.pageToken);
    return await readPage(this.client, call, operation, path, size, empty, projectCreative,
      (creatives, nextPageToken) => ({ creatives, nextPageToken }), true);
  }
}

/** Read one LinkedIn advertising account. */
export class GetAdAccountOperation implements Query<GetAdAccountInput, AdAccount> {
  /** Bind the provider client. */ constructor(private readonly client: AdsClient) {}
  /** Return the generated account lookup Query contract. */ definition(): QueryDefinition { return GetAdAccountDefinition; }
  /** Validate the account ID and return its identity and name. */
  async invoke(call: Call, input: GetAdAccountInput): Promise<QueryAttempt<AdAccount>> {
    const operation = 'getAdAccount';
    const empty = emptyAccount();
    if (!decimalID(input.id))
      return queryBranch(operation, empty, 'defect', 'VALIDATION', 'account ID is invalid');
    return readResource(this.client, call, operation, `/rest/adAccounts/${input.id}`, empty, projectAccount);
  }
}

/** Read one campaign group's identity and status. */
export class GetCampaignGroupOperation implements Query<GetCampaignGroupInput, CampaignGroup> {
  /** Bind the provider client. */ constructor(private readonly client: AdsClient) {}
  /** Return the generated campaign group lookup Query contract. */ definition(): QueryDefinition { return GetCampaignGroupDefinition; }
  /** Read a group scoped to its advertising account. */
  async invoke(call: Call, input: GetCampaignGroupInput): Promise<QueryAttempt<CampaignGroup>> {
    const operation = 'getCampaignGroup';
    const empty: CampaignGroup = emptyCampaign();
    if (!decimalID(input.accountId) || !decimalID(input.groupId))
      return queryBranch(operation, empty, 'defect', 'VALIDATION', 'account or group ID is invalid');
    return readResource(this.client, call, operation,
      `/rest/adAccounts/${input.accountId}/adCampaignGroups/${input.groupId}`, empty, projectGroup);
  }
}

/** Read one campaign's identity and status. */
export class GetCampaignOperation implements Query<GetCampaignInput, Campaign> {
  /** Bind the provider client. */ constructor(private readonly client: AdsClient) {}
  /** Return the generated campaign lookup Query contract. */ definition(): QueryDefinition { return GetCampaignDefinition; }
  /** Read a campaign scoped to its advertising account. */
  async invoke(call: Call, input: GetCampaignInput): Promise<QueryAttempt<Campaign>> {
    const operation = 'getCampaign';
    const empty = emptyCampaign();
    if (!decimalID(input.accountId) || !decimalID(input.campaignId))
      return queryBranch(operation, empty, 'defect', 'VALIDATION', 'account or campaign ID is invalid');
    return readResource(this.client, call, operation,
      `/rest/adAccounts/${input.accountId}/adCampaigns/${input.campaignId}`, empty, projectCampaign);
  }
}

/** Read one creative's identity, campaign, and intended status. */
export class GetCreativeOperation implements Query<GetCreativeInput, Creative> {
  /** Bind the provider client. */ constructor(private readonly client: AdsClient) {}
  /** Return the generated creative lookup Query contract. */ definition(): QueryDefinition { return GetCreativeDefinition; }
  /** Read a creative by its sponsored creative URN. */
  async invoke(call: Call, input: GetCreativeInput): Promise<QueryAttempt<Creative>> {
    const operation = 'getCreative';
    const empty = emptyCreative();
    if (!decimalID(input.accountId) || !creativeURN(input.creativeUrn))
      return queryBranch(operation, empty, 'defect', 'VALIDATION', 'account ID or creative URN is invalid');
    return readResource(this.client, call, operation,
      `/rest/adAccounts/${input.accountId}/creatives/${input.creativeUrn}`, empty, projectCreativeLookup);
  }
}

function decimalID(value: unknown): value is string {
  return typeof value === 'string' && /^[1-9][0-9]{0,15}$/.test(value);
}

function creativeURN(value: unknown): value is string {
  return typeof value === 'string' && value.startsWith(creativePrefix) && decimalID(value.slice(creativePrefix.length));
}

function validPage(input: ListAdAccountsInput, maximum: number): boolean {
  const { pageSize = 0, pageToken = '' } = input;
  return Number.isSafeInteger(pageSize) && pageSize >= 0 && pageSize <= maximum &&
    typeof pageToken === 'string' && safePageToken(pageToken);
}

function validCampaignSearch(input: ListCampaignsInput, statuses: ReadonlySet<string>): boolean {
  return decimalID(input.accountId) && statuses.has(input.status) && validPage(input, 1000);
}

function pagePath(path: string, fields: Record<string, string>, size: number, token?: string): string {
  const query = new URLSearchParams({ ...fields, pageSize: String(size) });
  if (token) query.set('pageToken', token);
  query.sort();
  return path + '?' + query.toString();
}

function campaignSearchPath(input: ListCampaignsInput, collection: string, size: number): string {
  return pagePath(`/rest/adAccounts/${input.accountId}/${collection}`, {
    q: 'search', search: `(status:(values:List(${input.status})))`,
  }, size, input.pageToken);
}

function parseResourceDocument(body: Uint8Array): Record<string, unknown> | undefined {
  try {
    // Preserve up to 16 decimal digits without rounding through a JS number.
    const document: unknown = JSON.parse(Buffer.from(body).toString('utf8'),
      (key: string, value: unknown, context?: { source?: string }) =>
        key === 'id' && typeof value === 'number' ? context?.source : value);
    return isObject(document) ? document : undefined;
  } catch { return undefined; }
}

function projectAccount(value: unknown): AdAccount | undefined {
  if (!isObject(value) || !decimalID(value.id) || typeof value.name !== 'string' || !value.name.trim()) return undefined;
  return { id: value.id, name: value.name };
}

function projectNamedStatus(value: unknown, statuses: ReadonlySet<string>): Campaign | undefined {
  const account = projectAccount(value);
  if (!account || !isObject(value) || typeof value.status !== 'string' || !statuses.has(value.status)) return undefined;
  return { ...account, status: value.status };
}

function projectGroup(value: unknown): CampaignGroup | undefined { return projectNamedStatus(value, groupStatuses); }

function projectCampaign(value: unknown): Campaign | undefined { return projectNamedStatus(value, campaignStatuses); }

function projectCreative(value: unknown): Creative | undefined {
  if (!isObject(value) || typeof value.id !== 'string' || !value.id.startsWith(creativePrefix) ||
    typeof value.campaign !== 'string' || !value.campaign.startsWith(campaignPrefix) ||
    typeof value.intendedStatus !== 'string' || !value.intendedStatus) return undefined;
  return { id: value.id, campaign: value.campaign, intendedStatus: value.intendedStatus };
}

function projectCreativeLookup(value: unknown): Creative | undefined {
  const creative = projectCreative(value);
  return creative && creativeURN(creative.id) ? creative : undefined;
}

async function readPage<Entry extends { id: string }, Page>(
  client: AdsClient, call: Call, operation: string, path: string, size: number, empty: Page,
  project: (value: unknown) => Entry | undefined, wrap: (entries: Entry[], token: string) => Page, finder = false,
): Promise<QueryAttempt<Page>> {
  const exchange = await client.get(call, path, finder);
  const failed = classifyRead(operation, empty, exchange);
  if (failed) return failed;
  const document = parseResourceDocument(exchange.body);
  const elements = document?.elements;
  const metadata = document?.metadata ?? {};
  const token = isObject(metadata) ? metadata.nextPageToken ?? '' : undefined;
  const invalid = 'LinkedIn Ads returned invalid resource JSON';
  if (!Array.isArray(elements) || elements.length > size || typeof token !== 'string' || !safePageToken(token))
    return queryBranch(operation, empty, 'invalidResponse', 'PROTOCOL', invalid);
  const entries: Entry[] = [];
  const seen = new Set<string>();
  for (const element of elements) {
    const entry = project(element);
    if (!entry || seen.has(entry.id)) return queryBranch(operation, empty, 'invalidResponse', 'PROTOCOL', invalid);
    seen.add(entry.id);
    entries.push(entry);
  }
  return newQueryBranch('listed', wrap(entries, token));
}

async function readResource<Output>(
  client: AdsClient, call: Call, operation: string, path: string, empty: Output,
  project: (value: unknown) => Output | undefined,
): Promise<QueryAttempt<Output>> {
  const exchange = await client.get(call, path);
  const failed = classifyRead(operation, empty, exchange, true);
  if (failed) return failed;
  const resource = project(parseResourceDocument(exchange.body));
  return resource === undefined ?
    queryBranch(operation, empty, 'invalidResponse', 'PROTOCOL', 'LinkedIn Ads returned invalid resource JSON') :
    newQueryBranch('found', resource);
}
