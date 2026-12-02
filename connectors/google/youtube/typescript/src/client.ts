// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { BodyTooLargeError, ProviderStalledError, ProviderTransportError, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { ManifestCredentialRefreshDriver } from '@superdurable/connectors-sdk/oauthtoken';
import { ConnectionNotSelectedError, CredentialBrokerRejectedError, ObjectNotFoundError } from '@superdurable/connectors-sdk/projectconfig';
import { ReauthorizationRequiredError, resolveCredential, resolveCredentialAfterRejection, type Call } from '@superdurable/connectors-sdk';
import { CheckpointError, DispatchNotAllowedError, InsufficientTimeError, type Fence } from '@superdurable/connectors-sdk/singledispatch';
import { Authorization, CredentialFields } from './generated/refresh.js';
import { decodeSignedInteger, isCredentialMaterialError, parseJSONNumberTokens, type Config, type CredentialSource, type Credentials } from './generated/models.js';
import { SearchVideosOperation, GetVideoOperation, GetChannelOperation, ListPlaylistItemsOperation, AddPlaylistItemOperation } from './operations.js';
import * as management from './operations.js';

const defaultEndpoint = 'https://www.googleapis.com/youtube/v3';
const defaultResponseBytes = 4_194_304;
const defaultTimeoutMs = 25_000;

/** Inject a provider transport for deterministic tests. */
export interface YouTubeClientOptions { send?: (request: ProviderRequest) => Promise<ProviderResponse>; now?: () => Date; }
/** One provider exchange. `isErrorBodyTooLarge` marks a non-2xx body dropped for its size. */
export interface YouTubeResponse { status: number; headers: ProviderResponse['headers']; body: Uint8Array; isTooLarge: boolean; isErrorBodyTooLarge?: boolean; }
/**
 * One classified provider exchange. A fenced write reports `retryUnprocessed` only when YouTube
 * provably did not act on it, `writeUnconfirmed` when it may have taken effect, and
 * `acceptedUnreadable` when YouTube accepted it, such as a 2xx whose body could not be read or a
 * response that names an item ID. `isTransientCredentialFailure` marks credentials that could not
 * be resolved or refreshed without a revoked grant.
 */
export class YouTubeExchangeError extends Error {
  constructor(readonly disposition: 'retry' | 'retryUnprocessed' | 'writeUnconfirmed' | 'acceptedUnreadable' | 'quotaExhausted' | 'notFound' | 'providerRejected' | 'invalidResponse' | 'defect', readonly kind: string, message: string, readonly response?: YouTubeResponse, readonly retryAfterMs = 0, readonly isTransientCredentialFailure = false, readonly isUnknownWriteOutcome = false) { super(message); }
}

/** YouTube API client using the generated OAuth refresh declaration. */
export class YouTubeClient {
  readonly endpoint: string;
  readonly maxResponseBytes: number;
  readonly timeoutMs: number;
  readonly now: () => Date;
  private readonly send: (request: ProviderRequest) => Promise<ProviderResponse>;
  private readonly refreshDriver = new ManifestCredentialRefreshDriver<Credentials>({ providerName: 'YouTube', auth: Authorization, credentialFields: CredentialFields });

