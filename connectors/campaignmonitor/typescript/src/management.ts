// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, newQueryBranch, newQueryRetry,
  type Call, type Failure, type Mutation, type MutationAttempt, type MutationDefinition,
  type Query, type QueryAttempt, type QueryDefinition,
} from '@superdurable/connectors-sdk';
import { CheckpointError, DispatchNotAllowedError, InsufficientTimeError, newFence } from '@superdurable/connectors-sdk/singledispatch';
import emailAddresses from 'email-addresses';
import type { CampaignMonitorClient, CampaignMonitorExchange } from './client.js';
import * as definitions from './generated/definitions.js';
import { decodeSignedInteger, parseJSONNumberTokens } from './generated/models.js';
import type * as models from './generated/models.js';

type RecordValue = Record<string, unknown>;
type Page = readonly [models.SignedInteger, number];
type Write = { method: string; path: string; branch: string; payload?: RecordValue; statuses?: number[]; hasNotFound?: boolean };
const failures = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);
const unsubscribeSettings = ['AllClientLists', 'OnlyThisList'];
const subscriberStates = ['active', 'unconfirmed', 'unsubscribed', 'bounced', 'deleted'];
const campaignPaths = new Map([['draft', 'drafts.json'], ['scheduled', 'scheduled.json'], ['sent', 'campaigns.json']]);
const emptyCampaign: models.CampaignIdentity = { id: '', name: '' };
const emptyCampaigns: models.CampaignsPage = { campaigns: [], pageNumber: 0, pageSize: 0, totalRecords: 0, numberOfPages: 0 };
const emptySummary: models.CampaignSummary = { name: '', recipients: 0, totalOpened: 0, clicks: 0, unsubscribed: 0 };
const emptySegment: models.SegmentIdentity = { id: '', listId: '', title: '' };
const emptySegmentProfile: models.SegmentProfile = { ...emptySegment, activeSubscribers: 0, ruleGroups: [] };
const emptyList: models.ListIdentity = { id: '', title: '' };
const emptyListProfile: models.ListProfile = { ...emptyList, unsubscribeSetting: '', confirmedOptIn: false };
const emptySubscriber: models.SubscriberIdentity = { email: '' };
const emptySubscriberProfile: models.SubscriberProfile = { email: '', name: '', state: '' };
const emptySubscribers: models.SubscribersPage = { subscribers: [], pageNumber: 0, pageSize: 0, totalRecords: 0, numberOfPages: 0 };

abstract class CampaignMonitorQuery {
  protected abstract readonly contract: QueryDefinition;
  /** Bind an authenticated Campaign Monitor client. */
  constructor(protected readonly client: CampaignMonitorClient) {}
  /** Return the generated operation contract. */
  definition(): QueryDefinition { return this.contract; }
}

abstract class CampaignMonitorMutation {
  protected abstract readonly contract: MutationDefinition;
  /** Bind an authenticated Campaign Monitor client. */
  constructor(protected readonly client: CampaignMonitorClient) {}
  /** Return the generated operation contract. */
  definition(): MutationDefinition { return this.contract; }
  /** Return the same Call ID for each attempt of the logical write. */
  idempotencyKey(callID: string): string { return callID; }
}

/** List draft, scheduled, or sent campaigns for one client. */
export class ListCampaignsOperation extends CampaignMonitorQuery implements Query<models.ListCampaignsInput, models.CampaignsPage> {
  protected readonly contract = definitions.ListCampaignsDefinition;
  /** Run the operation through the authenticated client. */
  invoke(call: Call, input: models.ListCampaignsInput): Promise<QueryAttempt<models.CampaignsPage>> {
    const page = pageNumbers(input.pageNumber, input.pageSize), status = input.status || 'draft';
    const endpoint = campaignPaths.get(status);
    if (!validID(input.clientId) || !page || !endpoint) return read(this.client, call, undefined, emptyCampaigns, 'listed', () => emptyCampaigns);
    const path = `/clients/${pathSegment(input.clientId)}/${endpoint}` + (status === 'sent' ? pageQuery(page) : '');
    return read(this.client, call, path, emptyCampaigns, 'listed', value => campaignPage(value, status, page));
  }
}

/** Read sent campaign result counts. */
export class GetCampaignSummaryOperation extends CampaignMonitorQuery implements Query<models.GetCampaignSummaryInput, models.CampaignSummary> {
  protected readonly contract = definitions.GetCampaignSummaryDefinition;
  /** Run the operation through the authenticated client. */
  invoke(call: Call, input: models.GetCampaignSummaryInput): Promise<QueryAttempt<models.CampaignSummary>> {
    const path = validID(input.campaignId) ? `/campaigns/${pathSegment(input.campaignId)}/summary.json` : undefined;
    return read(this.client, call, path, emptySummary, 'found', campaignSummary);
  }
}

