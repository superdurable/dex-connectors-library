// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, newQueryBranch, newQueryRetry,
  type Call, type CallID, type Failure, type Mutation, type MutationAttempt, type MutationDefinition,
  type Query, type QueryAttempt, type QueryDefinition,
} from '@superdurable/connectors-sdk';
import { encodeQueryValues } from '@superdurable/connectors-sdk/providerhttp';
import { newFence } from '@superdurable/connectors-sdk/singledispatch';
import type { DripClient, Exchange } from './client.js';
import * as contract from './generated/definitions.js';
import { decodeSignedInteger, parseJSONNumberTokens } from './generated/models.js';
import type {
  CampaignIdentityInput, CampaignMetadata, CampaignsPage, CampaignState, CampaignSubscription,
  CampaignSubscriptionsPage, DeletedSubscriber, DeleteSubscriberInput, ListCampaignsInput, ListCampaignSubscribersInput,
  ListSubscribersInput, SignedInteger, SubscriberCampaignIdentityInput, SubscriberIdentityInput, SubscriberMetadata,
  SubscribersPage, SubscribeToCampaignInput, UpsertSubscriberInput,
} from './generated/models.js';

type JSONRecord = Record<string, unknown>;
const emptyCampaign: CampaignMetadata = { id: '', name: '', status: '' };
const emptySubscriber: SubscriberMetadata = { id: '', email: '', firstName: '', lastName: '', status: '' };
const emptyPagination = { page: 0, totalPages: 0, totalCount: 0 };
const campaignStatuses = new Set(['draft', 'active', 'paused']);
const subscriberStatuses = new Set(['all', 'active', 'unsubscribed', 'active_or_unsubscribed', 'undeliverable']);
const campaignSubscriberStatuses = new Set(['active', 'unsubscribed', 'removed']);
const directions = new Set(['', 'asc', 'desc']);

abstract class DripQuery {
  protected abstract readonly contract: QueryDefinition;
  /** Bind the authenticated Drip client. */
  constructor(protected readonly client: DripClient) {}
  /** Return the generated operation definition. */
  definition(): QueryDefinition { return this.contract; }
}

abstract class DripMutation {
  protected abstract readonly contract: MutationDefinition;
  /** Bind the authenticated Drip client. */
  constructor(protected readonly client: DripClient) {}
  /** Return the generated operation definition. */
  definition(): MutationDefinition { return this.contract; }
  /** Use the stable Dex call ID across attempts. */
  idempotencyKey(callID: CallID): string { return callID; }
}

/** Read one page of email series campaigns. */
export class ListCampaignsOperation extends DripQuery implements Query<ListCampaignsInput, CampaignsPage> {
  protected readonly contract = contract.ListCampaignsDefinition;
  /** Validate the filters and read one page. */
  async invoke(call: Call, input: ListCampaignsInput): Promise<QueryAttempt<CampaignsPage>> {
    const name = 'listCampaigns';
    const empty: CampaignsPage = { ...emptyPagination, campaigns: [] };
    const page = readNonnegative(input.page ?? 0);
    const { status = '', sort = '', direction = '' } = input;
    if (!isValidID(input.accountId) || page === undefined || status && !campaignStatuses.has(status)
        || !['', 'created_at', 'name'].includes(sort) || !directions.has(direction)) return queryDefect(name, empty);
    const path = withQuery(`/${input.accountId}/campaigns`, { page: String(page || 1n), status, sort, direction });
    return query(this.client, call, name, path, empty, 'listed', document => ({
      campaigns: records(document, 'campaigns').map(campaign), ...pagination(document),
    }));
  }
}

/** Read one email series campaign. */
export class GetCampaignOperation extends DripQuery implements Query<CampaignIdentityInput, CampaignMetadata> {
  protected readonly contract = contract.GetCampaignDefinition;
  /** Read campaign identity and state. */
  async invoke(call: Call, input: CampaignIdentityInput): Promise<QueryAttempt<CampaignMetadata>> {
    const name = 'getCampaign';
    if (!validCampaignIdentity(input)) return queryDefect(name, emptyCampaign);
    return query(this.client, call, name, campaignPath(input), emptyCampaign, 'found',
      document => campaign(single(document, 'campaigns')), true);
  }
}

