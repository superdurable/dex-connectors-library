// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { BodyTooLargeError, ProviderTransportError, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { SecretString, type Call, type CredentialProvider, type Failure, type QueryAttempt } from '@superdurable/connectors-sdk';
import { newQueryBranch, newQueryRetry } from '@superdurable/connectors-sdk';
import type { Config, Credentials } from './generated/models.js';
import { GetStatsOperation, ListTemplatesOperation } from './operations.js';
import { GetContactOperation, SearchContactsOperation, ListContactsOperation, UpsertContactOperation, DeleteContactOperation, GetListOperation, ListListsOperation, UpdateListOperation, DeleteListOperation, CreateListOperation, SendMailOperation } from './marketing.js';

/** Injectable HTTP sender for deterministic provider tests. */
export type SendGridRequestSender = (request: ProviderRequest) => Promise<ProviderResponse>;
/** Optional dependencies for provider tests. */
export interface SendGridClientOptions { /** Custom sender. */ send?: SendGridRequestSender; /** Clock for Retry-After. */ now?: () => Date }

export interface Exchange {
  status: number;
  body: Uint8Array;
  retryAfterMs: number;
  error?: 'credential' | 'request' | 'tooLarge' | 'interrupted';
}

/** Validated SendGrid client resolving the current key for every attempt. */
export class SendGridClient {
  private readonly baseUrl: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly send: SendGridRequestSender;
  private readonly now: () => Date;

