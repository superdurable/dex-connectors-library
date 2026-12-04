// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, newQueryBranch, newQueryRetry,
  type Call, type CallID, type Failure, type IdempotencyKey, type MutationAttempt, type MutationDefinition,
  type QueryAttempt, type QueryDefinition,
} from '@superdurable/connectors-sdk';
import { Fence } from '@superdurable/connectors-sdk/singledispatch';
import type { MicrosoftAdvertisingClient, MicrosoftAdvertisingExchange } from './client.js';
import { requestProvider } from './transport.js';
import { validAdvertisingID } from './operations.js';
import * as contracts from './generated/definitions.js';
import type * as models from './generated/models.js';

type Document = Record<string, unknown>;
type Exchange = MicrosoftAdvertisingExchange;
type Kind = Failure['kind'];

const root = '/CampaignManagement/v13/';
const allCampaignTypes = 'App Audience Hotel ObjectiveBased PerformanceMax Search Shopping';
const matchTypes = new Set(['Broad', 'Phrase', 'Exact']);
const writeStatuses = new Set(['Active', 'Paused']);
const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);
const auth = 'Microsoft Advertising connection needs authorization';
const checkpoint = 'Microsoft Advertising dispatch checkpoint is unavailable';

abstract class Operation<Output> {
  protected abstract readonly operation: string;
  protected abstract readonly collection: string;
  protected abstract empty(): Output;

  constructor(private readonly client: MicrosoftAdvertisingClient) {
    if (!client) throw new TypeError('Microsoft Advertising client is required');
  }

  protected failure(kind: Kind, message: string): Failure {
    return { kind, provider: 'microsoft-advertising', operation: this.operation, message };
  }

  protected request(call: Call, method: string, suffix: string, accountId: string, payload: object, signal?: AbortSignal):
    Promise<Exchange> {
    return this.client[requestProvider](call, method, root + this.collection + suffix, accountId, payload, signal);
  }
}

abstract class QueryOperation<Output> extends Operation<Output> {
  protected abstract readonly contract: QueryDefinition;

  /** Return the generated Query contract. */
  definition(): QueryDefinition { return this.contract; }

  protected defect(): QueryAttempt<Output> {
    return this.branch('defect', 'VALIDATION', 'Microsoft Advertising query input is invalid');
  }

  protected async list(call: Call, accountId: string, suffix: string, payload: object, decode: (body: Uint8Array) => Output):
    Promise<QueryAttempt<Output>> {
    const exchange = await this.request(call, 'POST', suffix, accountId, payload);
    const decision = this.classify(exchange);
    if (decision) return decision;
    try { return newQueryBranch('listed', decode(exchange.body)); }
    catch { return this.invalid(); }
  }

  protected async get(
    call: Call, accountId: string, payload: object, identity: string,
    decode: (body: Uint8Array) => (Output & { id: string })[],
  ): Promise<QueryAttempt<Output>> {
    const exchange = await this.request(call, 'POST', '/QueryByIds', accountId, payload);
    const decision = this.classify(exchange);
    if (decision) return decision;
    try {
      const raw = entities(exchange.body, this.collection);
      const rows = raw.length === 1 && raw[0] === null ? [] : decode(exchange.body);
      if (!rows.length) {
        if (this.collection === 'Campaigns')
          return this.branch('notFound', 'NOT_FOUND', 'Microsoft Advertising did not find the campaign');
        return newQueryBranch('notFound', this.empty());
      }
      if (rows.length !== 1 || rows[0]?.id !== identity) return this.invalid();
      return newQueryBranch('found', rows[0]);
    } catch { return this.invalid(); }
  }

  private classify(exchange: Exchange): QueryAttempt<Output> | undefined {
    if (exchange.error === 'credential') return this.branch('defect', 'AUTHENTICATION', auth);
    if (shouldRetry(exchange))
      return newQueryRetry(this.failure(failureKind(exchange), 'Microsoft Advertising query is temporarily unavailable'),
        exchange.retryAfterMs);
    if (exchange.status !== 200)
      return this.branch('providerRejected', 'PROVIDER_REJECTION', `Microsoft Advertising rejected HTTP ${exchange.status}`);
  }

  private invalid(): QueryAttempt<Output> {
    return this.branch('invalidResponse', 'PROTOCOL', 'Microsoft Advertising returned invalid data');
  }

  private branch(branch: string, kind: Kind, message: string): QueryAttempt<Output> {
    return newQueryBranch(branch, this.empty(), {}, this.failure(kind, message));
  }
}

