// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { newMutationBranch, newMutationRetry, newQueryBranch, newQueryRetry, ReauthorizationRequiredError, zeroReceipt, type Call, type CredentialProvider, type Failure, type MutationAttempt, type QueryAttempt } from '@superdurable/connectors-sdk';
import { ConnectionNotSelectedError, CredentialBrokerRejectedError, ObjectNotFoundError } from '@superdurable/connectors-sdk/projectconfig';
import { BodyTooLargeError, ProviderStalledError, ProviderTransportError, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { isCredentialMaterialError, type Config, type Credentials, type SelectRowsOutput, type UpsertRowsOutput } from './generated/models.js';
import { CreateRowOperation, DeleteRowOperation, GetRowOperation, SelectRowsOperation, UpdateRowOperation, UpsertRowsOperation } from './operations.js';

const emptyOutput = { data: null };

/** Injectable provider transport for deterministic tests. */
export type SupabaseRequestSender = (request: ProviderRequest) => Promise<ProviderResponse>;
/** Dependencies used by one provider client. */
export interface SupabaseClientOptions {
  /** Sender; production uses the SDK transport. */ send?: SupabaseRequestSender;
}

type FailedExchange = { branch?: string; failure: Failure; retryAfterMs?: number; status?: number; refusalBody?: Uint8Array };
type Exchange = { body: Uint8Array } | FailedExchange;

const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);
const rowWrites = new Set(['createRow', 'updateRow', 'deleteRow']);

