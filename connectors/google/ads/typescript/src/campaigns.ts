// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, newQueryBranch, newQueryRetry,
  type Call, type Failure, type Mutation, type MutationAttempt, type MutationDefinition,
  type Query, type QueryAttempt, type QueryDefinition,
} from '@superdurable/connectors-sdk';
import { CheckpointError, InsufficientTimeError, newFence, type Fence } from '@superdurable/connectors-sdk/singledispatch';
import {
  CreateCampaignDefinition, GetCampaignDefinition, ListCampaignsDefinition,
  RemoveCampaignDefinition, UpdateCampaignStatusDefinition,
} from './generated/definitions.js';
import type {
  CampaignMutationResult, CampaignPage, CampaignRow, CreateCampaignInput,
  GetCampaignInput, ListCampaignsInput, UpdateCampaignStatusInput,
} from './generated/models.js';
import type { AdsClient, AdsExchange } from './client.js';
import { isObject, parseDocument } from './operations.js';

const campaignSelect = 'SELECT campaign.resource_name, campaign.id, campaign.name, campaign.status, ' +
  'campaign.advertising_channel_type, campaign.campaign_budget, metrics.impressions, ' +
  'metrics.clicks, metrics.cost_micros FROM campaign';
const numericID = /^[0-9]{1,20}$/;
const budgetName = /^customers\/([0-9]{1,20})\/campaignBudgets\/[0-9]{1,20}$/;
const statuses = ['ENABLED', 'PAUSED', 'REMOVED'];
const dateRanges = ['TODAY', 'YESTERDAY', 'LAST_7_DAYS', 'LAST_30_DAYS', 'THIS_MONTH', 'LAST_MONTH'];
const euDeclarations = ['DOES_NOT_CONTAIN_EU_POLITICAL_ADVERTISING', 'CONTAINS_EU_POLITICAL_ADVERTISING'];
const refusalStatuses = [400, 401, 403, 404, 411, 413, 414, 415, 422];

/** List campaigns with optional status and date filters. */
export class ListCampaignsOperation implements Query<ListCampaignsInput, CampaignPage> {
  /** Bind the Ads client. */ constructor(private readonly client: AdsClient) {}
  /** Return the generated page Query. */ definition(): QueryDefinition { return ListCampaignsDefinition; }
  /** Read one page and its continuation token. */
  async invoke(call: Call, input: ListCampaignsInput): Promise<QueryAttempt<CampaignPage>> {
    const operation = 'listCampaigns';
    const empty = { rows: [] };
    const { customerId, managerCustomerId, status, dateRange, pageToken = '' } = input;
    if (!validIDs(customerId, managerCustomerId) || status && !statuses.includes(status) ||
        dateRange && !dateRanges.includes(dateRange) || Buffer.byteLength(pageToken) > 2048)
      return queryBranch(operation, 'defect', empty, 'VALIDATION', 'customer ID or filter is invalid');
    let query = campaignSelect + ' WHERE campaign.id > 0';
    if (status) query += ' AND campaign.status = ' + status;
    if (dateRange) query += ' AND segments.date DURING ' + dateRange;
    const response = await this.client.post(call, searchPath(customerId), { query, pageToken }, managerCustomerId);
    const failed = queryFailure<CampaignPage>(operation, response, empty);
    if (failed) return failed;
    const page = decodePage(response.body);
    return page ? newQueryBranch('listed', page) :
      queryBranch(operation, 'invalidResponse', empty, 'PROTOCOL', 'Google Ads returned invalid campaign JSON');
  }
}

/** Read one campaign selected by its account and campaign IDs. */
export class GetCampaignOperation implements Query<GetCampaignInput, CampaignRow> {
  /** Bind the Ads client. */ constructor(private readonly client: AdsClient) {}
  /** Return the generated lookup Query. */ definition(): QueryDefinition { return GetCampaignDefinition; }
  /** Read the campaign and selected performance totals. */
  async invoke(call: Call, input: GetCampaignInput): Promise<QueryAttempt<CampaignRow>> {
    const operation = 'getCampaign';
    const { customerId, managerCustomerId, campaignId } = input;
    const empty = { campaign: { resourceName: '', id: '', name: '', status: '' }, metrics: {} };
    if (!validCampaign(input))
      return queryBranch(operation, 'defect', empty, 'VALIDATION', 'customer, manager, or campaign ID is invalid');
    const query = campaignSelect + ' WHERE campaign.id = ' + campaignId;
    const response = await this.client.post(call, searchPath(customerId), { query }, managerCustomerId);
    const failed = queryFailure<CampaignRow>(operation, response, empty);
    if (failed) return failed;
    const rows = decodePage(response.body)?.rows;
    if (!rows || rows.length > 1) return queryBranch(operation, 'invalidResponse', empty, 'PROTOCOL', 'Google Ads returned invalid campaign JSON');
    const row = rows[0];
    return row ? newQueryBranch('found', row) : queryBranch(operation, 'notFound', empty, 'NOT_FOUND', 'campaign was not found');
  }
}

