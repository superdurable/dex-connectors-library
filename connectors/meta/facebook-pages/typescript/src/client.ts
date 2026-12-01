// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { ReauthorizationRequiredError, SecretString, definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, newQueryBranch, newQueryRetry, type Call, type CallID, type CredentialProvider, type Failure, type Mutation, type MutationAttempt, type MutationDefinition, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { ConnectionNotSelectedError, CredentialBrokerRejectedError, ObjectNotFoundError } from '@superdurable/connectors-sdk/projectconfig';
import { BodyTooLargeError, isHeaderSafeCredential, parseRetryAfter, ProviderStalledError, ProviderTransportError, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { CheckpointError, DispatchNotAllowedError, InsufficientTimeError, newFence } from '@superdurable/connectors-sdk/singledispatch';
import { DeletePostDefinition, GetPostDefinition, ListPostsDefinition, PublishTextPostDefinition, UpdatePostDefinition } from './generated/definitions.js';
import { isCredentialMaterialError, type ChangedPost, type Config, type DeletePostInput, type Credentials, type GetPostInput, type ListPostsInput, type PagePostMetadata, type PagePostsPage, type PublishedPost, type PublishTextPostInput, type UpdatePostInput } from './generated/models.js';

const emptyPage = (): PagePostsPage => ({ posts: [], nextCursor: '' });
const emptyPost = (): PagePostMetadata => ({ id: '', message: '', createdTime: '', permalinkUrl: '' });
const emptyPublishedPost = (): PublishedPost => ({ postId: '' });
const numericID = /^[0-9]{1,40}$/;
const postID = /^[0-9]{1,40}(?:_[0-9]{1,40})?$/;

/** Optional provider transport for local tests and examples. */
export interface FacebookPagesClientOptions {
  /** One bounded provider request sender. */ send?: (request: ProviderRequest) => Promise<ProviderResponse>;
}

interface ProviderOutcome {
  body?: Uint8Array;
  branch?: string;
  failure?: Failure;
  retry?: boolean;
  retryAfterMs?: number;
}

/** Authenticated Meta client with call-time Page token resolution. */
export class FacebookPagesClient {
  private readonly baseUrl: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly sendRequest: (request: ProviderRequest) => Promise<ProviderResponse>;

  /** Validate configuration without contacting Meta. */
  constructor(config: Config, private readonly credentials: CredentialProvider<Credentials>, options: FacebookPagesClientOptions = {}) {
    if (!credentials) throw new TypeError('Facebook Pages credential source is required');
    this.baseUrl = validateBaseURL(config.baseUrl || 'https://graph.facebook.com/v25.0');
    this.timeoutMs = config.timeoutMs || 15_000;
    this.maxResponseBytes = config.maxResponseBytes || 1_048_576;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0) throw new TypeError('Meta timeout is invalid');
    if (!Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0) throw new TypeError('Meta response limit is invalid');
    this.sendRequest = options.send ?? sendProviderRequest;
  }

  /** Bind the Page feed Query. */ listPosts(): ListPostsOperation { return new ListPostsOperation(this); }
  /** Bind the post identity Query. */ getPost(): GetPostOperation { return new GetPostOperation(this); }
  /** Bind the Page publishing Mutation. */ publishTextPost(): PublishTextPostOperation {
    return new PublishTextPostOperation((call, input) => this.publishTextPostAttempt(call, input));
  }

  /** Bind the absolute message replacement. */
  updatePost(): UpdatePostOperation { return new UpdatePostOperation(this); }
  /** Bind the post deletion. */
  deletePost(): DeletePostOperation { return new DeletePostOperation(this); }

  private async publishTextPostAttempt(call: Call, input: PublishTextPostInput): Promise<MutationAttempt<PublishedPost>> {
    const operation = 'publishTextPost';
    const zero = emptyPublishedPost();
    if (!input || typeof input.pageId !== 'string' || !numericID.test(input.pageId) || typeof input.message !== 'string' || !input.message.trim() || Buffer.from(input.message, 'utf8').toString('utf8') !== input.message || Buffer.byteLength(input.message, 'utf8') > 65_536) {
      return newMutationBranch('defect', zero, {}, failure(operation, 'VALIDATION', 'Page ID or message is invalid'));
    }
    const operationMaxSends = definitionMaxSends(PublishTextPostDefinition);
    let fence: ReturnType<typeof newFence>;
    try { fence = newFence(call, PublishTextPostDefinition.stepDefaults.executeMethodTimeoutMs ?? 30_000, { maxSends: operationMaxSends }); }
    catch { return newMutationBranch('defect', zero, {}, failure(operation, 'LOCAL_DEFECT', 'Meta dispatch fence is unavailable')); }
    const decision = fence.decide();
    if (decision.kind === 'failClosed') return newMutationRetry(failure(operation, 'AVAILABILITY', 'Meta dispatch checkpoint is unreadable; no post was sent in this attempt'));
    if (decision.kind === 'readBackRequired' || decision.kind === 'readBackThenResendAllowed') {
      const savedPostId = decision.marker?.providerId ?? '';
      // Meta returned this ID only for a post it accepted, so the post is never resent.
      if (postID.test(savedPostId)) return newMutationBranch('published', { postId: savedPostId });
      if (decision.kind === 'readBackRequired') return newMutationUncertain(zero, failure(operation, 'TRANSPORT', 'an earlier attempt may have published the post, and the send cap is reached'));
    }
    const priorSendUpperBound = decision.priorSendUpperBound ?? 0;
    // This attempt's send would be the last one the cap allows when no further send remains.
    const canResendUnknownOutcome = priorSendUpperBound + 1 < effectiveMaxSends(call, operationMaxSends);
    // An earlier send may have published, so a refusal of a resend proves nothing.
    const hasPossibleEarlierSend = priorSendUpperBound > 0;
    const resendOrSelectUncertain = (kind: Failure['kind'], message: string, retryAfterMs = 0): MutationAttempt<PublishedPost> =>
      // The claim stays the last marker, so the next attempt counts this send.
      canResendUnknownOutcome ? newMutationRetry(failure(operation, kind, message), retryAfterMs) : newMutationUncertain(zero, failure(operation, kind, message));
    let accessToken: string;
    try {
      const resolved = await this.credentials.resolve(call, call.context.cancellationSignal);
      accessToken = resolved.pageAccessToken instanceof SecretString ? resolved.pageAccessToken.reveal() : '';
    } catch (error) { return localPublishFailure(fence, hasPossibleEarlierSend, isTerminalCredentialError(error), 'AUTHENTICATION', 'connection credentials are unavailable'); }
    if (!accessToken || !isHeaderSafeCredential(accessToken)) return localPublishFailure(fence, hasPossibleEarlierSend, true, 'AUTHENTICATION', 'connection credentials are invalid');
    const form = new URLSearchParams({ message: input.message }).toString();
    const request: ProviderRequest = {
      url: `${this.baseUrl}/${input.pageId}/feed`, method: 'POST',
      headers: { Accept: 'application/json', 'Content-Type': 'application/x-www-form-urlencoded', Authorization: `Bearer ${accessToken}`, 'User-Agent': 'Dex Connector (https://superdurable.io)' },
      body: Buffer.from(form), maxResponseBytes: this.maxResponseBytes, timeoutMs: this.timeoutMs,
      addressPolicy: this.baseUrl.startsWith('https://') ? 'publicHTTPS' : 'privateNetworkHTTP',
      signal: call.context.cancellationSignal,
    };
    let response: ProviderResponse;
    let isBodyReadable = true;
    try { response = await fence.dispatch(signal => this.sendRequest({ ...request, signal })); }
    catch (error) {
      // The Fence raises these before sending, including its AggregateError for a short window and a failed notSent.
      if (error instanceof CheckpointError || error instanceof InsufficientTimeError || error instanceof DispatchNotAllowedError || isFenceInsufficientTimeAggregateError(error)) return newMutationRetry(failure(operation, 'TRANSPORT', 'Meta dispatch was not started'));
      if (error instanceof ProviderTransportError && error.isProvablyNotSent) {
        try { await fence.recordCanResend(); }
        catch { /* A lost canResend checkpoint leaves the claim, which the next attempt counts. */ }
        return newMutationRetry(failure(operation, 'TRANSPORT', 'Meta could not be reached before sending'));
      }
      // Keep a status that arrived before the body failed, so an accepted post is never resent.
      const statusBeforeBodyFailure = error instanceof BodyTooLargeError || error instanceof ProviderTransportError || error instanceof ProviderStalledError ? error.status : undefined;
      if (statusBeforeBodyFailure === undefined) return resendOrSelectUncertain('TRANSPORT', 'Meta publish outcome is unknown');
      response = { status: statusBeforeBodyFailure, headers: (error as { headers?: ProviderResponse['headers'] }).headers ?? {}, body: new Uint8Array() };
      isBodyReadable = false;
    }
    if (response.body.length > this.maxResponseBytes) isBodyReadable = false;
    const status = response.status;
    const retryAfterMs = parseRetryAfter(headerValue(response.headers['retry-after']));
    // A Graph throttling code means Meta refused the post before processing it.
    const graphError = isBodyReadable && status >= 400 && status < 500 ? decodeGraphError(response.body) : undefined;
    const isRateLimited = status === 429 || graphError?.isThrottled === true;
    if (isRateLimited || status === 503) {
      try { await fence.recordCanResend(); }
      catch { return newMutationRetry(failure(operation, 'AVAILABILITY', 'Meta retry checkpoint is unavailable')); }
      const kind = isRateLimited ? 'RATE_LIMIT' : 'AVAILABILITY';
      return newMutationRetry(failure(operation, kind, 'Meta did not process the post'), retryAfterMs);
    }
    const acceptedPostId = isBodyReadable ? readPostID(response.body) : '';
    if (status >= 200 && status < 300) {
      // Meta accepted the post, so a resend could duplicate it.
      if (!isBodyReadable) return newMutationUncertain(zero, failure(operation, 'TRANSPORT', 'Meta accepted the post, but its response could not be read'));
      if (!acceptedPostId) return newMutationUncertain(zero, failure(operation, 'PROTOCOL', 'Meta accepted the post, but its response is malformed'));
      try { await fence.recordProviderId(acceptedPostId); }
      catch { /* A lost provider-ID checkpoint leaves the claim, which still counts this send. */ }
      return newMutationBranch('published', { postId: acceptedPostId });
    }
    // A body that reports a created post means a resend could duplicate it.
    if (acceptedPostId) return newMutationUncertain(zero, failure(operation, 'PROTOCOL', 'Meta returned a contradictory publish response'));
    // is_transient does not prove Meta skipped the post, so the outcome is unknown.
    if (graphError?.isTransient === true) return resendOrSelectUncertain('AVAILABILITY', 'Meta reported a transient error; the post may have been published', retryAfterMs);
    // An unreadable or oversized body cannot prove a refusal.
    if (isBodyReadable && definiteRefusalStatuses.has(status)) {
      const kind = status === 401 ? 'AUTHENTICATION' : status === 403 ? 'AUTHORIZATION' : 'PROVIDER_REJECTION';
      if (hasPossibleEarlierSend) return newMutationUncertain(zero, failure(operation, kind, `Meta rejected HTTP ${status}`));
      try { await fence.recordCanResend(); }
      catch { /* The branch is terminal, so a lost canResend checkpoint cannot cause a resend. */ }
      return newMutationBranch('providerRejected', zero, {}, failure(operation, kind, `Meta rejected HTTP ${status}`));
    }
    return resendOrSelectUncertain('AVAILABILITY', `Meta publish outcome is unknown after HTTP ${status}`, retryAfterMs);
  }

  /** Fetch one provider response and classify transport and HTTP failures. */
  async exchange(call: Call, operation: string, path: string, postChange?: { method: 'POST'; message: string } | { method: 'DELETE' }): Promise<ProviderOutcome> {
    let accessToken: string;
    try {
      const resolved = await this.credentials.resolve(call, call.context.cancellationSignal);
      accessToken = resolved.pageAccessToken instanceof SecretString ? resolved.pageAccessToken.reveal() : '';
    } catch (error) {
      if (!postChange && !isTerminalCredentialError(error)) return { retry: true, failure: failure(operation, 'AVAILABILITY', 'connection credentials are temporarily unavailable') };
      return { branch: 'defect', failure: failure(operation, 'AUTHENTICATION', 'connection credentials are unavailable or invalid') };
    }
    if (!accessToken || !isHeaderSafeCredential(accessToken)) return { branch: 'defect', failure: failure(operation, 'AUTHENTICATION', 'connection credentials are unavailable or invalid') };
    const form = postChange?.method === 'POST' ? Buffer.from(new URLSearchParams({ message: postChange.message }).toString()) : undefined;
    const request: ProviderRequest = {
      url: `${this.baseUrl}${path}`, method: postChange?.method ?? 'GET',
      headers: { Accept: 'application/json', Authorization: `Bearer ${accessToken}`, 'User-Agent': 'Dex Connector (https://superdurable.io)',
        ...(form ? { 'Content-Type': 'application/x-www-form-urlencoded' } : {}) },
      ...(form ? { body: form } : {}),
      maxResponseBytes: this.maxResponseBytes, timeoutMs: this.timeoutMs,
      addressPolicy: this.baseUrl.startsWith('https://') ? 'publicHTTPS' : 'privateNetworkHTTP',
      signal: call.context.cancellationSignal,
    };
    let response: ProviderResponse;
    let bodyIssue: Failure['kind'] | undefined;
    try { response = await this.sendRequest(request); }
    catch (error) {
      if (error instanceof BodyTooLargeError && error.status !== undefined) {
        response = { status: error.status, headers: error.headers ?? {}, body: new Uint8Array() };
        bodyIssue = 'RESPONSE_TOO_LARGE';
        if (!postChange && response.status === 200) return { branch: 'invalidResponse', failure: failure(operation, 'RESPONSE_TOO_LARGE', 'Meta response exceeded the configured limit') };
      } else if (postChange && (error instanceof ProviderTransportError || error instanceof ProviderStalledError) && error.status !== undefined) {
        response = { status: error.status, headers: error.headers ?? {}, body: new Uint8Array() };
        bodyIssue = 'TRANSPORT';
      } else return { retry: true, failure: failure(operation, 'TRANSPORT', 'Meta request failed') };
    }
    const status = response.status;
    const retryAfter = parseRetryAfter(headerValue(response.headers['retry-after']));
    if (Buffer.from(response.body).includes(accessToken)) return { branch: 'defect', failure: failure(operation, 'AUTHENTICATION', 'connection credentials are unavailable or invalid') };
    if (postChange) {
      if (response.body.length > this.maxResponseBytes) bodyIssue = 'RESPONSE_TOO_LARGE';
      return classifyPostChange(operation, response, retryAfter, postChange.method === 'DELETE', bodyIssue);
    }
    if (status === 429) return { retry: true, retryAfterMs: retryAfter, failure: failure(operation, 'RATE_LIMIT', 'Meta rate limited the request') };
    if (status === 408 || status >= 500) return { retry: true, retryAfterMs: retryAfter, failure: failure(operation, 'AVAILABILITY', 'Meta is temporarily unavailable') };
    const graphError = status >= 400 ? decodeGraphError(response.body) : undefined;
    if (graphError?.isThrottled) return { retry: true, retryAfterMs: retryAfter, failure: failure(operation, 'RATE_LIMIT', 'Meta rate limited the request') };
    if (graphError?.isTransient) return { retry: true, retryAfterMs: retryAfter, failure: failure(operation, 'AVAILABILITY', 'Meta reported a transient error') };
    if (status === 404) return { branch: 'notFound', failure: failure(operation, 'NOT_FOUND', 'Meta did not find the resource') };
    if (status !== 200) return { branch: 'providerRejected', failure: failure(operation, 'PROVIDER_REJECTION', `Meta rejected HTTP ${status}`) };
    if (response.body.length > this.maxResponseBytes) return { branch: 'invalidResponse', failure: failure(operation, 'RESPONSE_TOO_LARGE', 'Meta response exceeded the configured limit') };
    return { body: response.body };
  }
}