/** Supabase REST client with immutable configuration and credentials resolved per call. */
export class SupabaseClient {
  private readonly baseUrl: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly send: SupabaseRequestSender;
  /** Validate settings without contacting Supabase. */
  constructor(config: Config, private readonly credentials: CredentialProvider<Credentials>, options: SupabaseClientOptions = {}) {
    if (!credentials) throw new TypeError('Supabase credentials are required');
    this.baseUrl = validateBaseURL(config.baseUrl);
    this.timeoutMs = config.timeoutMs || 15_000;
    this.maxResponseBytes = config.maxResponseBytes || 2_097_152;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0) throw new TypeError('Supabase timeout must be positive');
    if (!Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0) throw new TypeError('Supabase maxResponseBytes must be positive');
    this.send = options.send ?? sendProviderRequest;
  }
  /** Bind the select query. */ selectRows(): SelectRowsOperation { return new SelectRowsOperation(this); }
  /** Bind the repeat-safe upsert mutation. */ upsertRows(): UpsertRowsOperation { return new UpsertRowsOperation(this); }

  /** Bind a single-row equality lookup. */
  getRow(): GetRowOperation { return new GetRowOperation(this); }
  /** Bind a fenced insert. */
  createRow(): CreateRowOperation { return new CreateRowOperation(this); }
  /** Bind an absolute filtered update. */
  updateRow(): UpdateRowOperation { return new UpdateRowOperation(this); }
  /** Bind a repeat-safe filtered delete. */
  deleteRow(): DeleteRowOperation { return new DeleteRowOperation(this); }

  /** Make one exchange, applying the Go provider status and body rules. */
  async exchange(call: Call, operation: string, method: 'GET' | 'POST' | 'PATCH' | 'DELETE', path: string, query: URLSearchParams,
    body?: Uint8Array, signal = call.context.cancellationSignal): Promise<Exchange> {
    let token: string;
    let credentials: Credentials;
    try { credentials = await this.credentials.resolve(call, signal); }
    catch (error) {
      if (!isTerminalCredentialError(error)) return { failure: failure(operation, 'AVAILABILITY', 'connection credentials are temporarily unavailable; nothing was sent') };
      return { branch: 'defect', failure: failure(operation, 'AUTHENTICATION', 'connection credentials are unavailable') };
    }
    try { token = credentials.apiKey.reveal(); }
    catch { return { branch: 'defect', failure: failure(operation, 'AUTHENTICATION', 'connection credentials are unavailable') }; }
    if (!token || !isHeaderSafeCredential(token)) return { branch: 'defect', failure: failure(operation, 'AUTHENTICATION', 'connection credential is invalid') };
    const sortedQuery = [...query.entries()].sort(([left], [right]) => Buffer.compare(Buffer.from(left), Buffer.from(right)));
    const encodedQuery = sortedQuery.map(([key, value]) => `${goQueryEscape(key)}=${goQueryEscape(value)}`).join('&');
    const url = this.baseUrl + path + (encodedQuery ? '?' + encodedQuery : '');
    const preference = operation === 'createRow' || method === 'PATCH' || method === 'DELETE'
      ? 'return=representation'
      : method === 'POST' ? 'resolution=merge-duplicates,return=representation' : undefined;
    let response: ProviderResponse;
    try {
      response = await this.send({ url, method,
        headers: { Accept: 'application/json', 'User-Agent': 'superdurable-supabase/0.1', apikey: token,
          ...(preference ? { Prefer: preference } : {}),
          ...(body ? { 'Content-Type': 'application/json' } : {}) },
        ...(body ? { body } : {}), maxResponseBytes: this.maxResponseBytes,
        timeoutMs: this.timeoutMs, signal,
        addressPolicy: this.baseUrl.startsWith('https://') ? 'publicHTTPS' : 'privateNetworkHTTP' });
    } catch (error) {
      if ((error instanceof BodyTooLargeError || error instanceof ProviderTransportError || error instanceof ProviderStalledError) &&
          error.status !== undefined) {
        const statusOutcome = classifyStatus(operation, method, error.status, error.headers?.['retry-after']);
        if (statusOutcome) {
          if (statusOutcome.branch === 'providerRejected' && rowWrites.has(operation))
            return { failure: failure(operation, 'PROTOCOL', 'provider rejection body could not be read') };
          return statusOutcome;
        }
        if (error instanceof BodyTooLargeError)
          return { branch: 'invalidResponse', failure: failure(operation, 'RESPONSE_TOO_LARGE', 'provider response exceeded the configured limit') };
        return { failure: failure(operation, 'AVAILABILITY', 'provider response was interrupted') };
      }
      return { failure: failure(operation, 'AVAILABILITY', 'provider request failed') };
    }
    const statusOutcome = classifyStatus(operation, method, response.status, response.headers['retry-after']);
    if (statusOutcome) {
      if (statusOutcome.branch === 'providerRejected' && rowWrites.has(operation)) {
        if (response.body.length > this.maxResponseBytes)
          return { failure: failure(operation, 'PROTOCOL', 'provider rejection body could not be read') };
        return { ...statusOutcome, refusalBody: response.body };
      }
      return statusOutcome;
    }
    if (response.body.length > this.maxResponseBytes)
      return { branch: 'invalidResponse', failure: failure(operation, 'RESPONSE_TOO_LARGE', 'provider response exceeded the configured limit') };
    let parsed: unknown;
    try { parsed = parseProviderJSON(response.body); }
    catch { return { branch: 'invalidResponse', failure: failure(operation, 'PROTOCOL', 'provider returned malformed JSON') }; }
    if ((operation === 'selectRows' || operation === 'upsertRows') && !Array.isArray(parsed)) return { branch: 'invalidResponse', failure: failure(operation, 'PROTOCOL', 'provider returned an incomplete response') };
    return { body: response.body };
  }
}

/** Report a credential failure that no later attempt resolves without a person. */
function isTerminalCredentialError(error: unknown): boolean {
  return isCredentialMaterialError(error) || error instanceof ReauthorizationRequiredError || error instanceof ObjectNotFoundError ||
    error instanceof ConnectionNotSelectedError || error instanceof CredentialBrokerRejectedError;
}

