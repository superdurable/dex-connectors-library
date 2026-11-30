// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { definitionMaxSends, SecretString, ReauthorizationRequiredError, resolveCredential, newQueryBranch, newQueryRetry, newMutationBranch, newMutationRetry, newMutationUncertain, type Call, type CallID, type CredentialProvider, type CredentialRefreshDriver, type Failure, type Mutation, type MutationAttempt, type MutationDefinition, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { ManifestCredentialRefreshDriver } from '@superdurable/connectors-sdk/oauthtoken';
import { BodyTooLargeError, ProviderStalledError, ProviderTransportError, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { CheckpointError, DispatchNotAllowedError, InsufficientTimeError, newFence } from '@superdurable/connectors-sdk/singledispatch';
import { ConnectionNotSelectedError, CredentialBrokerRejectedError, ObjectNotFoundError } from '@superdurable/connectors-sdk/projectconfig';
import { GetMessageDefinition, DeleteMessageDefinition, ListSocialProfilesDefinition, ListScheduledPostsDefinition, SchedulePostDefinition } from './generated/definitions.js';
import { Authorization, CredentialFields } from './generated/refresh.js';
import { isCredentialMaterialError } from './generated/models.js';
import type { GetMessageInput, DeleteMessageInput, DeletedMessage, OutboundMessage, Config, Credentials, ListSocialProfilesInput, SocialProfile, SocialProfilesPage, ListScheduledPostsInput, ScheduledPost, ScheduledPostsPage, SchedulePostInput, ScheduledPostReceipt } from './generated/models.js';

const emptyProfiles = (): SocialProfilesPage => ({ profiles: [] });
const emptyScheduledPosts = (): ScheduledPostsPage => ({ posts: [], nextCursor: '' });
const emptyReceipt = (): ScheduledPostReceipt => ({ id: '', state: '', socialProfileId: '' });
const numericID = /^[0-9]{1,40}$/;
const utcInstant = /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?Z$/;

/** Injectable transport and OAuth refresh dependencies. */
export interface HootsuiteClientOptions {
  /** Provider sender; omitted uses the SDK HTTP transport. */ send?: (request: ProviderRequest) => Promise<ProviderResponse>;
  /** Refresh driver; omitted uses the manifest declaration. */ refreshDriver?: CredentialRefreshDriver<Credentials>;
  /** Clock used to interpret HTTP Retry-After dates. */ now?: () => Date;
}

/** One bounded Hootsuite exchange with positive send evidence. */
export interface HootsuiteExchange {
  /** Provider HTTP status, or zero before response headers. */ status: number;
  /** Bounded response body retained only in process memory. */ body: Uint8Array;
  /** Provider Retry-After delay in milliseconds. */ retryAfterMs: number;
  /** Safe local error class; read means the body failed after its status arrived. */ error?: 'credential' | 'refresh' | 'request' | 'read' | 'tooLarge';
  /** Whether request bytes may have reached Hootsuite. */ requestSent: boolean;
}

/** Hootsuite client with call-time OAuth resolution and bounded responses. */
export class HootsuiteClient {
  private readonly baseURL: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly refreshDriver: CredentialRefreshDriver<Credentials>;
  private readonly sendRequest: (request: ProviderRequest) => Promise<ProviderResponse>;
  private readonly now: () => Date;

  /** Validate configuration without contacting Hootsuite. */
  constructor(config: Config, private readonly credentials: CredentialProvider<Credentials>, options: HootsuiteClientOptions = {}) {
    if (!config || !credentials) throw new TypeError('Hootsuite configuration and credentials are required');
    this.baseURL = validateBaseURL(config.baseUrl || 'https://platform.hootsuite.com');
    this.timeoutMs = config.timeoutMs || 15_000;
    this.maxResponseBytes = config.maxResponseBytes || 1_048_576;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0 || !Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0) throw new TypeError('Hootsuite request limits are invalid');
    this.refreshDriver = options.refreshDriver ?? new ManifestCredentialRefreshDriver<Credentials>({
      providerName: 'Hootsuite', auth: Authorization, credentialFields: CredentialFields,
    });
    this.sendRequest = options.send ?? sendProviderRequest;
    this.now = options.now ?? (() => new Date());
  }

  /** Bind the outbound message Query. */
  getMessage(): GetMessageOperation { return new GetMessageOperation(this); }
  /** Bind the outbound message deletion Mutation. */
  deleteMessage(): DeleteMessageOperation { return new DeleteMessageOperation(this); }
  /** Bind the social profile Query. */ listSocialProfiles(): ListSocialProfilesOperation { return new ListSocialProfilesOperation(this); }
  /** Bind the scheduled message Query. */ listScheduledPosts(): ListScheduledPostsOperation { return new ListScheduledPostsOperation(this); }
  /** Bind the scheduled message Mutation. */ schedulePost(): SchedulePostOperation { return new SchedulePostOperation(this); }

  /** Resolve a header-safe access token for the current call, classified as for a write. */
  async resolveToken(call: Call): Promise<string | HootsuiteExchange> {
    return this.resolveTokenClassifying(call, isTerminalCredentialError);
  }

  /**
   * Resolve a header-safe access token for a write. A revoked, missing, unselected, or broker-refused
   * connection is `credential`; any other read failure is `refresh` and may succeed on a later attempt.
   */
  async resolveWriteToken(call: Call): Promise<string | HootsuiteExchange> {
    return this.resolveTokenClassifying(call, isTerminalCredentialError);
  }

  private async resolveTokenClassifying(call: Call, isTerminal: (error: unknown) => boolean): Promise<string | HootsuiteExchange> {
    try {
      const resolved = await resolveCredential(this.credentials, call, this.refreshDriver, call.context.cancellationSignal);
      const token = resolved.accessToken instanceof SecretString ? resolved.accessToken.reveal() : '';
      return token && isHeaderSafeCredential(token) ? token : failedExchange('credential');
    } catch (error) {
      return failedExchange(isTerminal(error) ? 'credential' : 'refresh');
    }
  }

  /** Read one bounded provider response for a Query. */
  async get(call: Call, path: string): Promise<HootsuiteExchange> {
    const token = await this.resolveToken(call);
    if (typeof token !== 'string') return token;
    return this.send('GET', path, token, call.context.cancellationSignal);
  }

  /** Send one authenticated request; the caller owns dispatch fencing for writes. */
  async send(method: string, path: string, token: string, signal: AbortSignal, body?: Uint8Array): Promise<HootsuiteExchange> {
    const request: ProviderRequest = {
      url: this.baseURL + path, method,
      headers: {
        Accept: 'application/json', Authorization: `Bearer ${token}`,
        'User-Agent': 'Dex Connector (https://superdurable.io)',
        ...(body === undefined ? {} : { 'Content-Type': 'application/json;charset=utf-8' }),
      },
      ...(body === undefined ? {} : { body }),
      maxResponseBytes: this.maxResponseBytes, timeoutMs: this.timeoutMs,
      addressPolicy: this.baseURL.startsWith('https://') ? 'publicHTTPS' : 'privateNetworkHTTP', signal,
    };
    let response: ProviderResponse;
    try { response = await this.sendRequest(request); }
    catch (error) {
      if (error instanceof BodyTooLargeError && error.status !== undefined) return {
        ...failedExchange('tooLarge'), status: error.status, requestSent: true,
        retryAfterMs: parseRetryAfter(header(error.headers ?? {}, 'retry-after'), this.now()),
      };
      // Headers arrived before the body failed, so the status still decides whether Hootsuite scheduled the message.
      if ((error instanceof ProviderTransportError && !error.isProvablyNotSent || error instanceof ProviderStalledError) && error.status !== undefined && error.status >= 100) return {
        ...failedExchange('read'), status: error.status, requestSent: true,
        retryAfterMs: parseRetryAfter(header(error.headers ?? {}, 'retry-after'), this.now()),
      };
      if (error instanceof ProviderTransportError) return { ...failedExchange('request'), requestSent: !error.isProvablyNotSent };
      // Any other failure gives no proof the request stayed local.
      return { ...failedExchange('request'), requestSent: true };
    }
    const retryAfterMs = parseRetryAfter(header(response.headers, 'retry-after'), this.now());
    if (Buffer.from(response.body).includes(token)) return { ...failedExchange('credential'), status: response.status, requestSent: true, retryAfterMs };
    if (response.body.length > this.maxResponseBytes) return { ...failedExchange('tooLarge'), status: response.status, requestSent: true, retryAfterMs };
    return { status: response.status, body: response.body, retryAfterMs, requestSent: true };
  }
}

