// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  ReauthorizationRequiredError, definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, newQueryBranch,
  newQueryRetry, type Call, type CredentialProvider, type Failure, type Mutation, type MutationAttempt,
  type Query, type QueryAttempt,
} from '@superdurable/connectors-sdk';
import { ConnectionNotSelectedError, CredentialBrokerRejectedError, ObjectNotFoundError } from '@superdurable/connectors-sdk/projectconfig';
import {
  BodyTooLargeError, ProviderStalledError, ProviderTransportError, parseRetryAfter, sendProviderRequest, validateBaseURL,
  type ProviderRequest, type ProviderResponse,
} from '@superdurable/connectors-sdk/providerhttp';
import { CheckpointError, DispatchNotAllowedError, InsufficientTimeError, newFence } from '@superdurable/connectors-sdk/singledispatch';
import { GetChatDefinition, SendMessageDefinition } from './generated/definitions.js';
import { isCredentialMaterialError, type Chat, type Config, type Credentials, type GetChatInput, type SendMessageInput, type SentMessage } from './generated/models.js';

import * as managed from './management.js';
import { decodeSignedInteger, parseJSONNumberTokens } from './generated/models.js';

const tokenPattern = /^[0-9]+:[A-Za-z0-9_-]+$/;
const usernamePattern = /^@[A-Za-z0-9_]{5,32}$/;
const chatTypes = new Set(['private', 'group', 'supergroup', 'channel']);
// Only these statuses prove Telegram refused a send; other 4xx statuses leave the outcome unknown.
/** Statuses eligible for definite refusal when the Bot API supplies matching evidence. */
export const definiteRefusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);
const emptyMessage: SentMessage = { chatId: 0, messageId: 0, date: 0 };
const emptyChat: Chat = { id: 0, type: '', title: '', username: '' };

/** Injectable Bot API sender and clock for deterministic provider replay. */
export interface TelegramClientOptions {
  /** Provider sender; omitted uses the SDK's redirect-safe transport. */
  send?: (request: ProviderRequest) => Promise<ProviderResponse>;
  /** Clock for Retry-After dates. */
  now?: () => Date;
}

/** One provider exchange, retaining only safe status and transport evidence. */
export interface TelegramExchange {
  /** HTTP status, or zero when no response arrived. */ status: number;
  /** Retry-After header delay before considering Bot API parameters. */ headerRetryAfterMs?: number;
  /** Complete bounded response body. */ body: Uint8Array;
  /** Retry-After delay in milliseconds. */ retryAfterMs: number;
  /** Safe transport classification without URL or token. */ error?: 'request' | 'tooLarge' | 'read';
  /** Whether the request may have reached Telegram. */ requestSent: boolean;
}

/** Telegram Bot API client with call-time credentials and bounded responses. */
export class TelegramClient {
  /** Provider base URL without a trailing slash. */ readonly baseUrl: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly credentials: CredentialProvider<Credentials>;
  private readonly send: (request: ProviderRequest) => Promise<ProviderResponse>;
  private readonly now: () => Date;