abstract class MutationOperation<Input, Output> extends Operation<Output> {
  protected abstract readonly contract: MutationDefinition;

  /** Return the generated Mutation contract. */
  definition(): MutationDefinition { return this.contract; }

  /** Use the stable call identity across attempts. */
  idempotencyKey(callId: CallID, input: Input): IdempotencyKey {
    void input;
    return callId as unknown as IdempotencyKey;
  }

  protected defect(): MutationAttempt<Output> {
    return this.branch('defect', 'VALIDATION', 'Microsoft Advertising write input is invalid');
  }

  protected branch(branch: string, kind: Kind, message: string): MutationAttempt<Output> {
    return newMutationBranch(branch, this.empty(), {}, this.failure(kind, message));
  }

  protected retry(kind: Kind, message: string, delay = 0): MutationAttempt<Output> {
    return newMutationRetry(this.failure(kind, message), delay);
  }

  protected async write(call: Call, accountId: string, method: string, payload: object, value: Output, branch: string):
    Promise<MutationAttempt<Output>> {
    const exchange = await this.request(call, method, '', accountId, payload);
    if (exchange.error === 'credential') return this.branch('defect', 'AUTHENTICATION', auth);
    if (shouldRetry(exchange))
      return this.retry(failureKind(exchange), 'Microsoft Advertising write is temporarily unavailable', exchange.retryAfterMs);
    if (exchange.status !== 200 && exchange.status !== 204) {
      if (!isDefiniteRefusal(exchange)) return this.retry(failureKind(exchange), 'Microsoft Advertising write outcome is unknown');
      return this.branch('providerRejected', 'PROVIDER_REJECTION', `Microsoft Advertising rejected HTTP ${exchange.status}`);
    }
    if (exchange.status === 200) {
      try {
        if (partialErrors(response(exchange.body)).length)
          return this.retry('PROTOCOL', 'Microsoft Advertising write response is contradictory');
      } catch { return this.retry('PROTOCOL', 'Microsoft Advertising write response is unconfirmed'); }
    }
    return newMutationBranch(branch, value);
  }
}

abstract class LimitedCreate<Input, Output> extends MutationOperation<Input, Output> {
  protected abstract readonly identityField: string;
  protected abstract result(id: string): Output;

  protected async create(call: Call, accountId: string, payload: object, readback: (id: string) => object):
    Promise<MutationAttempt<Output>> {
    const maxSends = call.maxSendsOverride ?? definitionMaxSends(this.contract);
    let fence: Fence;
    try { fence = new Fence(call, this.contract.stepDefaults.executeMethodTimeoutMs!, { maxSends }); }
    catch { return this.branch('defect', 'LOCAL_DEFECT', checkpoint); }
    const decision = fence.decide();
    if (decision.kind === 'failClosed') return this.retry('LOCAL_DEFECT', checkpoint);
    let identity = decision.marker?.providerId ?? '';
    if (identity && await this.confirmed(call, accountId, identity, readback(identity)))
      return newMutationBranch('created', this.result(identity));
    if (decision.kind !== 'sendAllowed' && decision.kind !== 'readBackThenResendAllowed')
      return this.uncertain('AVAILABILITY', 'Microsoft Advertising creation is unconfirmed');
    const prior = decision.priorSendUpperBound ?? 0;
    let exchange: Exchange;
    try {
      exchange = await fence.dispatch(signal => this.request(call, 'POST', '', accountId, payload, signal));
    } catch { return this.retry('TRANSPORT', 'Microsoft Advertising dispatch could not start'); }
    if (exchange.status === 429 || exchange.status === 503) {
      if (!await recordResend(fence)) return this.retry('TRANSPORT', checkpoint);
      return this.retry(failureKind(exchange), 'Microsoft Advertising temporarily refused creation', exchange.retryAfterMs);
    }
    if (exchange.error === 'credential') {
      if (prior || exchange.status) return this.retry('AUTHENTICATION', 'Microsoft Advertising creation is unconfirmed');
      if (!await recordResend(fence)) return this.retry('TRANSPORT', checkpoint);
      return this.branch('defect', 'AUTHENTICATION', auth);
    }
    if (shouldRetry(exchange))
      return this.retry('AVAILABILITY', 'Microsoft Advertising creation outcome is unknown', exchange.retryAfterMs);
    if (exchange.status !== 200) {
      if (prior || !isDefiniteRefusal(exchange)) return this.retry('PROVIDER_REJECTION', 'Microsoft Advertising creation is unconfirmed');
      if (!await recordResend(fence)) return this.retry('TRANSPORT', checkpoint);
      return this.branch('providerRejected', 'PROVIDER_REJECTION', `Microsoft Advertising rejected HTTP ${exchange.status}`);
    }
    let errors: unknown[];
    try {
      const body = response(exchange.body);
      const ids = optionalArray(body, this.identityField);
      if (ids.some(id => id !== null && typeof id !== 'string')) throw new TypeError('Invalid Microsoft Advertising IDs');
      identity = ids.length === 1 && validAdvertisingID(ids[0]) ? ids[0] : '';
      errors = partialErrors(body);
    } catch { return this.retry('PROTOCOL', 'Microsoft Advertising creation response is incomplete'); }
    if (errors.length) {
      if (prior || identity) return this.retry('PROTOCOL', 'Microsoft Advertising creation response is contradictory');
      if (!await recordResend(fence)) return this.retry('TRANSPORT', checkpoint);
      return this.branch('providerRejected', 'PROVIDER_REJECTION', 'Microsoft Advertising rejected creation');
    }
    if (!identity) return this.retry('PROTOCOL', 'Microsoft Advertising creation response is incomplete');
    try { await fence.recordProviderId(identity); }
    catch { return this.uncertain('LOCAL_DEFECT', 'Created identity could not be checkpointed'); }
    return newMutationBranch('created', this.result(identity));
  }