/** Publish one plain-text Page post through a durable dispatch fence. */
export class PublishTextPostOperation implements Mutation<PublishTextPostInput, PublishedPost> {
  /** Bind a client's single-dispatch publishing callback. */
  constructor(private readonly publish: (call: Call, input: PublishTextPostInput) => Promise<MutationAttempt<PublishedPost>>) {}
  /** Return the manifest-generated publishing contract. */ definition(): MutationDefinition { return PublishTextPostDefinition; }
  /** Record the stable Call ID; Meta does not deduplicate on this key. */ idempotencyKey(callID: CallID): string { return callID; }
  /** Publish once, returning uncertainty when the result cannot be confirmed. */ invoke(call: Call, input: PublishTextPostInput): Promise<MutationAttempt<PublishedPost>> { return this.publish(call, input); }
}

/** Read one Page feed page without comments or reactions. */
export class ListPostsOperation implements Query<ListPostsInput, PagePostsPage> {
  /** Bind the provider client. */ constructor(private readonly client: FacebookPagesClient) {}
  /** Return the manifest-generated contract. */ definition(): QueryDefinition { return ListPostsDefinition; }
  /** Read one feed page or select a Go-compatible optional branch. */
  async invoke(call: Call, input: ListPostsInput): Promise<QueryAttempt<PagePostsPage>> {
    if (!input || typeof input.pageId !== 'string' || !numericID.test(input.pageId) || (input.after !== undefined && (typeof input.after !== 'string' || input.after.length > 4096 || /[\r\n\0]/.test(input.after)))) {
      return terminal('listPosts', 'defect', 'VALIDATION', 'Page ID or cursor is invalid', emptyPage());
    }
    const query = new URLSearchParams({ fields: 'id,message,created_time,permalink_url', limit: '100' });
    if (input.after) query.set('after', input.after);
    const result = await this.client.exchange(call, 'listPosts', `/${input.pageId}/feed?${query}`);
    if (result.retry) return newQueryRetry(result.failure!, result.retryAfterMs);
    if (result.failure) return newQueryBranch(result.branch!, emptyPage(), {}, result.failure);
    const document = parseJSON(result.body!);
    if (!isObject(document) || !Array.isArray(document.data) || document.data.length > 100) return invalid('listPosts', emptyPage());
    const paging = document.paging ?? {};
    if (!isObject(paging)) return invalid('listPosts', emptyPage());
    const cursors = paging.cursors ?? {};
    if (!isObject(cursors)) return invalid('listPosts', emptyPage());
    const after = cursors.after ?? '';
    if (typeof after !== 'string' || after.length > 4096) return invalid('listPosts', emptyPage());
    const posts: PagePostMetadata[] = [];
    for (const item of document.data) {
      const post = projectPost(item);
      if (!post) return invalid('listPosts', emptyPage());
      posts.push(post);
    }
    return newQueryBranch('listed', { posts, nextCursor: after });
  }
}