/** Read visible Hootsuite social profile identities. */
export class ListSocialProfilesOperation implements Query<ListSocialProfilesInput, SocialProfilesPage> {
  /** Bind the provider client. */ constructor(private readonly client: HootsuiteClient) {}
  /** Return the generated Query definition. */ definition(): QueryDefinition { return ListSocialProfilesDefinition; }
  /** Project one bounded provider response. */
  async invoke(call: Call, input: ListSocialProfilesInput): Promise<QueryAttempt<SocialProfilesPage>> {
    if (!input || typeof input !== 'object') return queryBranch('listSocialProfiles', 'defect', 'VALIDATION', 'social profile input is invalid', emptyProfiles());
    const exchange = await this.client.get(call, '/v1/socialProfiles');
    const decision = queryFailure('listSocialProfiles', exchange, emptyProfiles());
    if (decision) return decision;
    const document = parseJSON(exchange.body);
    if (!isObject(document) || !Array.isArray(document.data) || document.data.length > 1000) return queryBranch('listSocialProfiles', 'invalidResponse', 'PROTOCOL', 'Hootsuite returned invalid social profile JSON', emptyProfiles());
    const profiles: SocialProfile[] = [];
    for (const item of document.data) {
      if (!isObject(item) || typeof item.id !== 'string' || !item.id || typeof item.type !== 'string' || !item.type || typeof item.socialNetworkUsername !== 'string' || !item.socialNetworkUsername) return queryBranch('listSocialProfiles', 'invalidResponse', 'PROTOCOL', 'Hootsuite returned incomplete social profile metadata', emptyProfiles());
      profiles.push({ id: item.id, type: item.type, username: item.socialNetworkUsername });
    }
    return newQueryBranch('listed', { profiles });
  }
}

