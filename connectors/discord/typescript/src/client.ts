// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { BodyTooLargeError, MaxErrorBodyBytes, ProviderStalledError, ProviderTransportError, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { ReauthorizationRequiredError, SecretString, type Call, type CredentialProvider, type Failure, type ReceiptDraft } from '@superdurable/connectors-sdk';
import { ConnectionNotSelectedError, CredentialBrokerRejectedError, ObjectNotFoundError } from '@superdurable/connectors-sdk/projectconfig';
import { isCredentialMaterialError, type Config, type Credentials } from './generated/models.js';
import { ListGuildMembersOperation, BanGuildMemberOperation, KickGuildMemberOperation, AddGuildMemberRoleOperation, RemoveGuildMemberRoleOperation, TimeoutGuildMemberOperation, UnbanGuildMemberOperation, ListGuildChannelsOperation, CreateGuildChannelOperation, UpdateChannelOperation, DeleteChannelOperation, GetMessageOperation, DeleteMessageOperation } from './management.js';
import { AddReactionOperation, CreateMessageOperation, GetChannelOperation, ListChannelMessagesOperation } from './operations.js';

const defaultEndpoint = 'https://discord.com/api/v10';
const defaultMaxResponseBytes = 4_194_304;
const documentedCodes = new Set(['0', '10003', '10008', '10014', '20028', '30010', '40001', '40005', '50001', '50006', '50008', '50013', '50035', '50083', '90001']);
const notFoundCodes = new Set(['10003', '10008', '10014']);

/** Injectable sender for deterministic provider tests. */
export type DiscordRequestSender = (request: ProviderRequest) => Promise<ProviderResponse>;
/** Optional client dependencies. */
export interface DiscordClientOptions {
  /** Sender; omit for the SDK's bounded, no redirect transport. */
  send?: DiscordRequestSender;
  /** Clock for receipts and Retry-After. */
  now?: () => Date;
}
/** Classified provider failure. */
export interface ExchangeFailure {
  /** Retry or terminal outcome. */
  disposition: 'retry' | 'notFound' | 'rejected' | 'invalidResponse' | 'defect';
  /** Secret-safe failure. */
  failure: Failure;
  /** Delay before a Retry, in milliseconds. */
  retryAfterMs: number;
  /** Provider correlation, when a request was attempted. */
  receipt: ReceiptDraft;
}
/** Successful response or classified failure. */
export type ExchangeResult = { response: ProviderResponse } | { outcome: ExchangeFailure };
/** One fenced send, retaining only status, body, and transport evidence. */
export interface FencedExchange {
  /** HTTP status, or zero when no response arrived. */ status: number;
  /** Response headers. */ headers: ProviderResponse['headers'];
  /** Complete bounded response body. */ body: Uint8Array;
  /** Why the response is incomplete: no response, an oversized body, or a broken body. */ error?: 'request' | 'tooLarge' | 'read';
  /** Whether the request may have reached Discord. */ requestSent: boolean;
}

/** Authenticated Discord HTTP client with immutable configuration. */
export class DiscordClient {
  private readonly endpoint: string;
  private readonly maxResponseBytes: number;
  private readonly credentials: CredentialProvider<Credentials>;
  private readonly send: DiscordRequestSender;
  private readonly now: () => Date;

  /** Validate configuration without network access. */
  constructor(config: Config, credentials: CredentialProvider<Credentials>, options: DiscordClientOptions = {}) {
    if (!credentials) throw new TypeError('Discord credential source is required');
    this.endpoint = validateBaseURL(config.endpoint || defaultEndpoint);
    this.maxResponseBytes = config.maxResponseBytes || defaultMaxResponseBytes;
    if (!Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0) throw new TypeError('Discord maxResponseBytes must be positive');
    this.credentials = credentials;
    this.send = options.send ?? sendProviderRequest;
    this.now = options.now ?? (() => new Date());
  }

  /** Bind the channel query. */ getChannel(): GetChannelOperation { return new GetChannelOperation(this); }
  /** Bind the message page query. */ listChannelMessages(): ListChannelMessagesOperation { return new ListChannelMessagesOperation(this); }
  /** Bind the message creation mutation. */ createMessage(): CreateMessageOperation { return new CreateMessageOperation(this); }
  /** Bind the reaction mutation. */ addReaction(): AddReactionOperation { return new AddReactionOperation(this); }

