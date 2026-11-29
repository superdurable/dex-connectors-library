// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { SecretString, newQueryBranch, newQueryRetry, type Call, type CredentialProvider, type Failure, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, parseRetryAfter, sendProviderRequest, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { GetTicketDefinition } from './generated/definitions.js';
import { decodeSignedInteger, parseJSONNumberTokens, type SignedInteger } from './generated/models.js';
import type { Config, Credentials, GetTicketInput, GetTicketOutput } from './generated/models.js';

/** Optional HTTP transport for provider tests. */
export interface KF5ClientOptions { send?: (request: ProviderRequest) => Promise<ProviderResponse>; }

/** Resolve KF5 tenant credentials for each ticket query. */
export class KF5Client {
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly send: (request: ProviderRequest) => Promise<ProviderResponse>;

  /** Validate local settings without contacting KF5. */
  constructor(config: Config, private readonly credentials: CredentialProvider<Credentials>, options: KF5ClientOptions = {}) {
    if (!config || !credentials) throw new TypeError('KF5 configuration and credentials are required');
    this.timeoutMs = config.timeoutMs || 10_000;
    this.maxResponseBytes = config.maxResponseBytes || 262_144;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0 || !Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0 || this.maxResponseBytes > (16 << 20)) throw new TypeError('KF5 request limits are invalid');
    this.send = options.send ?? sendProviderRequest;
  }

  /** Bind the ticket Query. */ getTicket(): GetTicketOperation { return new GetTicketOperation(this); }

  /** Send one bounded ticket request. */
  async readTicket(call: Call, ticketID: SignedInteger): Promise<{ response?: ProviderResponse; value?: GetTicketOutput; error?: 'credential' | 'transport' | 'tooLarge'; retryAfterMs: number }> {
    let credential: Credentials;
    try { credential = await this.credentials.resolve(call, call.context.cancellationSignal); }
    catch { return { error: 'credential', retryAfterMs: 0 }; }
    const subdomain = credential.subdomain;
    const email = credential.email instanceof SecretString ? credential.email.reveal() : '';
    const token = credential.apiToken instanceof SecretString ? credential.apiToken.reveal() : '';
    if (!/^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$/.test(subdomain) || !validASCII(email, 254) || email.split('@').length !== 2 || !validASCII(token, 1024)) return { error: 'credential', retryAfterMs: 0 };
    const request: ProviderRequest = {
      url: `https://${subdomain}.kf5.com/apiv2/tickets/${JSON.stringify(ticketID)}.json`, method: 'GET',
      headers: { Authorization: 'Basic ' + Buffer.from(`${email}/token:${token}`).toString('base64'), Accept: 'application/json' },
      timeoutMs: this.timeoutMs, maxResponseBytes: this.maxResponseBytes, addressPolicy: 'publicHTTPS', signal: call.context.cancellationSignal,
    };
    try {
      const response = await this.send(request);
      return { ...readTicketMetadata(response,ticketID,this.maxResponseBytes,[email, token]), retryAfterMs: parseRetryAfter(header(response.headers, 'retry-after')) };
    } catch (error) {
      if (error instanceof BodyTooLargeError && error.status !== undefined) return { response: { status: error.status, headers: error.headers ?? {}, body: new Uint8Array() }, error: 'tooLarge', retryAfterMs: parseRetryAfter(header(error.headers ?? {}, "retry-after")) };
      return { error: 'transport', retryAfterMs: 0 };
    }
  }
}