/** Create a draft campaign with hosted HTML and selected recipients. */
export class CreateDraftCampaignOperation extends CampaignMonitorMutation implements Mutation<models.CreateDraftCampaignInput, models.CampaignIdentity> {
  protected readonly contract = definitions.CreateDraftCampaignDefinition;
  /** Run the operation through the authenticated client. */
  async invoke(call: Call, input: models.CreateDraftCampaignInput): Promise<MutationAttempt<models.CampaignIdentity>> {
    if (!validID(input.clientId) || !input.name.trim() || !input.subject.trim() || !input.fromName.trim() ||
        !validEmail(input.fromEmail) || !validEmail(input.replyTo) || !input.htmlUrl || !validURL(input.htmlUrl) ||
        (!(input.listIds?.length) && !(input.segmentIds?.length)) ||
        ![...input.listIds ?? [], ...input.segmentIds ?? []].every(validID)) return defect(call, emptyCampaign);
    const payload = { Name: input.name, Subject: input.subject, FromName: input.fromName, FromEmail: input.fromEmail,
      ReplyTo: input.replyTo, HtmlUrl: input.htmlUrl, ListIDs: input.listIds ?? null, SegmentIDs: input.segmentIds ?? null,
      ...(input.inlineCss == null ? {} : { InlineCss: input.inlineCss }) };
    return limitedWrite(this.client, call, this.contract,
      { method: 'POST', path: resource('campaigns', input.clientId), branch: 'created', payload, statuses: [201] },
      emptyCampaign, body => ({ id: identity(body), name: input.name }),
      () => lookupDraft(this.client, call, input.clientId, input.name));
  }
}

/** Send or schedule an existing draft campaign in the client's timezone. */
export class SendCampaignOperation extends CampaignMonitorMutation implements Mutation<models.SendCampaignInput, models.CampaignIdentity> {
  protected readonly contract = definitions.SendCampaignDefinition;
  /** Run the operation through the authenticated client. */
  async invoke(call: Call, input: models.SendCampaignInput): Promise<MutationAttempt<models.CampaignIdentity>> {
    const date = input.sendDate ?? '';
    if (!validID(input.clientId) || !validID(input.campaignId) || !validEmail(input.confirmationEmail) || (date && !validDate(date)))
      return defect(call, emptyCampaign);
    const path = `/campaigns/${pathSegment(input.campaignId)}/send.json`;
    const payload = { ConfirmationEmail: input.confirmationEmail, SendDate: date || 'Immediately' };
    return limitedWrite(this.client, call, this.contract, { method: 'POST', path, branch: 'sent', payload, statuses: [200] },
      emptyCampaign, body => emptyAcknowledgement(body, { ...emptyCampaign, id: input.campaignId }),
      () => lookupSent(this.client, call, input.clientId, input.campaignId, Boolean(date)));
  }
}

/** Send a draft campaign preview to selected addresses. */
export class SendCampaignPreviewOperation extends CampaignMonitorMutation implements Mutation<models.SendCampaignPreviewInput, models.CampaignIdentity> {
  protected readonly contract = definitions.SendCampaignPreviewDefinition;
  /** Run the operation through the authenticated client. */
  async invoke(call: Call, input: models.SendCampaignPreviewInput): Promise<MutationAttempt<models.CampaignIdentity>> {
    if (!validID(input.campaignId) || !input.recipients?.length || input.recipients.length > 5 || !input.recipients.every(validEmail))
      return defect(call, emptyCampaign);
    const path = `/campaigns/${pathSegment(input.campaignId)}/sendpreview.json`;
    return limitedWrite(this.client, call, this.contract,
      { method: 'POST', path, branch: 'sent', payload: { PreviewRecipients: input.recipients }, statuses: [200] },
      emptyCampaign, body => emptyAcknowledgement(body, { ...emptyCampaign, id: input.campaignId }));
  }
}

/** Move a scheduled campaign back to drafts. */
export class UnscheduleCampaignOperation extends CampaignMonitorMutation implements Mutation<models.UnscheduleCampaignInput, models.CampaignIdentity> {
  protected readonly contract = definitions.UnscheduleCampaignDefinition;
  /** Run the operation through the authenticated client. */
  async invoke(call: Call, input: models.UnscheduleCampaignInput): Promise<MutationAttempt<models.CampaignIdentity>> {
    if (!validID(input.campaignId)) return defect(call, emptyCampaign);
    return write(this.client, call, { method: 'POST', path: `/campaigns/${pathSegment(input.campaignId)}/unschedule.json`,
      branch: 'unscheduled' }, emptyCampaign, { ...emptyCampaign, id: input.campaignId });
  }
}

/** Delete a campaign by ID. */
export class DeleteCampaignOperation extends CampaignMonitorMutation implements Mutation<models.DeleteCampaignInput, models.CampaignIdentity> {
  protected readonly contract = definitions.DeleteCampaignDefinition;
  /** Run the operation through the authenticated client. */
  async invoke(call: Call, input: models.DeleteCampaignInput): Promise<MutationAttempt<models.CampaignIdentity>> {
    if (!validID(input.campaignId)) return defect(call, emptyCampaign);
    return write(this.client, call, { method: 'DELETE', path: resource('campaigns', input.campaignId), branch: 'deleted' },
      emptyCampaign, { ...emptyCampaign, id: input.campaignId });
  }
}

/** List segment IDs and names for one subscriber list. */
export class ListSegmentsOperation extends CampaignMonitorQuery implements Query<models.ListSegmentsInput, models.SegmentsList> {
  protected readonly contract = definitions.ListSegmentsDefinition;
  /** Run the operation through the authenticated client. */
  invoke(call: Call, input: models.ListSegmentsInput): Promise<QueryAttempt<models.SegmentsList>> {
    const path = validID(input.listId) ? `/lists/${pathSegment(input.listId)}/segments.json` : undefined;
    return read(this.client, call, path, { segments: [] }, 'listed', value => segments(value, input.listId));
  }
}

