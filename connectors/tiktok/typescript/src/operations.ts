// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, newQueryBranch, newQueryRetry,
  type Call, type Failure, type Mutation, type MutationAttempt, type MutationDefinition, type Query,
  type QueryAttempt, type QueryDefinition,
} from '@superdurable/connectors-sdk';
import { newFence, type Fence } from '@superdurable/connectors-sdk/singledispatch';
import { CreateAdDefinition, UpdateAdDefinition, CreateAdgroupDefinition, UpdateAdgroupDefinition, CreateCampaignDefinition, UpdateCampaignDefinition, UpdateCampaignStatusDefinition, UpdateAdgroupStatusDefinition, UpdateAdStatusDefinition, ListAdgroupsDefinition, ListAdsDefinition } from './generated/definitions.js';
import type { AdWriteResult, AdgroupWriteResult, AdgroupsPage, AdsPage, AdvertisingResourceMetadata, AdvertisingStatusResult, CampaignWriteResult, CreateAdInput, CreateAdgroupInput, CreateCampaignInput, ListAdgroupsInput, ListAdsInput, UpdateAdInput, UpdateAdStatusInput, UpdateAdgroupInput, UpdateAdgroupStatusInput, UpdateCampaignInput, UpdateCampaignStatusInput } from './generated/models.js';
import { decodeListing, isDecimalID, isObject, isTikTokSystemErrorCode, tiktokCodeRateLimited,
  type TikTokClient, type Exchange } from './client.js';

type AdListingInput = ListAdgroupsInput | ListAdsInput;

class AdvertisingQuery<Input extends AdListingInput, Output> implements Query<Input, Output> {
  constructor(private readonly client: TikTokClient, private readonly contract: QueryDefinition,
    private readonly resource: 'adgroup' | 'ad', private readonly empty: () => Output,
    private readonly output: (items: AdvertisingResourceMetadata[], page: number, totalPages: number) => Output) {
    if (!client) throw new TypeError('TikTok client is required');
  }

  /** Return the manifest Query contract. */
  definition(): QueryDefinition { return this.contract; }

  /** Validate pagination and project the listed identities. */
  async invoke(call: Call, input: Input): Promise<QueryAttempt<Output>> {
    const operation = this.contract.operation.operationId;
    const page = input?.page ?? 0, size = input?.pageSize ?? 0;
    if (!isDecimalID(input?.advertiserId) || !Number.isSafeInteger(page) || page < 0 || page > 1_000_000
      || !Number.isSafeInteger(size) || size < 0 || size > 1000)
      return newQueryBranch('defect', this.empty(), {}, failure(operation, 'VALIDATION'));
    const selectedPage = page || 1;
    const selectedSize = size || 10;
    const response = await this.client.get(call, input.advertiserId, selectedPage, selectedSize, this.resource);
    if (response.error === 'credential') return newQueryBranch('defect', this.empty(), {}, failure(operation, 'AUTHENTICATION'));
    if (response.error === 'request') return newQueryRetry(failure(operation, 'TRANSPORT'), response.retryAfterMs);
    if (response.status === 429) return newQueryRetry(failure(operation, 'RATE_LIMIT'), response.retryAfterMs);
    if (response.status === 408 || response.status >= 500) return newQueryRetry(failure(operation, 'AVAILABILITY'), response.retryAfterMs);
    if (response.status !== 200) return newQueryBranch('providerRejected', this.empty(), {}, failure(operation, 'PROVIDER_REJECTION'));
    if (response.error === 'tooLarge') return newQueryBranch('invalidResponse', this.empty(), {}, failure(operation, 'RESPONSE_TOO_LARGE'));
    if (response.error) return newQueryRetry(failure(operation, 'TRANSPORT'), response.retryAfterMs);
    const result = decodeListing(response.body, selectedPage, selectedSize, this.resource);
    if (!result) return newQueryBranch('invalidResponse', this.empty(), {}, failure(operation, 'PROTOCOL'));
    if (result.apiCode === tiktokCodeRateLimited) return newQueryRetry(failure(operation, 'RATE_LIMIT'), response.retryAfterMs);
    if (isTikTokSystemErrorCode(result.apiCode)) return newQueryRetry(failure(operation, 'AVAILABILITY'), response.retryAfterMs);
    if (result.apiCode) return newQueryBranch('providerRejected', this.empty(), {}, failure(operation, 'PROVIDER_REJECTION'));
    return newQueryBranch('listed', this.output(result.items, selectedPage, result.totalPages), {});
  }
}