  private async confirmed(call: Call, accountId: string, identity: string, payload: object): Promise<boolean> {
    const exchange = await this.request(call, 'POST', '/QueryByIds', accountId, payload);
    if (exchange.error || exchange.status !== 200) return false;
    try {
      const rows = entities(exchange.body, this.collection);
      return rows.length === 1 && document(rows[0]).Id === identity;
    } catch { return false; }
  }

  private uncertain(kind: Kind, message: string): MutationAttempt<Output> {
    return newMutationUncertain(this.empty(), this.failure(kind, message), {});
  }
}

async function recordResend(fence: Fence): Promise<boolean> {
  try { await fence.recordCanResend(); return true; }
  catch { return false; }
}

function shouldRetry(exchange: Exchange): boolean {
  return !!exchange.error || exchange.status === 408 || exchange.status === 429 || exchange.status >= 500;
}

function failureKind(exchange: Exchange): Kind {
  if (exchange.status === 429) return 'RATE_LIMIT';
  if (exchange.status >= 500) return 'AVAILABILITY';
  return 'TRANSPORT';
}

function response(body: Uint8Array): Document {
  const value: unknown = JSON.parse(Buffer.from(body).toString('utf8'));
  return value === null ? {} : document(value);
}

function document(value: unknown): Document {
  if (!value || typeof value !== 'object' || Array.isArray(value))
    throw new TypeError('Microsoft Advertising response object is invalid');
  return value as Document;
}

function optionalArray(body: Document, field: string): unknown[] {
  const value = body[field];
  if (value == null) return [];
  if (!Array.isArray(value)) throw new TypeError('Microsoft Advertising response array is invalid');
  return value;
}

function partialErrors(body: Document): unknown[] { return optionalArray(body, 'PartialErrors'); }

function isDefiniteRefusal(exchange: Exchange): boolean {
  if (exchange.error || !refusalStatuses.has(exchange.status)) return false;
  try {
    const body = response(exchange.body);
    return optionalArray(body, 'Errors').length > 0 || body.Error != null;
  } catch { return false; }
}

function entities(body: Uint8Array, collection: string): unknown[] {
  const rows = response(body)[collection];
  if (!Array.isArray(rows)) throw new TypeError('Microsoft Advertising collection is missing');
  return rows;
}

function text(row: Document, field: string): string {
  const value = row[field];
  if (typeof value !== 'string' || !value) throw new TypeError('Microsoft Advertising response field is missing');
  return value;
}

function identity(row: Document): string {
  if (!validAdvertisingID(row.Id)) throw new TypeError('Microsoft Advertising response ID is invalid');
  return row.Id;
}

function ads(body: Uint8Array): models.AdSummary[] {
  return entities(body, 'Ads').map(entry => {
    const row = document(entry);
    const status = text(row, 'Status');
    const urls = optionalArray(row, 'FinalUrls');
    const url = urls[0];
    if (!['Active', 'Paused', 'Deleted'].includes(status) || !validURL(url) ||
        urls.some(item => item !== null && typeof item !== 'string'))
      throw new TypeError('Microsoft Advertising ad is invalid');
    return { id: identity(row), status, finalUrl: url };
  });
}