/** Read one page of scheduled outbound messages. */
export class ListScheduledPostsOperation implements Query<ListScheduledPostsInput, ScheduledPostsPage> {
  /** Bind the provider client. */ constructor(private readonly client: HootsuiteClient) {}
  /** Return the generated Query definition. */ definition(): QueryDefinition { return ListScheduledPostsDefinition; }
  /** Read one UTC interval of at most four weeks. */
  async invoke(call: Call, input: ListScheduledPostsInput): Promise<QueryAttempt<ScheduledPostsPage>> {
    const start = utcTime(input?.startTime);
    const end = utcTime(input?.endTime);
    if (start === undefined || end === undefined || end <= start || end - start > 28 * 24 * 60 * 60 * 1000 || typeof input.socialProfileId !== 'string' && input.socialProfileId !== undefined || typeof input.cursor !== 'string' && input.cursor !== undefined || (input.socialProfileId?.length ?? 0) > 40 || (input.cursor?.length ?? 0) > 4096 || !safeQueryValue(input.socialProfileId ?? '') || !safeQueryValue(input.cursor ?? '')) return queryBranch('listScheduledPosts', 'defect', 'VALIDATION', 'scheduled post interval or filter is invalid', emptyScheduledPosts());
    const query = new URLSearchParams({ startTime: input.startTime, endTime: input.endTime, state: 'SCHEDULED', limit: '100' });
    if (input.socialProfileId) query.set('socialProfileIds', input.socialProfileId);
    if (input.cursor) query.set('cursor', input.cursor);
    const exchange = await this.client.get(call, `/v1/messages?${query}`);
    const decision = queryFailure('listScheduledPosts', exchange, emptyScheduledPosts());
    if (decision) return decision;
    const document = parseJSON(exchange.body);
    if (!isObject(document) || !Array.isArray(document.data) || document.data.length > 100) return queryBranch('listScheduledPosts', 'invalidResponse', 'PROTOCOL', 'Hootsuite returned invalid scheduled message JSON', emptyScheduledPosts());
    const posts: ScheduledPost[] = [];
    for (const item of document.data) {
      if (!isObject(item) || typeof item.id !== 'string' || !item.id || item.state !== 'SCHEDULED' || typeof item.scheduledSendTime !== 'string' || !item.scheduledSendTime || !isObject(item.socialProfile) || typeof item.socialProfile.id !== 'string' || !item.socialProfile.id) return queryBranch('listScheduledPosts', 'invalidResponse', 'PROTOCOL', 'Hootsuite returned incomplete scheduled message metadata', emptyScheduledPosts());
      posts.push({ id: item.id, state: item.state, socialProfileId: item.socialProfile.id, scheduledSendTime: item.scheduledSendTime });
    }
    const metadata = document.metadata ?? {};
    if (!isObject(metadata)) return queryBranch('listScheduledPosts', 'invalidResponse', 'PROTOCOL', 'Hootsuite returned an invalid page cursor', emptyScheduledPosts());
    const cursor = metadata.cursor ?? {};
    if (!isObject(cursor)) return queryBranch('listScheduledPosts', 'invalidResponse', 'PROTOCOL', 'Hootsuite returned an invalid page cursor', emptyScheduledPosts());
    const nextCursor = cursor.next ?? '';
    if (typeof nextCursor !== 'string' || nextCursor.length > 4096 || !safeQueryValue(nextCursor)) return queryBranch('listScheduledPosts', 'invalidResponse', 'PROTOCOL', 'Hootsuite returned an invalid page cursor', emptyScheduledPosts());
    return newQueryBranch('listed', { posts, nextCursor });
  }
}