/** Ensure an email series campaign is active. */
export class ActivateCampaignOperation extends DripMutation implements Mutation<CampaignIdentityInput, CampaignState> {
  protected readonly contract = contract.ActivateCampaignDefinition;
  /** Activate or confirm an already-active campaign. */
  async invoke(call: Call, input: CampaignIdentityInput): Promise<MutationAttempt<CampaignState>> {
    return changeCampaign(this.client, call, input, 'activate', 'active');
  }
}

/** Ensure an email series campaign is paused. */
export class PauseCampaignOperation extends DripMutation implements Mutation<CampaignIdentityInput, CampaignState> {
  protected readonly contract = contract.PauseCampaignDefinition;
  /** Pause or confirm an already-paused campaign. */
  async invoke(call: Call, input: CampaignIdentityInput): Promise<MutationAttempt<CampaignState>> {
    return changeCampaign(this.client, call, input, 'pause', 'paused');
  }
}

/** Read one page of subscribers in an email series. */
export class ListCampaignSubscribersOperation extends DripQuery implements Query<ListCampaignSubscribersInput, SubscribersPage> {
  protected readonly contract = contract.ListCampaignSubscribersDefinition;
  /** Validate and read the selected campaign subscriber page. */
  async invoke(call: Call, input: ListCampaignSubscribersInput): Promise<QueryAttempt<SubscribersPage>> {
    const name = 'listCampaignSubscribers';
    const empty: SubscribersPage = { ...emptyPagination, subscribers: [] };
    const { status = '', direction = '' } = input;
    const page = readNonnegative(input.page ?? 0);
    const perPage = readNonnegative(input.perPage ?? 0);
    if (!validCampaignIdentity(input) || page === undefined || perPage === undefined || perPage > 1000n
        || status && !campaignSubscriberStatuses.has(status) || !directions.has(direction)) return queryDefect(name, empty);
    const path = withQuery(campaignPath(input) + '/subscribers',
      { page: page ? String(page) : '', per_page: perPage ? String(perPage) : '', status, direction });
    return query(this.client, call, name, path, empty, 'listed', subscribersPage);
  }
}

/** Read one subscriber's campaign memberships. */
export class ListSubscriberCampaignSubscriptionsOperation extends DripQuery implements Query<SubscriberIdentityInput, CampaignSubscriptionsPage> {
  protected readonly contract = contract.ListSubscriberCampaignSubscriptionsDefinition;
  /** Read one membership page and pagination metadata. */
  async invoke(call: Call, input: SubscriberIdentityInput): Promise<QueryAttempt<CampaignSubscriptionsPage>> {
    const name = 'listSubscriberCampaignSubscriptions';
    const empty: CampaignSubscriptionsPage = { ...emptyPagination, subscriptions: [] };
    if (!validSubscriberIdentity(input)) return queryDefect(name, empty);
    return query(this.client, call, name, subscriberPath(input.accountId, input.subscriberIdOrEmail) + '/campaign_subscriptions',
      empty, 'listed', subscriptionsPage);
  }
}