/** Read a segment's title, list, rules, and active count. */
export class GetSegmentOperation extends CampaignMonitorQuery implements Query<models.GetSegmentInput, models.SegmentProfile> {
  protected readonly contract = definitions.GetSegmentDefinition;
  /** Run the operation through the authenticated client. */
  invoke(call: Call, input: models.GetSegmentInput): Promise<QueryAttempt<models.SegmentProfile>> {
    const path = validID(input.segmentId) ? resource('segments', input.segmentId) : undefined;
    return read(this.client, call, path, emptySegmentProfile, 'found', value => segmentProfile(value, input.segmentId));
  }
}

/** Create a segment with optional rule groups. */
export class CreateSegmentOperation extends CampaignMonitorMutation implements Mutation<models.CreateSegmentInput, models.SegmentIdentity> {
  protected readonly contract = definitions.CreateSegmentDefinition;
  /** Run the operation through the authenticated client. */
  async invoke(call: Call, input: models.CreateSegmentInput): Promise<MutationAttempt<models.SegmentIdentity>> {
    if (!validID(input.listId) || !input.title.trim() || !validGroups(input.ruleGroups)) return defect(call, emptySegment);
    return limitedWrite(this.client, call, this.contract,
      { method: 'POST', path: resource('segments', input.listId), branch: 'created',
        payload: segmentPayload(input.title, input.ruleGroups), statuses: [201] }, emptySegment,
      body => ({ id: identity(body), listId: input.listId, title: input.title }));
  }
}

/** Replace a segment's title and optionally its complete rule groups. */
export class UpdateSegmentOperation extends CampaignMonitorMutation implements Mutation<models.UpdateSegmentInput, models.SegmentIdentity> {
  protected readonly contract = definitions.UpdateSegmentDefinition;
  /** Run the operation through the authenticated client. */
  async invoke(call: Call, input: models.UpdateSegmentInput): Promise<MutationAttempt<models.SegmentIdentity>> {
    if (!validID(input.segmentId) || !input.title.trim() || !validGroups(input.ruleGroups)) return defect(call, emptySegment);
    return write(this.client, call, { method: 'PUT', path: resource('segments', input.segmentId), branch: 'updated',
      payload: segmentPayload(input.title, input.ruleGroups), hasNotFound: true }, emptySegment, { ...emptySegment, id: input.segmentId, title: input.title });
  }
}

/** Delete one segment by ID. */
export class DeleteSegmentOperation extends CampaignMonitorMutation implements Mutation<models.DeleteSegmentInput, models.SegmentIdentity> {
  protected readonly contract = definitions.DeleteSegmentDefinition;
  /** Run the operation through the authenticated client. */
  async invoke(call: Call, input: models.DeleteSegmentInput): Promise<MutationAttempt<models.SegmentIdentity>> {
    if (!validID(input.segmentId)) return defect(call, emptySegment);
    return write(this.client, call, { method: 'DELETE', path: resource('segments', input.segmentId), branch: 'deleted' },
      emptySegment, { ...emptySegment, id: input.segmentId });
  }
}

/** Read one subscriber list's settings. */
export class GetListOperation extends CampaignMonitorQuery implements Query<models.GetListInput, models.ListProfile> {
  protected readonly contract = definitions.GetListDefinition;
  /** Run the operation through the authenticated client. */
  invoke(call: Call, input: models.GetListInput): Promise<QueryAttempt<models.ListProfile>> {
    const path = validID(input.listId) ? resource('lists', input.listId) : undefined;
    return read(this.client, call, path, emptyListProfile, 'found', value => listProfile(value, input.listId));
  }
}

/** Create a subscriber list for one client. */
export class CreateListOperation extends CampaignMonitorMutation implements Mutation<models.CreateListInput, models.ListIdentity> {
  protected readonly contract = definitions.CreateListDefinition;
  /** Run the operation through the authenticated client. */
  async invoke(call: Call, input: models.CreateListInput): Promise<MutationAttempt<models.ListIdentity>> {
    const payload = listSettings(input);
    if (!validID(input.clientId) || !payload) return defect(call, emptyList);
    return limitedWrite(this.client, call, this.contract,
      { method: 'POST', path: resource('lists', input.clientId), branch: 'created', payload, statuses: [201] },
      emptyList, body => ({ id: identity(body), title: input.title }));
  }
}

/** Replace one list's basic settings without suppression-list scrubbing. */
export class UpdateListOperation extends CampaignMonitorMutation implements Mutation<models.UpdateListInput, models.ListIdentity> {
  protected readonly contract = definitions.UpdateListDefinition;
  /** Run the operation through the authenticated client. */
  async invoke(call: Call, input: models.UpdateListInput): Promise<MutationAttempt<models.ListIdentity>> {
    const settings = listSettings(input);
    if (!validID(input.listId) || !settings) return defect(call, emptyList);
    const payload = { ...settings, AddUnsubscribesToSuppList: false, ScrubActiveWithSuppList: false };
    return write(this.client, call, { method: 'PUT', path: resource('lists', input.listId), branch: 'updated',
      payload, hasNotFound: true }, emptyList, { id: input.listId, title: input.title });
  }
}

