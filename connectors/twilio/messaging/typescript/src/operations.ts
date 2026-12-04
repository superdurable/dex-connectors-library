// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, newQueryBranch, newQueryRetry, type Call, type Failure, type Mutation, type MutationAttempt, type Query, type QueryAttempt } from '@superdurable/connectors-sdk';
import type { ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { CheckpointError, DispatchNotAllowedError, Fence, InsufficientTimeError, type Marker } from '@superdurable/connectors-sdk/singledispatch';
import { DeleteMessageDefinition, GetMessageDefinition, ListMessagesDefinition, RedactMessageDefinition, SendMessageDefinition } from './generated/definitions.js';
import type { DeleteMessageInput, DeletedMessage, GetMessageInput, ListMessagesInput, Message, MessagePage, RedactMessageInput, SendMessageInput } from './generated/models.js';
import { buildSendRequest, encodeGoForm, errorCode, parseTwilioJSON, retryAfter, safeAddress, twilioFailure, zeroMessage, type TwilioAuthorization, type TwilioClient, type TwilioExchange } from './client.js';

const messagePattern = /^(SM|MM)[0-9a-f]{32}$/;
// Only these statuses prove Twilio refused a send; other 4xx statuses leave the outcome unknown.
const definiteRefusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);
function requestedMessage(client: TwilioClient, to: string, sender?: { fromAddress: string; messagingServiceSid: string }): Message {
  return { accountSid: client.accountSid, to,
    createdAt: zeroMessage.createdAt, sentAt: zeroMessage.sentAt, updatedAt: zeroMessage.updatedAt,
    ...(sender?.fromAddress ? { from: sender.fromAddress } : {}), ...(sender?.messagingServiceSid ? { messagingServiceSid: sender.messagingServiceSid } : {}) };
}
function rejection(operation: string, subject: string, status: number, code: number): Failure {
  const kind: Failure['kind'] = status === 401 ? 'AUTHENTICATION' : status === 403 ? 'AUTHORIZATION' : status === 404 ? 'NOT_FOUND' : status === 409 ? 'CONFLICT' : 'PROVIDER_REJECTION';
  return twilioFailure(operation, kind, `Twilio rejected the ${subject}${code > 0 ? ` with error ${code}` : ''}`);
}

