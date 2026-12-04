// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { BodyTooLargeError, ProviderStalledError, ProviderTransportError, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { ReauthorizationRequiredError, SecretString, type Call, type CredentialProvider, type Failure, type FailureKind } from '@superdurable/connectors-sdk';
import { ConnectionNotSelectedError, CredentialBrokerRejectedError, ObjectNotFoundError } from '@superdurable/connectors-sdk/projectconfig';
import { isCredentialMaterialError, type Config, type Credentials } from './generated/models.js';
import { ListZonesOperation, PurgeCacheByURLsOperation, CreateDNSRecordOperation, PurgeEntireCacheOperation, ListDNSRecordsOperation, GetDNSRecordOperation, UpdateDNSRecordOperation, DeleteDNSRecordOperation } from './operations.js';

const defaultBaseURL = 'https://api.cloudflare.com/client/v4';
const defaultTimeoutMs = 15_000;
const defaultMaxResponseBytes = 2_097_152;

/** Injectable provider sender for deterministic transport tests. */
export type CloudflareRequestSender = (request: ProviderRequest) => Promise<ProviderResponse>;

/** Transport and clock dependencies for one client. */
export interface CloudflareClientOptions {
  /** Provider sender; production uses the SDK's bounded, redirect-safe transport. */
  send?: CloudflareRequestSender;
  /** Clock for HTTP Retry-After dates. */
  now?: () => Date;
}

/** Classified provider exchange, independent of operation output. */
export type CloudflareExchange = { response: ProviderResponse } | {
  disposition: 'retry' | 'notFound' | 'providerRejected' | 'invalidResponse' | 'defect';
  failure: Failure;
  retryAfterMs: number;
  /** HTTP status of a non-200 answer; absent otherwise. */
  status?: number;
};

/** Bounded HTTP result and transport status. */
export type CloudflareResponse = {
  /** HTTP status when available. */ status: number;
  /** Bounded response body. */ body: Uint8Array;
  /** Provider response headers when available. */ headers?: ProviderResponse['headers'];
  /** Parsed Retry-After delay. */ retryAfterMs: number;
  /** Stage at which the exchange failed. */ error?: 'request' | 'size' | 'read';
};
type CloudflareFailure = Exclude<CloudflareExchange, { response: ProviderResponse }>;

/** Authenticated Cloudflare client resolving credentials for each invocation. */
export class CloudflareClient {
  private readonly baseURL: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly credentials: CredentialProvider<Credentials>;
  private readonly send: CloudflareRequestSender;
  private readonly now: () => Date;