/** Delete one subscriber list by ID. */
export class DeleteListOperation extends CampaignMonitorMutation implements Mutation<models.DeleteListInput, models.ListIdentity> {
  protected readonly contract = definitions.DeleteListDefinition;
  /** Run the operation through the authenticated client. */
  async invoke(call: Call, input: models.DeleteListInput): Promise<MutationAttempt<models.ListIdentity>> {
    if (!validID(input.listId)) return defect(call, emptyList);
    return write(this.client, call, { method: 'DELETE', path: resource('lists', input.listId), branch: 'deleted' },
      emptyList, { ...emptyList, id: input.listId });
  }
}

/** List one page of subscribers in a selected list state. */
export class ListSubscribersOperation extends CampaignMonitorQuery implements Query<models.ListSubscribersInput, models.SubscribersPage> {
  protected readonly contract = definitions.ListSubscribersDefinition;
  /** Run the operation through the authenticated client. */
  invoke(call: Call, input: models.ListSubscribersInput): Promise<QueryAttempt<models.SubscribersPage>> {
    const page = pageNumbers(input.pageNumber, input.pageSize), state = input.state || 'active';
    if (!validID(input.listId) || !page || !subscriberStates.includes(state))
      return read(this.client, call, undefined, emptySubscribers, 'listed', () => emptySubscribers);
    return read(this.client, call, `/lists/${pathSegment(input.listId)}/${state}.json` + pageQuery(page),
      emptySubscribers, 'listed', value => subscribers(value, page));
  }
}

/** List subscriber list IDs and names for one client. */
export class ListSubscriberListsOperation extends CampaignMonitorQuery implements Query<models.ListSubscriberListsInput, models.SubscriberLists> {
  protected readonly contract = definitions.ListSubscriberListsDefinition;
  /** Run the operation through the authenticated client. */
  invoke(call: Call, input: models.ListSubscriberListsInput): Promise<QueryAttempt<models.SubscriberLists>> {
    const path = validID(input.clientId) ? `/clients/${pathSegment(input.clientId)}/lists.json` : undefined;
    return read(this.client, call, path, { lists: [] }, 'listed', subscriberLists);
  }
}

/** Read one subscriber's email, name, and state. */
export class GetSubscriberOperation extends CampaignMonitorQuery implements Query<models.GetSubscriberInput, models.SubscriberProfile> {
  protected readonly contract = definitions.GetSubscriberDefinition;
  /** Run the operation through the authenticated client. */
  invoke(call: Call, input: models.GetSubscriberInput): Promise<QueryAttempt<models.SubscriberProfile>> {
    const path = validID(input.listId) && validEmail(input.email) ? subscriberPath(input.listId, input.email) : undefined;
    return read(this.client, call, path, emptySubscriberProfile, 'found', subscriberProfile);
  }
}

/** Add a subscriber or replace the existing subscriber's name. */
export class UpsertSubscriberOperation extends CampaignMonitorMutation implements Mutation<models.UpsertSubscriberInput, models.SubscriberIdentity> {
  protected readonly contract = definitions.UpsertSubscriberDefinition;
  /** Run the operation through the authenticated client. */
  invoke(call: Call, input: models.UpsertSubscriberInput): Promise<MutationAttempt<models.SubscriberIdentity>> {
    return changeSubscriber(this.client, call, input.listId, input.email, input.name, false);
  }
}

/** Replace one existing subscriber's name without resubscribing. */
export class UpdateSubscriberOperation extends CampaignMonitorMutation implements Mutation<models.UpdateSubscriberInput, models.SubscriberIdentity> {
  protected readonly contract = definitions.UpdateSubscriberDefinition;
  /** Run the operation through the authenticated client. */
  invoke(call: Call, input: models.UpdateSubscriberInput): Promise<MutationAttempt<models.SubscriberIdentity>> {
    return changeSubscriber(this.client, call, input.listId, input.email, input.name, true);
  }
}

/** Mark one active subscriber deleted in a list. */
export class DeleteSubscriberOperation extends CampaignMonitorMutation implements Mutation<models.DeleteSubscriberInput, models.SubscriberIdentity> {
  protected readonly contract = definitions.DeleteSubscriberDefinition;
  /** Run the operation through the authenticated client. */
  async invoke(call: Call, input: models.DeleteSubscriberInput): Promise<MutationAttempt<models.SubscriberIdentity>> {
    if (!validID(input.listId) || !validEmail(input.email)) return defect(call, emptySubscriber);
    return write(this.client, call, { method: 'DELETE', path: subscriberPath(input.listId, input.email), branch: 'deleted' },
      emptySubscriber, { email: input.email });
  }
}

/** Unsubscribe one active subscriber and apply the list's suppression policy. */
export class UnsubscribeSubscriberOperation extends CampaignMonitorMutation implements Mutation<models.UnsubscribeSubscriberInput, models.SubscriberIdentity> {
  protected readonly contract = definitions.UnsubscribeSubscriberDefinition;
  /** Run the operation through the authenticated client. */
  async invoke(call: Call, input: models.UnsubscribeSubscriberInput): Promise<MutationAttempt<models.SubscriberIdentity>> {
    if (!validID(input.listId) || !validEmail(input.email)) return defect(call, emptySubscriber);
    const path = `/subscribers/${pathSegment(input.listId)}/unsubscribe.json`;
    return write(this.client, call, { method: 'POST', path, branch: 'unsubscribed',
      payload: { EmailAddress: input.email }, statuses: [200] }, emptySubscriber, { email: input.email }, undefined,
      () => confirmUnsubscribe(this.client, call, subscriberPath(input.listId, input.email), input.email));
  }
}