/** Create a paused Search campaign with a durable send cap. */
export class CreateCampaignOperation implements Mutation<CreateCampaignInput, CampaignMutationResult> {
  /** Bind the Ads client. */ constructor(private readonly client: AdsClient) {}
  /** Return the generated creation Mutation. */ definition(): MutationDefinition { return CreateCampaignDefinition; }
  /** Use the stable Dex call ID for checkpointing. */ idempotencyKey(callId: string): string { return callId; }
  /** Create a paused campaign with the specified existing budget. */
  async invoke(call: Call, input: CreateCampaignInput): Promise<MutationAttempt<CampaignMutationResult>> {
    const operation = 'createCampaign';
    const { customerId, managerCustomerId, campaignBudget, name, containsEuPoliticalAdvertising } = input;
    if (!validIDs(customerId, managerCustomerId) || budgetName.exec(campaignBudget)?.[1] !== customerId ||
        !name.trim() || Buffer.byteLength(name) > 255 || !euDeclarations.includes(containsEuPoliticalAdvertising))
      return mutationBranch(operation, 'defect', 'VALIDATION', 'campaign identity, budget, name, or EU declaration is invalid');
    const maxSends = call.maxSendsOverride ?? definitionMaxSends(CreateCampaignDefinition);
    let fence: Fence;
    try { fence = newFence(call, CreateCampaignDefinition.stepDefaults.executeMethodTimeoutMs ?? 30_000, { maxSends }); }
    catch { return mutationBranch(operation, 'defect', 'LOCAL_DEFECT', 'dispatch fence is unavailable'); }

    const decision = fence.decide();
    if (decision.kind === 'failClosed') return mutationRetry(operation, 'AVAILABILITY', 'campaign dispatch checkpoint is unreadable');
    if (decision.kind === 'readBackRequired') return uncertain('a previous create cannot be confirmed');

    const body = { operations: [{ create: {
      name, campaignBudget, advertisingChannelType: 'SEARCH', status: 'PAUSED', manualCpc: {}, containsEuPoliticalAdvertising,
    } }] };
    const send = this.client.post.bind(this.client, call, mutatePath(customerId), body, managerCustomerId);
    let response: AdsExchange;
    try { response = await fence.dispatch(send); }
    catch (error) {
      if (error instanceof CheckpointError || error instanceof InsufficientTimeError ||
          error instanceof AggregateError && error.errors.some(cause => cause instanceof InsufficientTimeError))
        return mutationRetry(operation, 'AVAILABILITY', 'campaign write was not dispatched');
      throw error;
    }
    return classifyCreateResponse(fence, decision.priorSendUpperBound ?? 0, maxSends, response);
  }
}

/** Set one campaign's serving status to an absolute value. */
export class UpdateCampaignStatusOperation implements Mutation<UpdateCampaignStatusInput, CampaignMutationResult> {
  /** Bind the Ads client. */ constructor(private readonly client: AdsClient) {}
  /** Return the generated status Mutation. */ definition(): MutationDefinition { return UpdateCampaignStatusDefinition; }
  /** Keep the call identity stable across retries. */ idempotencyKey(callId: string): string { return callId; }
  /** Set the requested serving status. */
  async invoke(call: Call, input: UpdateCampaignStatusInput): Promise<MutationAttempt<CampaignMutationResult>> {
    const operation = 'updateCampaignStatus';
    const { customerId, managerCustomerId, campaignId, status } = input;
    if (!validCampaign(input) || !['ENABLED', 'PAUSED'].includes(status))
      return mutationBranch(operation, 'defect', 'VALIDATION', 'campaign identity or status is invalid');
    const body = { operations: [{ updateMask: 'status', update: { resourceName: campaignName(customerId, campaignId), status } }] };
    return safeMutation(operation, await this.client.post(call, mutatePath(customerId), body, managerCustomerId), 'updated');
  }
}

/** Mark a campaign as removed using its provider resource name. */
export class RemoveCampaignOperation implements Mutation<GetCampaignInput, CampaignMutationResult> {
  /** Bind the Ads client. */ constructor(private readonly client: AdsClient) {}
  /** Return the generated removal Mutation. */ definition(): MutationDefinition { return RemoveCampaignDefinition; }
  /** Keep the call identity stable across retries. */ idempotencyKey(callId: string): string { return callId; }
  /** Remove one campaign from its account. */
  async invoke(call: Call, input: GetCampaignInput): Promise<MutationAttempt<CampaignMutationResult>> {
    const operation = 'removeCampaign';
    const { customerId, managerCustomerId, campaignId } = input;
    if (!validCampaign(input)) return mutationBranch(operation, 'defect', 'VALIDATION', 'campaign identity is invalid');
    const body = { operations: [{ remove: campaignName(customerId, campaignId) }] };
    return safeMutation(operation, await this.client.post(call, mutatePath(customerId), body, managerCustomerId), 'removed');
  }
}