function classifyStatus(operation: string, method: string, status: number, retryHeader: string | string[] | undefined): FailedExchange | undefined {
  if (status === 429 || status === 408 || status >= 500) return { status, failure: failure(operation, status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY', 'provider is temporarily unavailable'), retryAfterMs: parseRetryAfter(Array.isArray(retryHeader) ? retryHeader[0] ?? '' : retryHeader ?? '') };
  if (status === (method === 'POST' ? 201 : 200) || (operation === 'upsertRows' && status === 200)) return undefined;
  const kind = status === 401 ? 'AUTHENTICATION' : status === 403 ? 'AUTHORIZATION' : status === 400 || status === 422 ? 'VALIDATION' : 'PROVIDER_REJECTION';
  // A repeated upsert merges the same rows by their conflict key, so an unknown outcome retries.
  if (operation === 'upsertRows' && !refusalStatuses.has(status))
    return { failure: failure(operation, kind, `provider rejected the request with HTTP ${status}`) };
  return { status, branch: 'providerRejected', failure: failure(operation, kind, `provider rejected the request with HTTP ${status}`) };
}

/** Build a secret-safe connector failure. */
export function failure(operation: string, kind: Failure['kind'], message: string): Failure { return { kind, provider: 'supabase', operation, message }; }
/** Convert one classified exchange to the query attempt. */
export function queryExchange(exchange: Exchange): QueryAttempt<SelectRowsOutput> {
  if ('body' in exchange) return newQueryBranch('selected', { data: parseProviderJSON(exchange.body) }, zeroReceipt());
  return exchange.branch ? newQueryBranch(exchange.branch, emptyOutput, zeroReceipt(), exchange.failure) : newQueryRetry(exchange.failure, exchange.retryAfterMs);
}
/** Convert one classified exchange to the mutation attempt. */
export function mutationExchange(exchange: Exchange): MutationAttempt<UpsertRowsOutput> {
  if ('body' in exchange) return newMutationBranch('upserted', { data: parseProviderJSON(exchange.body) }, zeroReceipt());
  if (exchange.branch === 'invalidResponse') return newMutationRetry(exchange.failure);
  return exchange.branch ? newMutationBranch(exchange.branch, emptyOutput, zeroReceipt(), exchange.failure) : newMutationRetry(exchange.failure, exchange.retryAfterMs);
}

/** Parse provider values while retaining exact JSON number tokens for Dex output. */
export function parseProviderJSON(body: Uint8Array): unknown {
  const rawJSON = (JSON as typeof JSON & { rawJSON(text: string): unknown }).rawJSON;
  return JSON.parse(Buffer.from(body).toString('utf8'), (_key, parsedValue: unknown, context?: { source?: string }) =>
    typeof parsedValue === 'number' && context?.source ? rawJSON(context.source) : parsedValue) as unknown;
}

function goQueryEscape(value: string): string {
  return encodeURIComponent(value).replace(/[!'()*]/g, character => `%${character.charCodeAt(0).toString(16).toUpperCase()}`).replace(/%20/g, '+');
}

/** Require structural refusal evidence before a write can select a terminal rejection. */
export function isDefiniteRowRefusal(exchange: FailedExchange): boolean {
  if (exchange.status === undefined || !refusalStatuses.has(exchange.status) || !exchange.refusalBody) return false;
  let value: unknown;
  try { value = JSON.parse(Buffer.from(exchange.refusalBody).toString('utf8')); }
  catch { return false; }
  if (!value || typeof value !== 'object' || Array.isArray(value)) return false;
  const { code, message } = value as Record<string, unknown>;
  return typeof code === 'string' && code.length > 0 && typeof message === 'string' &&
    message.length > 0 && !Object.hasOwn(value, 'data');
}

/** Apply provider outcomes to a repeatable filtered write. */
export function rowWriteExchange<Output>(exchange: FailedExchange, empty: Output): MutationAttempt<Output> {
  if (exchange.branch === 'invalidResponse' || (exchange.branch === 'providerRejected' && !isDefiniteRowRefusal(exchange)))
    return newMutationRetry(exchange.failure, exchange.retryAfterMs);
  return exchange.branch ? newMutationBranch(exchange.branch, empty, zeroReceipt(), exchange.failure) :
    newMutationRetry(exchange.failure, exchange.retryAfterMs);
}