  /** Validate configuration without contacting Telegram. */
  constructor(config: Config, credentials: CredentialProvider<Credentials>, options: TelegramClientOptions = {}) {
    if (!config || !credentials) throw new TypeError('Telegram configuration and credential source are required');
    this.baseUrl = validateBaseURL(config.baseUrl || 'https://api.telegram.org');
    this.timeoutMs = config.timeoutMs || 15_000;
    this.maxResponseBytes = config.maxResponseBytes || 1_048_576;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0 ||
      !Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0)
      throw new TypeError('Telegram timeout and response limit must be positive integers');
    this.credentials = credentials;
    this.send = options.send ?? sendProviderRequest;
    this.now = options.now ?? (() => new Date());
  }

  /** Bind the single-dispatch text Mutation. */ sendMessage(): SendMessageOperation {
    return new SendMessageOperation(this);
  }
  /** Bind the chat metadata Query. */ getChat(): GetChatOperation {
    return new GetChatOperation(this);
  }

  /** Bind the edit message text operation. */
  editMessageText(): managed.EditMessageTextOperation { return new managed.EditMessageTextOperation(this); }
  /** Bind the delete message operation. */
  deleteMessage(): managed.DeleteMessageOperation { return new managed.DeleteMessageOperation(this); }
  /** Bind the pin chat message operation. */
  pinChatMessage(): managed.PinChatMessageOperation { return new managed.PinChatMessageOperation(this); }
  /** Bind the unpin chat message operation. */
  unpinChatMessage(): managed.UnpinChatMessageOperation { return new managed.UnpinChatMessageOperation(this); }
  /** Bind the send chat action operation. */
  sendChatAction(): managed.SendChatActionOperation { return new managed.SendChatActionOperation(this); }
  /** Bind the answer callback query operation. */
  answerCallbackQuery(): managed.AnswerCallbackQueryOperation { return new managed.AnswerCallbackQueryOperation(this); }
  /** Bind the answer inline query operation. */
  answerInlineQuery(): managed.AnswerInlineQueryOperation { return new managed.AnswerInlineQueryOperation(this); }
  /** Bind the get file operation. */
  getFile(): managed.GetFileOperation { return new managed.GetFileOperation(this); }
  /** Bind the get chat administrators operation. */
  getChatAdministrators(): managed.GetChatAdministratorsOperation { return new managed.GetChatAdministratorsOperation(this); }
  /** Bind the get chat member operation. */
  getChatMember(): managed.GetChatMemberOperation { return new managed.GetChatMemberOperation(this); }
  /** Bind the leave chat operation. */
  leaveChat(): managed.LeaveChatOperation { return new managed.LeaveChatOperation(this); }
  /** Bind the set chat description operation. */
  setChatDescription(): managed.SetChatDescriptionOperation { return new managed.SetChatDescriptionOperation(this); }
  /** Bind the set chat title operation. */
  setChatTitle(): managed.SetChatTitleOperation { return new managed.SetChatTitleOperation(this); }
  /** Bind the send animation operation. */
  sendAnimation(): managed.SendAnimationOperation { return new managed.SendAnimationOperation(this); }
  /** Bind the send audio operation. */
  sendAudio(): managed.SendAudioOperation { return new managed.SendAudioOperation(this); }
  /** Bind the send document operation. */
  sendDocument(): managed.SendDocumentOperation { return new managed.SendDocumentOperation(this); }
  /** Bind the send photo operation. */
  sendPhoto(): managed.SendPhotoOperation { return new managed.SendPhotoOperation(this); }
  /** Bind the send sticker operation. */
  sendSticker(): managed.SendStickerOperation { return new managed.SendStickerOperation(this); }
  /** Bind the send video operation. */
  sendVideo(): managed.SendVideoOperation { return new managed.SendVideoOperation(this); }
  /** Bind the send location operation. */
  sendLocation(): managed.SendLocationOperation { return new managed.SendLocationOperation(this); }
  /** Bind the send media group operation. */
  sendMediaGroup(): managed.SendMediaGroupOperation { return new managed.SendMediaGroupOperation(this); }

  /** Resolve and validate the current bot token without returning it in failures. */
  async botToken(call: Call): Promise<string | undefined> {
    const resolution = await this.botTokenWithReason(call);
    return 'token' in resolution ? resolution.token : undefined;
  }

  /**
   * Resolve the bot token, separating a terminal failure from a transient one. A revoked, missing,
   * unselected, broker-refused, or malformed credential is terminal; any other read failure is transient.
   */
  async botTokenWithReason(call: Call): Promise<{ token: string } | { isTerminal: boolean }> {
    let credentials: Credentials;
    try { credentials = await this.credentials.resolve(call, call.context.cancellationSignal); }
    catch (error) { return { isTerminal: isTerminalCredentialError(error) }; }
    try {
      const token = credentials.botToken.reveal();
      return tokenPattern.test(token) ? { token } : { isTerminal: true };
    } catch { return { isTerminal: true }; }
  }

  /** Send one bounded Bot API request and retain positive no-send evidence. */
  async exchange(call: Call, method: 'GET' | 'POST', url: string,
    headers: Record<string, string>, body?: Uint8Array, signal?: AbortSignal): Promise<TelegramExchange> {
    const request: ProviderRequest = {
      url, method, headers, maxResponseBytes: this.maxResponseBytes, timeoutMs: this.timeoutMs,
      addressPolicy: url.startsWith('https://') ? 'publicHTTPS' : 'privateNetworkHTTP',
      signal: signal ?? call.context.cancellationSignal,
      ...(body ? { body } : {}),
    };
    try {
      const response = await this.send(request);
      const headerRetryAfterMs = this.retryAfter(response.headers);
      return { status: response.status, body: response.body, headerRetryAfterMs,
        retryAfterMs: headerRetryAfterMs || this.bodyRetryAfter(response.body), requestSent: true };
    } catch (error) {
      if (error instanceof BodyTooLargeError && error.status !== undefined)
        return { status: error.status, body: new Uint8Array(),
          retryAfterMs: this.retryAfter(error.headers ?? {}), error: 'tooLarge', requestSent: true };
      // Headers arrived before the body failed, so the status still decides whether Telegram sent the message.
      if ((error instanceof ProviderTransportError && !error.isProvablyNotSent || error instanceof ProviderStalledError) && error.status !== undefined && error.status >= 100)
        return { status: error.status, body: new Uint8Array(),
          retryAfterMs: this.retryAfter(error.headers ?? {}), error: 'read', requestSent: true };
      if (error instanceof ProviderTransportError)
        return { status: 0, body: new Uint8Array(),
          retryAfterMs: 0, error: 'request',
          requestSent: !error.isProvablyNotSent };
      return { status: 0, body: new Uint8Array(), retryAfterMs: 0,
        error: 'request', requestSent: true };
    }
  }

  /** Read Bot API parameters.retry_after seconds when Retry-After is absent. */
  private bodyRetryAfter(body: Uint8Array): number {
    const envelope = parseJSON(body);
    const parameters = isRecord(envelope) && isRecord(envelope.parameters) ? envelope.parameters : {};
    const seconds = parameters.retry_after;
    if (!Number.isSafeInteger(seconds) || (seconds as number) <= 0) return 0;
    return parseRetryAfter(String(seconds), this.now());
  }

  private retryAfter(headers: ProviderResponse['headers']): number {
    const entry = Object.entries(headers).find(([name]) => name.toLowerCase() === 'retry-after')?.[1];
    return parseRetryAfter(Array.isArray(entry) ? entry[0] ?? '' : entry ?? '', this.now());
  }
}