async function classifyCreateResponse(fence: Fence, prior: number, maxSends: number, response: AdsExchange): Promise<MutationAttempt<CampaignMutationResult>> {
  const operation = 'createCampaign';
  const { status, error, retryAfterMs } = response;
  const canRepeat = prior + 1 < maxSends;
  if (error === 'credential') {
    if (prior || status) return unknownCreate(canRepeat, 'AVAILABILITY', 'campaign creation cannot be confirmed after credentials became unavailable');
    try { await fence.recordNotSent(); }
    catch (checkpointError) {
      if (checkpointError instanceof CheckpointError)
        return mutationRetry(operation, 'AVAILABILITY', 'credential checkpoint is unavailable');
      throw checkpointError;
    }
    return mutationBranch(operation, 'defect', 'AUTHENTICATION', 'connection credentials are unavailable');
  }
  if (status === 429 || status === 503) {
    if (!await recordResend(fence)) return mutationRetry(operation, 'AVAILABILITY', 'retry checkpoint is unavailable');
    return mutationRetry(operation, retryKind(status), 'Google Ads asked to retry', retryAfterMs);
  }
  if (error || status === 408 || status >= 500)
    return unknownCreate(canRepeat, 'AVAILABILITY', 'campaign create outcome is unknown', retryAfterMs);
  if (status === 200) {
    const result = decodeMutation(response.body);
    if (!result) return unknownCreate(canRepeat, 'PROTOCOL', 'Google Ads accepted a campaign but returned invalid JSON');
    try { await fence.recordProviderId(result.resourceName); }
    catch (checkpointError) {
      // The send claim remains durable if saving the provider ID fails.
      if (!(checkpointError instanceof CheckpointError)) throw checkpointError;
    }
    return newMutationBranch('created', result, { providerObjectId: result.resourceName });
  }
  if (prior || !isDefiniteRefusal(response))
    return unknownCreate(canRepeat, 'AVAILABILITY', 'a previous campaign create cannot be ruled out', retryAfterMs);
  if (!await recordResend(fence)) return mutationRetry(operation, 'AVAILABILITY', 'campaign refusal checkpoint is unavailable');
  return mutationBranch(operation, 'providerRejected', 'PROVIDER_REJECTION', `Google Ads rejected HTTP ${status}`);
}

function safeMutation(operation: string, response: AdsExchange, success: string): MutationAttempt<CampaignMutationResult> {
  const { status, error, retryAfterMs } = response;
  if (error === 'credential') return status ?
    mutationRetry(operation, 'AVAILABILITY', 'campaign write response cannot be confirmed') :
    mutationBranch(operation, 'defect', 'AUTHENTICATION', 'connection credentials are unavailable');
  if (error === 'tooLarge') return mutationRetry(operation, 'RESPONSE_TOO_LARGE', 'Google Ads response exceeded the limit');
  if (error) return mutationRetry(operation, 'TRANSPORT', 'Google Ads request failed');
  if (status === 408 || status === 429 || status >= 500)
    return mutationRetry(operation, retryKind(status), 'Google Ads asked to retry', retryAfterMs);
  if (status !== 200) return isDefiniteRefusal(response) ?
    mutationBranch(operation, 'providerRejected', 'PROVIDER_REJECTION', `Google Ads rejected HTTP ${status}`) :
    mutationRetry(operation, 'AVAILABILITY', 'campaign response does not prove refusal', retryAfterMs);
  const result = decodeMutation(response.body);
  return result ? newMutationBranch(success, result, { providerObjectId: result.resourceName }) :
    mutationRetry(operation, 'PROTOCOL', 'Google Ads returned invalid campaign JSON');
}

function queryFailure<Output>(operation: string, response: AdsExchange, value: Output): QueryAttempt<Output> | undefined {
  const { status, error, retryAfterMs } = response;
  if (error === 'credential') return queryBranch(operation, 'defect', value, 'AUTHENTICATION', 'connection credentials are unavailable');
  if (error === 'tooLarge') return queryBranch(operation, 'invalidResponse', value, 'RESPONSE_TOO_LARGE', 'Google Ads response exceeded the limit');
  if (error) return newQueryRetry(failure(operation, 'TRANSPORT', 'Google Ads request failed'));
  if (status === 408 || status === 429 || status >= 500)
    return newQueryRetry(failure(operation, retryKind(status), 'Google Ads asked to retry'), retryAfterMs);
  if (status !== 200) return queryBranch(operation, 'providerRejected', value, 'PROVIDER_REJECTION', `Google Ads rejected HTTP ${status}`);
  return undefined;
}

