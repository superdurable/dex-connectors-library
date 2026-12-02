// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { isIP } from 'node:net';
import { SecretString, definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, newQueryBranch, newQueryRetry, type Call, type CredentialProvider, type Failure, type Mutation, type MutationAttempt, type MutationDefinition, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, ProviderTransportError, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { CheckpointError, DispatchNotAllowedError, InsufficientTimeError, newFence, type Fence } from '@superdurable/connectors-sdk/singledispatch';
import { GetUserProfileDefinition, UpdateUserProfileDefinition, DeleteUserProfileDefinition, ListCampaignsDefinition, ListCanvasesDefinition, ListSegmentsDefinition, TriggerCampaignSendDefinition, TriggerCanvasSendDefinition } from './generated/definitions.js';
import type { Config, Credentials, GetUserProfileInput, UserProfile, CampaignsList, CanvasesList, DeleteUserProfileInput, ListCampaignsInput, ListCanvasesInput, ListSegmentsInput, SegmentsList, TargetedSendResult, TriggerCampaignSendInput, TriggerCanvasSendInput, UpdateUserProfileInput, UserDeleteResult, UserWriteResult } from './generated/models.js';

const fieldsToExport = ['external_id', 'braze_id', 'first_name', 'last_name', 'email'];
const emptyProfile = (): UserProfile => ({ externalId: '' });

/** Injectable provider sender for tests and local applications. */
export interface BrazeClientOptions {
  /** Provider sender; omitted uses the SDK transport. */ send?: (request: ProviderRequest) => Promise<ProviderResponse>;
}

interface Exchange {
  status: number;
  body: Uint8Array;
  retryAfterMs: number;
  error?: 'credential' | 'request' | 'interrupted' | 'tooLarge';
}

const providerRequest = Symbol('Braze provider request');
const prepareTargetedSend = Symbol('Braze targeted send');

/** Authenticated Braze REST client for bounded provider requests. */
export class BrazeClient {
  private readonly baseURL: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly send: (request: ProviderRequest) => Promise<ProviderResponse>;

  /** Validate account endpoint and request limits without contacting Braze. */
  constructor(config: Config, private readonly credentials: CredentialProvider<Credentials>, options: BrazeClientOptions = {}) {
    if (!config || !credentials) throw new TypeError('Braze configuration and credentials are required');
    this.baseURL = validateBaseURL(config.baseUrl);
    this.timeoutMs = config.timeoutMs || 15_000;
    this.maxResponseBytes = config.maxResponseBytes || 1_048_576;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0 ||
      !Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0)
      throw new TypeError('Braze request limits must be positive integers');
    this.send = options.send ?? sendProviderRequest;
  }

  /** Bind the getUserProfile Query. */ getUserProfile(): GetUserProfileOperation { return new GetUserProfileOperation(this); }

  /** Submit absolute attributes for one Braze profile. */
  updateUserProfile(): UpdateUserProfileOperation { return new UpdateUserProfileOperation(this); }
  /** Queue deletion of one Braze profile. */
  deleteUserProfile(): DeleteUserProfileOperation { return new DeleteUserProfileOperation(this); }
  /** List one page of Braze campaign identities. */
  listCampaigns(): ListCampaignsOperation { return new ListCampaignsOperation(this); }
  /** List one page of Braze Canvas identities. */
  listCanvases(): ListCanvasesOperation { return new ListCanvasesOperation(this); }
  /** List one page of Braze segment identities. */
  listSegments(): ListSegmentsOperation { return new ListSegmentsOperation(this); }
  /** Dispatch one Braze campaign to an existing user. */
  triggerCampaignSend(): TriggerCampaignSendOperation { return new TriggerCampaignSendOperation(this); }
  /** Dispatch one Braze Canvas to an existing user. */
  triggerCanvasSend(): TriggerCanvasSendOperation { return new TriggerCanvasSendOperation(this); }

  /** Resolve the key and send one bounded profile export request. */
  async post(call: Call, externalID: string): Promise<Exchange> {
    return this[providerRequest](call, 'POST', '/users/export/ids', jsonBody({ external_ids: [externalID], fields_to_export: fieldsToExport }));
  }

  private async resolveToken(call: Call): Promise<string | undefined> {
    try {
      const credentials = await this.credentials.resolve(call, call.context.cancellationSignal);
      const token = credentials.restApiKey instanceof SecretString ? credentials.restApiKey.reveal() : '';
      return token && isHeaderSafeCredential(token) ? token : undefined;
    } catch { return undefined; }
  }

  async [providerRequest](call: Call, method: 'GET' | 'POST', path: string, payload?: Uint8Array): Promise<Exchange> {
    const token = await this.resolveToken(call);
    if (!token) return emptyExchange('credential');
    return this.sendRequest(token, method, path, payload, call.context.cancellationSignal);
  }

  async [prepareTargetedSend](call: Call, path: string, payload: Uint8Array): Promise<((signal: AbortSignal) => Promise<Exchange>) | undefined> {
    const token = await this.resolveToken(call);
    return token ? this.sendRequest.bind(this, token, 'POST', path, payload) : undefined;
  }

  private async sendRequest(token: string, method: 'GET' | 'POST', path: string, payload: Uint8Array | undefined, signal: AbortSignal): Promise<Exchange> {
    const request: ProviderRequest = {
      url: this.baseURL + path, method,
      headers: { Accept: 'application/json', 'Content-Type': 'application/json', Authorization: `Bearer ${token}` },
      ...(payload ? { body: payload } : {}),
      maxResponseBytes: this.maxResponseBytes, timeoutMs: this.timeoutMs,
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
        return { status: error.status, body: new Uint8Array(), retryAfterMs: parseRetryAfter(header(error.headers ?? {}, 'retry-after')), error: 'interrupted' };
      } else return emptyExchange('request');
    }
    const retryAfterMs = parseRetryAfter(header(response.headers, 'retry-after'));
    if (isTooLarge || response.body.length > this.maxResponseBytes)
      return { status: response.status, body: new Uint8Array(), retryAfterMs, error: 'tooLarge' };
    return { status: response.status, body: response.body, retryAfterMs };
  }
}