/** Subscribe one email address with bounded sends. */
export class SubscribeToCampaignOperation extends DripMutation implements Mutation<SubscribeToCampaignInput, SubscriberMetadata> {
  protected readonly contract = contract.SubscribeToCampaignDefinition;
  /** Subscribe the email and check membership before resending an ambiguous write. */
  async invoke(call: Call, input: SubscribeToCampaignInput): Promise<MutationAttempt<SubscriberMetadata>> {
    const name = 'subscribeToCampaign';
    if (!validCampaignIdentity(input) || !validEmail(input.email)) {
      return mutationBranch(name, 'defect', emptySubscriber, 'VALIDATION');
    }
    const defaultMaxSends = definitionMaxSends(this.contract);
    const maxSends = call.maxSendsOverride ?? defaultMaxSends;
    let fence: ReturnType<typeof newFence>;
    try { fence = newFence(call, this.contract.stepDefaults.executeMethodTimeoutMs!, { maxSends: defaultMaxSends }); }
    catch { return mutationBranch(name, 'defect', emptySubscriber, 'LOCAL_DEFECT'); }
    const decision = fence.decide();
    if (decision.kind === 'failClosed') return mutationRetry(name, 'AVAILABILITY');
    const priorSends = decision.priorSendUpperBound ?? 0;
    if (priorSends) {
      const readBack = await checkSubscription(this.client, call, input);
      if (readBack) return readBack;
    }
    if (decision.kind === 'readBackRequired') return subscriptionUncertain();

    const path = campaignPath(input) + '/subscribers';
    let response: Exchange;
    try {
      response = await fence.dispatch(signal =>
        this.client.send(call, 'POST', path, { subscribers: [{ email: input.email }] }, signal));
    } catch { return mutationRetry(name, 'AVAILABILITY'); }
    const { status, retryAfterMs, error } = response;
    if (error === 'credential' && priorSends) return mutationRetry(name, 'AUTHENTICATION');
    const refused = !error && !priorSends && definiteRefusal(response);
    if (error === 'credential' || status === 429 || status === 503 || refused) {
      try { await fence.recordCanResend(); }
      catch { return mutationRetry(name, 'AVAILABILITY'); }
    }
    if (error === 'credential') return mutationBranch(name, 'defect', emptySubscriber, 'AUTHENTICATION');
    if (status === 429) return mutationRetry(name, 'RATE_LIMIT', retryAfterMs);
    if (error || status === 408 || status >= 500) return mutationRetry(name, 'AVAILABILITY', retryAfterMs);
    if (status !== 200 && status !== 201) {
      if (refused) return mutationBranch(name, 'providerRejected', emptySubscriber, 'PROVIDER_REJECTION');
      if (priorSends + 1 >= maxSends) return subscriptionUncertain();
      return mutationRetry(name, 'AVAILABILITY', retryAfterMs);
    }
    try {
      const subscriber = decodeSubscriber(response.body);
      if (subscriber.email !== input.email) throw new TypeError('unexpected subscriber');
      return newMutationBranch('subscribed', subscriber);
    } catch { return mutationRetry(name, 'PROTOCOL'); }
  }
}

/** Remove one subscriber from an email series. */
export class RemoveSubscriberFromCampaignOperation extends DripMutation implements Mutation<SubscriberCampaignIdentityInput, SubscriberMetadata> {
  protected readonly contract = contract.RemoveSubscriberFromCampaignDefinition;
  /** Remove the campaign membership and return subscriber metadata. */
  async invoke(call: Call, input: SubscriberCampaignIdentityInput): Promise<MutationAttempt<SubscriberMetadata>> {
    const name = 'removeSubscriberFromCampaign';
    if (!validSubscriberIdentity(input) || !isValidID(input.campaignId)) {
      return mutationBranch(name, 'defect', emptySubscriber, 'VALIDATION');
    }
    const path = withQuery(subscriberPath(input.accountId, input.subscriberIdOrEmail) + '/remove', { campaign_id: input.campaignId });
    return write(this.client, call, name, 'POST', path, undefined, emptySubscriber, 'removed', decodeSubscriber);
  }
}