function decodePage(body: Uint8Array): CampaignPage | undefined {
  const document = parseDocument(body);
  if (!document || !Array.isArray(document.results) || document.results.length > 10_000) return undefined;
  try {
    const rows = document.results.map(decodeRow);
    const nextPageToken = stringField(document.nextPageToken);
    return { rows, ...(nextPageToken && { nextPageToken }) };
  } catch { return undefined; }
}

function decodeRow(raw: unknown): CampaignRow {
  if (!isObject(raw) || !isObject(raw.campaign) || raw.metrics != null && !isObject(raw.metrics)) throw new TypeError('invalid row');
  const resourceName = stringField(raw.campaign.resourceName);
  if (!resourceName.startsWith('customers/')) throw new TypeError('invalid resource name');
  const advertisingChannelType = stringField(raw.campaign.advertisingChannelType);
  const campaignBudget = stringField(raw.campaign.campaignBudget);
  const name = stringField(raw.campaign.name);
  const status = stringField(raw.campaign.status);
  const impressions = stringField(raw.metrics?.impressions);
  const clicks = stringField(raw.metrics?.clicks);
  const costMicros = stringField(raw.metrics?.costMicros);
  return {
    campaign: {
      resourceName, id: stringField(raw.campaign.id),
      name, status, ...(advertisingChannelType && { advertisingChannelType }),
      ...(campaignBudget && { campaignBudget }),
    },
    metrics: { ...(impressions && { impressions }), ...(clicks && { clicks }), ...(costMicros && { costMicros }) },
  };
}

function decodeMutation(body: Uint8Array): CampaignMutationResult | undefined {
  const document = parseDocument(body);
  if (!document || 'partialFailureError' in document || !Array.isArray(document.results) || document.results.length !== 1) return undefined;
  const result: unknown = document.results[0];
  return isObject(result) && typeof result.resourceName === 'string' && result.resourceName.startsWith('customers/') ?
    { resourceName: result.resourceName } : undefined;
}

function isDefiniteRefusal({ status, body }: AdsExchange): boolean {
  if (!refusalStatuses.includes(status)) return false;
  const document = parseDocument(body);
  if (!document || document.results != null || !isObject(document.error)) return false;
  const error = document.error;
  return error.code === status && typeof error.message === 'string' && error.message !== '' &&
    typeof error.status === 'string' && error.status !== '';
}

function stringField(value: unknown): string {
  if (value == null) return '';
  if (typeof value !== 'string') throw new TypeError('invalid string field');
  return value;
}

function validIDs(customer: string, manager?: string): boolean {
  return numericID.test(customer) && (!manager || numericID.test(manager));
}
function validCampaign(input: GetCampaignInput): boolean {
  return validIDs(input.customerId, input.managerCustomerId) && numericID.test(input.campaignId);
}
function searchPath(customer: string): string { return `/v26/customers/${customer}/googleAds:search`; }
function mutatePath(customer: string): string { return `/v26/customers/${customer}/campaigns:mutate`; }
function campaignName(customer: string, campaign: string): string { return `customers/${customer}/campaigns/${campaign}`; }
function retryKind(status: number): Failure['kind'] { return status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY'; }
function failure(operation: string, kind: Failure['kind'], message: string): Failure {
  return { kind, provider: 'google-ads', operation, message };
}
function queryBranch<Output>(operation: string, branch: string, value: Output, kind: Failure['kind'], message: string): QueryAttempt<Output> {
  return newQueryBranch(branch, value, {}, failure(operation, kind, message));
}
function mutationBranch(operation: string, branch: string, kind: Failure['kind'], message: string): MutationAttempt<CampaignMutationResult> {
  return newMutationBranch(branch, { resourceName: '' }, {}, failure(operation, kind, message));
}
function mutationRetry(operation: string, kind: Failure['kind'], message: string, delay = 0): MutationAttempt<CampaignMutationResult> {
  return newMutationRetry(failure(operation, kind, message), delay);
}
function uncertain(message: string): MutationAttempt<CampaignMutationResult> {
  return newMutationUncertain({ resourceName: '' }, failure('createCampaign', 'TRANSPORT', message));
}
function unknownCreate(canRepeat: boolean, kind: Failure['kind'], message: string, delay = 0): MutationAttempt<CampaignMutationResult> {
  return canRepeat ? mutationRetry('createCampaign', kind, message, delay) : uncertain(message);
}
async function recordResend(fence: Fence): Promise<boolean> {
  try { await fence.recordCanResend(); }
  catch (error) {
    if (error instanceof CheckpointError) return false;
    throw error;
  }
  return true;
}