function failure(call: Call, kind: Failure['kind'], message: string): Failure {
  return { kind, provider: 'campaignmonitor', operation: call.operation.operationId, message };
}

function terminal<T>(call: Call, empty: T, branch: string, kind: Failure['kind'], message: string): MutationAttempt<T> {
  return newMutationBranch(branch, empty, {}, failure(call, kind, message));
}

function defect<T>(call: Call, empty: T): MutationAttempt<T> {
  return terminal(call, empty, 'defect', 'VALIDATION', 'Campaign Monitor input is invalid');
}

function retry<T>(call: Call, kind: Failure['kind'], delay = 0): MutationAttempt<T> {
  return newMutationRetry(failure(call, kind, 'Campaign Monitor request may be retried'), delay);
}

function retryKind(status: number): Failure['kind'] {
  return status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY';
}

function responseFailure(result: CampaignMonitorExchange): Failure['kind'] | undefined {
  if (result.error === 'tooLarge') return 'RESPONSE_TOO_LARGE';
  return result.error ? 'TRANSPORT' : undefined;
}

async function read<T>(client: CampaignMonitorClient, call: Call, path: string | undefined, empty: T, branch: string,
  parse: (value: unknown) => T): Promise<QueryAttempt<T>> {
  const terminal = (id: string, kind: Failure['kind'], message: string) =>
    newQueryBranch(id, empty, {}, failure(call, kind, message));
  if (path === undefined) return terminal('defect', 'VALIDATION', 'Campaign Monitor input is invalid');
  const result = await client.request(call, 'GET', path);
  if (result.error === 'credential') return terminal('defect', 'AUTHENTICATION', 'Campaign Monitor credentials are invalid');
  if (result.error === 'request') return newQueryRetry(failure(call, 'TRANSPORT', 'Campaign Monitor request failed'));
  if (result.status === 408 || result.status === 429 || result.status >= 500)
    return newQueryRetry(failure(call, retryKind(result.status), 'Campaign Monitor asked to retry'), result.retryAfterMs);
  if (result.status === 404 && branch === 'found')
    return terminal('notFound', 'NOT_FOUND', 'Campaign Monitor did not find the resource');
  if (result.status !== 200) return terminal('providerRejected', 'PROVIDER_REJECTION', 'Campaign Monitor rejected the read');
  if (result.error === 'tooLarge') return terminal('invalidResponse', 'RESPONSE_TOO_LARGE', 'Campaign Monitor response exceeded the limit');
  if (result.error) return newQueryRetry(failure(call, 'TRANSPORT', 'Campaign Monitor response was interrupted'));
  try { return newQueryBranch(branch, parse(providerJSON(result.body))); }
  catch { return terminal('invalidResponse', 'PROTOCOL', 'Campaign Monitor returned invalid JSON'); }
}

async function write<T>(client: CampaignMonitorClient, call: Call, spec: Write, empty: T, value: T,
  parse: (body: Uint8Array) => boolean = body => body.length === 0,
  confirm?: () => Promise<MutationAttempt<T>>): Promise<MutationAttempt<T>> {
  const result = await client.request(call, spec.method, spec.path, spec.payload);
  const repeated = call.context.attempt > 1;
  if (result.error === 'credential') {
    if (repeated) return retry(call, 'TRANSPORT');
    return terminal(call, empty, 'defect', 'AUTHENTICATION', 'Campaign Monitor credentials are invalid');
  }
  if (result.error === 'request') return retry(call, 'TRANSPORT');
  if (result.status === 408 || result.status === 429 || result.status >= 500)
    return retry(call, retryKind(result.status), result.retryAfterMs);
  if (confirm && result.status === 400 && notInList(result)) return confirm();
  if (!(spec.statuses ?? [200, 204]).includes(result.status)) {
    if (repeated || !definiteRefusal(result)) return retry(call, 'TRANSPORT');
    if (result.status === 404 && spec.hasNotFound)
      return terminal(call, empty, 'notFound', 'NOT_FOUND', 'Campaign Monitor did not find the resource');
    return terminal(call, empty, 'providerRejected', 'PROVIDER_REJECTION', 'Campaign Monitor rejected the write');
  }
  const error = responseFailure(result);
  if (error) return retry(call, error);
  if (!parse(result.body)) return retry(call, 'PROTOCOL');
  return newMutationBranch(spec.branch, value);
}