/** Ensure a subscriber is unsubscribed from all Drip mailings. */
export class UnsubscribeSubscriberFromAllOperation extends DripMutation implements Mutation<SubscriberIdentityInput, SubscriberMetadata> {
  protected readonly contract = contract.UnsubscribeSubscriberFromAllDefinition;
  /** Send the unsubscribe request and return subscriber metadata. */
  async invoke(call: Call, input: SubscriberIdentityInput): Promise<MutationAttempt<SubscriberMetadata>> {
    const name = 'unsubscribeSubscriberFromAll';
    if (!validSubscriberIdentity(input)) return mutationBranch(name, 'defect', emptySubscriber, 'VALIDATION');
    const path = subscriberPath(input.accountId, input.subscriberIdOrEmail) + '/unsubscribe_all';
    return write(this.client, call, name, 'POST', path, undefined, emptySubscriber, 'unsubscribed', decodeSubscriber);
  }
}

/** Read one page of an account's subscribers. */
export class ListSubscribersOperation extends DripQuery implements Query<ListSubscribersInput, SubscribersPage> {
  protected readonly contract = contract.ListSubscribersDefinition;
  /** Read a page with an optional status filter. */
  async invoke(call: Call, input: ListSubscribersInput): Promise<QueryAttempt<SubscribersPage>> {
    const name = 'listSubscribers';
    const empty: SubscribersPage = { ...emptyPagination, subscribers: [] };
    const status = input.status ?? '';
    const page = readNonnegative(input.page ?? 0);
    const perPage = readNonnegative(input.perPage ?? 0);
    if (!isValidID(input.accountId) || page === undefined || perPage === undefined || perPage > 1000n || status && !subscriberStatuses.has(status)) {
      return queryDefect(name, empty);
    }
    const path = withQuery(`/${input.accountId}/subscribers`, { page: String(page || 1n), per_page: String(perPage || 100n), status });
    return query(this.client, call, name, path, empty, 'listed', subscribersPage);
  }
}

/** Create or update one subscriber by email. */
export class UpsertSubscriberOperation extends DripMutation implements Mutation<UpsertSubscriberInput, SubscriberMetadata> {
  protected readonly contract = contract.UpsertSubscriberDefinition;
  /** Send the subscriber email and any supplied name fields. */
  async invoke(call: Call, input: UpsertSubscriberInput): Promise<MutationAttempt<SubscriberMetadata>> {
    const name = 'upsertSubscriber';
    const { firstName = '', lastName = '' } = input;
    if (!isValidID(input.accountId) || !validEmail(input.email) || !validTextSize(firstName) || !validTextSize(lastName)) {
      return mutationBranch(name, 'defect', emptySubscriber, 'VALIDATION');
    }
    const person = { email: input.email, ...(firstName ? { first_name: firstName } : {}), ...(lastName ? { last_name: lastName } : {}) };
    return write(this.client, call, name, 'POST', `/${input.accountId}/subscribers`, { subscribers: [person] },
      emptySubscriber, 'upserted', decodeSubscriber);
  }
}

/** Permanently delete one subscriber. */
export class DeleteSubscriberOperation extends DripMutation implements Mutation<DeleteSubscriberInput, DeletedSubscriber> {
  protected readonly contract = contract.DeleteSubscriberDefinition;
  /** Delete the subscriber or confirm it was already absent. */
  async invoke(call: Call, input: DeleteSubscriberInput): Promise<MutationAttempt<DeletedSubscriber>> {
    const name = 'deleteSubscriber';
    const empty = { deleted: false };
    if (!validSubscriberIdentity(input)) return mutationBranch(name, 'defect', empty, 'VALIDATION');
    return write(this.client, call, name, 'DELETE', subscriberPath(input.accountId, input.subscriberIdOrEmail),
      undefined, empty, 'deleted', body => {
        if (body.length) throw new TypeError('expected empty delete response');
        return { deleted: true };
      });
  }
}

async function query<Output>(client: DripClient, call: Call, name: string, path: string, empty: Output,
  branch: string, decode: (value: JSONRecord) => Output, hasNotFound = false): Promise<QueryAttempt<Output>> {
  const result = await client.exchange(call, name, path, hasNotFound);
  if (result.retry) return newQueryRetry(result.failure!, result.retryAfterMs);
  if (result.failure) return newQueryBranch(result.branch!, empty, {}, result.failure);
  try { return newQueryBranch(branch, decode(document(result.body!))); }
  catch { return newQueryBranch('invalidResponse', empty, {}, failure(name, 'PROTOCOL')); }
}