/** Read one Braze user's selected identity and contact fields. */
export class GetUserProfileOperation implements Query<GetUserProfileInput, UserProfile> {
  /** Bind the provider client. */ constructor(private readonly client: BrazeClient) {}
  /** Return the generated Query contract. */ definition(): QueryDefinition { return GetUserProfileDefinition; }
  /** Classify provider outcomes consistently with the Go implementation. */
  async invoke(call: Call, input: GetUserProfileInput): Promise<QueryAttempt<UserProfile>> {
    if (!input || typeof input.externalId !== 'string' || !input.externalId.trim() || /[\uD800-\uDFFF]/u.test(input.externalId) || Buffer.byteLength(input.externalId, 'utf8') > 987)
      return terminal('defect', 'VALIDATION', 'external ID must be a nonempty UTF-8 value of at most 987 bytes');
    const exchange = await this.client.post(call, input.externalId);
    if (exchange.error === 'credential') return terminal('defect', 'AUTHENTICATION', 'Braze credentials are unavailable or invalid');
    if (exchange.error === 'request') return retry('TRANSPORT', 'Braze profile request failed');
    if (exchange.status === 429) return retry('RATE_LIMIT', 'Braze rate limited the request', exchange.retryAfterMs);
    if (exchange.status === 408 || exchange.status >= 500) return retry('AVAILABILITY', 'Braze is temporarily unavailable', exchange.retryAfterMs);
    if (exchange.status !== 200 && exchange.status !== 201) return terminal('providerRejected', 'PROVIDER_REJECTION', `Braze rejected HTTP ${exchange.status}`);
    if (exchange.error === 'tooLarge') return terminal('invalidResponse', 'RESPONSE_TOO_LARGE', 'Braze response exceeded the configured limit');
    if (exchange.error) return retry('TRANSPORT', 'Braze response was interrupted');
    const profile = decodeProfile(exchange.body, input.externalId);
    if (profile === undefined) return terminal('invalidResponse', 'PROTOCOL', 'Braze returned an invalid profile response');
    if (profile === null) return terminal('notFound', 'NOT_FOUND', 'Braze did not find the user');
    return newQueryBranch('found', profile);
  }
}