async function limitedWrite<T>(client: CampaignMonitorClient, call: Call, contract: MutationDefinition, spec: Write,
  empty: T, parse: (body: Uint8Array) => T, readBack?: () => Promise<T | undefined>): Promise<MutationAttempt<T>> {
  const uncertain = (kind: Failure['kind']) => newMutationUncertain(empty, failure(call, kind, 'Campaign Monitor write could not be confirmed'));
  const maxSends = call.maxSendsOverride ?? definitionMaxSends(contract);
  let fence: ReturnType<typeof newFence>;
  try { fence = newFence(call, contract.stepDefaults.executeMethodTimeoutMs!, { maxSends }); }
  catch { return terminal(call, empty, 'defect', 'LOCAL_DEFECT', 'Campaign Monitor dispatch fence is invalid'); }
  const decision = await fence.decide();
  if (decision.kind === 'failClosed') return retry(call, 'TRANSPORT');
  if (readBack && decision.kind !== 'sendAllowed') {
    const confirmed = await readBack();
    if (confirmed !== undefined) return newMutationBranch(spec.branch, confirmed);
  }
  if (decision.kind === 'readBackRequired') return uncertain('TRANSPORT');
  const priorSends = decision.priorSendUpperBound ?? 0;
  const atCap = priorSends + 1 >= maxSends;
  let result: CampaignMonitorExchange;
  try { result = await fence.dispatch(signal => client.request(call, spec.method, spec.path, spec.payload, signal)); }
  catch (error) {
    if (error instanceof CheckpointError || error instanceof DispatchNotAllowedError || error instanceof InsufficientTimeError)
      return retry(call, 'AVAILABILITY');
    return atCap ? uncertain('TRANSPORT') : retry(call, 'TRANSPORT');
  }
  if (result.status === 429 || result.status === 503) {
    try { await fence.recordCanResend(); }
    catch { return retry(call, 'AVAILABILITY'); }
    return retry(call, retryKind(result.status), result.retryAfterMs);
  }
  if (result.error || result.status === 408 || result.status >= 500)
    return atCap ? uncertain('TRANSPORT') : retry(call, 'TRANSPORT');
  if (!(spec.statuses ?? [200, 204]).includes(result.status)) {
    if (priorSends || !definiteRefusal(result)) return retry(call, 'TRANSPORT');
    try { await fence.recordCanResend(); }
    catch { return retry(call, 'TRANSPORT'); }
    return terminal(call, empty, 'providerRejected', 'PROVIDER_REJECTION', 'Campaign Monitor rejected the write');
  }
  try { return newMutationBranch(spec.branch, parse(result.body)); }
  catch { return atCap ? uncertain('PROTOCOL') : retry(call, 'PROTOCOL'); }
}

function definiteRefusal(result: CampaignMonitorExchange): boolean {
  if (result.error || !failures.has(result.status)) return false;
  const absent = (value: unknown) => value == null || (typeof value === 'object' && Object.keys(value).length === 0);
  try {
    const body = object(JSON.parse(Buffer.from(result.body).toString('utf8')) as unknown);
    return body.success !== true && ['data', 'result', 'results'].every(name => absent(body[name])) &&
      ['code', 'message', 'error', 'errors', 'errorInfo', 'Code', 'Message'].some(name => body[name] !== '' && !absent(body[name]));
  } catch { return false; }
}

function providerJSON(body: Uint8Array): unknown {
  return parseJSONNumberTokens(Buffer.from(body).toString('utf8'));
}

function object(value: unknown): RecordValue {
  const nativeJSON = JSON as typeof JSON & { isRawJSON(value: unknown): boolean };
  if (typeof value !== 'object' || value === null || Array.isArray(value) || nativeJSON.isRawJSON(value))
    throw new TypeError('Campaign Monitor object is missing');
  return value as RecordValue;
}

function array(value: unknown): unknown[] {
  if (!Array.isArray(value)) throw new TypeError('Campaign Monitor list is missing');
  return value as unknown[];
}

function field(body: RecordValue, name: string): unknown {
  if (Object.hasOwn(body, name)) return body[name];
  const key = Object.keys(body).find(key => key.toLowerCase() === name.toLowerCase());
  return key === undefined ? undefined : body[key];
}

function text(body: RecordValue, name: string, required = false): string {
  const value = field(body, name);
  if (value == null && !required) return '';
  if (typeof value !== 'string' || (required && !value)) throw new TypeError('Campaign Monitor text field is invalid');
  return value;
}

function integer(value: unknown): models.SignedInteger { return decodeSignedInteger(value ?? 0); }
function signed(value: models.SignedInteger): bigint { return BigInt(typeof value === 'number' ? value : value.rawJSON); }

function count(row: RecordValue, name: string): models.SignedInteger {
  const value = integer(field(row, name));
  if (signed(value) < 0n) throw new TypeError('Campaign Monitor returned a negative count');
  return value;
}

function pageNumbers(pageNumber: unknown, pageSize: unknown): Page | undefined {
  try {
    const number = integer(pageNumber), size = integer(pageSize);
    if (signed(number) >= 0n && typeof size === 'number' && size >= 0 && size <= 1000) return [number || 1, size || 100];
  } catch { return undefined; }
  return undefined;
}

function counts(row: RecordValue, page: Page) {
  const pageNumber = count(row, 'PageNumber'), pageSize = count(row, 'PageSize');
  if (signed(pageNumber) !== signed(page[0]) || pageSize !== page[1])
    throw new TypeError('Campaign Monitor page does not match the request');
  return { pageNumber, pageSize, totalRecords: count(row, 'TotalNumberOfRecords'), numberOfPages: count(row, 'NumberOfPages') };
}