async function write<Output>(client: DripClient, call: Call, name: string, method: string, path: string,
  data: JSONRecord | undefined, empty: Output, branch: string, decode: (body: Uint8Array) => Output): Promise<MutationAttempt<Output>> {
  const response = await client.send(call, method, path, data);
  const { status, error, retryAfterMs } = response;
  if (error === 'credential') return mutationBranch(name, 'defect', empty, 'AUTHENTICATION');
  if (error === 'request') return mutationRetry(name, 'TRANSPORT');
  if (status === 429) return mutationRetry(name, 'RATE_LIMIT', retryAfterMs);
  if (status === 408 || status >= 500) return mutationRetry(name, 'AVAILABILITY', retryAfterMs);
  if (method === 'DELETE' && status === 404) return newMutationBranch(branch, decode(new Uint8Array()));
  if (![200, 201, 204].includes(status)) {
    if (!error && definiteRefusal(response)) return mutationBranch(name, 'providerRejected', empty, 'PROVIDER_REJECTION');
    return mutationRetry(name, 'AVAILABILITY', retryAfterMs);
  }
  if (error === 'tooLarge') return mutationRetry(name, 'RESPONSE_TOO_LARGE', retryAfterMs);
  if (error) return mutationRetry(name, 'TRANSPORT');
  try { return newMutationBranch(branch, decode(response.body)); }
  catch { return mutationRetry(name, 'PROTOCOL', retryAfterMs); }
}

async function changeCampaign(client: DripClient, call: Call, input: CampaignIdentityInput,
  action: 'activate' | 'pause', target: string): Promise<MutationAttempt<CampaignState>> {
  const name = action + 'Campaign';
  const empty = { id: '', status: '' };
  if (!validCampaignIdentity(input)) return mutationBranch(name, 'defect', empty, 'VALIDATION');
  const path = campaignPath(input);
  const response = await client.send(call, 'POST', `${path}/${action}`);
  const { status, retryAfterMs, error } = response;
  if (error === 'credential') return mutationBranch(name, 'defect', empty, 'AUTHENTICATION');
  if (status === 429) return mutationRetry(name, 'RATE_LIMIT', retryAfterMs);
  if (status === 408 || status >= 500) return mutationRetry(name, 'AVAILABILITY', retryAfterMs);
  if (error) return mutationRetry(name, 'TRANSPORT');
  if (status === 204) return newMutationBranch(target, { id: input.campaignId, status: target });
  if (status === 422) {
    const readBack = await client.send(call, 'GET', path);
    if (readUnavailable(readBack)) return mutationRetry(name, 'AVAILABILITY', readBack.retryAfterMs);
    if (readBack.status === 200) {
      try {
        const value = campaign(single(document(readBack.body), 'campaigns'));
        if (value.id === input.campaignId && value.status === target) return newMutationBranch(target, { id: value.id, status: target });
      } catch { /* The malformed read-back cannot confirm the requested state. */ }
    }
  }
  if (definiteRefusal(response)) return mutationBranch(name, 'providerRejected', empty, 'PROVIDER_REJECTION');
  return mutationRetry(name, 'AVAILABILITY', retryAfterMs);
}