/** Schedule one text post behind a durable single-dispatch fence. */
export class SchedulePostOperation implements Mutation<SchedulePostInput, ScheduledPostReceipt> {
  /** Bind the provider client. */ constructor(private readonly client: HootsuiteClient) {}
  /** Return the generated Mutation definition. */ definition(): MutationDefinition { return SchedulePostDefinition; }
  /** Record the Call ID; Hootsuite does not deduplicate this key. */ idempotencyKey(callID: CallID): string { return callID; }
  /**
   * Schedule under a single-dispatch fence. Hootsuite has no message idempotency key, so an unknown
   * outcome retries while possible sends stay below the send cap and selects uncertain at the cap.
   * A definite refusal is never resent.
   */
  async invoke(call: Call, input: SchedulePostInput): Promise<MutationAttempt<ScheduledPostReceipt>> {
    const operation = 'schedulePost';
    const empty = emptyReceipt();
    if (!input || typeof input.text !== 'string' || !input.text.trim() || Buffer.from(input.text, 'utf8').toString('utf8') !== input.text || Buffer.byteLength(input.text, 'utf8') > 10_000 || typeof input.socialProfileId !== 'string' || !numericID.test(input.socialProfileId) || utcTime(input.scheduledSendTime) === undefined) return newMutationBranch('defect', empty, {}, failure(operation, 'VALIDATION', 'scheduled message text, profile ID, or UTC time is invalid'));
    const operationMaxSends = definitionMaxSends(SchedulePostDefinition);
    let fence: ReturnType<typeof newFence>;
    try { fence = newFence(call, SchedulePostDefinition.stepDefaults.executeMethodTimeoutMs ?? 30_000, { maxSends: operationMaxSends }); }
    catch { return newMutationBranch('defect', empty, {}, failure(operation, 'LOCAL_DEFECT', 'Hootsuite dispatch fence is unavailable')); }
    const decision = fence.decide();
    if (decision.kind === 'failClosed') return newMutationRetry(failure(operation, 'AVAILABILITY', 'Hootsuite dispatch checkpoint is unreadable; no message was scheduled in this attempt'));
    if (decision.kind === 'readBackRequired') return newMutationUncertain(empty, failure(operation, 'TRANSPORT', 'an earlier attempt may have scheduled the Hootsuite message, and the send cap is reached; inspect Planner before resending'));
    // A saved message ID proves Hootsuite scheduled the message, so it is never resent.
    if (decision.kind === 'readBackThenResendAllowed' && decision.marker?.providerId) return newMutationUncertain(empty, failure(operation, 'TRANSPORT', 'an earlier attempt scheduled the Hootsuite message, but its confirmation was lost'));
    const priorSendUpperBound = decision.priorSendUpperBound ?? 0;
    // This attempt's send would be the last one the cap allows when no further send remains.
    const canResendUnknownOutcome = priorSendUpperBound + 1 < effectiveMaxSends(call, operationMaxSends);
    // An earlier send may have scheduled the message, so a refusal of a resend proves nothing.
    const hasPossibleEarlierSend = priorSendUpperBound > 0;
    const token = await this.client.resolveWriteToken(call);
    if (typeof token !== 'string') {
      if (token.error === 'credential') return localScheduleFailure(fence, hasPossibleEarlierSend, failure(operation, 'AUTHENTICATION', 'connection credentials are unavailable or require reauthorization'));
      // notSent would hide an earlier possible send, so it is recorded only before any send.
      if (!hasPossibleEarlierSend) {
        try { await fence.recordNotSent(); }
        catch { /* Without notSent the next attempt counts this attempt as a possible send. */ }
      }
      return newMutationRetry(failure(operation, 'TRANSPORT', 'connection refresh failed'));
    }
    const body = Buffer.from(JSON.stringify({ text: input.text, socialProfileIds: [input.socialProfileId], scheduledSendTime: input.scheduledSendTime }));
    let exchange: HootsuiteExchange;
    try { exchange = await fence.dispatch(signal => this.client.send('POST', '/v1/messages', token, signal, body)); }
    catch (error) {
      // The Fence raises these before sending, including its AggregateError for a short window and a failed notSent.
      if (error instanceof CheckpointError || error instanceof InsufficientTimeError || error instanceof DispatchNotAllowedError || isFenceInsufficientTimeAggregateError(error)) return newMutationRetry(failure(operation, 'TRANSPORT', 'Hootsuite dispatch did not start'));
      return resendOrSelectUncertain(canResendUnknownOutcome, failure(operation, 'TRANSPORT', 'Hootsuite schedule outcome is unknown'));
    }
    if (exchange.error === 'request') {
      if (!exchange.requestSent) {
        try { await fence.recordCanResend(); }
        catch { /* A lost canResend checkpoint leaves the claim, which the next attempt counts. */ }
        return newMutationRetry(failure(operation, 'TRANSPORT', 'Hootsuite could not be reached before sending'));
      }
      return resendOrSelectUncertain(canResendUnknownOutcome, failure(operation, 'TRANSPORT', 'Hootsuite schedule outcome is unknown'));
    }
    if (exchange.status === 429 || exchange.status === 503) {
      try { await fence.recordCanResend(); }
      catch { return newMutationRetry(failure(operation, 'AVAILABILITY', 'Hootsuite retry checkpoint is unavailable')); }
      const kind = exchange.status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY';
      return newMutationRetry(failure(operation, kind, 'Hootsuite did not schedule the message'), exchange.retryAfterMs);
    }
    const isSuccessStatus = exchange.status >= 200 && exchange.status < 300;
    const isBodyReadable = !exchange.error;
    const document = isBodyReadable ? parseJSON(exchange.body) : undefined;
    const data = isObject(document) ? document.data : undefined;
    // A message ID in the body means Hootsuite scheduled the message.
    const first = Array.isArray(data) && isObject(data[0]) ? data[0] : undefined;
    const messageID = first && typeof first.id === 'string' ? first.id : '';
    // Hootsuite accepted the request, so a resend could duplicate the message.
    if (isSuccessStatus && !isBodyReadable) return newMutationUncertain(empty, failure(operation, 'TRANSPORT', 'Hootsuite accepted the request, but its response could not be read'));
    if (isSuccessStatus && !messageID) return newMutationUncertain(empty, failure(operation, 'PROTOCOL', 'Hootsuite accepted the request, but its response is malformed'));
    if (!isSuccessStatus && messageID) return newMutationUncertain(empty, failure(operation, 'PROTOCOL', 'Hootsuite returned a contradictory schedule response'));
    if (!isSuccessStatus) {
      // An unreadable or oversized error body cannot prove a refusal.
      if (isBodyReadable && definiteRefusalStatuses.has(exchange.status)) return rejectOrSelectUncertain(fence, hasPossibleEarlierSend, failure(operation, rejectionKind(exchange.status), `Hootsuite rejected HTTP ${exchange.status}`));
      return resendOrSelectUncertain(canResendUnknownOutcome, failure(operation, 'AVAILABILITY', `Hootsuite schedule outcome is unknown after HTTP ${exchange.status}`), exchange.retryAfterMs);
    }
    if (!first || !Array.isArray(data)) return newMutationUncertain(empty, failure(operation, 'PROTOCOL', 'Hootsuite accepted the request, but its response is malformed'));
    try { await fence.recordProviderId(messageID); }
    catch { /* A lost provider-ID checkpoint leaves the claim, which still counts this send. */ }
    // Hootsuite reported a message ID, so an unexpected response is never resent.
    if (exchange.status !== 200 || data.length !== 1 || typeof first.state !== 'string' || !first.state) return newMutationUncertain(empty, failure(operation, 'PROTOCOL', 'Hootsuite accepted the request but returned an unexpected schedule response'));
    const socialProfile = first.socialProfile ?? {};
    if (!isObject(socialProfile) || (socialProfile.id && socialProfile.id !== input.socialProfileId)) return newMutationUncertain(empty, failure(operation, 'PROTOCOL', 'Hootsuite returned an unexpected social profile'));
    return newMutationBranch('scheduled', { id: messageID, state: first.state, socialProfileId: input.socialProfileId });
  }
}