function pathSegment(value: string): string {
  return encodeURIComponent(value)
    .replace(/[!'()*]/g, character => `%${character.charCodeAt(0).toString(16).toUpperCase()}`)
    .replace(/%(24|26|2B|3A|3D|40)/gi, encoded => String.fromCharCode(Number.parseInt(encoded.slice(1), 16)));
}

function resource(kind: string, id: string): string { return `/${kind}/${pathSegment(id)}.json`; }

function subscriberPath(id: string, email = ''): string {
  const path = resource('subscribers', id);
  return email ? path + '?' + new URLSearchParams({ email }) : path;
}

function pageQuery(page: Page): string {
  return '?' + new URLSearchParams({ page: String(signed(page[0])), pagesize: String(page[1]) });
}

function validID(value: unknown): value is string {
  return typeof value === 'string' && Boolean(value) && value.trim() === value && !/[/?#\r\n]/.test(value);
}

function identity(body: Uint8Array): string {
  const id = providerJSON(body);
  if (!validID(id)) throw new TypeError('Campaign Monitor returned an invalid ID');
  return id;
}

function validEmail(value: string): boolean {
  const address = emailAddresses.parseOneAddress({ input: value, rfc6532: true });
  return address?.type === 'mailbox' && address.address === value && value.trim() === value;
}

function validURL(value: string): boolean {
  if (!value) return true;
  if (!value.startsWith('https://')) return false;
  try {
    const url = new URL(value);
    return Boolean(url.host) && !url.username && !url.password && !url.hash;
  } catch { return false; }
}

function validDate(value: string): boolean {
  const parts = /^([0-9]{4})-([0-9]{2})-([0-9]{2}) ([0-9]{1,2}):([0-9]{2})$/.exec(value);
  if (!parts || parts[0] !== value) return false;
  const [, year, month, day, hour, minute] = parts;
  const date = new Date(`${year}-${month}-${day}T${hour!.padStart(2, '0')}:${minute}:00Z`);
  return date.getUTCDate() === Number(day) && date.getUTCHours() === Number(hour);
}

function emptyAcknowledgement<T>(body: Uint8Array, value: T): T {
  if (body.length) throw new TypeError('Campaign Monitor returned an unexpected confirmation body');
  return value;
}

function returnedEmail(body: Uint8Array, expected: string): boolean {
  try {
    const email = providerJSON(body);
    return typeof email === 'string' && email.toLowerCase() === expected.toLowerCase();
  } catch { return false; }
}

function notInList(result: CampaignMonitorExchange): boolean {
  try { return integer(field(object(providerJSON(result.body)), 'Code')) === 203; }
  catch { return false; }
}

function campaignPage(value: unknown, status: string, page: Page): models.CampaignsPage {
  let rows: unknown[];
  let pageInfo: ReturnType<typeof counts>;
  if (status === 'sent') {
    const record = object(value);
    rows = array(field(record, 'Results'));
    pageInfo = counts(record, page);
  } else {
    rows = array(value);
    pageInfo = { pageNumber: 1, pageSize: rows.length, totalRecords: rows.length, numberOfPages: 1 };
  }
  const campaigns = rows.map(value => {
    const row = object(value), id = text(row, 'CampaignID');
    if (!validID(id)) throw new TypeError('Campaign Monitor campaign ID is invalid');
    return { id, name: text(row, 'Name', true), subject: text(row, 'Subject'), status };
  });
  return { campaigns, ...pageInfo };
}

function campaignSummary(value: unknown): models.CampaignSummary {
  const row = object(value);
  return { name: text(row, 'Name', true), recipients: count(row, 'Recipients'), totalOpened: count(row, 'TotalOpened'),
    clicks: count(row, 'Clicks'), unsubscribed: count(row, 'Unsubscribed') };
}

function segment(value: unknown): models.SegmentIdentity {
  const row = object(value), id = text(row, 'SegmentID'), listId = text(row, 'ListID');
  if (!validID(id) || !validID(listId)) throw new TypeError('Campaign Monitor segment IDs are invalid');
  return { id, listId, title: text(row, 'Title', true) };
}

function segments(value: unknown, listId: string): models.SegmentsList {
  const segments = array(value).map(segment);
  if (segments.some(segment => segment.listId !== listId)) throw new TypeError('Campaign Monitor segment belongs to a different list');
  return { segments };
}

function segmentProfile(value: unknown, id: string): models.SegmentProfile {
  const result = segment(value), row = object(value);
  if (result.id !== id) throw new TypeError('Campaign Monitor returned a different segment');
  const ruleGroups = array(field(row, 'RuleGroups')).map(group => ({
    rules: array(field(object(group), 'Rules')).map(rule => {
      const row = object(rule);
      return { ruleType: text(row, 'RuleType', true), clause: text(row, 'Clause', true) };
    }),
  }));
  return { ...result, activeSubscribers: count(row, 'ActiveSubscribers'), ruleGroups };
}

function validGroups(groups: readonly models.SegmentRuleGroup[] | undefined): boolean {
  return (groups ?? []).every(group => Boolean(group.rules?.length &&
    group.rules.every(rule => rule.ruleType.trim() && rule.clause.trim())));
}

function segmentPayload(title: string, groups: readonly models.SegmentRuleGroup[] | undefined): RecordValue {
  return { Title: title, ...(groups == null ? {} : {
    RuleGroups: groups.map(group => ({ Rules: group.rules!.map(rule => ({ RuleType: rule.ruleType, Clause: rule.clause })) })),
  }) };
}

function listProfile(value: unknown, id: string): models.ListProfile {
  const row = object(value), unsubscribeSetting = text(row, 'UnsubscribeSetting'), confirmed = field(row, 'ConfirmedOptIn');
  if (text(row, 'ListID') !== id || !unsubscribeSettings.includes(unsubscribeSetting) ||
      (confirmed != null && typeof confirmed !== 'boolean')) throw new TypeError('Campaign Monitor list settings are invalid');
  const unsubscribePage = text(row, 'UnsubscribePage'), confirmationSuccessPage = text(row, 'ConfirmationSuccessPage');
  return { id, title: text(row, 'Title', true), unsubscribeSetting, confirmedOptIn: confirmed === true,
    ...(unsubscribePage ? { unsubscribePage } : {}), ...(confirmationSuccessPage ? { confirmationSuccessPage } : {}) };
}

function listSettings(input: models.CreateListInput | models.UpdateListInput): RecordValue | undefined {
  const unsubscribePage = input.unsubscribePage ?? '', confirmation = input.confirmationSuccessPage ?? '';
  if (!input.title || input.title.trim() !== input.title || !unsubscribeSettings.includes(input.unsubscribeSetting) ||
      !validURL(unsubscribePage) || !validURL(confirmation)) return undefined;
  return { Title: input.title, UnsubscribeSetting: input.unsubscribeSetting, ConfirmedOptIn: input.confirmedOptIn,
    ...(unsubscribePage ? { UnsubscribePage: unsubscribePage } : {}), ...(confirmation ? { ConfirmationSuccessPage: confirmation } : {}) };
}

function subscriberProfile(value: unknown): models.SubscriberProfile {
  const row = object(value);
  return { email: text(row, 'EmailAddress', true), name: text(row, 'Name'), state: text(row, 'State', true) };
}

function subscribers(value: unknown, page: Page): models.SubscribersPage {
  const row = object(value), subscribers = array(field(row, 'Results')).map(subscriberProfile);
  if (subscribers.some(subscriber => !validEmail(subscriber.email))) throw new TypeError('Campaign Monitor subscriber email is invalid');
  return { subscribers, ...counts(row, page) };
}

function subscriberLists(value: unknown): models.SubscriberLists {
  return { lists: array(value).map(value => {
    const row = object(value);
    return { id: text(row, 'ListID', true), name: text(row, 'Name', true) };
  }) };
}

async function lookupDraft(client: CampaignMonitorClient, call: Call, clientId: string, name: string): Promise<models.CampaignIdentity | undefined> {
  const result = await client.request(call, 'GET', `/clients/${pathSegment(clientId)}/drafts.json`);
  if (result.error || result.status !== 200) return undefined;
  try {
    const rows = array(providerJSON(result.body)).map(object).map(row => ({ name: text(row, 'Name'), id: text(row, 'CampaignID') }));
    const matches = rows.filter(row => row.name === name);
    return matches.length === 1 && validID(matches[0]!.id) ? matches[0] : undefined;
  } catch { return undefined; }
}

async function lookupSent(client: CampaignMonitorClient, call: Call, clientId: string, id: string,
  scheduled: boolean): Promise<models.CampaignIdentity | undefined> {
  const endpoint = scheduled ? 'scheduled.json' : 'campaigns.json?page=1&pagesize=1000';
  const result = await client.request(call, 'GET', `/clients/${pathSegment(clientId)}/${endpoint}`);
  if (result.error || result.status !== 200) return undefined;
  try {
    const value = providerJSON(result.body);
    const rows = array(scheduled ? value : field(object(value), 'Results'));
    return rows.map(row => text(object(row), 'CampaignID')).includes(id) ? { ...emptyCampaign, id } : undefined;
  } catch { return undefined; }
}

async function changeSubscriber(client: CampaignMonitorClient, call: Call, id: string, email: string, name: string,
  update: boolean): Promise<MutationAttempt<models.SubscriberIdentity>> {
  if (!validID(id) || !validEmail(email) || !name.trim()) return defect(call, emptySubscriber);
  const payload = { EmailAddress: email, Name: name, Resubscribe: false, RestartSubscriptionBasedAutoresponders: false };
  const spec = { method: update ? 'PUT' : 'POST', path: subscriberPath(id, update ? email : ''),
    branch: update ? 'updated' : 'saved', payload, statuses: [update ? 200 : 201], hasNotFound: update };
  return write(client, call, spec, emptySubscriber, { email }, body => returnedEmail(body, email));
}

async function confirmUnsubscribe(client: CampaignMonitorClient, call: Call, path: string, email: string): Promise<MutationAttempt<models.SubscriberIdentity>> {
  const result = await client.request(call, 'GET', path);
  if (result.error === 'credential' || result.error === 'request') return retry(call, 'TRANSPORT');
  if (result.status === 408 || result.status === 429 || result.status >= 500)
    return retry(call, retryKind(result.status), result.retryAfterMs);
  if (result.status !== 200) return retry(call, 'TRANSPORT');
  const error = responseFailure(result);
  if (error) return retry(call, error);
  try {
    const profile = subscriberProfile(providerJSON(result.body));
    if (profile.email.toLowerCase() !== email.toLowerCase()) return retry(call, 'PROTOCOL');
    if (profile.state !== 'Unsubscribed') return retry(call, 'TRANSPORT');
    return newMutationBranch('unsubscribed', { email });
  } catch { return retry(call, 'PROTOCOL'); }
}