  /** Validate immutable configuration without contacting the provider. */
  constructor(config: Config, credentials: CredentialProvider<Credentials>, options: CloudflareClientOptions = {}) {
    if (!config) throw new TypeError('Cloudflare configuration is required');
    if (!credentials) throw new TypeError('Cloudflare credential source is required');
    this.baseURL = validateBaseURL(config.baseUrl || defaultBaseURL);
    this.timeoutMs = config.timeoutMs || defaultTimeoutMs;
    this.maxResponseBytes = config.maxResponseBytes || defaultMaxResponseBytes;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0 || !Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0) {
      throw new TypeError('Cloudflare timeout and maxResponseBytes must be positive');
    }
    this.credentials = credentials;
    this.send = options.send ?? sendProviderRequest;
    this.now = options.now ?? (() => new Date());
  }

  /** Bind the zone query. */
  listZones(): ListZonesOperation { return new ListZonesOperation(this); }
  /** Bind the repeat-safe URL purge mutation. */
  purgeCacheByURLs(): PurgeCacheByURLsOperation { return new PurgeCacheByURLsOperation(this); }

  /** Bind the create dns record operation. */
  createDNSRecord(): CreateDNSRecordOperation { return new CreateDNSRecordOperation(this); }
  /** Bind the purge entire cache operation. */
  purgeEntireCache(): PurgeEntireCacheOperation { return new PurgeEntireCacheOperation(this); }
  /** Bind the list dns records operation. */
  listDNSRecords(): ListDNSRecordsOperation { return new ListDNSRecordsOperation(this); }
  /** Bind the get dns record operation. */
  getDNSRecord(): GetDNSRecordOperation { return new GetDNSRecordOperation(this); }
  /** Bind the update dns record operation. */
  updateDNSRecord(): UpdateDNSRecordOperation { return new UpdateDNSRecordOperation(this); }
  /** Bind the delete dns record operation. */
  deleteDNSRecord(): DeleteDNSRecordOperation { return new DeleteDNSRecordOperation(this); }

  /** Send one provider request and classify status and transport failures. */
  async exchange(call: Call, operation: string, method: string, path: string, body?: Uint8Array, hasNotFound = false): Promise<CloudflareExchange> {
    const token = await this.resolveToken(call, operation);
    const expanded = safeDNSWrites.has(operation);
    const prior = expanded && call.context.attempt > 1;
    if (typeof token !== 'string') {
      if (prior && token.disposition !== 'retry') return outcome('retry', operation, 'TRANSPORT', 'an earlier Cloudflare write remains unconfirmed');
      return token;
    }
    const response = await this.request(call, token, method, path, body);
    const { status, retryAfterMs } = response;
    if (response.error === 'request') return outcome('retry', operation, 'AVAILABILITY', 'Cloudflare request failed');
    if (status === 408 || status === 409 || status === 429 || status >= 500)
      return outcome('retry', operation, status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY', `Cloudflare returned HTTP ${status}`, retryAfterMs);
    if (status !== 200) {
      if ((expanded || operation === 'purgeCacheByURLs' && status !== 404) && (prior || !isDefiniteRefusal(response)))
        return outcome('retry', operation, 'AVAILABILITY', 'Cloudflare write outcome is unknown');
      return statusRejection(operation, status, hasNotFound);
    }
    if (response.error === 'size') return outcome('invalidResponse', operation, 'RESPONSE_TOO_LARGE', 'response exceeded the configured limit');
    if (response.error) return outcome('retry', operation, 'AVAILABILITY', 'response was interrupted');
    if (isRejection(response.body)) {
      if (expanded) return outcome('retry', operation, 'PROTOCOL', 'Cloudflare write outcome is unknown');
      return outcome('providerRejected', operation, 'PROVIDER_REJECTION', 'Cloudflare rejected the request');
    }
    return { response: { status, headers: response.headers ?? {}, body: response.body } };
  }

  /** Resolve and validate a call's API token before an HTTP dispatch. */
  async resolveToken(call: Call, operation: string): Promise<string | CloudflareFailure> {
    let resolved: Credentials;
    try { resolved = await this.credentials.resolve(call, call.context.cancellationSignal); }
    catch (error) {
      if (!isTerminalCredentialError(error)) return outcome('retry', operation, 'AVAILABILITY', 'connection credentials are temporarily unavailable; nothing was sent');
      return outcome('defect', operation, 'AUTHENTICATION', 'connection credentials are unavailable');
    }
    try {
      if (!(resolved.apiToken instanceof SecretString)) return outcome('defect', operation, 'AUTHENTICATION', 'connection credentials are invalid');
      const token = resolved.apiToken.reveal();
      if (!token || !isHeaderSafeCredential(token)) return outcome('defect', operation, 'AUTHENTICATION', 'connection credentials are invalid');
      return token;
    } catch { return outcome('defect', operation, 'AUTHENTICATION', 'connection credentials are unavailable'); }
  }

  /** Send once with a resolved API token and a bounded response body. */
  async request(
    call: Call, token: string, method: string, path: string, body?: Uint8Array,
    signal = call.context.cancellationSignal,
  ): Promise<CloudflareResponse> {
    const request: ProviderRequest = {
      url: this.baseURL + path, method,
      headers: { Authorization: `Bearer ${token}`, Accept: 'application/json', ...(body ? { 'Content-Type': 'application/json' } : {}) },
      ...(body ? { body } : {}), maxResponseBytes: this.maxResponseBytes, timeoutMs: this.timeoutMs,
      addressPolicy: this.baseURL === defaultBaseURL ? 'publicHTTPS' : 'privateNetworkHTTP', signal,
    };
    let response: ProviderResponse;
    try { response = await this.send(request); }
    catch (error) {
      if (error instanceof BodyTooLargeError || error instanceof ProviderStalledError || error instanceof ProviderTransportError) {
        if (error.status !== undefined || error instanceof BodyTooLargeError) return {
          status: error.status ?? 200, body: new Uint8Array(), retryAfterMs: this.retryAfter(error.headers ?? {}),
          error: error instanceof BodyTooLargeError ? 'size' : 'read',
        };
      }
      return { status: 0, body: new Uint8Array(), retryAfterMs: 0, error: 'request' };
    }
    const retryAfterMs = this.retryAfter(response.headers);
    if (response.body.byteLength > this.maxResponseBytes)
      return { status: response.status, body: new Uint8Array(), retryAfterMs, error: 'size' };
    return { status: response.status, body: response.body, headers: response.headers, retryAfterMs };
  }

  private retryAfter(headers: ProviderResponse['headers']): number {
    const value = Object.entries(headers).find(([name]) => name.toLowerCase() === 'retry-after')?.[1];
    return parseRetryAfter(Array.isArray(value) ? value[0] ?? '' : value ?? '', this.now());
  }
}

/** Report a credential failure that no later attempt resolves without a person. */
function isTerminalCredentialError(error: unknown): boolean {
  return isCredentialMaterialError(error) || error instanceof ReauthorizationRequiredError || error instanceof ObjectNotFoundError ||
    error instanceof ConnectionNotSelectedError || error instanceof CredentialBrokerRejectedError;
}

function outcome(disposition: CloudflareFailure['disposition'], operation: string, kind: FailureKind, message: string, retryAfterMs = 0): CloudflareFailure {
  return { disposition, failure: { kind, provider: 'cloudflare', operation, message }, retryAfterMs };
}

const safeDNSWrites = new Set(['purgeEntireCache', 'updateDNSRecord', 'deleteDNSRecord']);
const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);

/** Classify a status that has already been established as a definitive refusal. */
export function statusRejection(operation: string, status: number, hasNotFound = false): CloudflareFailure {
  const kind: FailureKind = status === 401 ? 'AUTHENTICATION' : status === 403 ? 'AUTHORIZATION' :
    status === 404 ? 'NOT_FOUND' : status === 400 || status === 422 ? 'VALIDATION' : 'PROVIDER_REJECTION';
  return { ...outcome(status === 404 && hasNotFound ? 'notFound' : 'providerRejected', operation, kind, `Cloudflare returned HTTP ${status}`), status };
}

/** Identify an explicit Cloudflare rejection envelope. */
export function isRejection(body: Uint8Array): boolean {
  try {
    const document: unknown = JSON.parse(Buffer.from(body).toString('utf8'));
    if (document === null || typeof document !== 'object' || Array.isArray(document)) return false;
    const fields = Object.entries(document).filter(([name]) => name.toLowerCase() === 'success');
    return fields.every(([, value]) => value == null || typeof value === 'boolean') && fields.at(-1)?.[1] === false;
  } catch { return false; }
}

/** Require both a refusal status and an explicit provider rejection. */
export function isDefiniteRefusal(response: CloudflareResponse): boolean {
  return !response.error && refusalStatuses.has(response.status) && isRejection(response.body);
}