/** Read one Page post's public metadata. */
export class GetPostOperation implements Query<GetPostInput, PagePostMetadata> {
  /** Bind the provider client. */ constructor(private readonly client: FacebookPagesClient) {}
  /** Return the manifest-generated contract. */ definition(): QueryDefinition { return GetPostDefinition; }
  /** Read post metadata or select a Go-compatible optional branch. */
  async invoke(call: Call, input: GetPostInput): Promise<QueryAttempt<PagePostMetadata>> {
    if (!input || typeof input.postId !== 'string' || !postID.test(input.postId)) return terminal('getPost', 'defect', 'VALIDATION', 'post ID is invalid', emptyPost());
    const query = new URLSearchParams({ fields: 'id,message,created_time,permalink_url' });
    const result = await this.client.exchange(call, 'getPost', `/${input.postId}?${query}`);
    if (result.retry) return newQueryRetry(result.failure!, result.retryAfterMs);
    if (result.failure) return newQueryBranch(result.branch!, emptyPost(), {}, result.failure);
    const post = projectPost(parseJSON(result.body!));
    if (!post) return invalid('getPost', emptyPost());
    return newQueryBranch('found', post);
  }
}

function projectPost(value: unknown): PagePostMetadata | undefined {
  if (!isObject(value) || typeof value.id !== 'string' || !postID.test(value.id)) return undefined;
  const message = value.message ?? '';
  const createdTime = value.created_time;
  const permalinkUrl = value.permalink_url ?? '';
  if (typeof message !== 'string' || typeof createdTime !== 'string' || !createdTime || typeof permalinkUrl !== 'string' || (permalinkUrl && !permalinkUrl.startsWith('https://'))) return undefined;
  return { id: value.id, message, createdTime, permalinkUrl };
}