async function checkSubscription(client: DripClient, call: Call,
  input: SubscribeToCampaignInput): Promise<MutationAttempt<SubscriberMetadata> | undefined> {
  const name = 'subscribeToCampaign';
  const lookup = await client.send(call, 'GET', subscriberPath(input.accountId, input.email));
  if (readUnavailable(lookup)) return mutationRetry(name, 'AVAILABILITY', lookup.retryAfterMs);
  if (lookup.status === 404) return undefined;
  if (lookup.status !== 200) return mutationRetry(name, 'PROTOCOL');
  let profile: SubscriberMetadata;
  try { profile = decodeSubscriber(lookup.body); }
  catch { return mutationRetry(name, 'PROTOCOL'); }
  if (profile.email !== input.email) return mutationRetry(name, 'PROTOCOL');
  const response = await client.send(call, 'GET', subscriberPath(input.accountId, profile.id) + '/campaign_subscriptions');
  if (readUnavailable(response)) return mutationRetry(name, 'AVAILABILITY', response.retryAfterMs);
  if (response.status !== 200) return mutationRetry(name, 'PROTOCOL');
  try {
    const page = subscriptionsPage(document(response.body));
    if (integerValue(page.totalPages) > 1n) return mutationRetry(name, 'PROTOCOL');
  } catch { return mutationRetry(name, 'PROTOCOL'); }
  // A membership can come from another request or application.
  return undefined;
}

function readUnavailable(response: Exchange): boolean {
  return !!response.error || response.status === 429 || response.status >= 500;
}

function definiteRefusal(response: Exchange): boolean {
  if (![400, 401, 403, 404, 411, 413, 414, 415, 422].includes(response.status)) return false;
  try {
    const { subscribers, errors } = document(response.body);
    return (subscribers == null || Array.isArray(subscribers) && subscribers.length === 0) && Array.isArray(errors)
      && errors.every(value => value === null || typeof value === 'string')
      && errors.some(value => typeof value === 'string' && !!value.trim());
  } catch { return false; }
}

function subscribersPage(value: JSONRecord): SubscribersPage {
  return { subscribers: records(value, 'subscribers').map(subscriber), ...pagination(value) };
}

function subscriptionsPage(value: JSONRecord): CampaignSubscriptionsPage {
  return { subscriptions: records(value, 'campaign_subscriptions').map(subscription), ...pagination(value) };
}

function subscription(value: JSONRecord): CampaignSubscription {
  const campaignId = text(value, 'campaign_id');
  if (!isValidID(campaignId)) throw new TypeError('invalid campaign identity');
  return { id: requiredText(value, 'id'), campaignId, status: requiredText(value, 'status') };
}

function pagination(value: JSONRecord): { page: SignedInteger; totalPages: SignedInteger; totalCount: SignedInteger } {
  const meta = record(value.meta);
  const page = decodeSignedInteger(meta.page ?? 0);
  const totalPages = decodeSignedInteger(meta.total_pages ?? 0);
  const totalCount = decodeSignedInteger(meta.total_count ?? 0);
  if (integerValue(page) < 1n || integerValue(totalPages) < 0n || integerValue(totalCount) < 0n) {
    throw new TypeError('invalid pagination');
  }
  return { page, totalPages, totalCount };
}

function readNonnegative(value: SignedInteger): bigint | undefined {
  try {
    const integer = integerValue(decodeSignedInteger(value));
    return integer >= 0n ? integer : undefined;
  } catch { return undefined; }
}

function integerValue(value: SignedInteger): bigint { return BigInt(integerText(value)); }
function integerText(value: SignedInteger): string { return typeof value === 'number' ? String(value) : value.rawJSON; }

function campaign(value: JSONRecord): CampaignMetadata {
  const id = text(value, 'id');
  const status = requiredText(value, 'status');
  if (!isValidID(id) || !campaignStatuses.has(status)) throw new TypeError('invalid campaign identity');
  return { id, name: requiredText(value, 'name'), status };
}

/** Decode one bounded Drip subscriber response. */
export function decodeSubscriber(body: Uint8Array): SubscriberMetadata {
  return subscriber(single(document(body), 'subscribers'));
}

function subscriber(value: JSONRecord): SubscriberMetadata {
  return { id: requiredText(value, 'id'), email: requiredText(value, 'email'),
    firstName: text(value, 'first_name'), lastName: text(value, 'last_name'), status: requiredText(value, 'status') };
}