// Only these statuses prove Hootsuite refused a write; other 4xx statuses leave the outcome unknown.
const definiteRefusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);

/** The Fence's own rule: a cap of 1 never resends, and otherwise an application override wins. */
function effectiveMaxSends(call: Call, operationMaxSends: number): number {
  return operationMaxSends >= 2 ? call.maxSendsOverride ?? operationMaxSends : 1;
}

/** Retry a possibly scheduled message while the send cap allows another send, else select uncertain. */
function resendOrSelectUncertain(canResendUnknownOutcome: boolean, unknownFailure: Failure, delay = 0): MutationAttempt<ScheduledPostReceipt> {
  // The claim stays the last marker, so the next attempt counts this send.
  return canResendUnknownOutcome ? newMutationRetry(unknownFailure, delay) : newMutationUncertain(emptyReceipt(), unknownFailure);
}

/** Select providerRejected only when no earlier send may have scheduled the message. */
async function rejectOrSelectUncertain(fence: ReturnType<typeof newFence>, hasPossibleEarlierSend: boolean, rejection: Failure): Promise<MutationAttempt<ScheduledPostReceipt>> {
  if (hasPossibleEarlierSend) return newMutationUncertain(emptyReceipt(), rejection);
  try { await fence.recordCanResend(); }
  catch { /* The branch is terminal, so a lost canResend checkpoint cannot cause a resend. */ }
  return newMutationBranch('providerRejected', emptyReceipt(), {}, rejection);
}