type Resource = 'campaign' | 'adgroup' | 'ad';
interface Write {
  path: string;
  payload: Record<string, unknown>;
  identity?: string;
  status?: string;
}

class AdvertisingMutation<Input, Output> implements Mutation<Input, Output> {
  constructor(private readonly client: TikTokClient, private readonly contract: MutationDefinition,
    private readonly resource: Resource, private readonly empty: () => Output,
    private readonly request: (input: Input) => Write,
    private readonly output: (identity: string, status: string) => Output, private readonly createsResource = false) {
    if (!client) throw new TypeError('TikTok client is required');
  }

  /** Return the manifest Mutation contract and send policy. */
  definition(): MutationDefinition { return this.contract; }

  /** Return the stable Dex receipt identity. TikTok does not deduplicate by it. */
  idempotencyKey(callId: string): string { return callId; }

  /** Validate and execute the selected TikTok write. */
  async invoke(call: Call, input: Input): Promise<MutationAttempt<Output>> {
    const operation = this.contract.operation.operationId;
    let write: Write;
    try { write = this.request(input); }
    catch { return branch(operation, 'defect', this.empty(), 'VALIDATION'); }
    let body: Uint8Array;
    try {
      body = Buffer.from(JSON.stringify(write.payload, (_key, value: unknown) => {
        if (typeof value === 'number' && !Number.isFinite(value)) throw new Error('nonfinite value');
        return value;
      }));
    } catch { return branch(operation, 'defect', this.empty(), 'LOCAL_DEFECT'); }
    if (this.createsResource) return this.create(call, operation, write, body);
    const response = await this.client.request(call, 'POST', write.path, call.context.cancellationSignal, body);
    if (response.error === 'credential') return branch(operation, 'defect', this.empty(), 'AUTHENTICATION');
    if (response.error === 'request') return retry(operation, 'TRANSPORT');
    if (response.status === 429) return retry(operation, 'RATE_LIMIT', response.retryAfterMs);
    if (response.status === 408 || response.status >= 500) return retry(operation, 'AVAILABILITY', response.retryAfterMs);
    if (response.status !== 200) {
      if (definiteRefusal(response)) return branch(operation, 'providerRejected', this.empty(), 'PROVIDER_REJECTION');
      return retry(operation, 'AVAILABILITY', response.retryAfterMs);
    }
    const detailDelay = write.status ? response.retryAfterMs : 0;
    if (response.error === 'tooLarge') return retry(operation, 'RESPONSE_TOO_LARGE', detailDelay);
    if (response.error) return retry(operation, 'TRANSPORT', detailDelay);
    const document = envelope(response.body);
    if (!document) return retry(operation, 'PROTOCOL', detailDelay);
    if (document.code === tiktokCodeRateLimited) return retry(operation, 'RATE_LIMIT', response.retryAfterMs);
    if (document.code !== 0) return retry(operation, 'AVAILABILITY', response.retryAfterMs);
    return newMutationBranch('updated', this.output(write.identity!, write.status ?? ''), {});
  }

