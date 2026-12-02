// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { BodyTooLargeError, isHeaderSafeCredential, parseRetryAfter, ProviderStalledError, ProviderTransportError, readErrorTokens, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { isIP } from 'node:net';
import { z } from 'zod';
import { defaultTriggerLogger, ReauthorizationRequiredError, type Call, type CredentialProvider, type Failure, type Receipt, type TriggerLogger } from '@superdurable/connectors-sdk';
import { ConnectionNotSelectedError, CredentialBrokerRejectedError, ObjectNotFoundError } from '@superdurable/connectors-sdk/projectconfig';
import { decodeSignedInteger, isCredentialMaterialError, parseJSONNumberTokens, type Config, type Credentials, type SignedInteger } from './generated/models.js';
import { RequestSpacingLimiter } from './request_spacing_limiter.js';
import { CreateTicketOperation, GetTicketOperation, SearchTicketsOperation, UpdateTicketOperation } from './operations.js';
import * as management from './management.js';

/** Injectable transport and receipt clock for deterministic provider tests. */
export interface ZendeskClientOptions {
  /** Local compatible API base URL, validated against provider address policy. */
  apiBaseURL?: string;
  /** Substitute the production safe HTTP sender. */
  send?: (request: ProviderRequest) => Promise<ProviderResponse>;
  /** Receipt, Retry-After, and ticketChanged baseline clock. */
  now?: () => Date;
  /**
   * Receives the ticketChanged runner's records: seeds, cursor resets, failed polls, rate-limit pauses, and the
   * durable inboxes newProjectTicketTriggerRunner opens. Records carry binding identity and never ticket payloads,
   * cursors, or credentials. Omitted uses defaultTriggerLogger. Operation Steps do not log.
   */
  logger?: TriggerLogger;
  /**
   * How many incremental ticket export requests every ticketChanged binding of this client may start per minute
   * together, from 1 to 600. Omitted uses DefaultIncrementalExportRequestsPerMinute; an account with Zendesk's High
   * Volume API add-on may pass 30. Other integrations on the same account share Zendesk's limit, and a 429 still
   * pauses the bindings.
   */
  incrementalExportRequestsPerMinute?: number;
}

/** Zendesk's documented incremental export rate limit for an account without the High Volume API add-on. */
export const DefaultIncrementalExportRequestsPerMinute = 10;
// Keeps a ticketChanged poll loop from spending the export rate limit on empty polls.
const minimumPollIntervalMs = 5_000;

/** Classified response to one Zendesk HTTP request. */
export type ZendeskExchange =
  | { outcome: 'success'; response: ZendeskResponse }
  | { outcome: 'retry' | 'notSent' | 'notFound' | 'rejected' | 'invalid' | 'defect'; response: ZendeskResponse; failure: Failure; retryAfterMs?: number };

/** Per-request transport options of one exchange. */
export interface ZendeskExchangeOptions {
  /** Replaces the call's cancellation signal, such as the fence's write window. */ signal?: AbortSignal;
  /** Reports a provably unsent fenced write as notSent. */ isFencedWrite?: boolean;
}

/** Secret-free response details needed by operations. */
export interface ZendeskResponse {
  status: number; headers: ProviderResponse['headers']; body: Uint8Array; requestId: string;
  /** A non-2xx body exceeded maxResponseBytes, so it cannot prove a refusal. */ hasOversizedBody?: boolean;
  /** A non-2xx body carries a ticket ID, which contradicts a refusal. */ hasTicketIdentity?: boolean;
  /** A non-2xx body contains the API token, so it cannot prove a refusal. */ hasCredentialEcho?: boolean;
  /** A non-2xx body contains a safe provider error token. */ hasReadableError?: boolean;
  /** A non-2xx body may contain an accepted resource identity. */ hasOtherProviderIdentity?: boolean;
}

/** Resolved credentials, or a failure that only reconnecting fixes (terminal) or that may pass (transient). */
export type ZendeskWriteCredentials =
  | { kind: 'resolved'; credentials: { email: string; apiToken: string } }
  | { kind: 'terminal' | 'transient'; failure: Failure };

/** Authenticated Zendesk Support client shared across Dex Steps. */
export class ZendeskClient {
  private readonly apiBaseURL: string;
  readonly agentTicketURL: string;
  private readonly maxResponseBytes: number;
  private readonly credentials: CredentialProvider<Credentials>;
  private readonly send: (request: ProviderRequest) => Promise<ProviderResponse>;
  private readonly now: () => Date;
  /** Delay between ticketChanged polls in milliseconds, at least 5 seconds; one minute by default. */ readonly pollIntervalMs: number;
  /** Receives the ticketChanged runner's and durable inboxes' records. */ readonly triggerLogger: TriggerLogger;
  /** Spaces incremental export requests across every ticketChanged binding of this client. */ readonly exportRequestLimiter: RequestSpacingLimiter;