/** Select defect only when no earlier send may have scheduled the message; this terminal failure is uncertain afterwards. */
async function localScheduleFailure(fence: ReturnType<typeof newFence>, hasPossibleEarlierSend: boolean, localFailure: Failure): Promise<MutationAttempt<ScheduledPostReceipt>> {
  if (hasPossibleEarlierSend) return newMutationUncertain(emptyReceipt(), { ...localFailure, message: `${localFailure.message}; an earlier attempt may have scheduled the message` });
  try { await fence.recordNotSent(); }
  catch { /* The branch is terminal, so a lost notSent checkpoint cannot cause a resend. */ }
  return newMutationBranch('defect', emptyReceipt(), {}, localFailure);
}

/** Report a credential failure that only reconnecting the connection can fix. */
function isTerminalCredentialError(error: unknown): boolean {
  return error instanceof ReauthorizationRequiredError || error instanceof ObjectNotFoundError ||
    error instanceof ConnectionNotSelectedError || error instanceof CredentialBrokerRejectedError || isCredentialMaterialError(error);
}

function rejectionKind(status: number): Failure['kind'] {
  return status === 401 ? 'AUTHENTICATION' : status === 403 ? 'AUTHORIZATION' : 'PROVIDER_REJECTION';
}

function failure(operation: string, kind: Failure['kind'], message: string): Failure { return { provider: 'hootsuite', operation, kind, message }; }
function queryBranch<Output>(operation: string, branch: string, kind: Failure['kind'], message: string, empty: Output): QueryAttempt<Output> { return newQueryBranch(branch, empty, {}, failure(operation, kind, message)); }
function queryRetry<Output>(operation: string, kind: Failure['kind'], message: string, delay = 0): QueryAttempt<Output> { return newQueryRetry(failure(operation, kind, message), delay); }
function queryFailure<Output>(operation: string, exchange: HootsuiteExchange, empty: Output): QueryAttempt<Output> | undefined {
  if (exchange.error === 'credential') return queryBranch(operation, 'defect', 'AUTHENTICATION', 'connection credentials are unavailable or invalid', empty);
  if (exchange.error === 'request' || exchange.error === 'refresh' || exchange.error === 'read') return queryRetry(operation, 'TRANSPORT', 'Hootsuite request failed');
  if (exchange.status === 429) return queryRetry(operation, 'RATE_LIMIT', 'Hootsuite rate limited the request', exchange.retryAfterMs);
  if (exchange.status === 408 || exchange.status >= 500) return queryRetry(operation, 'AVAILABILITY', 'Hootsuite is temporarily unavailable', exchange.retryAfterMs);
  if (exchange.status !== 200) return queryBranch(operation, 'providerRejected', 'PROVIDER_REJECTION', `Hootsuite rejected HTTP ${exchange.status}`, empty);
  if (exchange.error === 'tooLarge') return queryBranch(operation, 'invalidResponse', 'RESPONSE_TOO_LARGE', 'Hootsuite response exceeded the configured limit', empty);
  return undefined;
}
function failedExchange(error: NonNullable<HootsuiteExchange['error']>): HootsuiteExchange { return { status: 0, body: new Uint8Array(), retryAfterMs: 0, error, requestSent: false }; }
function isObject(value: unknown): value is Record<string, unknown> { return typeof value === 'object' && value !== null && !Array.isArray(value); }
function parseJSON(body: Uint8Array): unknown { try { return JSON.parse(Buffer.from(body).toString('utf8')) as unknown; } catch { return undefined; } }
function safeQueryValue(value: string): boolean { return ![...value].some(character => { const code = character.charCodeAt(0); return code < 32 || code === 127; }); }
function utcTime(value: unknown): number | undefined { if (typeof value !== 'string' || !utcInstant.test(value)) return undefined; const parsed = Date.parse(value); return Number.isNaN(parsed) ? undefined : parsed; }
function header(headers: ProviderResponse['headers'], name: string): string { const value = Object.entries(headers).find(([key]) => key.toLowerCase() === name.toLowerCase())?.[1]; return Array.isArray(value) ? value[0] ?? '' : value ?? ''; }
/** Match only the Fence's pre-send AggregateError: too little time, and the notSent checkpoint failed. */
function isFenceInsufficientTimeAggregateError(error: unknown): boolean { return error instanceof AggregateError && error.errors.some(cause => cause instanceof InsufficientTimeError); }