/** Send one plain text message without repeating an ambiguous dispatch. */
export class SendMessageOperation implements Mutation<SendMessageInput, SentMessage> {
  /** Bind the provider client. */ constructor(private readonly client: TelegramClient) {}
  /** Return the generated Mutation contract. */ definition() { return SendMessageDefinition; }
  /** Keep stable Dex call identity; Telegram receives no deduplication key. */
  idempotencyKey(callId: string): string { return callId; }

  /**
   * Send under a single-dispatch fence. Telegram has no send idempotency key or message read-back,
   * so an unknown outcome retries while possible sends stay below the send cap and selects
   * uncertain at the cap. A definite refusal is never resent.
   */
  async invoke(call: Call, input: SendMessageInput): Promise<MutationAttempt<SentMessage>> {
    if (!input || !validChatID(input.chatId) || typeof input.text !== 'string' || !input.text ||
      Buffer.from(input.text).toString() !== input.text || [...input.text].length > 4096)
      return sendFailure('defect', 'VALIDATION', 'chatId or text is invalid');
    const operationMaxSends = definitionMaxSends(SendMessageDefinition);
    let fence: ReturnType<typeof newFence>;
    try {
      fence = newFence(call, SendMessageDefinition.stepDefaults.executeMethodTimeoutMs ?? 30_000,
        { maxSends: operationMaxSends });
    } catch { return sendFailure('defect', 'LOCAL_DEFECT', 'Telegram dispatch fence is unavailable'); }
    const decision = fence.decide();
    if (decision.kind === 'failClosed')
      return sendRetry('AVAILABILITY', 'Telegram dispatch checkpoint is unreadable; no message was sent in this attempt');
    if (decision.kind === 'readBackRequired')
      return sendUncertain('TRANSPORT', 'an earlier attempt may have sent the Telegram message, and the send cap is reached');
    // A saved message ID proves Telegram created the message, so it is never resent.
    if (decision.kind === 'readBackThenResendAllowed' && decision.marker?.providerId)
      return sendUncertain('TRANSPORT', 'an earlier attempt sent the Telegram message, but its confirmation was lost');
    const priorSendUpperBound = decision.priorSendUpperBound ?? 0;
    // This attempt's send would be the last one the cap allows when no further send remains.
    const canResendUnknownOutcome = priorSendUpperBound + 1 < effectiveMaxSends(call, operationMaxSends);
    // An earlier send may have created the message, so a refusal of a resend proves nothing.
    const hasPossibleEarlierSend = priorSendUpperBound > 0;
    const resolution = await this.client.botTokenWithReason(call);
    if (!('token' in resolution)) return localSendFailure(fence, hasPossibleEarlierSend, resolution.isTerminal,
      resolution.isTerminal ? 'AUTHENTICATION' : 'AVAILABILITY',
      resolution.isTerminal ? 'bot token is unavailable or invalid' : 'bot token could not be read');
    const token = resolution.token;
    const body = Buffer.from(new URLSearchParams({ chat_id: input.chatId, text: input.text }).toString());
    const url = `${this.client.baseUrl}/bot${token}/sendMessage`;
    let exchange: TelegramExchange;
    try {
      exchange = await fence.dispatch(signal => this.client.exchange(call, 'POST', url,
        { Accept: 'application/json', 'Content-Type': 'application/x-www-form-urlencoded' }, body, signal));
    } catch (error) {
      // The Fence raises these before sending, including its AggregateError for a short window and a failed notSent.
      if (error instanceof CheckpointError || error instanceof InsufficientTimeError || error instanceof DispatchNotAllowedError || isFenceInsufficientTimeAggregateError(error))
        return sendRetry('TRANSPORT', 'Telegram dispatch was not started');
      return resendOrSelectUncertain(canResendUnknownOutcome, 'TRANSPORT', 'Telegram message outcome is unknown');
    }
    if (exchange.error === 'request') {
      if (!exchange.requestSent) {
        try { await fence.recordCanResend(); }
        catch { /* A lost canResend checkpoint leaves the claim, which the next attempt counts. */ }
        return sendRetry('TRANSPORT', 'Telegram could not be reached before sending');
      }
      return resendOrSelectUncertain(canResendUnknownOutcome, 'TRANSPORT', 'Telegram message outcome is unknown');
    }
    if (exchange.status === 429 || exchange.status === 503) {
      try { await fence.recordCanResend(); }
      catch { return sendRetry('AVAILABILITY', 'Telegram retry checkpoint is unavailable'); }
      return sendRetry(exchange.status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY',
        'Telegram did not process the send', exchange.retryAfterMs);
    }
    const isSuccessStatus = exchange.status >= 200 && exchange.status < 300;
    const isBodyReadable = !exchange.error;
    const envelope = isBodyReadable ? parseJSON(exchange.body, true) : undefined;
    // Telegram refuses with an error status, so ok:true or a 2xx means it created the message.
    const isAccepted = isRecord(envelope) && envelope.ok === true;
    if (isSuccessStatus && !isBodyReadable) return sendUncertain('TRANSPORT', 'Telegram accepted the message, but its response could not be read');
    if (isSuccessStatus && !isAccepted) return sendUncertain('PROTOCOL', 'Telegram accepted the message, but its response is malformed');
    // A body that reports acceptance means a resend could duplicate the message.
    if (!isSuccessStatus && isAccepted) return sendUncertain('PROTOCOL', 'Telegram returned a contradictory send response');
    if (!isSuccessStatus) {
      // An unreadable or oversized error body cannot prove a refusal.
      if (isBodyReadable && definiteRefusalStatuses.has(exchange.status))
        return rejectOrSelectUncertain(fence, hasPossibleEarlierSend, rejectionKind(exchange.status),
          `Telegram rejected the message with HTTP ${exchange.status}`);
      return resendOrSelectUncertain(canResendUnknownOutcome, 'AVAILABILITY',
        `Telegram message outcome is unknown after HTTP ${exchange.status}`);
    }
    if (!isRecord(envelope)) return sendUncertain('PROTOCOL', 'Telegram accepted the message, but its response is malformed');
    const result = envelope.result;
    let message: SentMessage;
    try {
      const chat = isRecord(result) ? result.chat : undefined;
      if (!isRecord(result) || !isRecord(chat)) throw new Error('missing message identity');
      const messageId = decodeSignedInteger(result.message_id), date = decodeSignedInteger(result.date);
      const chatId = decodeSignedInteger(chat.id);
      if (BigInt(exactIntegerText(messageId)) <= 0n || BigInt(exactIntegerText(date)) <= 0n || chatId === 0) {
        throw new Error('invalid message identity');
      }
      message = { chatId, messageId, date };
    } catch { return sendUncertain('PROTOCOL', 'Telegram send response is incomplete'); }
    try { await fence.recordProviderId(exactIntegerText(message.messageId)); }
    catch { /* A lost provider-ID checkpoint leaves the claim, which still counts this send. */ }
    return newMutationBranch('sent', message);
  }
}