  /** Validate local configuration without making a provider request. */
  constructor(config: Config, private readonly credentials: CredentialProvider<Credentials>, options: SendGridClientOptions = {}) {
    if (!credentials) throw new TypeError('SendGrid credential source is required');
    this.baseUrl = validateBaseURL(config.baseUrl || 'https://api.sendgrid.com');
    this.timeoutMs = config.timeoutMs || 15_000;
    this.maxResponseBytes = config.maxResponseBytes || 1_048_576;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0 || !Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0) throw new TypeError('SendGrid timeout and maxResponseBytes must be positive');
    this.send = options.send ?? sendProviderRequest;
    this.now = options.now ?? (() => new Date());
  }

  /** Bind the statistics query. */ getStats(): GetStatsOperation { return new GetStatsOperation(this); }
  /** Bind the template listing query. */ listTemplates(): ListTemplatesOperation { return new ListTemplatesOperation(this); }

  /** Read one marketing contact. */
  getContact(): GetContactOperation { return new GetContactOperation(this); }
  /** Search marketing contacts with a bounded SGQL expression. */
  searchContacts(): SearchContactsOperation { return new SearchContactsOperation(this); }
  /** Read the recent contact sample. */
  listContacts(): ListContactsOperation { return new ListContactsOperation(this); }
  /** Queue a contact upsert by email. */
  upsertContact(): UpsertContactOperation { return new UpsertContactOperation(this); }
  /** Queue deletion of one contact. */
  deleteContact(): DeleteContactOperation { return new DeleteContactOperation(this); }
  /** Read one static marketing list. */
  getList(): GetListOperation { return new GetListOperation(this); }
  /** Read one page of static marketing lists. */
  listLists(): ListListsOperation { return new ListListsOperation(this); }
  /** Replace a static marketing list name. */
  updateList(): UpdateListOperation { return new UpdateListOperation(this); }
  /** Delete a list while retaining its contacts. */
  deleteList(): DeleteListOperation { return new DeleteListOperation(this); }
  /** Create a static marketing list. */
  createList(): CreateListOperation { return new CreateListOperation(this); }
  /** Submit one transactional email for delivery. */
  sendMail(): SendMailOperation { return new SendMailOperation(this); }

  /** Perform one provider attempt and classify its transport and status. */
  async query<Output>(call: Call, operation: string, branch: string, path: string, parameters: URLSearchParams, empty: Output,
    decode: (body: Uint8Array) => Output, options: { method?: string; body?: Uint8Array | undefined; hasNotFound?: boolean } = {}): Promise<QueryAttempt<Output>> {
    const failure = (kind: Failure['kind'], message: string): Failure => ({ kind, provider: 'sendgrid', operation, message });
    const failed = (selected: string, kind: Failure['kind'], message: string): QueryAttempt<Output> => newQueryBranch(selected, empty, {}, failure(kind, message));
    const response = await this.request(call, options.method ?? 'GET', path, parameters, options.body, call.context.cancellationSignal);
    if (response.error === 'credential') return failed('defect', 'AUTHENTICATION', 'connection credentials are unavailable or invalid');
    if (response.error === 'request') return newQueryRetry(failure('AVAILABILITY', 'provider request failed'));
    const { status, body, retryAfterMs } = response;
    if (status === 429) return newQueryRetry(failure('RATE_LIMIT', 'provider rate limited the request'), retryAfterMs);
    if (status === 408 || status >= 500) return newQueryRetry(failure('AVAILABILITY', 'provider is temporarily unavailable'), retryAfterMs);
    if (status === 404 && options.hasNotFound) return failed('notFound', 'NOT_FOUND', 'provider did not find the resource');
    if (status !== 200) return failed('providerRejected', 'PROVIDER_REJECTION', 'provider rejected the request with HTTP ' + status);
    if (response.error === 'tooLarge') return failed('invalidResponse', 'RESPONSE_TOO_LARGE', 'provider response exceeded the configured limit');
    if (response.error) return newQueryRetry(failure('AVAILABILITY', 'provider response was interrupted'));
    try { return newQueryBranch(branch, decode(body), {}); }
    catch { return failed('invalidResponse', 'PROTOCOL', 'provider returned an invalid response'); }
  }

  /** Make one bounded request with call-time credentials and a cancellation signal. */
  async request(call: Call, method: string, path: string, parameters: URLSearchParams, body: Uint8Array | undefined, signal: AbortSignal): Promise<Exchange> {
    const empty = { status: 0, body: new Uint8Array(), retryAfterMs: 0 };
    let key: string;
    try {
      const resolved = await this.credentials.resolve(call, signal);
      key = resolved.apiKey instanceof SecretString ? resolved.apiKey.reveal() : '';
      if (!isHeaderSafeCredential(key)) return { ...empty, error: 'credential' };
    } catch { return { ...empty, error: 'credential' }; }
    const query = encodeQueryParameters(parameters);
    const headers: Record<string, string> = { Authorization: 'Bearer ' + key, Accept: 'application/json' };
    if (body !== undefined) headers['Content-Type'] = 'application/json';
    try {
      const response = await this.send({
        url: this.baseUrl + path + (query ? '?' + query : ''), method, headers,
        ...(body === undefined ? {} : { body }),
        maxResponseBytes: this.maxResponseBytes, timeoutMs: this.timeoutMs,
        addressPolicy: this.baseUrl === 'https://api.sendgrid.com' ? 'publicHTTPS' : 'privateNetworkHTTP', signal,
      });
      const retryAfterMs = this.retryAfter(response.headers['retry-after']);
      if (response.body.length > this.maxResponseBytes) {
        return { status: response.status, body: empty.body, retryAfterMs, error: 'tooLarge' };
      }
      return { status: response.status, body: response.body, retryAfterMs };
    } catch (error) {
      if ((error instanceof BodyTooLargeError || error instanceof ProviderTransportError) && error.status !== undefined) {
        return { status: error.status, body: empty.body, retryAfterMs: this.retryAfter(error.headers?.['retry-after']),
          error: error instanceof BodyTooLargeError ? 'tooLarge' : 'interrupted' };
      }
      return { ...empty, error: 'request' };
    }
  }

  private retryAfter(header: string | string[] | undefined): number {
    return parseRetryAfter(Array.isArray(header) ? header[0] ?? '' : header ?? '', this.now());
  }
}

function encodeQueryParameters(parameters: URLSearchParams): string {
  return [...parameters.entries()]
    .sort(([left], [right]) => Buffer.compare(Buffer.from(left), Buffer.from(right)))
    .map(([key, value]) => `${goQueryEscape(key)}=${goQueryEscape(value)}`)
    .join('&');
}

function goQueryEscape(value: string): string {
  let encoded = '';
  for (const byte of Buffer.from(value, 'utf8')) {
    if ((byte >= 65 && byte <= 90) || (byte >= 97 && byte <= 122) ||
      (byte >= 48 && byte <= 57) || byte === 45 || byte === 46 || byte === 95 || byte === 126) {
      encoded += String.fromCharCode(byte);
    } else if (byte === 32) {
      encoded += '+';
    } else {
      encoded += `%${byte.toString(16).toUpperCase().padStart(2, '0')}`;
    }
  }
  return encoded;
}