/** Read a single outbound Hootsuite message. */
export class GetMessageOperation implements Query<GetMessageInput, OutboundMessage> {
  /** Bind a configured Hootsuite client. */
  constructor(private readonly client: HootsuiteClient) {}
  /** Return the manifest message lookup contract. */
  definition(): QueryDefinition {
    return GetMessageDefinition;
  }
  /** Read metadata for the supplied decimal message ID. */
  async invoke(call: Call, input: GetMessageInput): Promise<QueryAttempt<OutboundMessage>> {
    const op = 'getMessage';
    const empty = { id: '', state: '', socialProfileId: '' };
    if (typeof input?.id !== 'string' || !numericID.test(input.id))
      return queryBranch(op, 'defect', 'VALIDATION', 'Invalid message ID', empty);
    const exchange = await this.client.get(call, '/v1/messages/' + input.id);
    if (exchange.status === 404 && !['request', 'refresh', 'credential'].includes(exchange.error ?? ''))
      return queryBranch(op, 'notFound', 'PROVIDER_REJECTION', 'Message does not exist', empty);
    const decision = queryFailure(op, exchange, empty);
    if (decision) return decision;
    const document = parseJSON(exchange.body);
    const data = isObject(document) ? document.data : undefined;
    if (
      !isObject(data) ||
      data.id !== input.id ||
      typeof data.state !== 'string' ||
      !data.state ||
      !isObject(data.socialProfile) ||
      typeof data.socialProfile.id !== 'string' ||
      !data.socialProfile.id ||
      (data.scheduledSendTime != null && typeof data.scheduledSendTime !== 'string')
    )
      return queryBranch(op, 'invalidResponse', 'PROTOCOL', 'Invalid message metadata', empty);
    return newQueryBranch('found', {
      id: input.id,
      state: data.state,
      socialProfileId: data.socialProfile.id,
      ...(data.scheduledSendTime ? { scheduledSendTime: data.scheduledSendTime } : {}),
    });
  }
}