  /**
   * Validate account configuration and bind the current credential provider. Throws for an invalid subdomain or
   * response limit, a pollInterval under 5s, or an export request rate outside 1 to 600.
   */
  constructor(config: Config, credentials: CredentialProvider<Credentials>, options: ZendeskClientOptions = {}) {
    if (!/^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$/.test(config.subdomain)) throw new TypeError('Zendesk subdomain must be lowercase letters, digits, and hyphens');
    if (!credentials) throw new TypeError('Zendesk credential provider is required');
    const maxResponseBytes = config.maxResponseBytes ?? 4_194_304;
    if (!Number.isSafeInteger(maxResponseBytes) || maxResponseBytes < 1) throw new TypeError('Zendesk response limit must be positive');
    this.pollIntervalMs = config.pollIntervalMs ?? 60_000;
    if (!Number.isSafeInteger(this.pollIntervalMs) || this.pollIntervalMs < minimumPollIntervalMs) throw new TypeError('Zendesk pollInterval must be at least 5s');
    const requestsPerMinute = options.incrementalExportRequestsPerMinute ?? DefaultIncrementalExportRequestsPerMinute;
    if (!Number.isSafeInteger(requestsPerMinute) || requestsPerMinute < 1 || requestsPerMinute > 600) throw new TypeError('Zendesk incremental export requests per minute must be 1 to 600');
    this.exportRequestLimiter = new RequestSpacingLimiter(60_000 / requestsPerMinute);
    this.triggerLogger = options.logger ?? defaultTriggerLogger;
    this.apiBaseURL = validateBaseURL(options.apiBaseURL ?? `https://${config.subdomain}.zendesk.com/api/v2`);
    this.agentTicketURL = `https://${config.subdomain}.zendesk.com/agent/tickets/`;
    this.maxResponseBytes = maxResponseBytes;
    this.credentials = credentials;
    this.send = options.send ?? sendProviderRequest;
    this.now = options.now ?? (() => new Date());
  }

  /** Bind searchTickets. */ searchTickets(): SearchTicketsOperation { return new SearchTicketsOperation(this); }
  /** Bind getTicket. */ getTicket(): GetTicketOperation { return new GetTicketOperation(this); }
  /** Bind createTicket. */ createTicket(): CreateTicketOperation { return new CreateTicketOperation(this); }
  /** Bind updateTicket. */ updateTicket(): UpdateTicketOperation { return new UpdateTicketOperation(this); }
  /** Bind listTickets. */ listTickets(): management.ListTicketsOperation { return new management.ListTicketsOperation(this); }
  /** Bind deleteTicket. */ deleteTicket(): management.DeleteTicketOperation { return new management.DeleteTicketOperation(this); }
  /** Bind recoverSuspendedTicket. */ recoverSuspendedTicket(): management.RecoverSuspendedTicketOperation { return new management.RecoverSuspendedTicketOperation(this); }
  /** Bind listTicketFields. */ listTicketFields(): management.ListTicketFieldsOperation { return new management.ListTicketFieldsOperation(this); }
  /** Bind getTicketField. */ getTicketField(): management.GetTicketFieldOperation { return new management.GetTicketFieldOperation(this); }
  /** Bind listUsers. */ listUsers(): management.ListUsersOperation { return new management.ListUsersOperation(this); }
  /** Bind getUser. */ getUser(): management.GetUserOperation { return new management.GetUserOperation(this); }
  /** Bind searchUsers. */ searchUsers(): management.SearchUsersOperation { return new management.SearchUsersOperation(this); }
  /** Bind createUser. */ createUser(): management.CreateUserOperation { return new management.CreateUserOperation(this); }
  /** Bind updateUser. */ updateUser(): management.UpdateUserOperation { return new management.UpdateUserOperation(this); }
  /** Bind deleteUser. */ deleteUser(): management.DeleteUserOperation { return new management.DeleteUserOperation(this); }
  /** Bind listOrganizations. */ listOrganizations(): management.ListOrganizationsOperation { return new management.ListOrganizationsOperation(this); }
  /** Bind countOrganizations. */ countOrganizations(): management.CountOrganizationsOperation { return new management.CountOrganizationsOperation(this); }
  /** Bind getOrganization. */ getOrganization(): management.GetOrganizationOperation { return new management.GetOrganizationOperation(this); }
  /** Bind getOrganizationRelated. */ getOrganizationRelated(): management.GetOrganizationRelatedOperation { return new management.GetOrganizationRelatedOperation(this); }
  /** Bind listUserOrganizations. */ listUserOrganizations(): management.ListUserOrganizationsOperation { return new management.ListUserOrganizationsOperation(this); }
  /** Bind getUserRelated. */ getUserRelated(): management.GetUserRelatedOperation { return new management.GetUserRelatedOperation(this); }
  /** Bind createOrganization. */ createOrganization(): management.CreateOrganizationOperation { return new management.CreateOrganizationOperation(this); }
  /** Bind updateOrganization. */ updateOrganization(): management.UpdateOrganizationOperation { return new management.UpdateOrganizationOperation(this); }
  /** Bind deleteOrganization. */ deleteOrganization(): management.DeleteOrganizationOperation { return new management.DeleteOrganizationOperation(this); }
  /** Return the current time of the injected clock. */ currentTime(): Date { return this.now(); }