  /** Validate the connection and bind host-owned renewable credentials. */
  constructor(config: Config & { timeoutMs?: number }, readonly credentials: CredentialSource, options: YouTubeClientOptions = {}) {
    if (!credentials) throw new TypeError('YouTube credential source is required');
    this.endpoint = validateBaseURL(config.endpoint || defaultEndpoint);
    this.maxResponseBytes = config.maxResponseBytes || defaultResponseBytes;
    this.timeoutMs = config.timeoutMs || defaultTimeoutMs;
    if (!Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0) throw new TypeError('YouTube maxResponseBytes must be positive');
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0) throw new TypeError('YouTube timeout must be positive');
    this.send = options.send ?? sendProviderRequest;
    this.now = options.now ?? (() => new Date());
  }

  /** Bind the search query. */ searchVideos() { return new SearchVideosOperation(this); }
  /** Bind the video query. */ getVideo() { return new GetVideoOperation(this); }
  /** Bind the channel query. */ getChannel() { return new GetChannelOperation(this); }
  /** Bind the playlist query. */ listPlaylistItems() { return new ListPlaylistItemsOperation(this); }
  /** Bind the playlist mutation. */ addPlaylistItem() { return new AddPlaylistItemOperation(this); }

  /** Bind the listChannels operation. */
  listChannels(): management.ListChannelsOperation { return new management.ListChannelsOperation(this); }

  /** Bind the updateChannel operation. */
  updateChannel(): management.UpdateChannelOperation { return new management.UpdateChannelOperation(this); }

  /** Bind the listVideos operation. */
  listVideos(): management.ListVideosOperation { return new management.ListVideosOperation(this); }

  /** Bind the listVideoCategories operation. */
  listVideoCategories(): management.ListVideoCategoriesOperation { return new management.ListVideoCategoriesOperation(this); }

  /** Bind the rateVideo operation. */
  rateVideo(): management.RateVideoOperation { return new management.RateVideoOperation(this); }

  /** Bind the deleteVideo operation. */
  deleteVideo(): management.DeleteVideoOperation { return new management.DeleteVideoOperation(this); }

  /** Bind the updateVideo operation. */
  updateVideo(): management.UpdateVideoOperation { return new management.UpdateVideoOperation(this); }

  /** Bind the createPlaylist operation. */
  createPlaylist(): management.CreatePlaylistOperation { return new management.CreatePlaylistOperation(this); }

  /** Bind the getPlaylistItem operation. */
  getPlaylistItem(): management.GetPlaylistItemOperation { return new management.GetPlaylistItemOperation(this); }

  /** Bind the deletePlaylistItem operation. */
  deletePlaylistItem(): management.DeletePlaylistItemOperation { return new management.DeletePlaylistItemOperation(this); }

  /** Bind the getPlaylist operation. */
  getPlaylist(): management.GetPlaylistOperation { return new management.GetPlaylistOperation(this); }

  /** Bind the listPlaylists operation. */
  listPlaylists(): management.ListPlaylistsOperation { return new management.ListPlaylistsOperation(this); }

  /** Bind the updatePlaylist operation. */
  updatePlaylist(): management.UpdatePlaylistOperation { return new management.UpdatePlaylistOperation(this); }

  /** Bind the deletePlaylist operation. */
  deletePlaylist(): management.DeletePlaylistOperation { return new management.DeletePlaylistOperation(this); }

  /** Send one request, resolving and refreshing credentials as the host requires; a write fence sends it at most once. */
  async exchange(call: Call, operation: string, path: string, query: Record<string, string>, requiresManage = false, body?: string, writeFence?: Fence, method = body === undefined ? 'GET' : 'POST'): Promise<YouTubeResponse> {
    let credentials: Credentials;
    try { credentials = await resolveCredential(this.credentials, call, this.refreshDriver, call.context.cancellationSignal); }
    catch (error) {
      if (isTerminalCredentialError(error)) throw new YouTubeExchangeError('providerRejected', 'AUTHENTICATION', 'the YouTube connection must be authorized again');
      throw new YouTubeExchangeError('retry', 'AUTHENTICATION', 'YouTube connection credentials are temporarily unavailable', undefined, 0, true);
    }
    if (!credentials.accessToken || !isHeaderSafeCredential(credentials.accessToken.reveal())) throw new YouTubeExchangeError('defect', 'AUTHENTICATION', 'YouTube connection credentials are unavailable or invalid');
    if (requiresManage && credentials.authMethodId !== 'google-oauth-manage') throw new YouTubeExchangeError('providerRejected', 'AUTHORIZATION', `${operation} requires a YouTube connection authorized with the google-oauth-manage method and its youtube scope`);
    const encoded = Object.keys(query).sort((left, right) => Buffer.compare(Buffer.from(left), Buffer.from(right))).map(key => `${goQueryEscape(key)}=${goQueryEscape(query[key]!)}`).join('&');
    const url = `${this.endpoint}${path}${encoded ? `?${encoded}` : ''}`;
    if (!writeFence) return this.sendAndClassify(call, operation, method, url, credentials, body, call.context.cancellationSignal, false);
    try { return await writeFence.dispatch(signal => this.sendAndClassify(call, operation, method, url, credentials, body, signal, true)); }
    catch (error) {
      if (error instanceof CheckpointError || error instanceof InsufficientTimeError || error instanceof DispatchNotAllowedError || error instanceof AggregateError)
        throw new YouTubeExchangeError('retry', 'TRANSPORT', 'the YouTube insert was not started');
      throw error;
    }
  }

  /**
   * Send once, resending after one refreshed 401, and classify the response. A fenced write retries as
   * unprocessed only after a rate-limit refusal, 503, or a connection that never opened; any other failure may have
   * applied it. A 2xx whose body cannot be read is accepted and never resent.
   */
  private async sendAndClassify(call: Call, operation: string, method: string, url: string, initialCredentials: Credentials, body: string | undefined, signal: AbortSignal, isFencedWrite: boolean): Promise<YouTubeResponse> {
    let credentials = initialCredentials;
    let response = await this.request(method, url, credentials.accessToken.reveal(), body, signal, isFencedWrite);
    if (response.status === 401 && operation !== 'createPlaylist' && 'resolveAfterRejection' in this.credentials) {
      try {
        credentials = await resolveCredentialAfterRejection(this.credentials, call, this.refreshDriver, call.context.cancellationSignal);
        response = await this.request(method, url, credentials.accessToken.reveal(), body, signal, isFencedWrite);
      } catch (error) {
        if (error instanceof YouTubeExchangeError) throw error;
        if (isTerminalCredentialError(error)) throw new YouTubeExchangeError('providerRejected', 'AUTHENTICATION', 'the YouTube connection must be authorized again');
        throw new YouTubeExchangeError('retry', 'AUTHENTICATION', 'YouTube connection credentials are temporarily unavailable', undefined, 0, true);
      }
    }
    if (response.isTooLarge) throw new YouTubeExchangeError(isFencedWrite ? 'acceptedUnreadable' : 'invalidResponse', 'RESPONSE_TOO_LARGE', 'YouTube response exceeds the configured size limit', response);
    if (response.status >= 200 && response.status < 300) return response;
    const classified = classifyError(response, operation, this.now());
    if (!isFencedWrite) {
      if (method !== 'GET' && !definiteYouTubeRefusal(response)) {
        throw new YouTubeExchangeError(classified.disposition, classified.kind, classified.message,
          response, classified.retryAfterMs, false, true);
      }
      throw classified;
    }
    // An item ID contradicts any other status, so YouTube stored the insert; it is read back, never resent.
    if (insertedItemID(response.body)) throw new YouTubeExchangeError('acceptedUnreadable', classified.kind, classified.message, response);
    if (classified.disposition === 'retry') {
      const isUnprocessed = classified.kind === 'RATE_LIMIT' || response.status === 503;
      throw new YouTubeExchangeError(isUnprocessed ? 'retryUnprocessed' : 'writeUnconfirmed', classified.kind, classified.message, response, classified.retryAfterMs);
    }
    // Any other status, such as 409, a redirect, or an unlisted 4xx, may follow an applied insert,
    // and an oversized refusal body might hide an item ID.
    if (classified.disposition !== 'quotaExhausted' && (operation === 'addPlaylistItem' ? !definiteRefusalStatuses.has(response.status) || response.isErrorBodyTooLarge
      : !definiteYouTubeRefusal(response)))
      throw new YouTubeExchangeError('writeUnconfirmed', classified.kind, classified.message, response);
    throw classified;
  }

  private async request(method: string, url: string, token: string, body: string | undefined, signal: AbortSignal, isFencedWrite: boolean): Promise<YouTubeResponse> {
    const request: ProviderRequest = { url, method, headers: { Accept: 'application/json', Authorization: `Bearer ${token}`, ...(body === undefined ? {} : { 'Content-Type': 'application/json' }) }, ...(body === undefined ? {} : { body: new TextEncoder().encode(body) }), addressPolicy: this.endpoint.startsWith('https://') ? 'publicHTTPS' : 'privateNetworkHTTP', maxResponseBytes: this.maxResponseBytes, timeoutMs: this.timeoutMs, signal };
    try { return { ...(await this.send(request)), isTooLarge: false }; }
    catch (error) {
      if (error instanceof BodyTooLargeError && error.status !== undefined && error.headers !== undefined) {
        if (error.status < 200 || error.status >= 300) return { status: error.status, headers: error.headers, body: new Uint8Array(), isTooLarge: false, isErrorBodyTooLarge: true };
        return { status: error.status, headers: error.headers, body: new Uint8Array(), isTooLarge: true };
      }
      if (isFencedWrite && error instanceof ProviderTransportError && error.isProvablyNotSent) throw new YouTubeExchangeError('retryUnprocessed', 'TRANSPORT', 'YouTube could not be reached before sending');
      const statusBeforeFailure = error instanceof ProviderTransportError || error instanceof ProviderStalledError ? error.status : undefined;
      if (isFencedWrite && statusBeforeFailure !== undefined && statusBeforeFailure >= 200 && statusBeforeFailure < 300)
        throw new YouTubeExchangeError('acceptedUnreadable', 'TRANSPORT', 'YouTube accepted the insert but its response body could not be read');
      throw new YouTubeExchangeError(isFencedWrite ? 'writeUnconfirmed' : 'retry', 'TRANSPORT', 'YouTube did not return a complete response');
    }
  }
}