function failure(operation: string, kind: Failure['kind'], message: string): Failure { return { provider: 'facebook-pages', operation, kind, message }; }
function terminal<Output>(operation: string, branch: string, kind: Failure['kind'], message: string, empty: Output): QueryAttempt<Output> { return newQueryBranch(branch, empty, {}, failure(operation, kind, message)); }
function invalid<Output>(operation: string, empty: Output): QueryAttempt<Output> { return terminal(operation, 'invalidResponse', 'PROTOCOL', 'Meta returned invalid JSON', empty); }
/** Decode Meta's Graph API error envelope; undefined means the body is not one. */
function decodeGraphError(body: Uint8Array): { code: number; isThrottled: boolean; isTransient: boolean } | undefined {
  const document = parseJSON(body);
  if (!isObject(document) || !isObject(document.error)) return undefined;
  const code = document.error.code ?? 0;
  const isTransient = document.error.is_transient ?? false;
  if (!Number.isSafeInteger(code) || typeof isTransient !== 'boolean') return undefined;
  const numericCode = code as number;
  // Meta documents these rate-limit codes, which Graph returns with HTTP 4xx.
  const isThrottled = [4, 17, 32, 341, 613].includes(numericCode) || (numericCode >= 80_000 && numericCode <= 80_014);
  return { code: numericCode, isThrottled, isTransient };
}
// Only these statuses prove Meta refused a post; other 4xx statuses leave the outcome unknown.
const definiteRefusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);
/** The Fence's own rule: a cap of 1 never resends, and otherwise an application override wins. */
function effectiveMaxSends(call: Call, operationMaxSends: number): number {
  return operationMaxSends >= 2 ? call.maxSendsOverride ?? operationMaxSends : 1;
}
/** Return the body's post ID, or empty when the body has no valid one. */
function readPostID(body: Uint8Array): string {
  const document = parseJSON(body);
  return isObject(document) && typeof document.id === 'string' && postID.test(document.id) ? document.id : '';
}
/** Select defect only when no earlier send may have published; afterwards a terminal failure selects uncertain. */
async function localPublishFailure(fence: ReturnType<typeof newFence>, hasPossibleEarlierSend: boolean, isTerminal: boolean, kind: Failure['kind'], message: string): Promise<MutationAttempt<PublishedPost>> {
  if (hasPossibleEarlierSend && isTerminal) return newMutationUncertain(emptyPublishedPost(), failure('publishTextPost', kind, `${message}; an earlier attempt may have published the post`));
  // notSent would hide the earlier possible send, so nothing is recorded.
  if (hasPossibleEarlierSend) return newMutationRetry(failure('publishTextPost', kind, `${message}; no post was sent in this attempt`));
  try { await fence.recordNotSent(); }
  catch { /* No claim was made, so a lost notSent checkpoint cannot count a send. */ }
  if (!isTerminal) return newMutationRetry(failure('publishTextPost', 'AVAILABILITY', `${message}; no post was sent`));
  return newMutationBranch('defect', emptyPublishedPost(), {}, failure('publishTextPost', kind, message));
}
/** Report a credential resolution failure that no retry fixes; broker outages and store reads are transient. */
function isTerminalCredentialError(error: unknown): boolean {
  return error instanceof ReauthorizationRequiredError || error instanceof ConnectionNotSelectedError || error instanceof CredentialBrokerRejectedError || error instanceof ObjectNotFoundError
    || isCredentialMaterialError(error);
}
function isObject(value: unknown): value is Record<string, unknown> { return typeof value === 'object' && value !== null && !Array.isArray(value); }
function parseJSON(body: Uint8Array): unknown { try { return JSON.parse(Buffer.from(body).toString('utf8')) as unknown; } catch { return undefined; } }
function headerValue(value: string | string[] | undefined): string { return Array.isArray(value) ? value[0] ?? '' : value ?? ''; }
/** Match only the Fence's pre-send AggregateError: too little time, and the notSent checkpoint failed. */
function isFenceInsufficientTimeAggregateError(error: unknown): boolean { return error instanceof AggregateError && error.errors.some(cause => cause instanceof InsufficientTimeError); }