  /** Resolve current credentials without exposing provider secrets through failures. */
  async resolveCredentials(call: Call): Promise<{ email: string; apiToken: string } | undefined> {
    try {
      const current = await this.credentials.resolve(call, call.context.cancellationSignal);
      const apiToken = current.apiToken?.reveal();
      if (!isBareEmailAddress(current.email) || !apiToken || !isHeaderSafeCredential(apiToken)) return undefined;
      return { email: current.email, apiToken };
    } catch { return undefined; }
  }

  /** Resolve credentials for a Mutation and classify a failure as terminal or transient. */
  async resolveWriteCredentials(call: Call, operation: string): Promise<ZendeskWriteCredentials> {
    let current: Credentials;
    try { current = await this.credentials.resolve(call, call.context.cancellationSignal); }
    catch (error) {
      const isTerminal = error instanceof ReauthorizationRequiredError || error instanceof ObjectNotFoundError || error instanceof ConnectionNotSelectedError || error instanceof CredentialBrokerRejectedError || isCredentialMaterialError(error) || error instanceof z.ZodError;
      return isTerminal
        ? { kind: 'terminal', failure: zendeskFailure(operation, 'AUTHENTICATION', 'connection credentials are unavailable') }
        : { kind: 'transient', failure: zendeskFailure(operation, 'AVAILABILITY', 'connection credentials could not be read') };
    }
    let apiToken: string | undefined;
    try { apiToken = current.apiToken?.reveal(); } catch { apiToken = undefined; }
    if (!isBareEmailAddress(current.email) || !apiToken || !isHeaderSafeCredential(apiToken)) return { kind: 'terminal', failure: zendeskFailure(operation, 'AUTHENTICATION', 'connection credentials are unavailable') };
    return { kind: 'resolved', credentials: { email: current.email, apiToken } };
  }