// Only these statuses prove YouTube refused a write; every other status is an unknown outcome.
const definiteRefusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);

function definiteYouTubeRefusal(response: YouTubeResponse): boolean {
  if (response.isErrorBodyTooLarge) return false;
  try {
    const envelope = parseJSONNumberTokens(new TextDecoder('utf-8', { fatal: true }).decode(response.body)) as {
      error?: { code?: unknown; errors?: { reason?: unknown }[] }
    };
    if (Object.keys(envelope).length !== 1 || !envelope.error || decodeSignedInteger(envelope.error.code) !== response.status ||
      !Array.isArray(envelope.error.errors)) return false;
    const reason = envelope.error.errors[0]?.reason;
    return typeof reason === 'string' && reason !== '' &&
      (definiteRefusalStatuses.has(response.status) || reason === 'quotaExceeded' || reason === 'dailyLimitExceeded');
  } catch { return false; }
}

/** Return the playlist item ID an error response still carries, whatever its other fields hold. */
export function insertedItemID(body: Uint8Array | undefined): string {
  if (!body) return '';
  try {
    const value = JSON.parse(new TextDecoder().decode(body)) as unknown;
    if (!value || typeof value !== 'object' || Array.isArray(value)) return '';
    const id = (value as Record<string, unknown>).id;
    return typeof id === 'string' ? id : '';
  } catch { return ''; }
}