function emptyExchange(error: NonNullable<Exchange['error']>): Exchange { return { status: 0, body: new Uint8Array(), retryAfterMs: 0, error }; }
function failure(kind: Failure['kind'], message: string): Failure { return { provider: 'braze', operation: 'getUserProfile', kind, message }; }
function terminal(branch: string, kind: Failure['kind'], message: string): QueryAttempt<UserProfile> { return newQueryBranch(branch, emptyProfile(), {}, failure(kind, message)); }
function retry(kind: Failure['kind'], message: string, delay = 0): QueryAttempt<UserProfile> { return newQueryRetry(failure(kind, message), delay); }
function header(headers: ProviderResponse['headers'], name: string): string {
  const entry = Object.entries(headers).find(([key]) => key.toLowerCase() === name.toLowerCase())?.[1];
  return Array.isArray(entry) ? entry[0] ?? '' : entry ?? '';
}
function isObject(value: unknown): value is Record<string, unknown> { return typeof value === 'object' && value !== null && !Array.isArray(value); }
function decodeProfile(body: Uint8Array, externalID: string): UserProfile | null | undefined {
  let raw: unknown;
  try { raw = JSON.parse(Buffer.from(body).toString('utf8')) as unknown; } catch { return undefined; }
  if (!isObject(raw) || raw.message !== 'success' || !Array.isArray(raw.users) || raw.users.length > 1) return undefined;
  if (raw.users.length === 0) return null;
  const user: unknown = raw.users[0];
  if (!isObject(user) || user.external_id !== externalID) return undefined;
  for (const field of ['braze_id', 'first_name', 'last_name', 'email'])
    if (user[field] !== undefined && user[field] !== null && typeof user[field] !== 'string') return undefined;
  const result: UserProfile = { externalId: externalID };
  if (user.braze_id) result.brazeId = user.braze_id as string;
  if (user.first_name) result.firstName = user.first_name as string;
  if (user.last_name) result.lastName = user.last_name as string;
  if (user.email) result.email = user.email as string;
  return result;
}

type Document = Record<string, unknown>;
const emptyUpdate: UserWriteResult = { externalId: '' };
const emptyDelete: UserDeleteResult = { externalId: '', deleted: 0 };
const emptyCampaigns: CampaignsList = { campaigns: [] };
const emptyCanvases: CanvasesList = { canvases: [] };
const emptySegments: SegmentsList = { segments: [] };
const emptySend: TargetedSendResult = { dispatchId: '' };