function adGroups(body: Uint8Array): models.AdGroupSummary[] {
  return entities(body, 'AdGroups').map(entry => {
    const row = document(entry);
    const status = text(row, 'Status');
    if (!['Active', 'Paused', 'Expired'].includes(status)) throw new TypeError('Microsoft Advertising ad group is invalid');
    return { id: identity(row), name: text(row, 'Name'), status };
  });
}

function keywords(body: Uint8Array): models.KeywordSummary[] {
  return entities(body, 'Keywords').map(entry => {
    const row = document(entry);
    const status = text(row, 'Status');
    const matchType = text(row, 'MatchType');
    if (!['Active', 'Paused', 'Deleted'].includes(status) || !matchTypes.has(matchType))
      throw new TypeError('Microsoft Advertising keyword is invalid');
    return { id: identity(row), text: text(row, 'Text'), matchType, status };
  });
}

function campaigns(body: Uint8Array): models.CampaignSummary[] {
  return entities(body, 'Campaigns').map(entry => {
    const row = document(entry);
    return { id: identity(row), name: text(row, 'Name'), campaignType: text(row, 'CampaignType'), status: text(row, 'Status') };
  });
}

function boundedText(value: unknown, length: number): value is string {
  return typeof value === 'string' && Buffer.byteLength(value) <= length &&
    !/(?:[\uD800-\uDBFF](?![\uDC00-\uDFFF])|(?<![\uD800-\uDBFF])[\uDC00-\uDFFF])/.test(value);
}

function trimmedText(value: unknown, length: number): value is string {
  return boundedText(value, length) && !!value && value.trim() === value;
}

function positive(value: unknown): boolean {
  return typeof value === 'number' && Number.isFinite(value) && value > 0;
}