  /** Build a nonsecret receipt. */
  receipt(call: Call, objectId: string): ReceiptDraft {
    return { callId: call.id, provider: 'discord', observedAt: this.now().toISOString(),
      ...(call.idempotencyKey ? { idempotencyKey: call.idempotencyKey } : {}),
      ...(objectId ? { providerObjectId: objectId } : {}) };
  }

  /** Bind the list guild members operation. */
  listGuildMembers(): ListGuildMembersOperation { return new ListGuildMembersOperation(this); }

  /** Bind the ban guild member operation. */
  banGuildMember(): BanGuildMemberOperation { return new BanGuildMemberOperation(this); }

  /** Bind the kick guild member operation. */
  kickGuildMember(): KickGuildMemberOperation { return new KickGuildMemberOperation(this); }

  /** Bind the add guild member role operation. */
  addGuildMemberRole(): AddGuildMemberRoleOperation { return new AddGuildMemberRoleOperation(this); }

  /** Bind the remove guild member role operation. */
  removeGuildMemberRole(): RemoveGuildMemberRoleOperation { return new RemoveGuildMemberRoleOperation(this); }

  /** Bind the timeout guild member operation. */
  timeoutGuildMember(): TimeoutGuildMemberOperation { return new TimeoutGuildMemberOperation(this); }

  /** Bind the unban guild member operation. */
  unbanGuildMember(): UnbanGuildMemberOperation { return new UnbanGuildMemberOperation(this); }

  /** Bind the list guild channels operation. */
  listGuildChannels(): ListGuildChannelsOperation { return new ListGuildChannelsOperation(this); }

  /** Bind the create guild channel operation. */
  createGuildChannel(): CreateGuildChannelOperation { return new CreateGuildChannelOperation(this); }

  /** Bind the update channel operation. */
  updateChannel(): UpdateChannelOperation { return new UpdateChannelOperation(this); }

  /** Bind the delete channel operation. */
  deleteChannel(): DeleteChannelOperation { return new DeleteChannelOperation(this); }

  /** Bind the get message operation. */
  getMessage(): GetMessageOperation { return new GetMessageOperation(this); }

  /** Bind the delete message operation. */
  deleteMessage(): DeleteMessageOperation { return new DeleteMessageOperation(this); }

  /** Resolve the current bot token, or classify why no request can be sent. */
  async resolveBotToken(call: Call, operation: string): Promise<{ token: string } | { outcome: ExchangeFailure }> {
    let credentials: Credentials;
    try {
      credentials = await this.credentials.resolve(call, call.context.cancellationSignal);
    } catch (error) {
      if (error instanceof ReauthorizationRequiredError) return { outcome: this.failure('rejected', operation, 'AUTHENTICATION', 'the Discord connection must be authorized again') };
      if (error instanceof ObjectNotFoundError || error instanceof ConnectionNotSelectedError || error instanceof CredentialBrokerRejectedError || isCredentialMaterialError(error))
        return { outcome: this.failure('defect', operation, 'AUTHENTICATION', 'Discord connection credentials are unavailable or invalid') };
      // Nothing reached Discord, so a transient credential failure retries.
      return { outcome: this.failure('retry', operation, 'AVAILABILITY', 'Discord connection credentials are temporarily unavailable') };
    }
    const token = credentials.botToken instanceof SecretString ? credentials.botToken.reveal() : '';
    if (!token || !isHeaderSafeCredential(token)) return { outcome: this.failure('defect', operation, 'AUTHENTICATION', 'Discord connection credentials are unavailable or invalid') };
    return { token };
  }

  /**
   * Send one fenced request once, keeping a broken or oversized body apart from proof that
   * nothing was sent. A status that arrived before the body failed is kept.
   */
  async sendFenced(path: string, token: string, body: Uint8Array, signal: AbortSignal): Promise<FencedExchange> {
    return this.sendOnce('POST', path, token, body, signal);
  }

  /** Read one accepted message by its path once, with the same evidence as a fenced send. */
  async readAcceptedMessage(path: string, token: string, signal: AbortSignal): Promise<FencedExchange> {
    return this.sendOnce('GET', path, token, undefined, signal);
  }