/** Replace the complete message of a Facebook Page post. */
export class UpdatePostOperation implements Mutation<UpdatePostInput, ChangedPost> {
  /** Bind the Page client. */
  constructor(private readonly client: FacebookPagesClient) {}
  /** Return the generated replacement contract. */
  definition(): MutationDefinition { return UpdatePostDefinition; }
  /** Correlate repeat-safe updates through one Dex Call ID. */
  idempotencyKey(callId: CallID): string { return callId; }
  /** Validate the ID and UTF-8 message before replacing the text. */
  async invoke(call: Call, input: UpdatePostInput): Promise<MutationAttempt<ChangedPost>> {
    const operation = 'updatePost';
    if (!postID.test(input.postId) || !input.message.trim()
        || Buffer.from(input.message).toString('utf8') !== input.message || Buffer.byteLength(input.message) > 65_536) {
      return newMutationBranch('defect', { postId: '' }, {}, failure(operation, 'VALIDATION', 'post ID or message is invalid'));
    }
    const outcome = await this.client.exchange(call, operation, `/${input.postId}`, { method: 'POST', message: input.message });
    return postChangeAttempt(outcome, 'updated', input.postId);
  }
}

/** Delete one Facebook Page post by its Graph API identity. */
export class DeletePostOperation implements Mutation<DeletePostInput, ChangedPost> {
  /** Bind the Page client. */
  constructor(private readonly client: FacebookPagesClient) {}
  /** Return the generated deletion contract. */
  definition(): MutationDefinition { return DeletePostDefinition; }
  /** Correlate repeat-safe deletions through one Dex Call ID. */
  idempotencyKey(callId: CallID): string { return callId; }
  /** Validate the ID and delete the post. */
  async invoke(call: Call, input: DeletePostInput): Promise<MutationAttempt<ChangedPost>> {
    const operation = 'deletePost';
    if (!postID.test(input.postId)) {
      return newMutationBranch('defect', { postId: '' }, {}, failure(operation, 'VALIDATION', 'post ID is invalid'));
    }
    const outcome = await this.client.exchange(call, operation, `/${input.postId}`, { method: 'DELETE' });
    return postChangeAttempt(outcome, 'deleted', input.postId);
  }
}