/** The Fence's own rule: a cap of 1 never resends, and otherwise an application override wins. */
function effectiveMaxSends(call: Call, operationMaxSends: number): number {
  return operationMaxSends >= 2 ? call.maxSendsOverride ?? operationMaxSends : 1;
}

/** Retry a possibly sent message while the send cap allows another send, else select uncertain. */
function resendOrSelectUncertain(canResendUnknownOutcome: boolean, kind: Failure['kind'], message: string): MutationAttempt<SentMessage> {
  // The claim stays the last marker, so the next attempt counts this send.
  return canResendUnknownOutcome ? sendRetry(kind, message) : sendUncertain(kind, message);
}

/** Select providerRejected only when no earlier send may have created the message. */
async function rejectOrSelectUncertain(fence: ReturnType<typeof newFence>, hasPossibleEarlierSend: boolean,
  kind: Failure['kind'], message: string): Promise<MutationAttempt<SentMessage>> {
  if (hasPossibleEarlierSend) return sendUncertain(kind, message);
  try { await fence.recordCanResend(); }
  catch { /* The branch is terminal, so a lost canResend checkpoint cannot cause a resend. */ }
  return sendFailure('providerRejected', kind, message);
}

/**
 * Return Retry for a transient failure, recording notSent only when no earlier send may have created
 * the message. A terminal failure selects defect before any possible send and uncertain after one.
 */