  /** Send and classify one request, keeping status classification independent of error-body size. */
  async exchange(call: Call, credentials: { email: string; apiToken: string }, operation: string, method: 'GET' | 'POST' | 'PUT' | 'DELETE', path: string, query?: Record<string, string>, payload?: unknown, idempotencyKey?: string, options: ZendeskExchangeOptions = {}): Promise<ZendeskExchange> {
    const headers: Record<string, string> = {
      Authorization: `Basic ${Buffer.from(`${credentials.email}/token:${credentials.apiToken}`).toString('base64')}`,
      Accept: 'application/json',
    };
    if (payload !== undefined) headers['Content-Type'] = 'application/json';
    if (idempotencyKey) headers['Idempotency-Key'] = idempotencyKey;
    const suffix = query ? `?${Object.keys(query).sort().map(key => `${goQueryEscape(key)}=${goQueryEscape(query[key]!)}`).join('&')}` : '';
    const request: ProviderRequest = {
      url: `${this.apiBaseURL}${path}${suffix}`, method, headers,
      maxResponseBytes: this.maxResponseBytes, timeoutMs: 9_000,
      addressPolicy: this.apiBaseURL.startsWith('https://') ? 'publicHTTPS' : 'privateNetworkHTTP',
      signal: options.signal ?? call.context.cancellationSignal,
      ...(payload === undefined ? {} : { body: Buffer.from(JSON.stringify(payload), 'utf8') }),
    };
    let response: ZendeskResponse;
    let oversized = false;
    try {
      const sent = await this.send(request);
      response = { status: sent.status, headers: sent.headers, body: sent.body, requestId: header(sent.headers, 'x-zendesk-request-id') };
    } catch (error) {
      if (options.isFencedWrite && error instanceof ProviderTransportError && error.isProvablyNotSent) {
        return { outcome: 'notSent', response: emptyResponse(), failure: zendeskFailure(operation, 'TRANSPORT', 'Zendesk could not be reached; no request was sent') };
      }
      if ((error instanceof ProviderTransportError || error instanceof ProviderStalledError) && error.status !== undefined && error.headers !== undefined) {
        // The status is kept: a write answered 2xx was accepted even when its body breaks.
        const partial = { status: error.status, headers: error.headers, body: new Uint8Array(), requestId: header(error.headers, 'x-zendesk-request-id') };
        return { outcome: 'retry', response: partial, failure: zendeskFailure(operation, 'TRANSPORT', 'Zendesk response could not be read') };
      }
      if (!(error instanceof BodyTooLargeError) || error.status === undefined || error.headers === undefined) {
        return { outcome: 'retry', response: emptyResponse(), failure: zendeskFailure(operation, 'TRANSPORT', 'Zendesk request failed before a response arrived') };
      }
      response = { status: error.status, headers: error.headers, body: new Uint8Array(), requestId: header(error.headers, 'x-zendesk-request-id') };
      oversized = true;
    }
    if (response.status >= 200 && response.status < 300) {
      if (oversized) return { outcome: 'invalid', response, failure: zendeskFailure(operation, 'RESPONSE_TOO_LARGE', 'Zendesk response exceeds the configured maxResponseBytes limit') };
      if (Buffer.from(response.body).includes(Buffer.from(credentials.apiToken))) return { outcome: 'invalid', response: { ...response, body: new Uint8Array() }, failure: zendeskFailure(operation, 'PROTOCOL', 'Zendesk response reflected the connection credential') };
      return { outcome: 'success', response };
    }
    const summary = describeError(response.body, credentials.apiToken);
    const token = readErrorTokens(response.body, ['/error'])[0];
    const hasCredentialEcho = credentials.apiToken !== '' && Buffer.from(response.body).includes(Buffer.from(credentials.apiToken));
    response = { ...response, hasOversizedBody: oversized, hasTicketIdentity: hasTicketIdentity(response.body), ...(hasCredentialEcho ? { hasCredentialEcho } : {}),
      hasReadableError: !!token && !token.includes(credentials.apiToken),
      hasOtherProviderIdentity: hasOtherProviderIdentity(response.body), body: new Uint8Array() };
    const status = response.status;
    const retryAfterMs = parseRetryAfter(header(response.headers, 'retry-after'), this.now());
    if (status === 429) return { outcome: 'retry', response, failure: zendeskFailure(operation, 'RATE_LIMIT', `Zendesk rate limited the request (HTTP 429)${summary}`), retryAfterMs };
    if (status === 408 || status === 409 || status >= 500) return { outcome: 'retry', response, failure: zendeskFailure(operation, status === 409 ? 'CONFLICT' : 'AVAILABILITY', `Zendesk could not complete the request yet (HTTP ${status})${summary}`), retryAfterMs };
    if (status === 404 || status === 410) return { outcome: 'notFound', response, failure: zendeskFailure(operation, 'NOT_FOUND', `Zendesk found no such resource (HTTP ${status})${summary}`) };
    if (status >= 300 && status < 400) return { outcome: 'rejected', response, failure: zendeskFailure(operation, 'PROTOCOL', `Zendesk redirected the request (HTTP ${status}); check that the subdomain is the zendesk.com account subdomain`) };
    const kind = summary.includes('IdempotentRequestError') ? 'CONFLICT' : status === 401 ? 'AUTHENTICATION' : status === 403 ? 'AUTHORIZATION' : status === 400 || status === 422 ? 'VALIDATION' : 'PROVIDER_REJECTION';
    return { outcome: 'rejected', response, failure: zendeskFailure(operation, kind, `Zendesk rejected the request (HTTP ${status})${summary}`) };
  }

  /** Produce a provider receipt with the same ticket object ID as Go. */
  receipt(call: Call, response: ZendeskResponse, ticketId: SignedInteger = 0): Receipt {
    return { callId: call.id, provider: 'zendesk', observedAt: this.now().toISOString().replace(/\.000Z$/, 'Z'),
      ...(call.idempotencyKey ? { idempotencyKey: call.idempotencyKey } : {}),
      ...(response.requestId ? { providerRequestId: response.requestId } : {}),
      ...(isPositiveInteger(ticketId) ? { providerObjectId: integerText(ticketId) } : {}) };
  }
}