  private async sendOnce(method: string, path: string, token: string, body: Uint8Array | undefined, signal: AbortSignal): Promise<FencedExchange> {
    try {
      const response = await this.send({ url: this.endpoint + path, method, headers: this.headers(token, body !== undefined), ...(body ? { body } : {}),
        maxResponseBytes: Math.max(this.maxResponseBytes, MaxErrorBodyBytes), addressPolicy: this.addressPolicy(), timeoutMs: 25_000, signal });
      const isSuccess = response.status >= 200 && response.status < 300;
      // Go and Python cut an error body at 64 KiB, so a longer one cannot prove a refusal.
      if (response.body.length > (isSuccess ? this.maxResponseBytes : MaxErrorBodyBytes))
        return { status: response.status, headers: response.headers, body: new Uint8Array(), error: 'tooLarge', requestSent: true };
      return { status: response.status, headers: response.headers, body: response.body, requestSent: true };
    } catch (error) {
      if (error instanceof BodyTooLargeError && error.status !== undefined)
        return { status: error.status, headers: error.headers ?? {}, body: new Uint8Array(), error: 'tooLarge', requestSent: true };
      if ((error instanceof ProviderTransportError && !error.isProvablyNotSent || error instanceof ProviderStalledError) && error.status !== undefined && error.status >= 100)
        return { status: error.status, headers: error.headers ?? {}, body: new Uint8Array(), error: 'read', requestSent: true };
      const requestSent = !(error instanceof ProviderTransportError && error.isProvablyNotSent);
      return { status: 0, headers: {}, body: new Uint8Array(), error: 'request', requestSent };
    }
  }

  /** Classify one non-2xx Discord answer by status and documented error code. */
  classifyErrorResponse(operation: string, response: ProviderResponse, receipt: ReceiptDraft): ExchangeFailure {
    return this.classify(operation, response, receipt);
  }

  /** Resolve credentials, perform one exchange, and classify its outcome. */
  async exchange(call: Call, operation: string, method: string, path: string, objectId: string, body?: unknown): Promise<ExchangeResult> {
    const resolution = await this.resolveBotToken(call, operation);
    if ('outcome' in resolution) return resolution;
    const token = resolution.token;
    let encoded: Uint8Array | undefined;
    try { if (body !== undefined) encoded = Buffer.from(JSON.stringify(body), 'utf8'); }
    catch { return { outcome: this.failure('defect', operation, 'LOCAL_DEFECT', `${operation} request could not be encoded`) }; }
    const receipt = this.receipt(call, objectId);
    let response: ProviderResponse;
    try {
      response = await this.send({ url: this.endpoint + path, method, headers: this.headers(token, encoded !== undefined),
        ...(encoded ? { body: encoded } : {}), maxResponseBytes: Math.max(this.maxResponseBytes, MaxErrorBodyBytes),
        addressPolicy: this.addressPolicy(), timeoutMs: 25_000, signal: call.context.cancellationSignal });
    } catch (error) {
      if (error instanceof BodyTooLargeError) {
        if (error.status !== undefined && (error.status < 200 || error.status >= 300)) {
          const outcome = this.classify(operation, { status: error.status, headers: error.headers ?? {}, body: Buffer.alloc(0) }, receipt);
          if (method !== 'GET' && outcome.disposition !== 'retry')
            return { outcome: this.failure('retry', operation, 'AVAILABILITY', 'Discord write outcome is unknown', receipt) };
          return { outcome };
        }
        return { outcome: this.failure('invalidResponse', operation, 'RESPONSE_TOO_LARGE', 'Discord response exceeds the configured size limit', receipt) };
      }
      return { outcome: this.failure('retry', operation, 'TRANSPORT', 'Discord did not return a complete response', receipt) };
    }
    if (response.status >= 200 && response.status < 300) {
      if (response.body.length > this.maxResponseBytes) return { outcome: this.failure('invalidResponse', operation, 'RESPONSE_TOO_LARGE', 'Discord response exceeds the configured size limit', receipt) };
      return { response };
    }
    const outcome = this.classify(operation, response, receipt);
    if (method !== 'GET' && outcome.disposition !== 'retry' && !definiteWriteRefusal(response.body))
      return { outcome: this.failure('retry', operation, 'AVAILABILITY', 'Discord write outcome is unknown', receipt) };
    return { outcome };

  }