/** Encode one query component exactly as Go url.QueryEscape. */
export function goQueryEscape(value: string): string { return encodeURIComponent(value).replace(/[!'()*]/g, character => `%${character.charCodeAt(0).toString(16).toUpperCase()}`).replace(/%20/g, '+'); }

/** Report a resolve failure that only reconnection repairs; any other one is transient. */
function isTerminalCredentialError(error: unknown): boolean {
  return error instanceof ReauthorizationRequiredError || error instanceof ObjectNotFoundError ||
    error instanceof ConnectionNotSelectedError || error instanceof CredentialBrokerRejectedError || isCredentialMaterialError(error);
}

function header(response: YouTubeResponse, name: string): string {
  const value = response.headers[name.toLowerCase()];
  return Array.isArray(value) ? value[0] ?? '' : value ?? '';
}
const documentedReasons = new Set(['quotaExceeded', 'dailyLimitExceeded', 'rateLimitExceeded', 'userRateLimitExceeded', 'forbidden', 'insufficientPermissions', 'authError', 'invalidCredentials', 'badRequest', 'invalidParameter', 'videoNotFound', 'playlistNotFound', 'channelNotFound', 'playlistItemsNotAccessible', 'playlistContainsMaximumNumberOfVideos', 'manualSortRequired', 'videoAlreadyInPlaylist', 'backendError', 'notFound', 'youtubeSignupRequired']);
function classifyError(response: YouTubeResponse, _operation: string, now: Date): YouTubeExchangeError {
  let reason = '';
  try { const parsed = JSON.parse(new TextDecoder().decode(response.body)) as { error?: { errors?: { reason?: unknown }[] } }; const candidate = parsed.error?.errors?.[0]?.reason; if (typeof candidate === 'string' && documentedReasons.has(candidate)) reason = candidate; } catch { /* An unreadable error body cannot alter status classification. */ }
  const detail = reason ? `, ${reason}` : '';
  const status = response.status;
  const retryAfterMs = parseRetryAfter(header(response, 'retry-after'), now);
  if (reason === 'quotaExceeded' || reason === 'dailyLimitExceeded') return new YouTubeExchangeError('quotaExhausted', 'QUOTA_EXHAUSTED', `the project's daily YouTube Data API quota is spent (HTTP ${status}${detail})`, response);
  if (status === 429 || reason === 'rateLimitExceeded' || reason === 'userRateLimitExceeded') return new YouTubeExchangeError('retry', 'RATE_LIMIT', `YouTube rate limited the request (HTTP ${status}${detail})`, response, retryAfterMs);
  if (status === 408 || (status >= 500 && status !== 501)) return new YouTubeExchangeError('retry', 'AVAILABILITY', `YouTube is temporarily unavailable (HTTP ${status}${detail})`, response, retryAfterMs);
  if (status === 401) return new YouTubeExchangeError('providerRejected', 'AUTHENTICATION', `Google rejected the access token after one refresh (HTTP 401${detail})`, response);
  if (status === 404) return new YouTubeExchangeError('notFound', 'NOT_FOUND', `YouTube found no such video, channel, or playlist (HTTP 404${detail})`, response);
  if (status === 403) return new YouTubeExchangeError('providerRejected', 'AUTHORIZATION', `YouTube denied access: check the youtube scope and that the account owns the playlist (HTTP 403${detail})`, response);
  if (status === 400 || status === 409) return new YouTubeExchangeError('providerRejected', 'VALIDATION', `YouTube rejected the request as invalid (HTTP ${status}${detail})`, response);
  if (status >= 300 && status < 400) return new YouTubeExchangeError('providerRejected', 'PROTOCOL', `YouTube redirected the request (HTTP ${status})`, response);
  return new YouTubeExchangeError('providerRejected', 'PROVIDER_REJECTION', `YouTube rejected the request (HTTP ${status}${detail})`, response);
}