  private async create(call: Call, operation: string, write: Write, body: Uint8Array): Promise<MutationAttempt<Output>> {
    const maxSends = call.maxSendsOverride ?? definitionMaxSends(this.contract);
    let fence: Fence;
    try { fence = newFence(call, this.contract.stepDefaults.executeMethodTimeoutMs!, { maxSends }); }
    catch { return branch(operation, 'defect', this.empty(), 'LOCAL_DEFECT'); }
    const decision = fence.decide();
    if (decision.kind === 'failClosed') return retry(operation, 'AVAILABILITY');
    if (decision.kind === 'readBackRequired') return uncertain(operation, this.empty(), 'AVAILABILITY');
    let response: Exchange;
    try { response = await fence.dispatch(signal => this.client.request(call, 'POST', write.path, signal, body)); }
    catch { return retry(operation, 'TRANSPORT'); }
    if ((response.status === 429 || response.status === 503) && !await recordCanResend(fence)) return retry(operation, 'AVAILABILITY');
    if (response.error === 'credential') return branch(operation, 'defect', this.empty(), 'AUTHENTICATION');
    if (response.status === 429) return retry(operation, 'RATE_LIMIT', response.retryAfterMs);
    if (response.status === 503) return retry(operation, 'AVAILABILITY', response.retryAfterMs);
    const priorSends = decision.priorSendUpperBound ?? 0;
    const atCap = priorSends + 1 >= maxSends;
    if (response.status !== 200 || response.error) {
      if (!priorSends && definiteRefusal(response)) {
        await recordCanResend(fence);
        return branch(operation, 'providerRejected', this.empty(), 'PROVIDER_REJECTION');
      }
      return unknown(operation, this.empty(), atCap, 'AVAILABILITY', response.retryAfterMs);
    }
    const document = envelope(response.body);
    if (!document) return unknown(operation, this.empty(), atCap, 'PROTOCOL');
    let identity: string;
    try { identity = createdIdentity(document, this.resource); }
    catch { return unknown(operation, this.empty(), atCap, 'PROTOCOL'); }
    if (document.code === tiktokCodeRateLimited) {
      if (!await recordCanResend(fence)) return retry(operation, 'AVAILABILITY');
      return retry(operation, 'RATE_LIMIT', response.retryAfterMs);
    }
    if (document.code !== 0) return unknown(operation, this.empty(), atCap, 'AVAILABILITY', response.retryAfterMs);
    if (!isDecimalID(identity)) return unknown(operation, this.empty(), atCap, 'PROTOCOL');
    try { await fence.recordProviderId(identity); } catch { /* The provider already confirmed creation. */ }
    return newMutationBranch('created', this.output(identity, ''), {});
  }
}

const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);

type Envelope = Record<string, unknown> & { code: number };

function envelope(body: Uint8Array): Envelope | undefined {
  try {
    const document: unknown = JSON.parse(Buffer.from(body).toString('utf8'));
    return isObject(document) && Number.isSafeInteger(document.code) ? document as Envelope : undefined;
  } catch { return undefined; }
}

function createdIdentity(document: Envelope, resource: Resource): string {
  const data = document.data;
  if (data === undefined || data === null) return '';
  if (!isObject(data)) throw new Error('invalid resource data');
  if (resource === 'ad') {
    const ids = data.ad_ids;
    if (ids === undefined || ids === null) return '';
    if (!Array.isArray(ids) || ids.some(value => value !== null && typeof value !== 'string')) throw new Error('invalid ad IDs');
    return ids.length === 1 ? ids[0] ?? '' : '';
  }
  const identity = data[resource + '_id'];
  if (identity === undefined || identity === null) return '';
  if (typeof identity !== 'string') throw new Error('invalid resource ID');
  return identity;
}

function definiteRefusal(response: Exchange): boolean {
  if (response.error || !refusalStatuses.has(response.status)) return false;
  const document = envelope(response.body);
  return !!document && document.code !== 0 && typeof document.message === 'string' && document.message !== ''
    && !Object.hasOwn(document, 'data');
}

async function recordCanResend(fence: Fence): Promise<boolean> {
  try { await fence.recordCanResend(); } catch { return false; }
  return true;
}

function failure(operation: string, kind: Failure['kind']): Failure {
  return { provider: 'tiktok-business', operation, kind, message: 'TikTok ' + kind.toLowerCase().replaceAll('_', ' ') };
}

function branch<Output>(operation: string, name: string, empty: Output, kind: Failure['kind']): MutationAttempt<Output> {
  return newMutationBranch(name, empty, {}, failure(operation, kind));
}

function retry<Output>(operation: string, kind: Failure['kind'], after = 0): MutationAttempt<Output> {
  return newMutationRetry(failure(operation, kind), after);
}

function uncertain<Output>(operation: string, empty: Output, kind: Failure['kind']): MutationAttempt<Output> {
  return newMutationUncertain(empty, failure(operation, kind), {});
}

function unknown<Output>(operation: string, empty: Output, atCap: boolean, kind: Failure['kind'], after = 0): MutationAttempt<Output> {
  return atCap ? uncertain(operation, empty, kind) : retry(operation, kind, after);
}

function id(value: string): string {
  if (!isDecimalID(value)) throw new Error('invalid resource ID');
  return value;
}

function nonblank(value: string): string {
  if (!value.trim()) throw new Error('a nonblank value is required');
  return value;
}