  private headers(token: string, hasBody: boolean): Record<string, string> {
    return { Accept: 'application/json', Authorization: `Bot ${token}`, 'User-Agent': 'DiscordBot (https://github.com/superdurable/dex-connectors-library, 0.1.0)', ...(hasBody ? { 'Content-Type': 'application/json' } : {}) };
  }

  private addressPolicy(): ProviderRequest['addressPolicy'] {
    return this.endpoint === defaultEndpoint ? 'publicHTTPS' : 'privateNetworkHTTP';
  }

  private classify(operation: string, response: ProviderResponse, receipt: ReceiptDraft): ExchangeFailure {
    const status = response.status;
    const code = readErrorCode(response.body);
    const detail = code ? `, code ${code}` : '';
    const retryAfter = parseRetryAfter(header(response, 'retry-after'), this.now());
    if (status === 429) return this.failure('retry', operation, 'RATE_LIMIT', 'Discord rate limited the request', receipt, rateLimitDelay(response.body, retryAfter));
    if (status === 408 || status >= 500) return this.failure('retry', operation, 'AVAILABILITY', `Discord is temporarily unavailable (HTTP ${status}${detail})`, receipt, retryAfter);
    if (status === 401) return this.failure('rejected', operation, 'AUTHENTICATION', `Discord rejected the bot token (HTTP 401${detail})`, receipt);
    if (status === 403) return this.failure('rejected', operation, 'AUTHORIZATION', `Discord denied access: check that the bot is in the server and has the channel permissions (HTTP 403${detail})`, receipt);
    if (status === 404 && (!code || notFoundCodes.has(code))) return this.failure('notFound', operation, 'NOT_FOUND', `Discord found no such channel, message, or emoji (HTTP 404${detail})`, receipt);
    if (status === 400 || status === 413) return this.failure('rejected', operation, 'VALIDATION', `Discord rejected the request as invalid (HTTP ${status}${detail})`, receipt);
    if ([404, 411, 414, 415, 422].includes(status)) return this.failure('rejected', operation, 'PROVIDER_REJECTION', `Discord rejected the request (HTTP ${status}${detail})`, receipt);
    // A redirect or unlisted status proves nothing, so the request is retried.
    return this.failure('retry', operation, 'AVAILABILITY', `Discord answered with an unexpected status (HTTP ${status}${detail})`, receipt);
  }

  private failure(disposition: ExchangeFailure['disposition'], operation: string, kind: Failure['kind'], message: string, receipt: ReceiptDraft = {}, retryAfterMs = 0): ExchangeFailure {
    return { disposition, failure: { kind, provider: 'discord', operation, message }, receipt, retryAfterMs };
  }
}

function header(response: ProviderResponse, name: string): string {
  const value = response.headers[name] ?? response.headers[name.toLowerCase()];
  return Array.isArray(value) ? (value[0] ?? '') : (value ?? '');
}
function readErrorCode(body: Uint8Array): string {
  if (body.length > 65_536) return '';
  try {
    const decoded: unknown = JSON.parse(Buffer.from(body).toString('utf8'));
    if (!decoded || typeof decoded !== 'object' || !('code' in decoded)) return '';
    const code = (decoded as { code: unknown }).code;
    const text = typeof code === 'number' && Number.isInteger(code) ? String(code) : typeof code === 'string' && /^-?\d+$/.test(code) ? code : '';
    return documentedCodes.has(text) ? text : '';
  } catch { return ''; }
}
function definiteWriteRefusal(body: Uint8Array): boolean {
  if (!readErrorCode(body)) return false;
  try {
    const fields = JSON.parse(Buffer.from(body).toString('utf8')) as object;
    return ['id', 'message_id', 'channel_id', 'guild_id'].every(field => !Object.hasOwn(fields, field));
  } catch { return false; }
}

function rateLimitDelay(body: Uint8Array, fallback: number): number {
  try {
    const decoded: unknown = JSON.parse(Buffer.from(body).toString('utf8'));
    if (decoded && typeof decoded === 'object' && 'retry_after' in decoded) {
      const seconds = (decoded as { retry_after: unknown }).retry_after;
      if (typeof seconds === 'number' && Number.isFinite(seconds) && seconds > 0) return Math.ceil(Math.min(seconds, 3_600) * 1000);
    }
  } catch { /* A malformed body leaves the header delay authoritative. */ }
  return fallback;
}