/** Construct a credential-safe failure for one operation. */
export function zendeskFailure(operation: string, kind: Failure['kind'], message: string): Failure { return { kind, provider: 'zendesk', operation, message }; }
/** Return one case-insensitive provider response header. */
export function header(headers: ProviderResponse['headers'], name: string): string { const value = headers[name.toLowerCase()]; return Array.isArray(value) ? (value[0] ?? '') : (value ?? ''); }
function emptyResponse(): ZendeskResponse { return { status: 0, headers: {}, body: new Uint8Array(), requestId: '' }; }
/** Report a body whose ticket object carries a positive integer ID, as Go decodes it. */
function hasTicketIdentity(body: Uint8Array): boolean {
  try {
    const parsed = parseJSONNumberTokens(Buffer.from(body).toString('utf8'));
    if (!parsed || typeof parsed !== 'object' || Array.isArray(parsed)) return false;
    const ticket = (parsed as Record<string, unknown>).ticket;
    if (!ticket || typeof ticket !== 'object' || Array.isArray(ticket)) return false;
    const id = (ticket as Record<string, unknown>).id;
    return isPositiveInteger(decodeSignedInteger(id));
  } catch { return false; }
}
/** Return the exact decimal digits of a decoded provider ID. */
export function integerText(value: SignedInteger): string {
  return typeof value === 'number' ? String(value) : value.rawJSON;
}

/** Report whether the value is a positive signed 64-bit integer. */
export function isPositiveInteger(value: unknown): value is SignedInteger {
  try { return BigInt(integerText(decodeSignedInteger(value))) > 0n; }
  catch { return false; }
}

function hasOtherProviderIdentity(body: Uint8Array): boolean {
  try {
    const parsed = parseJSONNumberTokens(Buffer.from(body).toString('utf8'));
    if (!parsed || typeof parsed !== 'object' || Array.isArray(parsed)) return true;
    const row = parsed as Record<string, unknown>;
    if (row.data != null || isPositiveInteger(decodeSignedInteger(row.id ?? 0))) return true;
    return ['user', 'organization'].some(field => {
      const value = row[field];
      if (value == null) return false;
      if (typeof value !== 'object' || Array.isArray(value)) return true;
      return isPositiveInteger(decodeSignedInteger((value as Record<string, unknown>).id ?? 0));
    });
  } catch { return true; }
}

function goQueryEscape(value: string): string { return encodeURIComponent(Buffer.from(value, 'utf8').toString('utf8')).replace(/%20/g, '+').replace(/[!'()*]/g, character => `%${character.charCodeAt(0).toString(16).toUpperCase()}`); }
function describeError(body: Uint8Array, secret: string): string {
  try {
    const parsed: unknown = JSON.parse(Buffer.from(body).toString('utf8'));
    if (!parsed || typeof parsed !== 'object' || Array.isArray(parsed)) return '';
    const error = parsed as Record<string, unknown>;
    const parts: string[] = [];
    const errorToken = readErrorTokens(body, ['/error'])[0];
    if (errorToken && !errorToken.includes(secret)) parts.push(errorToken);
    if (error.details && typeof error.details === 'object' && !Array.isArray(error.details)) {
      const details = Object.keys(error.details).filter(key => /^[a-z][a-z0-9_]{0,63}$/.test(key) && !key.includes(secret)).sort().slice(0, 5);
      const fields = details.map(key => { const token = readErrorTokens(body, [`/details/${key}/0/type`, `/details/${key}/0/error`])[0]; return `${key}${token && !token.includes(secret) ? `=${token}` : ''}`; });
      if (fields.length) parts.push(`details: ${fields.join(', ')}`);
    }
    return parts.length ? ` [${parts.join('; ')}]` : '';
  } catch { return ''; }
}
/** Match Go's bare mail.ParseAddress result, including Unicode atoms and domain literals. */
export function isBareEmailAddress(value: string): boolean {
  if (/[\s\p{Cc}"'()<>,;]/u.test(value) || value.includes('\\')) return false;
  const at = value.lastIndexOf('@');
  if (at < 1 || at !== value.indexOf('@') || at === value.length - 1) return false;
  const local = value.slice(0, at);
  const domain = value.slice(at + 1);
  const dotAtom = /^[^\s@.[\]:]+(?:\.[^\s@.[\]:]+)*$/u;
  if (!dotAtom.test(local)) return false;
  if (domain.startsWith('[') && domain.endsWith(']')) return !domain.includes('%') && isIP(domain.slice(1, -1)) !== 0;
  return dotAtom.test(domain);
}