/** Read limited ticket status metadata without content or requester data. */
export class GetTicketOperation implements Query<GetTicketInput, GetTicketOutput> {
  /** Bind the provider client. */ constructor(private readonly client: KF5Client) {}
  /** Return the generated Query definition. */ definition(): QueryDefinition { return GetTicketDefinition; }
  /** Classify one provider response using the Go connector contract. */
  async invoke(call: Call, input: GetTicketInput): Promise<QueryAttempt<GetTicketOutput>> {
    if (!isPositiveID(input?.ticketID)) return branch('defect', 'VALIDATION');
    const exchange = await this.client.readTicket(call, input.ticketID);
    if (exchange.error === 'credential') return branch('defect', 'AUTHENTICATION');
    if (exchange.error === 'transport' || !exchange.response) return retry('AVAILABILITY');
    const { status } = exchange.response;
    if (status === 429) return retry('RATE_LIMIT', exchange.retryAfterMs);
    if (status === 408 || status >= 500) return retry('AVAILABILITY', exchange.retryAfterMs);
    if (status === 404) return branch('noData', 'NOT_FOUND');
    if (status !== 200) return branch('providerRejected', status === 401 ? 'AUTHENTICATION' : status === 403 ? 'AUTHORIZATION' : 'PROVIDER_REJECTION');
    if (exchange.error === 'tooLarge') return branch('invalidResponse', 'RESPONSE_TOO_LARGE');
    return exchange.value ? newQueryBranch('found', exchange.value) : branch('invalidResponse', 'PROTOCOL');
  }
}

function validASCII(value: string, limit: number): boolean { return !!value && value.length <= limit && !/[^\x21-\x7e]/.test(value); }
function header(headers: ProviderResponse['headers'], name: string): string { const value = Object.entries(headers).find(([key]) => key.toLowerCase() === name)?.[1]; return Array.isArray(value) ? value[0] ?? '' : value ?? ''; }
function failure(kind: Failure['kind']): Failure { return { provider: 'kf5', operation: 'getTicket', kind, message: 'KF5 ticket query failed' }; }
function branch(name: string, kind: Failure['kind']): QueryAttempt<GetTicketOutput> { return newQueryBranch(name, { ticketID: 0, status: '', priority: '', type: '', createdAt: '', updatedAt: '' }, {}, failure(kind)); }
function retry(kind: Failure['kind'], delay = 0): QueryAttempt<GetTicketOutput> { return newQueryRetry(failure(kind), delay); }

function isPositiveID(value: unknown): boolean {
  try { return BigInt(JSON.stringify(decodeSignedInteger(value))) > 0n; }
  catch { return false; }
}

function providerFields(value: unknown): Record<string, unknown> {
  if (!value || typeof value !== 'object' || Array.isArray(value)) throw new TypeError('invalid provider object');
  return Object.fromEntries(Object.entries(value).map(([key, field]) => [key.toLowerCase(), field]));
}

function textField(value: unknown, byteLimit: number): string {
  if (value == null) return '';
  if (typeof value !== 'string' || Buffer.byteLength(value) > byteLimit) throw new TypeError('invalid metadata');
  return value;
}
function readTicketMetadata(response: ProviderResponse, id: SignedInteger, limit: number, secrets: readonly string[]):
  {response?: ProviderResponse; value?: GetTicketOutput; error?: 'credential' | 'tooLarge'} {
  if (response.status !== 200) return {response};
  if (response.body.byteLength > limit) return {response, error: 'tooLarge'};
  try {
    const document = providerFields(parseJSONNumberTokens(Buffer.from(response.body).toString('utf8')));
    const record = providerFields(document.ticket);
    if (JSON.stringify(decodeSignedInteger(record.id)) !== JSON.stringify(id)) return {response};
    const status = textField(record.status, 16);
    const priority = textField(record.priority, 30);
    const type = textField(record.type, 30);
    const createdAt = textField(record.created_at, 40);
    const updatedAt = textField(record.updated_at, 40);
    if (!['new', 'open', 'pending', 'solved', 'closed'].includes(status)) return {response};
    if ([status, priority, type, createdAt, updatedAt].some(field => secrets.some(secret => field.includes(secret)))) return {error: 'credential'};
    return {response, value: {ticketID: id, status, priority, type, createdAt, updatedAt}};
  } catch { return {response}; }
}