function validURL(value: unknown): value is string {
  if (!boundedText(value, 2048) || !/^https?:\/\/[^/\s?#]/i.test(value) ||
      [...value].some(character => character.charCodeAt(0) < 32 || character.charCodeAt(0) === 127)) return false;
  try { return !!new URL(value).hostname; }
  catch { return false; }
}

function validCopy(lines: string[] | null, minimum: number, maximum: number): lines is string[] {
  return Array.isArray(lines) && lines.length >= minimum && lines.length <= maximum &&
    lines.every(line => trimmedText(line, 1000) && !/[\r\n]/.test(line)) && new Set(lines).size === lines.length;
}

function assetLinks(lines: string[]): object[] {
  return lines.map(Text => ({ Asset: { Type: 'TextAsset', Text } }));
}

/** List responsive search ads in one ad group. */
export class ListAdsOperation extends QueryOperation<models.AdsPage> {
  protected readonly operation = 'listAds';
  protected readonly contract = contracts.ListAdsDefinition;
  protected readonly collection = 'Ads';
  protected empty(): models.AdsPage { return { ads: [] }; }

  /** List responsive search ads in one ad group. */
  async invoke(call: Call, input: models.ListAdsInput): Promise<QueryAttempt<models.AdsPage>> {
    if (!validAdvertisingID(input.accountId) ||
        !validAdvertisingID(input.adGroupId)) return this.defect();
    const payload = { AdGroupId: input.adGroupId, AdTypes: ['ResponsiveSearch'] };
    return this.list(call, input.accountId, '/QueryByAdGroupId', payload, body => ({ ads: ads(body) }));
  }
}

/** Read one responsive search ad by ID. */
export class GetAdOperation extends QueryOperation<models.AdSummary> {
  protected readonly operation = 'getAd';
  protected readonly contract = contracts.GetAdDefinition;
  protected readonly collection = 'Ads';
  protected empty(): models.AdSummary { return { id: '', status: '', finalUrl: '' }; }

  /** Read one responsive search ad by ID. */
  async invoke(call: Call, input: models.GetAdInput): Promise<QueryAttempt<models.AdSummary>> {
    if (!validAdvertisingID(input.accountId) ||
        !validAdvertisingID(input.adGroupId) ||
        !validAdvertisingID(input.adId)) return this.defect();
    const payload = { AdGroupId: input.adGroupId, AdIds: [input.adId], AdTypes: ['ResponsiveSearch'] };
    return this.get(call, input.accountId, payload, input.adId, ads);
  }
}

/** Create one paused responsive search ad. */
export class CreateResponsiveSearchAdOperation extends LimitedCreate<models.CreateResponsiveSearchAdInput, models.AdMutationResult> {
  protected readonly operation = 'createResponsiveSearchAd';
  protected readonly contract = contracts.CreateResponsiveSearchAdDefinition;
  protected readonly collection = 'Ads';
  protected empty(): models.AdMutationResult { return { adId: '' }; }
  protected readonly identityField = 'AdIds';
  protected result(id: string): models.AdMutationResult { return { adId: id }; }

  /** Create one paused responsive search ad. */
  async invoke(call: Call, input: models.CreateResponsiveSearchAdInput): Promise<MutationAttempt<models.AdMutationResult>> {
    if (!validAdvertisingID(input.accountId) ||
        !validAdvertisingID(input.adGroupId) ||
        !validURL(input.finalUrl) ||
        !validCopy(input.headlines, 3, 15) ||
        !validCopy(input.descriptions, 2, 4)) return this.defect();
    const entity = {
      Type: 'ResponsiveSearch', Status: 'Paused', FinalUrls: [input.finalUrl],
      Headlines: assetLinks(input.headlines), Descriptions: assetLinks(input.descriptions),
    };
    const payload = { AdGroupId: input.adGroupId, Ads: [entity] };
    return this.create(call, input.accountId, payload, id => ({ AdGroupId: input.adGroupId, AdIds: [id], AdTypes: ['ResponsiveSearch'] }));
  }
}

/** Replace an ad's serving status. */
export class UpdateAdOperation extends MutationOperation<models.UpdateAdInput, models.AdMutationResult> {
  protected readonly operation = 'updateAd';
  protected readonly contract = contracts.UpdateAdDefinition;
  protected readonly collection = 'Ads';
  protected empty(): models.AdMutationResult { return { adId: '' }; }

  /** Replace an ad's serving status. */
  async invoke(call: Call, input: models.UpdateAdInput): Promise<MutationAttempt<models.AdMutationResult>> {
    if (!validAdvertisingID(input.accountId) ||
        !validAdvertisingID(input.adGroupId) ||
        !validAdvertisingID(input.adId) ||
        !writeStatuses.has(input.status)) return this.defect();
    const entity = { Id: input.adId, Type: 'ResponsiveSearch', Status: input.status };
    const payload = { AdGroupId: input.adGroupId, Ads: [entity] };
    return this.write(call, input.accountId, 'PUT', payload, { adId: input.adId }, 'updated');
  }
}

/** Delete one ad by ID. */
export class DeleteAdOperation extends MutationOperation<models.DeleteAdInput, models.AdMutationResult> {
  protected readonly operation = 'deleteAd';
  protected readonly contract = contracts.DeleteAdDefinition;
  protected readonly collection = 'Ads';
  protected empty(): models.AdMutationResult { return { adId: '' }; }

  /** Delete one ad by ID. */
  async invoke(call: Call, input: models.DeleteAdInput): Promise<MutationAttempt<models.AdMutationResult>> {
    if (!validAdvertisingID(input.accountId) ||
        !validAdvertisingID(input.adGroupId) ||
        !validAdvertisingID(input.adId)) return this.defect();
    const payload = { AdGroupId: input.adGroupId, AdIds: [input.adId] };
    return this.write(call, input.accountId, 'DELETE', payload, { adId: input.adId }, 'deleted');
  }
}

/** List keywords in one ad group. */
export class ListKeywordsOperation extends QueryOperation<models.KeywordsPage> {
  protected readonly operation = 'listKeywords';
  protected readonly contract = contracts.ListKeywordsDefinition;
  protected readonly collection = 'Keywords';
  protected empty(): models.KeywordsPage { return { keywords: [] }; }

  /** List keywords in one ad group. */
  async invoke(call: Call, input: models.ListKeywordsInput): Promise<QueryAttempt<models.KeywordsPage>> {
    if (!validAdvertisingID(input.accountId) ||
        !validAdvertisingID(input.adGroupId)) return this.defect();
    const payload = { AdGroupId: input.adGroupId };
    return this.list(call, input.accountId, '/QueryByAdGroupId', payload, body => ({ keywords: keywords(body) }));
  }
}

/** Read one keyword by ID in an ad group. */
export class GetKeywordOperation extends QueryOperation<models.KeywordSummary> {
  protected readonly operation = 'getKeyword';
  protected readonly contract = contracts.GetKeywordDefinition;
  protected readonly collection = 'Keywords';
  protected empty(): models.KeywordSummary { return { id: '', text: '', matchType: '', status: '' }; }

  /** Read one keyword by ID in an ad group. */
  async invoke(call: Call, input: models.GetKeywordInput): Promise<QueryAttempt<models.KeywordSummary>> {
    if (!validAdvertisingID(input.accountId) ||
        !validAdvertisingID(input.adGroupId) ||
        !validAdvertisingID(input.keywordId)) return this.defect();
    const payload = { AdGroupId: input.adGroupId, KeywordIds: [input.keywordId] };
    return this.get(call, input.accountId, payload, input.keywordId, keywords);
  }
}

/** Create one paused keyword in an ad group. */
export class CreateKeywordOperation extends LimitedCreate<models.CreateKeywordInput, models.KeywordMutationResult> {
  protected readonly operation = 'createKeyword';
  protected readonly contract = contracts.CreateKeywordDefinition;
  protected readonly collection = 'Keywords';
  protected empty(): models.KeywordMutationResult { return { keywordId: '' }; }
  protected readonly identityField = 'KeywordIds';
  protected result(id: string): models.KeywordMutationResult { return { keywordId: id }; }

  /** Create one paused keyword in an ad group. */
  async invoke(call: Call, input: models.CreateKeywordInput): Promise<MutationAttempt<models.KeywordMutationResult>> {
    if (!validAdvertisingID(input.accountId) ||
        !validAdvertisingID(input.adGroupId) ||
        !trimmedText(input.text, 100) ||
        !matchTypes.has(input.matchType) ||
        (input.bid != null && !positive(input.bid))) return this.defect();
    const entity = { Text: input.text, MatchType: input.matchType, Status: 'Paused',
      ...(input.bid == null ? {} : { Bid: { Amount: input.bid } }) };
    const payload = { AdGroupId: input.adGroupId, Keywords: [entity] };
    return this.create(call, input.accountId, payload, id => ({ AdGroupId: input.adGroupId, KeywordIds: [id] }));
  }
}

/** Replace one keyword's status. */
export class UpdateKeywordOperation extends MutationOperation<models.UpdateKeywordInput, models.KeywordMutationResult> {
  protected readonly operation = 'updateKeyword';
  protected readonly contract = contracts.UpdateKeywordDefinition;
  protected readonly collection = 'Keywords';
  protected empty(): models.KeywordMutationResult { return { keywordId: '' }; }

  /** Replace one keyword's status. */
  async invoke(call: Call, input: models.UpdateKeywordInput): Promise<MutationAttempt<models.KeywordMutationResult>> {
    if (!validAdvertisingID(input.accountId) ||
        !validAdvertisingID(input.adGroupId) ||
        !validAdvertisingID(input.keywordId) ||
        (!input.status && input.bid == null) ||
        (!!input.status && !writeStatuses.has(input.status)) ||
        (input.bid != null && !positive(input.bid))) return this.defect();
    const entity: Document = { Id: input.keywordId };
    if (input.status) entity.Status = input.status;
    if (input.bid != null) entity.Bid = { Amount: input.bid };
    const payload = { AdGroupId: input.adGroupId, Keywords: [entity] };
    return this.write(call, input.accountId, 'PUT', payload, { keywordId: input.keywordId }, 'updated');
  }
}

/** Delete one keyword by ID. */
export class DeleteKeywordOperation extends MutationOperation<models.DeleteKeywordInput, models.KeywordMutationResult> {
  protected readonly operation = 'deleteKeyword';
  protected readonly contract = contracts.DeleteKeywordDefinition;
  protected readonly collection = 'Keywords';
  protected empty(): models.KeywordMutationResult { return { keywordId: '' }; }

  /** Delete one keyword by ID. */
  async invoke(call: Call, input: models.DeleteKeywordInput): Promise<MutationAttempt<models.KeywordMutationResult>> {
    if (!validAdvertisingID(input.accountId) ||
        !validAdvertisingID(input.adGroupId) ||
        !validAdvertisingID(input.keywordId)) return this.defect();
    const payload = { AdGroupId: input.adGroupId, KeywordIds: [input.keywordId] };
    return this.write(call, input.accountId, 'DELETE', payload, { keywordId: input.keywordId }, 'deleted');
  }
}

/** List ad groups in one campaign. */
export class ListAdGroupsOperation extends QueryOperation<models.AdGroupsPage> {
  protected readonly operation = 'listAdGroups';
  protected readonly contract = contracts.ListAdGroupsDefinition;
  protected readonly collection = 'AdGroups';
  protected empty(): models.AdGroupsPage { return { adGroups: [] }; }

  /** List ad groups in one campaign. */
  async invoke(call: Call, input: models.ListAdGroupsInput): Promise<QueryAttempt<models.AdGroupsPage>> {
    if (!validAdvertisingID(input.accountId) ||
        !validAdvertisingID(input.campaignId)) return this.defect();
    const payload = { CampaignId: input.campaignId };
    return this.list(call, input.accountId, '/QueryByCampaignId', payload, body => ({ adGroups: adGroups(body) }));
  }
}

/** Read one ad group in a campaign by ID. */
export class GetAdGroupOperation extends QueryOperation<models.AdGroupSummary> {
  protected readonly operation = 'getAdGroup';
  protected readonly contract = contracts.GetAdGroupDefinition;
  protected readonly collection = 'AdGroups';
  protected empty(): models.AdGroupSummary { return { id: '', name: '', status: '' }; }

  /** Read one ad group in a campaign by ID. */
  async invoke(call: Call, input: models.GetAdGroupInput): Promise<QueryAttempt<models.AdGroupSummary>> {
    if (!validAdvertisingID(input.accountId) ||
        !validAdvertisingID(input.campaignId) ||
        !validAdvertisingID(input.adGroupId)) return this.defect();
    const payload = { CampaignId: input.campaignId, AdGroupIds: [input.adGroupId] };
    return this.get(call, input.accountId, payload, input.adGroupId, adGroups);
  }
}

/** Create a paused ad group with a unique name within its campaign. */
export class CreateAdGroupOperation extends LimitedCreate<models.CreateAdGroupInput, models.AdGroupMutationResult> {
  protected readonly operation = 'createAdGroup';
  protected readonly contract = contracts.CreateAdGroupDefinition;
  protected readonly collection = 'AdGroups';
  protected empty(): models.AdGroupMutationResult { return { adGroupId: '' }; }
  protected readonly identityField = 'AdGroupIds';
  protected result(id: string): models.AdGroupMutationResult { return { adGroupId: id }; }

  /** Create a paused ad group with a unique name within its campaign. */
  async invoke(call: Call, input: models.CreateAdGroupInput): Promise<MutationAttempt<models.AdGroupMutationResult>> {
    if (!validAdvertisingID(input.accountId) ||
        !validAdvertisingID(input.campaignId) ||
        !trimmedText(input.name, 256)) return this.defect();
    const entity = { Name: input.name, Status: 'Paused' };
    const payload = { CampaignId: input.campaignId, AdGroups: [entity] };
    return this.create(call, input.accountId, payload, id => ({ CampaignId: input.campaignId, AdGroupIds: [id] }));
  }
}

/** Replace an ad group's name or status. */
export class UpdateAdGroupOperation extends MutationOperation<models.UpdateAdGroupInput, models.AdGroupMutationResult> {
  protected readonly operation = 'updateAdGroup';
  protected readonly contract = contracts.UpdateAdGroupDefinition;
  protected readonly collection = 'AdGroups';
  protected empty(): models.AdGroupMutationResult { return { adGroupId: '' }; }

  /** Replace an ad group's name or status. */
  async invoke(call: Call, input: models.UpdateAdGroupInput): Promise<MutationAttempt<models.AdGroupMutationResult>> {
    if (!validAdvertisingID(input.accountId) ||
        !validAdvertisingID(input.campaignId) ||
        !validAdvertisingID(input.adGroupId) ||
        !boundedText(input.name ?? '', 256) ||
        (!input.name && !input.status) ||
        (!!input.status && !writeStatuses.has(input.status))) return this.defect();
    const entity: Document = { Id: input.adGroupId };
    if (input.name) entity.Name = input.name;
    if (input.status) entity.Status = input.status;
    const payload = { CampaignId: input.campaignId, AdGroups: [entity] };
    return this.write(call, input.accountId, 'PUT', payload, { adGroupId: input.adGroupId }, 'updated');
  }
}

/** Delete one ad group in its campaign. */
export class DeleteAdGroupOperation extends MutationOperation<models.DeleteAdGroupInput, models.AdGroupMutationResult> {
  protected readonly operation = 'deleteAdGroup';
  protected readonly contract = contracts.DeleteAdGroupDefinition;
  protected readonly collection = 'AdGroups';
  protected empty(): models.AdGroupMutationResult { return { adGroupId: '' }; }

  /** Delete one ad group in its campaign. */
  async invoke(call: Call, input: models.DeleteAdGroupInput): Promise<MutationAttempt<models.AdGroupMutationResult>> {
    if (!validAdvertisingID(input.accountId) ||
        !validAdvertisingID(input.campaignId) ||
        !validAdvertisingID(input.adGroupId)) return this.defect();
    const payload = { CampaignId: input.campaignId, AdGroupIds: [input.adGroupId] };
    return this.write(call, input.accountId, 'DELETE', payload, { adGroupId: input.adGroupId }, 'deleted');
  }
}

/** Read one campaign by ID in an account. */
export class GetCampaignOperation extends QueryOperation<models.CampaignSummary> {
  protected readonly operation = 'getCampaign';
  protected readonly contract = contracts.GetCampaignDefinition;
  protected readonly collection = 'Campaigns';
  protected empty(): models.CampaignSummary { return { id: '', name: '', campaignType: '', status: '' }; }

  /** Read one campaign by ID in an account. */
  async invoke(call: Call, input: models.GetCampaignInput): Promise<QueryAttempt<models.CampaignSummary>> {
    if (!validAdvertisingID(input.accountId) ||
        !validAdvertisingID(input.campaignId)) return this.defect();
    const payload = { AccountId: input.accountId, CampaignIds: [input.campaignId], CampaignType: allCampaignTypes };
    return this.get(call, input.accountId, payload, input.campaignId, campaigns);
  }
}

/** Create one paused search campaign with its daily budget. */
export class CreateCampaignOperation extends LimitedCreate<models.CreateCampaignInput, models.CampaignMutationResult> {
  protected readonly operation = 'createCampaign';
  protected readonly contract = contracts.CreateCampaignDefinition;
  protected readonly collection = 'Campaigns';
  protected empty(): models.CampaignMutationResult { return { campaignId: '' }; }
  protected readonly identityField = 'CampaignIds';
  protected result(id: string): models.CampaignMutationResult { return { campaignId: id }; }

  /** Create one paused search campaign with its daily budget. */
  async invoke(call: Call, input: models.CreateCampaignInput): Promise<MutationAttempt<models.CampaignMutationResult>> {
    if (!validAdvertisingID(input.accountId) ||
        !trimmedText(input.name, 128) ||
        !positive(input.dailyBudget) ||
        !input.timeZone ||
        !boundedText(input.timeZone, 100)) return this.defect();
    const entity = {
      Name: input.name, CampaignType: 'Search', BudgetType: 'DailyBudgetStandard',
      DailyBudget: input.dailyBudget, TimeZone: input.timeZone, Status: 'Paused',
    };
    const payload = { AccountId: input.accountId, Campaigns: [entity] };
    return this.create(call, input.accountId, payload, id => ({ AccountId: input.accountId, CampaignIds: [id], CampaignType: allCampaignTypes }));
  }
}

/** Set a campaign name, status, or daily budget. */
export class UpdateCampaignOperation extends MutationOperation<models.UpdateCampaignInput, models.CampaignMutationResult> {
  protected readonly operation = 'updateCampaign';
  protected readonly contract = contracts.UpdateCampaignDefinition;
  protected readonly collection = 'Campaigns';
  protected empty(): models.CampaignMutationResult { return { campaignId: '' }; }

  /** Set a campaign name, status, or daily budget. */
  async invoke(call: Call, input: models.UpdateCampaignInput): Promise<MutationAttempt<models.CampaignMutationResult>> {
    if (!validAdvertisingID(input.accountId) ||
        !validAdvertisingID(input.campaignId) ||
        !boundedText(input.name ?? '', 128) ||
        (!input.name && !input.status && input.dailyBudget == null) ||
        (!!input.status && !writeStatuses.has(input.status)) ||
        (input.dailyBudget != null && !positive(input.dailyBudget))) return this.defect();
    const entity: Document = { Id: input.campaignId };
    if (input.name) entity.Name = input.name;
    if (input.status) entity.Status = input.status;
    if (input.dailyBudget != null) entity.DailyBudget = input.dailyBudget;
    const payload = { AccountId: input.accountId, Campaigns: [entity] };
    return this.write(call, input.accountId, 'PUT', payload, { campaignId: input.campaignId }, 'updated');
  }
}

/** Delete one campaign by ID. */
export class DeleteCampaignOperation extends MutationOperation<models.DeleteCampaignInput, models.CampaignMutationResult> {
  protected readonly operation = 'deleteCampaign';
  protected readonly contract = contracts.DeleteCampaignDefinition;
  protected readonly collection = 'Campaigns';
  protected empty(): models.CampaignMutationResult { return { campaignId: '' }; }

  /** Delete one campaign by ID. */
  async invoke(call: Call, input: models.DeleteCampaignInput): Promise<MutationAttempt<models.CampaignMutationResult>> {
    if (!validAdvertisingID(input.accountId) ||
        !validAdvertisingID(input.campaignId)) return this.defect();
    const payload = { AccountId: input.accountId, CampaignIds: [input.campaignId] };
    return this.write(call, input.accountId, 'DELETE', payload, { campaignId: input.campaignId }, 'deleted');
  }
}