async function localSendFailure(fence: ReturnType<typeof newFence>, hasPossibleEarlierSend: boolean,
  isTerminal: boolean, kind: Failure['kind'], message: string): Promise<MutationAttempt<SentMessage>> {
  if (!isTerminal) {
    if (!hasPossibleEarlierSend) {
      try { await fence.recordNotSent(); }
      catch { /* Without notSent the next attempt counts this attempt as a possible send. */ }
    }
    // After a possible send, notSent would hide that send, so nothing is recorded.
    return sendRetry(kind, `${message}; no message was sent in this attempt`);
  }
  if (hasPossibleEarlierSend) return sendUncertain(kind, `${message}; an earlier attempt may have sent the message`);
  try { await fence.recordNotSent(); }
  catch { /* The branch is terminal, so a lost notSent checkpoint cannot cause a resend. */ }
  return sendFailure('defect', kind, message);
}

/** Read basic metadata for one bot-accessible Telegram chat. */
export class GetChatOperation implements Query<GetChatInput, Chat> {
  /** Bind the provider client. */ constructor(private readonly client: TelegramClient) {}
  /** Return the generated Query contract. */ definition() { return GetChatDefinition; }

  /** Validate the selector and classify one Bot API chat response. */
  async invoke(call: Call, input: GetChatInput): Promise<QueryAttempt<Chat>> {
    if (!input || !validChatID(input.chatId))
      return chatFailure('defect', 'VALIDATION', 'chatId must be a decimal ID or public @username');
    const resolution = await this.client.botTokenWithReason(call);
    if (!('token' in resolution) && !resolution.isTerminal) return chatRetry('AVAILABILITY', 'bot token is temporarily unavailable');
    if (!('token' in resolution)) return chatFailure('defect', 'AUTHENTICATION', 'bot token is unavailable or invalid');
    const token = resolution.token;
    const url = `${this.client.baseUrl}/bot${token}/getChat?${new URLSearchParams({ chat_id: input.chatId })}`;
    const exchange = await this.client.exchange(call, 'GET', url, { Accept: 'application/json' });
    if (exchange.error === 'request') return chatRetry('AVAILABILITY', 'Telegram request failed');
    if (exchange.status === 429)
      return chatRetry('RATE_LIMIT', 'Telegram rate limited the request', exchange.retryAfterMs);
    if (exchange.status === 408 || exchange.status >= 500)
      return chatRetry('AVAILABILITY', 'Telegram is temporarily unavailable', exchange.retryAfterMs);
    if (exchange.error === 'tooLarge')
      return chatFailure('invalidResponse', 'RESPONSE_TOO_LARGE', 'Telegram response exceeded the configured limit');
    if (exchange.error) return chatRetry('AVAILABILITY', 'Telegram response was interrupted');
    const envelope = parseJSON(exchange.body, true);
    if (!isRecord(envelope)) return chatFailure('invalidResponse', 'PROTOCOL', 'Telegram returned invalid JSON');
    const isOK = envelope.ok === true;
    const errorCode = optionalSafeInteger(envelope.error_code);
    if (exchange.status === 200 && !isOK && errorCode === 0)
      return chatFailure('invalidResponse', 'PROTOCOL', 'Telegram returned an incomplete response');
    if (!isOK) {
      const status = errorCode || exchange.status;
      if (status === 429) {
        const parameters = isRecord(envelope.parameters) ? envelope.parameters : {};
        const seconds = optionalSafeInteger(parameters.retry_after);
        return chatRetry('RATE_LIMIT', 'Telegram rate limited the request', Math.max(seconds, 0) * 1000);
      }
      if (status >= 500) return chatRetry('AVAILABILITY', 'Telegram is temporarily unavailable');
      if (status === 400 && typeof envelope.description === 'string' &&
        envelope.description.toLowerCase().includes('chat not found'))
        return chatFailure('notFound', 'NOT_FOUND', 'Telegram did not find the chat');
      if (status === 401) return chatFailure('providerRejected', 'AUTHENTICATION', 'Telegram rejected the bot token');
      if (status === 403) return chatFailure('providerRejected', 'AUTHORIZATION', 'Telegram denied access to the chat');
      return chatFailure('providerRejected', 'PROVIDER_REJECTION', `Telegram rejected HTTP ${status}`);
    }
    const result = envelope.result;
    if (exchange.status !== 200 || !isRecord(result))
      return chatFailure('invalidResponse', 'PROTOCOL', 'Telegram returned an inconsistent response');
    let id: Chat['id'];
    try { id = decodeSignedInteger(result.id); }
    catch { return chatFailure('invalidResponse', 'PROTOCOL', 'Telegram returned unusable chat data'); }
    if (id === 0 || typeof result.type !== 'string' ||
      !chatTypes.has(result.type) || (result.title != null && typeof result.title !== 'string') ||
      (result.username != null && typeof result.username !== 'string'))
      return chatFailure('invalidResponse', 'PROTOCOL', 'Telegram returned unusable chat data');
    return newQueryBranch('found', { id, type: result.type,
      title: result.title ?? '' as string, username: result.username ?? '' as string });
  }
}