const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);
const emailAtom = /^[A-Za-z0-9!#$%&'*+/=?^_`{|}~\u0080-\u{10ffff}-]+$/u;

/** Submit absolute attributes for one Braze profile. */
export class UpdateUserProfileOperation implements Mutation<UpdateUserProfileInput, UserWriteResult> {
  /** Bind the provider client. */ constructor(private readonly client: BrazeClient) {}
  /** Return the safe profile update contract. */ definition(): MutationDefinition { return UpdateUserProfileDefinition; }
  /** Identify the logical update across attempts. */ idempotencyKey(callId: string): string { return callId; }

  /** Send only supplied attributes and require a successful acknowledgment. */
  async invoke(call: Call, input: UpdateUserProfileInput): Promise<MutationAttempt<UserWriteResult>> {
    const operation = 'updateUserProfile';
    if (!validExternalID(input.externalId) || (input.firstName == null && input.lastName == null && input.email == null)) {
      return mutationBranch(operation, emptyUpdate, 'defect', 'VALIDATION', 'external ID and at least one attribute are required');
    }
    if (input.email != null && !plainAddress(input.email)) {
      return mutationBranch(operation, emptyUpdate, 'defect', 'VALIDATION', 'email must be a plain address');
    }
    const payload = jsonBody({ attributes: [{
      external_id: input.externalId,
      ...(input.firstName != null ? { first_name: input.firstName } : {}),
      ...(input.lastName != null ? { last_name: input.lastName } : {}),
      ...(input.email != null ? { email: input.email } : {}),
    }] });
    if (payload.byteLength > 1 << 20) return mutationBranch(operation, emptyUpdate, 'defect', 'VALIDATION', 'profile update is invalid or too large');
    return safeWrite(this.client, call, operation, '/users/track', payload, 'accepted', emptyUpdate, document => {
      const errors = field(document, 'errors');
      if (errors != null && (!Array.isArray(errors) || errors.length !== 0)) throw new TypeError('Braze update has errors');
      return { externalId: input.externalId };
    });
  }
}

/** Queue permanent deletion of one profile. */
export class DeleteUserProfileOperation implements Mutation<DeleteUserProfileInput, UserDeleteResult> {
  /** Bind the provider client. */ constructor(private readonly client: BrazeClient) {}
  /** Return the safe profile deletion contract. */ definition(): MutationDefinition { return DeleteUserProfileDefinition; }
  /** Identify the logical deletion across attempts. */ idempotencyKey(callId: string): string { return callId; }

  /** Request deletion and report whether Braze matched the profile. */
  async invoke(call: Call, input: DeleteUserProfileInput): Promise<MutationAttempt<UserDeleteResult>> {
    const operation = 'deleteUserProfile';
    if (!validExternalID(input.externalId)) return mutationBranch(operation, emptyDelete, 'defect', 'VALIDATION',
      'external ID must be a nonempty UTF-8 value of at most 987 bytes');
    return safeWrite(this.client, call, operation, '/users/delete', jsonBody({ external_ids: [input.externalId] }),
      'deleted', emptyDelete, document => {
        const deleted = field(document, 'deleted');
        if (deleted !== 0 && deleted !== 1) throw new TypeError('Braze deletion count is invalid');
        return { externalId: input.externalId, deleted };
      });
  }
}

/** Read one page of campaign identities. */
export class ListCampaignsOperation implements Query<ListCampaignsInput, CampaignsList> {
  /** Bind the provider client. */ constructor(private readonly client: BrazeClient) {}
  /** Return the campaign list Query contract. */ definition(): QueryDefinition { return ListCampaignsDefinition; }

  /** Fetch the specified zero-based page. */
  async invoke(call: Call, input: ListCampaignsInput): Promise<QueryAttempt<CampaignsList>> {
    return listPage(this.client, call, 'listCampaigns', '/campaigns/list', input.page, 'campaigns', emptyCampaigns,
      document => ({ campaigns: identities(document, 'campaigns').map(({ id, name }) => ({ id, name })) }));
  }
}

/** Read one page of Canvas identities. */
export class ListCanvasesOperation implements Query<ListCanvasesInput, CanvasesList> {
  /** Bind the provider client. */ constructor(private readonly client: BrazeClient) {}
  /** Return the Canvas list Query contract. */ definition(): QueryDefinition { return ListCanvasesDefinition; }

  /** Fetch the specified zero-based page. */
  async invoke(call: Call, input: ListCanvasesInput): Promise<QueryAttempt<CanvasesList>> {
    return listPage(this.client, call, 'listCanvases', '/canvas/list', input.page, 'canvases', emptyCanvases,
      document => ({ canvases: identities(document, 'canvases').map(({ id, name }) => ({ id, name })) }));
  }
}

/** Read segment identities and tracking settings. */
export class ListSegmentsOperation implements Query<ListSegmentsInput, SegmentsList> {
  /** Bind the provider client. */ constructor(private readonly client: BrazeClient) {}
  /** Return the segment list Query contract. */ definition(): QueryDefinition { return ListSegmentsDefinition; }

  /** Fetch the specified zero-based page. */
  async invoke(call: Call, input: ListSegmentsInput): Promise<QueryAttempt<SegmentsList>> {
    return listPage(this.client, call, 'listSegments', '/segments/list', input.page, 'segments', emptySegments, document => ({
      segments: identities(document, 'segments').map(({ id, name, entry }) => {
        const enabled = field(entry, 'analytics_tracking_enabled');
        if (enabled != null && typeof enabled !== 'boolean') throw new TypeError('Braze segment tracking flag is invalid');
        return { id, name, analyticsTrackingEnabled: enabled ?? false };
      }),
    }));
  }
}

/** Send one dashboard-configured campaign to an existing user. */
export class TriggerCampaignSendOperation implements Mutation<TriggerCampaignSendInput, TargetedSendResult> {
  /** Bind the provider client. */ constructor(private readonly client: BrazeClient) {}
  /** Return the limited-send campaign contract. */ definition(): MutationDefinition { return TriggerCampaignSendDefinition; }
  /** Identify the logical dispatch across attempts. */ idempotencyKey(callId: string): string { return callId; }

  /** Dispatch the campaign to the specified existing external user. */
  async invoke(call: Call, input: TriggerCampaignSendInput): Promise<MutationAttempt<TargetedSendResult>> {
    const operation = 'triggerCampaignSend';
    if (!validMessageID(input.campaignId) || !validExternalID(input.externalId)) {
      return mutationBranch(operation, emptySend, 'defect', 'VALIDATION', 'campaign ID and existing external user ID are required');
    }
    const payload = jsonBody({
      campaign_id: input.campaignId, recipients: [{ external_user_id: input.externalId, send_to_existing_only: true }],
    });
    return targetedSend(this.client, call, operation, '/campaigns/trigger/send', payload, this.definition());
  }
}

/** Send one dashboard-configured Canvas to an existing user. */
export class TriggerCanvasSendOperation implements Mutation<TriggerCanvasSendInput, TargetedSendResult> {
  /** Bind the provider client. */ constructor(private readonly client: BrazeClient) {}
  /** Return the limited-send Canvas contract. */ definition(): MutationDefinition { return TriggerCanvasSendDefinition; }
  /** Identify the logical dispatch across attempts. */ idempotencyKey(callId: string): string { return callId; }

  /** Dispatch the Canvas to the specified external user. */
  async invoke(call: Call, input: TriggerCanvasSendInput): Promise<MutationAttempt<TargetedSendResult>> {
    const operation = 'triggerCanvasSend';
    if (!validMessageID(input.canvasId) || !validExternalID(input.externalId)) {
      return mutationBranch(operation, emptySend, 'defect', 'VALIDATION', 'Canvas ID and existing external user ID are required');
    }
    const payload = jsonBody({ canvas_id: input.canvasId, recipients: [{ external_user_id: input.externalId }] });
    return targetedSend(this.client, call, operation, '/canvas/trigger/send', payload, this.definition());
  }
}

async function listPage<Output>(
  client: BrazeClient, call: Call, operation: string, path: string, page: number, resource: string,
  empty: Output, decode: (document: Document) => Output,
): Promise<QueryAttempt<Output>> {
  if (!Number.isSafeInteger(page) || page < 0) return queryBranch(operation, empty, 'defect', 'VALIDATION', 'page must be non-negative');
  const response = await client[providerRequest](call, 'GET', `${path}?page=${page}`);
  if (response.error === 'credential') return queryBranch(operation, empty, 'defect', 'AUTHENTICATION', 'Braze credentials are unavailable or invalid');
  if (response.error === 'request') return newQueryRetry(operationFailure(operation, 'TRANSPORT', `Braze ${resource} request failed`));
  const transient = transientStatus(response.status);
  if (transient) return newQueryRetry(operationFailure(operation, ...transient), response.retryAfterMs);
  if (response.status !== 200) return queryBranch(operation, empty, 'providerRejected', 'PROVIDER_REJECTION', `Braze rejected HTTP ${response.status}`);
  if (response.error === 'tooLarge') return queryBranch(operation, empty, 'invalidResponse', 'RESPONSE_TOO_LARGE', 'Braze response exceeded the configured limit');
  if (response.error) return newQueryRetry(operationFailure(operation, 'TRANSPORT', 'Braze response was interrupted'));
  try { return newQueryBranch('listed', decode(successfulDocument(response.body))); }
  catch { return queryBranch(operation, empty, 'invalidResponse', 'PROTOCOL', `Braze returned invalid ${resource} JSON`); }
}

async function safeWrite<Output>(
  client: BrazeClient, call: Call, operation: string, path: string, payload: Uint8Array, success: string,
  empty: Output, decode: (document: Document) => Output,
): Promise<MutationAttempt<Output>> {
  const response = await client[providerRequest](call, 'POST', path, payload);
  const attempt = call.context.attempt ?? 1;
  if (response.error === 'credential') {
    if (attempt > 1) return mutationRetry(operation, 'TRANSPORT', 'an earlier Braze write remains unconfirmed');
    return mutationBranch(operation, empty, 'defect', 'AUTHENTICATION', 'Braze credentials are unavailable or invalid');
  }
  if (response.error === 'request') return mutationRetry(operation, 'TRANSPORT', 'Braze response is unavailable');
  const transient = transientStatus(response.status);
  if (transient) return mutationRetry(operation, ...transient, response.retryAfterMs);
  if (response.status !== 201) {
    if (attempt === 1 && definiteRefusal(response)) return mutationBranch(operation, empty, 'providerRejected', 'PROVIDER_REJECTION', `Braze rejected HTTP ${response.status}`);
    return mutationRetry(operation, 'TRANSPORT', 'Braze write outcome is unknown');
  }
  if (response.error === 'tooLarge') return mutationRetry(operation, 'RESPONSE_TOO_LARGE', 'Braze response exceeded the configured limit');
  if (response.error) return mutationRetry(operation, 'TRANSPORT', 'Braze response was interrupted');
  try { return newMutationBranch(success, decode(successfulDocument(response.body))); }
  catch { return mutationRetry(operation, 'PROTOCOL', 'Braze returned an invalid write acknowledgment'); }
}

async function targetedSend(
  client: BrazeClient, call: Call, operation: string, path: string, payload: Uint8Array, definition: MutationDefinition,
): Promise<MutationAttempt<TargetedSendResult>> {
  const maxSends = call.maxSendsOverride ?? definitionMaxSends(definition);
  let fence: Fence;
  try { fence = newFence(call, definition.stepDefaults.executeMethodTimeoutMs ?? 30_000, { maxSends }); }
  catch { return mutationBranch(operation, emptySend, 'defect', 'LOCAL_DEFECT', 'send fence could not be constructed'); }
  const decision = fence.decide();
  if (decision.kind === 'failClosed') return mutationRetry(operation, 'TRANSPORT', 'dispatch checkpoint could not be trusted');
  if (decision.kind === 'readBackRequired') return sendUncertain(operation, 'TRANSPORT', 'an earlier message may have been dispatched');
  const send = await client[prepareTargetedSend](call, path, payload);
  if (!send) return mutationBranch(operation, emptySend, 'defect', 'AUTHENTICATION', 'Braze credentials are unavailable or invalid');
  const prior = decision.priorSendUpperBound ?? 0;
  const isFinalSend = prior + 1 >= maxSends;
  let response: Exchange;
  try { response = await fence.dispatch(send); }
  catch (error) {
    if (error instanceof CheckpointError || error instanceof DispatchNotAllowedError || error instanceof InsufficientTimeError ||
        error instanceof AggregateError && error.errors.some(cause => cause instanceof InsufficientTimeError)) {
      return mutationRetry(operation, 'AVAILABILITY', 'send dispatch was not recorded or sent');
    }
    return unknownSend(operation, isFinalSend);
  }
  if (response.status === 429 || response.status === 503) {
    try { await fence.recordCanResend(); }
    catch { return mutationRetry(operation, 'AVAILABILITY', 'send retry checkpoint failed'); }
    return mutationRetry(operation, 'RATE_LIMIT', 'Braze asked to retry the send', response.retryAfterMs);
  }
  if (response.error || response.status === 408 || response.status >= 500) return unknownSend(operation, isFinalSend);
  if (response.status !== 201) {
    if (prior || !definiteRefusal(response)) return mutationRetry('targeted_sends', 'TRANSPORT', 'provider write outcome is unknown');
    try { await fence.recordCanResend(); }
    catch { return mutationRetry('targeted_sends', 'TRANSPORT', 'provider write outcome is unknown'); }
    return mutationBranch(operation, emptySend, 'providerRejected', 'PROVIDER_REJECTION', `Braze rejected HTTP ${response.status}`);
  }
  try {
    const dispatchId = field(successfulDocument(response.body), 'dispatch_id');
    if (typeof dispatchId !== 'string' || !dispatchId) throw new TypeError('dispatch ID missing');
    return newMutationBranch('sent', { dispatchId });
  } catch {
    const message = 'Braze accepted a send but its dispatch ID could not be confirmed';
    if (isFinalSend) return sendUncertain(operation, 'PROTOCOL', message);
    return mutationRetry(operation, 'PROTOCOL', message);
  }
}

function unknownSend(operation: string, isFinalSend: boolean): MutationAttempt<TargetedSendResult> {
  if (isFinalSend) return sendUncertain(operation, 'TRANSPORT', 'send outcome is unknown after bounded sends');
  return mutationRetry(operation, 'TRANSPORT', 'send outcome is unknown');
}

function sendUncertain(operation: string, kind: Failure['kind'], message: string): MutationAttempt<TargetedSendResult> {
  return newMutationUncertain(emptySend, operationFailure(operation, kind, message));
}

function transientStatus(status: number): [Failure['kind'], string] | undefined {
  if (status === 429) return ['RATE_LIMIT', 'Braze rate limited the request'];
  if (status === 408 || status >= 500) return ['AVAILABILITY', 'Braze is temporarily unavailable'];
  return undefined;
}

function definiteRefusal(response: Exchange): boolean {
  if (!refusalStatuses.has(response.status)) return false;
  const document = parseDocument(response.body);
  if (document.success === true || ['data', 'result', 'results'].some(key => hasContent(document[key]))) return false;
  return ['code', 'message', 'error', 'errors', 'errorInfo'].some(key => document[key] !== '' && hasContent(document[key]));
}

function hasContent(value: unknown): boolean {
  if (value == null) return false;
  if (typeof value === 'object') return Object.keys(value).length > 0;
  return true;
}

function jsonBody(document: object): Uint8Array {
  const content = JSON.stringify(document).replace(/[&<>\u2028\u2029]/gu, character => '\\u' + character.charCodeAt(0).toString(16).padStart(4, '0'));
  return new TextEncoder().encode(content);
}

function plainAddress(value: string): boolean {
  const separator = value.lastIndexOf('@');
  if (separator < 0 || /[\uD800-\uDFFF]/u.test(value) || !isDotAtom(value.slice(0, separator))) return false;
  const domain = value.slice(separator + 1);
  if (domain.startsWith('[') && domain.endsWith(']')) {
    const literal = domain.slice(1, -1);
    return !literal.includes('%') && isIP(literal) !== 0;
  }
  return isDotAtom(domain);
}

function isDotAtom(value: string): boolean {
  return value.split('.').every(atom => emailAtom.exec(atom)?.[0] === atom);
}

function validExternalID(value: string): boolean {
  return !!value.trim() && !/[\uD800-\uDFFF]/u.test(value) && Buffer.byteLength(value, 'utf8') <= 987;
}

function validMessageID(value: string): boolean {
  return !!value && value === value.trim() && !/[\uD800-\uDFFF]/u.test(value) && Buffer.byteLength(value, 'utf8') <= 128;
}

function parseDocument(bytes: Uint8Array): Document {
  try {
    const document: unknown = JSON.parse(Buffer.from(bytes).toString('utf8'));
    return isObject(document) ? document : {};
  } catch { return {}; }
}

function field(document: Document, name: string): unknown {
  if (Object.hasOwn(document, name)) return document[name];
  const key = Object.keys(document).find(key => key.toLowerCase() === name.toLowerCase());
  return key === undefined ? undefined : document[key];
}

function successfulDocument(body: Uint8Array): Document {
  const document = parseDocument(body);
  if (field(document, 'message') !== 'success') throw new TypeError('Braze success message missing');
  return document;
}

function identities(document: Document, name: string): { id: string; name: string; entry: Document }[] {
  const entries = field(document, name);
  if (!Array.isArray(entries)) throw new TypeError('Braze list missing');
  return entries.map((entry: unknown) => {
    if (!isObject(entry)) throw new TypeError('Braze list item invalid');
    const id = field(entry, 'id'), name = field(entry, 'name');
    if (typeof id !== 'string' || !id || typeof name !== 'string' || !name) throw new TypeError('Braze identity missing');
    return { id, name, entry };
  });
}

function operationFailure(operation: string, kind: Failure['kind'], message: string): Failure {
  return { provider: 'braze', operation, kind, message };
}

function queryBranch<Output>(operation: string, value: Output, branch: string, kind: Failure['kind'], message: string): QueryAttempt<Output> {
  return newQueryBranch(branch, value, {}, operationFailure(operation, kind, message));
}

function mutationBranch<Output>(operation: string, value: Output, branch: string, kind: Failure['kind'], message: string): MutationAttempt<Output> {
  return newMutationBranch(branch, value, {}, operationFailure(operation, kind, message));
}

function mutationRetry<Output>(operation: string, kind: Failure['kind'], message: string, delay = 0): MutationAttempt<Output> {
  return newMutationRetry(operationFailure(operation, kind, message), delay);
}