function landingPage(value: string): string {
  const parsed = new URL(value);
  if (!/^https:\/\/[^/?#]+/.test(value) || !parsed.hostname || parsed.username || parsed.password
      || /^https:\/\/[^/]*@/.test(value) || parsed.search || parsed.hash) throw new Error('invalid landing page URL');
  return value;
}

function createCampaign(input: CreateCampaignInput): Write {
  const budget = input.budget ?? 0;
  if (budget < 0 || (budget > 0 && !input.budgetMode)) throw new Error('invalid campaign budget');
  return { path: '/campaign/create/', payload: {
    advertiser_id: id(input.advertiserId), campaign_name: nonblank(input.name),
    objective_type: nonblank(input.objectiveType),
    ...(input.budgetMode ? { budget_mode: input.budgetMode } : {}),
    ...(budget > 0 ? { budget } : {}),
  } };
}

function createAdgroup(input: CreateAdgroupInput): Write {
  if (input.budget <= 0) throw new Error('invalid ad group budget');
  return { path: '/adgroup/create/', payload: {
    advertiser_id: id(input.advertiserId), campaign_id: id(input.campaignId), adgroup_name: nonblank(input.name),
    billing_event: nonblank(input.billingEvent), budget: input.budget, budget_mode: nonblank(input.budgetMode),
    optimization_goal: nonblank(input.optimizationGoal), pacing: nonblank(input.pacing),
    schedule_start_time: nonblank(input.scheduleStartTime), schedule_type: nonblank(input.scheduleType),
    ...(input.scheduleEndTime ? { schedule_end_time: input.scheduleEndTime } : {}),
    ...(input.locationIds?.length ? { location_ids: input.locationIds.map(id) } : {}),
  } };
}

function createAd(input: CreateAdInput): Write {
  const creative = {
    ad_name: nonblank(input.name), ad_text: nonblank(input.text), ad_format: 'SINGLE_VIDEO',
    video_id: nonblank(input.videoId), image_ids: [nonblank(input.imageId)],
    identity_id: nonblank(input.identityId), identity_type: nonblank(input.identityType),
    call_to_action: nonblank(input.callToAction), landing_page_url: landingPage(input.landingPageUrl),
  };
  return { path: '/ad/create/', payload: { advertiser_id: id(input.advertiserId), adgroup_id: id(input.adgroupId), creatives: [creative] } };
}

function updateBudget(resource: 'campaign' | 'adgroup', advertiser: string, identity: string, name?: string | null, budget?: number | null): Write {
  if (name == null && budget == null) throw new Error('expected a replacement name or budget');
  if (budget != null && budget <= 0) throw new Error('invalid replacement budget');
  return { path: '/' + resource + '/update/', identity, payload: {
    advertiser_id: id(advertiser), [resource + '_id']: id(identity),
    ...(name == null ? {} : { [resource + '_name']: nonblank(name) }),
    ...(budget == null ? {} : { budget }),
  } };
}

function updateAd(input: UpdateAdInput): Write {
  if (input.name == null && input.text == null) throw new Error('expected a replacement name or text');
  const creative = { ad_id: id(input.adId),
    ...(input.name == null ? {} : { ad_name: nonblank(input.name) }),
    ...(input.text == null ? {} : { ad_text: nonblank(input.text) }) };
  return { path: '/ad/update/', identity: input.adId, payload: {
    advertiser_id: id(input.advertiserId), adgroup_id: id(input.adgroupId), creatives: [creative], patch_update: true,
  } };
}

function updateStatus(resource: Resource, advertiser: string, identity: string, status: string): Write {
  if (status !== 'ENABLE' && status !== 'DISABLE' && status !== 'DELETE') throw new Error('invalid operation status');
  return { path: '/' + resource + '/status/update/', identity, status, payload: {
    advertiser_id: id(advertiser), [resource + '_ids']: [id(identity)], operation_status: status,
  } };
}

/** Create a regular single-video ad. */
export class CreateAdOperation extends AdvertisingMutation<CreateAdInput, AdWriteResult> {
  /** Bind an authenticated provider client. */
  constructor(client: TikTokClient) {
    super(client, CreateAdDefinition, 'ad', () => ({ id: '' }), createAd, id => ({ id }), true);
  }
}

/** Replace an ad's name or text. */
export class UpdateAdOperation extends AdvertisingMutation<UpdateAdInput, AdWriteResult> {
  /** Bind an authenticated provider client. */
  constructor(client: TikTokClient) {
    super(client, UpdateAdDefinition, 'ad', () => ({ id: '' }), updateAd, id => ({ id }));
  }
}

/** Create a regular ad group. */
export class CreateAdgroupOperation extends AdvertisingMutation<CreateAdgroupInput, AdgroupWriteResult> {
  /** Bind an authenticated provider client. */
  constructor(client: TikTokClient) {
    super(client, CreateAdgroupDefinition, 'adgroup', () => ({ id: '' }), createAdgroup, id => ({ id }), true);
  }
}

/** Replace an ad group name or budget. */
export class UpdateAdgroupOperation extends AdvertisingMutation<UpdateAdgroupInput, AdgroupWriteResult> {
  /** Bind an authenticated provider client. */
  constructor(client: TikTokClient) {
    super(client, UpdateAdgroupDefinition, 'adgroup', () => ({ id: '' }),
      input => updateBudget('adgroup', input.advertiserId, input.adgroupId, input.name, input.budget), id => ({ id }));
  }
}

/** Create a regular campaign. */
export class CreateCampaignOperation extends AdvertisingMutation<CreateCampaignInput, CampaignWriteResult> {
  /** Bind an authenticated provider client. */
  constructor(client: TikTokClient) {
    super(client, CreateCampaignDefinition, 'campaign', () => ({ id: '' }), createCampaign, id => ({ id }), true);
  }
}

/** Replace a campaign name or budget. */
export class UpdateCampaignOperation extends AdvertisingMutation<UpdateCampaignInput, CampaignWriteResult> {
  /** Bind an authenticated provider client. */
  constructor(client: TikTokClient) {
    super(client, UpdateCampaignDefinition, 'campaign', () => ({ id: '' }),
      input => updateBudget('campaign', input.advertiserId, input.campaignId, input.name, input.budget), id => ({ id }));
  }
}

/** Set a campaign status. */
export class UpdateCampaignStatusOperation extends AdvertisingMutation<UpdateCampaignStatusInput, AdvertisingStatusResult> {
  /** Bind an authenticated provider client. */
  constructor(client: TikTokClient) {
    super(client, UpdateCampaignStatusDefinition, 'campaign', () => ({ resourceId: '', operationStatus: '' }),
      input => updateStatus('campaign', input.advertiserId, input.campaignId, input.operationStatus),
      (resourceId, operationStatus) => ({ resourceId, operationStatus }));
  }
}

/** Set an ad group status. */
export class UpdateAdgroupStatusOperation extends AdvertisingMutation<UpdateAdgroupStatusInput, AdvertisingStatusResult> {
  /** Bind an authenticated provider client. */
  constructor(client: TikTokClient) {
    super(client, UpdateAdgroupStatusDefinition, 'adgroup', () => ({ resourceId: '', operationStatus: '' }),
      input => updateStatus('adgroup', input.advertiserId, input.adgroupId, input.operationStatus),
      (resourceId, operationStatus) => ({ resourceId, operationStatus }));
  }
}

/** Set an ad status. */
export class UpdateAdStatusOperation extends AdvertisingMutation<UpdateAdStatusInput, AdvertisingStatusResult> {
  /** Bind an authenticated provider client. */
  constructor(client: TikTokClient) {
    super(client, UpdateAdStatusDefinition, 'ad', () => ({ resourceId: '', operationStatus: '' }),
      input => updateStatus('ad', input.advertiserId, input.adId, input.operationStatus),
      (resourceId, operationStatus) => ({ resourceId, operationStatus }));
  }
}

/** Read one page of ad groups. */
export class ListAdgroupsOperation extends AdvertisingQuery<ListAdgroupsInput, AdgroupsPage> {
  /** Bind an authenticated provider client. */
  constructor(client: TikTokClient) {
    super(client, ListAdgroupsDefinition, 'adgroup', () => ({ adgroups: [], page: 0, totalPages: 0 }),
      (items, page, totalPages) => ({ adgroups: items, page, totalPages }));
  }
}

/** Read one page of ads. */
export class ListAdsOperation extends AdvertisingQuery<ListAdsInput, AdsPage> {
  /** Bind an authenticated provider client. */
  constructor(client: TikTokClient) {
    super(client, ListAdsDefinition, 'ad', () => ({ ads: [], page: 0, totalPages: 0 }),
      (items, page, totalPages) => ({ ads: items, page, totalPages }));
  }
}