function postChangeAttempt(outcome: ProviderOutcome, success: string, postId: string): MutationAttempt<ChangedPost> {
  if (outcome.retry && outcome.failure) return newMutationRetry(outcome.failure, outcome.retryAfterMs);
  if (outcome.branch) return newMutationBranch(outcome.branch, { postId: '' }, {}, outcome.failure);
  return newMutationBranch(success, { postId });
}

function classifyPostChange(
  operation: string, response: ProviderResponse, retryAfterMs: number, allowEmpty: boolean, bodyIssue?: Failure['kind'],
): ProviderOutcome {
  const { status, body } = response;
  if (status === 429) return postChangeRetry(operation, 'RATE_LIMIT', 'Meta rate limited the post change', retryAfterMs);
  if (status === 408 || status >= 500) return postChangeRetry(operation, 'AVAILABILITY', 'Meta post change outcome is not confirmed', retryAfterMs);
  if (status < 200 || status >= 300) {
    const graphError = status >= 400 && !bodyIssue ? decodeGraphError(body) : undefined;
    if (graphError?.isThrottled) return postChangeRetry(operation, 'RATE_LIMIT', 'Meta rate limited the post change', retryAfterMs);
    if (graphError?.isTransient) return postChangeRetry(operation, 'AVAILABILITY', 'Meta reported a transient error', retryAfterMs);
    if (graphError?.code && definiteRefusalStatuses.has(status)) {
      if (status === 404) return { branch: 'notFound', failure: failure(operation, 'NOT_FOUND', 'Meta did not find the post') };
      return { branch: 'providerRejected', failure: failure(operation, 'PROVIDER_REJECTION', `Meta rejected HTTP ${status}`) };
    }
    return postChangeRetry(operation, 'TRANSPORT', 'Meta post change outcome is unknown', retryAfterMs);
  }
  if (bodyIssue === 'RESPONSE_TOO_LARGE') return postChangeRetry(operation, bodyIssue, 'Meta write response exceeded the configured limit');
  if (bodyIssue) return postChangeRetry(operation, bodyIssue, 'Meta response was interrupted');
  if (allowEmpty && status === 204 && body.length === 0) return {};
  const decoded = parseJSON(body);
  if (!isObject(decoded) || decoded.success !== true) return postChangeRetry(operation, 'PROTOCOL', 'Meta write response did not confirm the result');
  return {};
}

function postChangeRetry(operation: string, kind: Failure['kind'], message: string, retryAfterMs = 0): ProviderOutcome {
  return { retry: true, failure: failure(operation, kind, message), retryAfterMs };
}