/** Send one Twilio message behind a durable single-dispatch fence. */
export class SendMessageOperation implements Mutation<SendMessageInput, Message> {
  /** Bind one client. */ constructor(private readonly client: TwilioClient) {}
  /** Stable manifest definition. */ definition() { return SendMessageDefinition; }
  /** Receipt identity only; Twilio does not accept an idempotency header. */ idempotencyKey(callId: string): string { return callId; }
  /**
   * Classify one fenced provider attempt. Twilio accepts no idempotency key, so an unknown outcome
   * retries while possible sends stay below the send cap and selects uncertain at the cap. A saved
   * message SID is read back instead of resent, and a definite refusal is never resent.
   */
  async invoke(call: Call, input: SendMessageInput): Promise<MutationAttempt<Message>> {
    let sendRequest: ReturnType<typeof buildSendRequest>;
    try { sendRequest = buildSendRequest(input, this.client.defaultSender); }
    catch (cause) { return newMutationBranch('defect', zeroMessage, {}, twilioFailure('sendMessage', 'VALIDATION', cause instanceof Error ? cause.message : 'invalid message')); }
    let requested = requestedMessage(this.client, sendRequest.recipient, sendRequest.sender);
    const operationMaxSends = definitionMaxSends(SendMessageDefinition);
    let fence: Fence;
    try { fence = new Fence(call, SendMessageDefinition.stepDefaults.executeMethodTimeoutMs ?? 30_000, { maxSends: operationMaxSends }); }
    catch { return newMutationBranch('defect', zeroMessage, {}, twilioFailure('sendMessage', 'LOCAL_DEFECT', 'Twilio dispatch fence could not be initialized')); }
    const decision = fence.decide();
    if (decision.kind === 'failClosed') return newMutationRetry(twilioFailure('sendMessage', 'AVAILABILITY', 'Twilio send checkpoint is unreadable; no message was sent in this attempt'));
    // A saved SID proves Twilio created the message, so it is read back and never resent.
    if (decision.kind === 'readBackRequired' || (decision.kind === 'readBackThenResendAllowed' && decision.marker?.providerId))
      return this.readBack(call, requested, decision.marker);
    const priorSendUpperBound = decision.priorSendUpperBound ?? 0;
    // This attempt's send would be the last one the cap allows when no further send remains.
    const canResendUnknownOutcome = priorSendUpperBound + 1 < effectiveMaxSends(call, operationMaxSends);
    // An earlier send may have created the message, so a refusal of a resend proves nothing.
    const hasPossibleEarlierSend = priorSendUpperBound > 0;
    const resendOrSelectUncertain = (kind: Failure['kind'], message: string, response?: ProviderResponse): MutationAttempt<Message> =>
      // The claim stays the last marker, so the next attempt counts this send.
      canResendUnknownOutcome ? newMutationRetry(twilioFailure('sendMessage', kind, message), response ? retryAfter(response, this.client.currentTime()) : 0)
        : newMutationUncertain(requested, twilioFailure('sendMessage', kind, message), this.client.receipt(call, response));
    const auth = await this.client.authorization(call, 'sendMessage');
    if ('failure' in auth) {
      // Terminal credentials forbid the resend, so only the earlier possible send remains.
      if (hasPossibleEarlierSend && !auth.isTransient) return newMutationUncertain(requested, twilioFailure('sendMessage', auth.failure.kind, `${auth.failure.message}; an earlier attempt may have created the message`), this.client.receipt(call));
      // notSent would hide the earlier possible send, so nothing is recorded.
      if (hasPossibleEarlierSend) return newMutationRetry(auth.failure);
      try { await fence.recordNotSent(); } catch { return newMutationRetry(auth.failure); }
      return auth.isTransient ? newMutationRetry(auth.failure) : newMutationBranch('defect', zeroMessage, {}, auth.failure);
    }
    let exchange: TwilioExchange;
    try {
      exchange = await fence.dispatch(signal => this.client.exchange(call, auth.authorization, 'POST', `${this.client.messagesURL}.json`, sendRequest.form, signal));
    } catch (cause) {
      // The Fence raises these before sending, including its AggregateError for a short window and a failed notSent.
      if (cause instanceof CheckpointError || cause instanceof InsufficientTimeError || cause instanceof DispatchNotAllowedError || isFenceInsufficientTimeAggregateError(cause)) return newMutationRetry(twilioFailure('sendMessage', 'TRANSPORT', 'Twilio dispatch checkpoint or attempt time is unavailable'));
      return resendOrSelectUncertain('TRANSPORT', 'Twilio message outcome is unknown');
    }
    if ('error' in exchange) {
      if (exchange.isProvablyNotSent) {
        try { await fence.recordCanResend(); } catch { return newMutationRetry(twilioFailure('sendMessage', 'TRANSPORT', 'Twilio could not be reached and its dispatch checkpoint is unavailable')); }
        return newMutationRetry(twilioFailure('sendMessage', 'TRANSPORT', 'Twilio could not be reached, so no message was sent'));
      }
      return resendOrSelectUncertain('TRANSPORT', 'Twilio message outcome is unknown');
    }
    const response = exchange.response;
    const isBodyUnreadable = exchange.isTooLarge || exchange.isBodyReadFailed;
    if (response.status >= 200 && response.status < 300) {
      // Twilio created the message, so an unusable body selects uncertain and is never resent.
      const accepted = (kind: Failure['kind'], message: string) => newMutationUncertain(requested, twilioFailure('sendMessage', kind, message), this.client.receipt(call, response));
      if (exchange.isTooLarge) return accepted('RESPONSE_TOO_LARGE', 'Twilio accepted the message, but its response exceeds the configured size limit');
      if (exchange.isBodyReadFailed) return accepted('TRANSPORT', 'Twilio accepted the message, but its response was interrupted');
      let message: Message;
      try { message = this.client.decodeMessage(response.body, auth.authorization); }
      catch {
        const acceptedSid = messageSid(response.body);
        // The SID names the created message, so it is read back and never resent.
        if (messagePattern.test(acceptedSid)) return this.readBackNamedMessage(call, fence, requested, response, acceptedSid, auth.authorization);
        return accepted('PROTOCOL', 'Twilio accepted the message, but its response is malformed');
      }
      try { await fence.recordProviderId(message.sid ?? ''); } catch { /* The accepted provider response determines the branch. */ }
      return newMutationBranch('accepted', message, this.client.receipt(call, response, message.sid));
    }
    const createdSid = isBodyUnreadable ? '' : messageSid(response.body);
    if (messagePattern.test(createdSid)) {
      // An error status naming a created message is contradictory, so its SID is read back, never resent.
      return this.readBackNamedMessage(call, fence, requested, response, createdSid, auth.authorization);
    }
    if (response.status === 429 || response.status === 503) {
      let checkpointFailed = false; try { await fence.recordCanResend(); } catch { checkpointFailed = true; }
      const message = response.status === 429 ? `Twilio rate limited the message before creating it${checkpointFailed ? '; retry checkpoint is unavailable' : ''}` : checkpointFailed ? 'Twilio service and retry checkpoint are temporarily unavailable' : 'Twilio service is temporarily unavailable';
      return newMutationRetry(twilioFailure('sendMessage', response.status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY', message), retryAfter(response, this.client.currentTime()));
    }
    // An unreadable 401 body cannot prove a refusal, so it falls through to the unknown outcome.
    if (response.status === 401 && !isBodyUnreadable) {
      const refreshed = await this.client.authorizationAfterRejection(call);
      // A readable 401 proves Twilio did not create this message, so a transient refresh failure retries.
      if ('failure' in refreshed && refreshed.isTransient) {
        try { await fence.recordCanResend(); }
        catch { return newMutationRetry(twilioFailure('sendMessage', 'AVAILABILITY', 'Twilio credential refresh and retry checkpoint are temporarily unavailable')); }
        return newMutationRetry(refreshed.failure);
      }
      if ('authorization' in refreshed && (refreshed.authorization.username !== auth.authorization.username || refreshed.authorization.password !== auth.authorization.password)) {
        try { await fence.recordCanResend(); }
        catch { return newMutationRetry(twilioFailure('sendMessage', 'AUTHENTICATION', 'Twilio credential changed but retry checkpoint is unavailable')); }
        return newMutationRetry(twilioFailure('sendMessage', 'AUTHENTICATION', 'Twilio credential changed after its rejection'));
      }
      const code = errorCode(response.body); requested = { ...requested, ...(code ? { errorCode: code } : {}) };
      return this.rejectOrSelectUncertain(call, fence, hasPossibleEarlierSend, requested, response, code, twilioFailure('sendMessage', 'AUTHENTICATION', 'failure' in refreshed ? refreshed.failure.message : 'Twilio rejected the message credentials; update the connection'));
    }
    // An unreadable error body cannot prove a refusal.
    if (definiteRefusalStatuses.has(response.status) && !isBodyUnreadable) {
      const code = errorCode(response.body); requested = { ...requested, ...(code ? { errorCode: code } : {}) };
      return this.rejectOrSelectUncertain(call, fence, hasPossibleEarlierSend, requested, response, code, rejection('sendMessage', 'message', response.status, code));
    }
    return resendOrSelectUncertain('AVAILABILITY', 'Twilio message outcome is unknown', response);
  }

  /** Select providerRejected only when no earlier send of this call may have created the message. */
  private async rejectOrSelectUncertain(call: Call, fence: Fence, hasPossibleEarlierSend: boolean, requested: Message,
    response: ProviderResponse, code: number, refusal: Failure): Promise<MutationAttempt<Message>> {
    const receipt = this.client.receipt(call, response, '', code);
    if (hasPossibleEarlierSend) return newMutationUncertain(requested, refusal, receipt);
    try { await fence.recordCanResend(); } catch { /* The branch is terminal, so a lost canResend checkpoint cannot cause a resend. */ }
    return newMutationBranch('providerRejected', requested, receipt, refusal);
  }

  /**
   * Checkpoint a SID that a send response named and read that message back. A SID that contains the
   * credential is never checkpointed, read back, or put in a Receipt. Read-back still runs when the
   * checkpoint fails, but a transient read-back failure cannot retry then.
   */
  private async readBackNamedMessage(call: Call, fence: Fence, requested: Message, response: ProviderResponse,
    messageSid: string, authorization: TwilioAuthorization): Promise<MutationAttempt<Message>> {
    if (authorization.password && messageSid.includes(authorization.password)) return newMutationUncertain(requested, twilioFailure('sendMessage', 'PROTOCOL', 'Twilio accepted the request but returned an unusable message'), this.client.receipt(call, response));
    let isProviderIdSaved = true;
    try { await fence.recordProviderId(messageSid); } catch { isProviderIdSaved = false; }
    return this.readBack(call, requested, { callId: call.id, attempt: call.context.attempt, state: 'claimed', providerId: messageSid } as Marker, isProviderIdSaved);
  }

  /** Confirm a saved message SID without resending; a transient failure retries only when the SID is saved. */
  private async readBack(call: Call, requested: Message, marker: Marker | undefined, isProviderIdSaved = true): Promise<MutationAttempt<Message>> {
    const providerId = marker?.providerId ?? '';
    if (marker?.callId !== call.id || !messagePattern.test(providerId)) return newMutationUncertain(requested, twilioFailure('sendMessage', 'TRANSPORT', 'Twilio send outcome cannot be confirmed'), this.client.receipt(call));
    const auth = await this.client.authorization(call, 'sendMessage');
    if ('failure' in auth) {
      if (auth.isTransient && isProviderIdSaved) return newMutationRetry(auth.failure);
      if (auth.isTransient) return newMutationUncertain(requested, twilioFailure('sendMessage', auth.failure.kind, `${auth.failure.message}; Twilio created the message, but its SID could not be saved for a later read-back`), this.client.receipt(call, undefined, providerId));
      return newMutationUncertain(requested, twilioFailure('sendMessage', 'AUTHENTICATION', 'Twilio accepted message cannot be read; reconnect the connection'), this.client.receipt(call, undefined, providerId));
    }
    const exchange = await this.client.exchange(call, auth.authorization, 'GET', `${this.client.messagesURL}/${providerId}.json`);
    if ('error' in exchange || exchange.isBodyReadFailed || exchange.response.status === 408 || exchange.response.status === 429 || exchange.response.status >= 500) {
      if (!isProviderIdSaved) return newMutationUncertain(requested, twilioFailure('sendMessage', 'AVAILABILITY', 'Twilio created the message, but its read-back is unavailable and its SID could not be saved'), this.client.receipt(call, 'error' in exchange ? undefined : exchange.response, providerId));
      return newMutationRetry(twilioFailure('sendMessage', 'AVAILABILITY', 'Twilio accepted message read-back is temporarily unavailable'));
    }
    if (exchange.response.status !== 200 || exchange.isTooLarge) return newMutationUncertain(requested, twilioFailure('sendMessage', 'PROTOCOL', 'Twilio accepted message could not be confirmed'), this.client.receipt(call, exchange.response, providerId));
    try {
      const message = this.client.decodeMessage(exchange.response.body, auth.authorization);
      if (message.sid !== providerId || message.to !== requested.to) throw new TypeError('read-back mismatch');
      return newMutationBranch('accepted', message, this.client.receipt(call, exchange.response, providerId));
    } catch { return newMutationUncertain(requested, twilioFailure('sendMessage', 'PROTOCOL', 'Twilio accepted message could not be confirmed'), this.client.receipt(call, exchange.response, providerId)); }
  }
}

/** Match only the Fence's pre-send AggregateError: too little time, and the notSent checkpoint failed. */
function isFenceInsufficientTimeAggregateError(error: unknown): boolean {
  return error instanceof AggregateError && error.errors.some(cause => cause instanceof InsufficientTimeError);
}

/** The Fence's own rule: a cap of 1 never resends, and otherwise an application override wins. */
function effectiveMaxSends(call: Call, operationMaxSends: number): number {
  return operationMaxSends >= 2 ? call.maxSendsOverride ?? operationMaxSends : 1;
}

/** Return the top-level sid of a response body, or empty when it has none. */
function messageSid(body: Uint8Array): string {
  try {
    const resource: unknown = JSON.parse(Buffer.from(body).toString('utf8'));
    if (typeof resource !== 'object' || resource === null || Array.isArray(resource)) return '';
    const sid = (resource as Record<string, unknown>).sid;
    return typeof sid === 'string' ? sid : '';
  } catch { return ''; }
}

/** Read one Twilio message status. */
export class GetMessageOperation implements Query<GetMessageInput, Message> {
  /** Bind one client. */ constructor(private readonly client: TwilioClient) {}
  /** Stable manifest definition. */ definition() { return GetMessageDefinition; }
  /** Classify one provider read. */
  async invoke(call: Call, input: GetMessageInput): Promise<QueryAttempt<Message>> {
    const sid = input.messageSid?.trim() ?? '';
    if (!messagePattern.test(sid)) return newQueryBranch('defect', zeroMessage, {}, twilioFailure('getMessage', 'VALIDATION', 'message SID must be SM or MM followed by 32 lowercase hexadecimal characters'));
    const auth = await this.client.authorization(call, 'getMessage');
    if ('failure' in auth) return auth.isTransient ? newQueryRetry(auth.failure) : newQueryBranch('defect', zeroMessage, {}, auth.failure);
    const exchange = await this.client.exchange(call, auth.authorization, 'GET', `${this.client.messagesURL}/${sid}.json`);
    if ('error' in exchange) return newQueryRetry(twilioFailure('getMessage', 'TRANSPORT', 'Twilio message status is temporarily unavailable'));
    const response = exchange.response;
    if (response.status >= 200 && response.status < 300) {
      if (exchange.isBodyReadFailed) return newQueryRetry(twilioFailure('getMessage', 'TRANSPORT', 'Twilio message response was interrupted'));
      if (exchange.isTooLarge) return newQueryBranch('invalidResponse', zeroMessage, this.client.receipt(call, response, sid), twilioFailure('getMessage', 'RESPONSE_TOO_LARGE', 'Twilio message response exceeds the configured size limit'));
      try {
        const message = this.client.decodeMessage(response.body, auth.authorization);
        if (message.sid !== sid) throw new TypeError('message SID mismatch');
        return newQueryBranch('found', message, this.client.receipt(call, response, sid));
      } catch { return newQueryBranch('invalidResponse', zeroMessage, this.client.receipt(call, response, sid), twilioFailure('getMessage', 'PROTOCOL', 'Twilio returned an invalid message')); }
    }
    if (response.status === 404) return newQueryBranch('notFound', zeroMessage, this.client.receipt(call, response, sid, errorCode(response.body)), twilioFailure('getMessage', 'NOT_FOUND', 'Twilio has no message with that SID'));
    if (response.status === 429) return newQueryRetry(twilioFailure('getMessage', 'RATE_LIMIT', 'Twilio rate limited the message query'), retryAfter(response, this.client.currentTime()));
    if (response.status === 408 || response.status >= 500) return newQueryRetry(twilioFailure('getMessage', 'AVAILABILITY', 'Twilio message status is temporarily unavailable'));
    if (response.status >= 400 && response.status < 500) {
      const code = errorCode(response.body);
      return newQueryBranch('providerRejected', zeroMessage, this.client.receipt(call, response, sid, code), rejection('getMessage', 'message query', response.status, code));
    }
    return newQueryBranch('invalidResponse', zeroMessage, this.client.receipt(call, response, sid), twilioFailure('getMessage', 'PROTOCOL', 'Twilio returned an unexpected HTTP status'));
  }
}

/** Read one page of account-scoped message metadata. */
export class ListMessagesOperation implements Query<ListMessagesInput, MessagePage> {
  /** Bind the Twilio Messages client. */
  constructor(private readonly client: TwilioClient) {}
  /** Return the generated message list contract. */
  definition() { return ListMessagesDefinition; }
  /** Validate the filters and project each message without its body. */
  async invoke(call: Call, input: ListMessagesInput): Promise<QueryAttempt<MessagePage>> {
    const operation = 'listMessages';
    const empty: MessagePage = { messages: [], page: 0, pageSize: 0 };
    const { page = 0, pageSize = 0, from = '', to = '' } = input;
    if (!isPageInteger(page) || !isPageInteger(pageSize) || pageSize > 1000 ||
        (to && !safeAddress(to)) || (from && !safeAddress(from))) {
      return newQueryBranch('defect', empty, {}, twilioFailure(operation, 'VALIDATION', 'message list filters or page settings are invalid'));
    }
    const auth = await this.client.authorization(call, operation);
    if ('failure' in auth) return auth.isTransient ? newQueryRetry(auth.failure) : newQueryBranch('defect', empty, {}, auth.failure);
    const filters = new URLSearchParams();
    if (from) filters.set('From', from);
    if (page) filters.set('Page', String(page));
    if (pageSize) filters.set('PageSize', String(pageSize));
    if (to) filters.set('To', to);
    const query = encodeGoForm(filters);
    const exchange = await this.client.exchange(
      call, auth.authorization, 'GET', this.client.messagesURL + '.json' + (query ? '?' + query : ''),
    );
    if ('error' in exchange)
      return newQueryRetry(twilioFailure(operation, 'TRANSPORT', 'Twilio message list is temporarily unavailable'));
    const { response } = exchange;
    if (response.status === 429)
      return newQueryRetry(twilioFailure(operation, 'RATE_LIMIT', 'Twilio rate limited the message list'), retryAfter(response, this.client.currentTime()));
    if (response.status === 408 || response.status >= 500)
      return newQueryRetry(twilioFailure(operation, 'AVAILABILITY', 'Twilio message list is temporarily unavailable'));
    if (response.status !== 200) {
      const code = errorCode(response.body);
      return newQueryBranch('providerRejected', empty, this.client.receipt(call, response, '', code),
        rejection(operation, 'message list', response.status, code));
    }
    if (exchange.isBodyReadFailed)
      return newQueryRetry(twilioFailure(operation, 'TRANSPORT', 'Twilio message list response was interrupted'));
    const receipt = this.client.receipt(call, response);
    if (exchange.isTooLarge) {
      return newQueryBranch('invalidResponse', empty, receipt,
        twilioFailure(operation, 'RESPONSE_TOO_LARGE', 'Twilio message list exceeds the configured size limit'));
    }
    try {
      const { value, rawIntegerTokens } = parseTwilioJSON(Buffer.from(response.body).toString('utf8'));
      if (!isRecord(value) || !Array.isArray(value.messages)) throw new TypeError('message list is missing');
      const responsePage = decodePageInteger(value, 'page', rawIntegerTokens);
      const responsePageSize = decodePageInteger(value, 'page_size', rawIntegerTokens);
      const messages = value.messages.map(item => this.client.convertMessageResource(item, rawIntegerTokens, auth.authorization));
      return newQueryBranch('listed', { messages, page: responsePage, pageSize: responsePageSize }, receipt);
    } catch {
      return newQueryBranch('invalidResponse', empty, receipt,
        twilioFailure(operation, 'PROTOCOL', 'Twilio returned an invalid message list'));
    }
  }
}

/** Delete one stored message and accept a verified absence. */
export class DeleteMessageOperation implements Mutation<DeleteMessageInput, DeletedMessage> {
  /** Bind the Twilio Messages client. */
  constructor(private readonly client: TwilioClient) {}
  /** Return the generated message deletion contract. */
  definition() { return DeleteMessageDefinition; }
  /** Correlate repeat-safe deletion attempts. */
  idempotencyKey(callId: string): string { return callId; }

  /** Delete the requested SID and verify the outcome. */
  async invoke(call: Call, input: DeleteMessageInput): Promise<MutationAttempt<DeletedMessage>> {
    const operation = 'deleteMessage';
    const empty = { messageSid: '' };
    const result = await performMessageWrite(this.client, call, operation, input.messageSid, empty);
    if ('kind' in result) return result;
    const { exchange, sid } = result;
    const { response } = exchange;
    const isDefiniteRefusal = isDefiniteMessageRefusal(exchange);
    const isEmptyConfirmation = response.status === 204 && !exchange.isBodyReadFailed && !exchange.isTooLarge && response.body.length === 0;
    if (isEmptyConfirmation || (response.status === 404 && isDefiniteRefusal))
      return newMutationBranch('deleted', { messageSid: sid }, this.client.receipt(call, response, sid));
    if (isDefiniteRefusal) {
      const code = errorCode(response.body);
      return newMutationBranch('providerRejected', empty, this.client.receipt(call, response, sid, code),
        rejection(operation, 'message deletion', response.status, code));
    }
    return newMutationRetry(twilioFailure(operation, 'AVAILABILITY', 'Twilio message deletion outcome is unknown'));
  }
}

/** Replace a stored message body with empty text. */
export class RedactMessageOperation implements Mutation<RedactMessageInput, Message> {
  /** Bind the Twilio Messages client. */
  constructor(private readonly client: TwilioClient) {}
  /** Return the generated message redaction contract. */
  definition() { return RedactMessageDefinition; }
  /** Correlate repeat-safe redaction attempts. */
  idempotencyKey(callId: string): string { return callId; }

  /** Submit an empty body and validate the response identity. */
  async invoke(call: Call, input: RedactMessageInput): Promise<MutationAttempt<Message>> {
    const operation = 'redactMessage';
    const result = await performMessageWrite(this.client, call, operation, input.messageSid, zeroMessage);
    if ('kind' in result) return result;
    const { exchange, authorization, sid } = result;
    const { response } = exchange;
    if (response.status !== 200) {
      if (!isDefiniteMessageRefusal(exchange))
        return newMutationRetry(twilioFailure(operation, 'AVAILABILITY', 'Twilio message redaction outcome is unknown'));
      if (response.status === 404) {
        return newMutationBranch('notFound', zeroMessage, this.client.receipt(call, response, sid),
          twilioFailure(operation, 'NOT_FOUND', 'Twilio has no message with that SID'));
      }
      const code = errorCode(response.body);
      return newMutationBranch('providerRejected', zeroMessage, this.client.receipt(call, response, sid, code),
        rejection(operation, 'message redaction', response.status, code));
    }
    if (exchange.isBodyReadFailed || exchange.isTooLarge)
      return newMutationRetry(twilioFailure(operation, 'TRANSPORT', 'Twilio message redaction response was interrupted'));
    try {
      const message = this.client.decodeMessage(response.body, authorization);
      if (message.sid !== sid) throw new TypeError('message SID differs');
      return newMutationBranch('redacted', message, this.client.receipt(call, response, sid));
    } catch {
      return newMutationRetry(twilioFailure(operation, 'PROTOCOL', 'Twilio message redaction response was invalid'));
    }
  }
}

type MessageResponse = Extract<TwilioExchange, { response: ProviderResponse }>;

async function performMessageWrite<Output>(
  client: TwilioClient, call: Call, operation: 'deleteMessage' | 'redactMessage', messageSid: string, empty: Output,
): Promise<MutationAttempt<Output> | { exchange: MessageResponse; authorization: TwilioAuthorization; sid: string }> {
  const sid = messageSid?.trim() ?? '';
  if (!messagePattern.test(sid)) {
    return newMutationBranch('defect', empty, {},
      twilioFailure(operation, 'VALIDATION', 'message SID must be SM or MM followed by 32 lowercase hexadecimal characters'));
  }
  const auth = await client.authorization(call, operation);
  if ('failure' in auth) return auth.isTransient ? newMutationRetry(auth.failure) : newMutationBranch('defect', empty, {}, auth.failure);
  const isDelete = operation === 'deleteMessage';
  const action = isDelete ? 'deletion' : 'redaction';
  const form = isDelete ? undefined : new URLSearchParams({ Body: '' });
  const exchange = await client.exchange(call, auth.authorization, isDelete ? 'DELETE' : 'POST', `${client.messagesURL}/${sid}.json`, form);
  if ('error' in exchange)
    return newMutationRetry(twilioFailure(operation, 'TRANSPORT', `Twilio message ${action} is temporarily unavailable`));
  const { response } = exchange;
  if (response.status === 429)
    return newMutationRetry(twilioFailure(operation, 'RATE_LIMIT', `Twilio rate limited message ${action}`), retryAfter(response, client.currentTime()));
  if (response.status === 408 || response.status >= 500)
    return newMutationRetry(twilioFailure(operation, 'AVAILABILITY', `Twilio message ${action} is temporarily unavailable`));
  return { exchange, authorization: auth.authorization, sid };
}

function isDefiniteMessageRefusal(exchange: MessageResponse): boolean {
  const { response } = exchange;
  if (exchange.isTooLarge || exchange.isBodyReadFailed || !definiteRefusalStatuses.has(response.status)) return false;
  try {
    const value: unknown = JSON.parse(Buffer.from(response.body).toString('utf8'));
    return isRecord(value) && Object.keys(value).length === 1 && [20003, 20404].includes(errorCode(response.body));
  } catch {
    return false;
  }
}

function isPageInteger(value: unknown): value is number {
  return typeof value === 'number' && Number.isSafeInteger(value) && value >= 0;
}

function decodePageInteger(resource: Record<string, unknown>, key: string, tokens: WeakMap<object, Map<string, string>>): number {
  const value = resource[key];
  if (value == null) return 0;
  if (!isPageInteger(value) || !/^-?(?:0|[1-9][0-9]*)$/.test(tokens.get(resource)?.get(key) ?? ''))
    throw new TypeError('message list pagination is invalid');
  return value;
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return value !== null && typeof value === 'object' && !Array.isArray(value);
}