/** Ensure one outbound Hootsuite message is absent. */
export class DeleteMessageOperation implements Mutation<DeleteMessageInput, DeletedMessage> {
  /** Bind a configured Hootsuite client. */
  constructor(private readonly client: HootsuiteClient) {}
  /** Return the manifest message deletion contract. */
  definition(): MutationDefinition {
    return DeleteMessageDefinition;
  }
  /** Identify a repeat of this absolute deletion. */
  idempotencyKey(callID: CallID): string {
    return callID;
  }
  /** Confirm deletion or classify an unconfirmed provider outcome. */
  async invoke(call: Call, input: DeleteMessageInput): Promise<MutationAttempt<DeletedMessage>> {
    const branch = (name: string, kind: Failure['kind'], message: string) =>
      newMutationBranch(name, { id: '' }, {}, failure('deleteMessage', kind, message));
    const retry = (kind: Failure['kind'], message: string, delay = 0) =>
      newMutationRetry<DeletedMessage>(failure('deleteMessage', kind, message), delay);
    if (typeof input?.id !== 'string' || !numericID.test(input.id))
      return branch('defect', 'VALIDATION', 'Invalid message ID');
    const token = await this.client.resolveToken(call);
    const exchange =
      typeof token === 'string'
        ? await this.client.send('DELETE', '/v1/messages/' + input.id, token, call.context.cancellationSignal)
        : token;
    if (exchange.error === 'credential')
      return branch('defect', 'AUTHENTICATION', 'Invalid connection credentials');
    if (exchange.error === 'request' || exchange.error === 'refresh')
      return retry('TRANSPORT', 'Hootsuite request failed');
    if (exchange.status === 429)
      return retry('RATE_LIMIT', 'Hootsuite rate limited deletion', exchange.retryAfterMs);
    if (exchange.status === 408 || exchange.status >= 500)
      return retry('AVAILABILITY', 'Hootsuite is temporarily unavailable', exchange.retryAfterMs);
    if (exchange.error) return retry('TRANSPORT', 'Incomplete deletion response');
    if (exchange.status === 200) {
      const document = parseJSON(exchange.body);
      if (!isObject(document) || Object.keys(document).length !== 1 || !isObject(document.data))
        return retry('PROTOCOL', 'Malformed deletion receipt');
    } else {
      if (!definiteMessageRefusal(exchange.status, exchange.body)) {
        return retry('AVAILABILITY', 'Unknown deletion outcome', exchange.retryAfterMs);
      }
      if (exchange.status !== 404)
        return branch('providerRejected', 'PROVIDER_REJECTION', 'Hootsuite rejected deletion');
    }
    return newMutationBranch('deleted', { id: input.id });
  }
}

function definiteMessageRefusal(status: number, body: Uint8Array): boolean {
  if (![400, 401, 403, 404, 411, 413, 414, 415, 422].includes(status)) return false;
  // Preserve the signed integer wire format before JavaScript rounds the provider code.
  function readCode(key: string, value: unknown, context?: { source?: string }): unknown {
    if (key !== 'code' || typeof value !== 'number') return value;
    const source = context?.source ?? '';
    if (!/^-?[0-9]{1,19}$/.test(source)) return undefinedCode;
    const code = BigInt(source);
    return code >= -(1n << 63n) && code < 1n << 63n ? code : undefinedCode;
  }
  const undefinedCode = Symbol('invalid Hootsuite error code');
  let document: unknown;
  try {
    document = JSON.parse(Buffer.from(body).toString('utf8'), readCode);
  } catch {
    return false;
  }
  if (!isObject(document) || Object.keys(document).length !== 1 || !Array.isArray(document.errors))
    return false;
  const errors: unknown[] = document.errors;
  const first = errors[0];
  return (
    isObject(first) &&
    typeof first.code === 'bigint' &&
    first.code !== 0n &&
    errors.every(
      (entry) =>
        entry === null || (isObject(entry) && (entry.code == null || typeof entry.code === 'bigint')),
    )
  );
}