/** Match only the Fence's pre-send AggregateError: too little time, and the notSent checkpoint failed. */
function isFenceInsufficientTimeAggregateError(error: unknown): boolean {
  return error instanceof AggregateError && error.errors.some(cause => cause instanceof InsufficientTimeError);
}

/** Report a credential failure that only reconnecting the connection can fix. */
function isTerminalCredentialError(error: unknown): boolean {
  return error instanceof ReauthorizationRequiredError || error instanceof ObjectNotFoundError ||
    error instanceof ConnectionNotSelectedError || error instanceof CredentialBrokerRejectedError || isCredentialMaterialError(error);
}
/** Validate a decimal chat ID or a public Telegram username. */
export function validChatID(value: unknown): boolean {
  if (typeof value !== 'string') return false;
  if (usernamePattern.test(value)) return true;
  if (!/^-?[0-9]+$/.test(value)) return false;
  try {
    const number = BigInt(value);
    return number !== 0n && number >= -(1n << 63n) && number < (1n << 63n);
  } catch { return false; }
}
function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === 'object' && value !== null && !Array.isArray(value);
}
function parseJSON(body: Uint8Array, keepNumericTokens = false): unknown {
  try {
    const text = Buffer.from(body).toString('utf8');
    return keepNumericTokens ? parseJSONNumberTokens(text) : JSON.parse(text) as unknown;
  } catch { return undefined; }
}
function exactIntegerText(value: SentMessage['messageId']): string {
  return typeof value === 'number' ? String(value) : value.rawJSON;
}
function optionalSafeInteger(value: unknown): number {
  try {
    const parsed = decodeSignedInteger(value);
    return typeof parsed === 'number' ? parsed : 0;
  } catch { return 0; }
}
/** Map Telegram authentication and authorization statuses to SDK failure kinds. */
export function rejectionKind(status: number): Failure['kind'] {
  return status === 401 ? 'AUTHENTICATION' : status === 403 ? 'AUTHORIZATION' : 'PROVIDER_REJECTION';
}
function failure(operation: string, kind: Failure['kind'], message: string): Failure {
  return { kind, provider: 'telegram', operation, message };
}
function sendFailure(branch: string, kind: Failure['kind'], message: string): MutationAttempt<SentMessage> {
  return newMutationBranch(branch, emptyMessage, {}, failure('sendMessage', kind, message));
}
function sendRetry(kind: Failure['kind'], message: string, after = 0): MutationAttempt<SentMessage> {
  return newMutationRetry(failure('sendMessage', kind, message), after);
}
function sendUncertain(kind: Failure['kind'], message: string): MutationAttempt<SentMessage> {
  return newMutationUncertain(emptyMessage, failure('sendMessage', kind, message));
}
function chatFailure(branch: string, kind: Failure['kind'], message: string): QueryAttempt<Chat> {
  return newQueryBranch(branch, emptyChat, {}, failure('getChat', kind, message));
}
function chatRetry(kind: Failure['kind'], message: string, after = 0): QueryAttempt<Chat> {
  return newQueryRetry(failure('getChat', kind, message), after);
}