function single(value: JSONRecord, field: string): JSONRecord {
  const items = records(value, field);
  if (items.length !== 1) throw new TypeError('expected one record');
  return items[0]!;
}

function records(value: JSONRecord, field: string): JSONRecord[] {
  const entries = value[field];
  if (!Array.isArray(entries)) throw new TypeError('expected an array');
  return entries.map(record);
}

function document(body: Uint8Array): JSONRecord {
  return record(parseJSONNumberTokens(Buffer.from(body).toString('utf8')));
}

function record(value: unknown): JSONRecord {
  if (typeof value !== 'object' || value === null || Array.isArray(value) || Object.getPrototypeOf(value) === null) {
    throw new TypeError('expected an object');
  }
  return value as JSONRecord;
}

function text(value: JSONRecord, field: string): string {
  const item = value[field] ?? '';
  if (typeof item !== 'string') throw new TypeError('expected text');
  return item;
}

function requiredText(value: JSONRecord, field: string): string {
  const item = text(value, field);
  if (!item) throw new TypeError('missing required text');
  return item;
}

function withQuery(path: string, fields: Record<string, string>): string {
  const queryString = encodeQueryValues(Object.fromEntries(Object.entries(fields)
    .filter(([, value]) => value)
    .map(([key, value]) => [key, [value]])));
  return queryString ? `${path}?${queryString}` : path;
}

function campaignPath(input: CampaignIdentityInput): string {
  return `/${input.accountId}/campaigns/${input.campaignId}`;
}

/** Escape one subscriber ID or email as a Go-compatible path segment. */
export function subscriberPath(account: string, subscriberID: string): string {
  const segment = encodeURIComponent(subscriberID)
    .replace(/[!'()*]/g, character => '%' + character.charCodeAt(0).toString(16).toUpperCase())
    .replace(/%(24|26|2B|3A|3D|40)/g, (_, hex: string) => String.fromCharCode(Number.parseInt(hex, 16)));
  return `/${account}/subscribers/${segment}`;
}

function validCampaignIdentity(input: CampaignIdentityInput): boolean {
  return isValidID(input.accountId) && isValidID(input.campaignId);
}

function validSubscriberIdentity(input: SubscriberIdentityInput): boolean {
  return isValidID(input.accountId) && isValidSubscriber(input.subscriberIdOrEmail);
}

/** Check the decimal format and range of a Drip numeric ID. */
export function isValidID(value: unknown): value is string {
  if (typeof value !== 'string' || !/^0*[0-9]{1,20}$/.test(value)) return false;
  const id = BigInt(value);
  return id > 0n && id < 1n << 64n;
}

function validTextSize(value: string): boolean {
  if (Buffer.byteLength(value) > 512) return false;
  try { encodeURIComponent(value); return true; }
  catch { return false; }
}

/** Check the wire size and format of a Drip subscriber identifier. */
export function isValidSubscriber(value: unknown): value is string {
  return typeof value === 'string' && value !== '' && value.trim() === value && validTextSize(value);
}

function validEmail(value: string): boolean { return isValidSubscriber(value) && value.includes('@'); }

function failure(operation: string, kind: Failure['kind']): Failure {
  return { provider: 'drip', operation, kind, message: `Drip ${operation} failed with ${kind}` };
}
function queryDefect<Output>(name: string, empty: Output): QueryAttempt<Output> {
  return newQueryBranch('defect', empty, {}, failure(name, 'VALIDATION'));
}
function mutationBranch<Output>(name: string, branch: string, empty: Output, kind: Failure['kind']): MutationAttempt<Output> {
  return newMutationBranch(branch, empty, {}, failure(name, kind));
}
function mutationRetry<Output>(name: string, kind: Failure['kind'], delay = 0): MutationAttempt<Output> {
  return newMutationRetry(failure(name, kind), delay);
}
function subscriptionUncertain(): MutationAttempt<SubscriberMetadata> {
  return newMutationUncertain(emptySubscriber, failure('subscribeToCampaign', 'AVAILABILITY'));
}
