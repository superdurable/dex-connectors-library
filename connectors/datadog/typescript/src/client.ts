// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { BodyTooLargeError, MaxErrorBodyBytes, ProviderStalledError, ProviderTransportError, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { SecretString, type Call, type CredentialProvider, type Failure } from '@superdurable/connectors-sdk';
import type { Config, Credentials } from './generated/models.js';
import { ListMonitorsOperation, QueryMetricsOperation } from './operations.js';
import { CreateMonitorOperation, DeleteMonitorOperation, GetMonitorOperation, UpdateMonitorOperation } from './monitor.js';

const defaultBaseURL = 'https://api.datadoghq.com';
const defaultTimeoutMs = 15_000;
const defaultMaxResponseBytes = 2_097_152;

/** Injectable bounded HTTP sender for provider tests. */
export type DatadogRequestSender = (request: ProviderRequest) => Promise<ProviderResponse>;

/** Transport dependency for a Datadog client. */
export interface DatadogClientOptions {
  /** Omit to use the Connector SDK's redirect-safe provider transport. */
  send?: DatadogRequestSender;
  /** Clock used to interpret HTTP Retry-After dates. */
  now?: () => Date;
}

/** Classified result of one provider request. */
export type DatadogExchange =
  | { response: ProviderResponse }
  | { branch: 'defect' | 'providerRejected' | 'invalidResponse'; failure: Failure }
  | { retry: true; failure: Failure; retryAfterMs: number };

/** Bounded provider exchange used by monitor writes. */
export interface MonitorExchange {
  status: number;
  body: Uint8Array;
  retryAfterMs: number;
  error?: 'request' | 'tooLarge' | 'interrupted';
  localFailure?: Failure;
}

/** Datadog HTTP client that resolves keys for every Step attempt. */
export class DatadogClient {
  private readonly baseURL: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly credentials: CredentialProvider<Credentials>;
  private readonly send: DatadogRequestSender;
  private readonly now: () => Date;

  /** Validate configuration without making a provider request. */
  constructor(config: Config, credentials: CredentialProvider<Credentials>, options: DatadogClientOptions = {}) {
    if (!credentials) throw new TypeError('Datadog credential source is required');
    this.baseURL = validateBaseURL(config.baseUrl || defaultBaseURL);
    this.timeoutMs = config.timeoutMs || defaultTimeoutMs;
    this.maxResponseBytes = config.maxResponseBytes || defaultMaxResponseBytes;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0) throw new TypeError('Datadog timeout must be positive');
    if (!Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0) throw new TypeError('Datadog maxResponseBytes must be positive');
    this.credentials = credentials;
    this.send = options.send ?? sendProviderRequest;
    this.now = options.now ?? (() => new Date());
  }

  /** Bind the timeseries Query. */
  queryMetrics(): QueryMetricsOperation { return new QueryMetricsOperation(this); }
  /** Bind the monitor-page Query. */
  listMonitors(): ListMonitorsOperation { return new ListMonitorsOperation(this); }

  /** Bind a single-monitor lookup. */
  getMonitor(): GetMonitorOperation { return new GetMonitorOperation(this); }
  /** Bind fenced monitor creation. */
  createMonitor(): CreateMonitorOperation { return new CreateMonitorOperation(this); }
  /** Bind an absolute monitor update. */
  updateMonitor(): UpdateMonitorOperation { return new UpdateMonitorOperation(this); }
  /** Bind monitor deletion. */
  deleteMonitor(): DeleteMonitorOperation { return new DeleteMonitorOperation(this); }

  /** Check whether both current Datadog credentials can be sent. */
  async hasMonitorCredentials(call: Call): Promise<boolean> {
    return !('kind' in await this.credentialHeaders(call, 'createMonitor'));
  }

  private async credentialHeaders(call: Call, operation: string, signal = call.context.cancellationSignal): Promise<CredentialHeaders | Failure> {
    let apiKey: string;
    let applicationKey: string;
    try {
      const credentials = await this.credentials.resolve(call, signal);
      if (!(credentials.apiKey instanceof SecretString) || !(credentials.applicationKey instanceof SecretString))
        return this.failureValue(operation, 'AUTHENTICATION', 'connection credentials are invalid');
      apiKey = credentials.apiKey.reveal();
      applicationKey = credentials.applicationKey.reveal();
    } catch {
      return this.failureValue(operation, 'AUTHENTICATION', 'connection credentials are unavailable');
    }
    if (!apiKey || !applicationKey || !isHeaderSafeCredential(apiKey) || !isHeaderSafeCredential(applicationKey))
      return this.failureValue(operation, 'AUTHENTICATION', 'connection credentials are invalid');
    return { 'DD-API-KEY': apiKey, 'DD-APPLICATION-KEY': applicationKey, Accept: 'application/json' };
  }

  /** Send one monitor write or read-back request with its attempt cancellation signal. */
  async monitorExchange(
    call: Call, operation: string, method: 'GET' | 'POST' | 'PUT' | 'DELETE', path: string,
    body?: Uint8Array, signal = call.context.cancellationSignal,
  ): Promise<MonitorExchange> {
    const empty = { status: 0, body: new Uint8Array(), retryAfterMs: 0 };
    const credentials = await this.credentialHeaders(call, operation, signal);
    if ('kind' in credentials) return { ...empty, localFailure: credentials };
    const isCreate = operation === 'createMonitor' && method === 'POST';
    let response: ProviderResponse;
    try {
      response = await this.send({
        url: this.baseURL + path, method,
        headers: { ...credentials, ...(body ? { 'Content-Type': 'application/json' } : {}) },
        ...(body ? { body } : {}), timeoutMs: this.timeoutMs,
        maxResponseBytes: isCreate ? Math.max(this.maxResponseBytes, MaxErrorBodyBytes) : this.maxResponseBytes,
        addressPolicy: this.baseURL === defaultBaseURL ? 'publicHTTPS' : 'privateNetworkHTTP',
        signal,
      });
    } catch (error) {
      if ((error instanceof BodyTooLargeError || error instanceof ProviderStalledError || error instanceof ProviderTransportError) &&
          error.status !== undefined) {
        return { status: error.status, body: empty.body, retryAfterMs: this.retryDelay(error.headers ?? {}),
          error: error instanceof BodyTooLargeError ? 'tooLarge' : 'interrupted' };
      }
      return { ...empty, error: 'request' };
    }
    const { status } = response;
    const retryAfterMs = this.retryDelay(response.headers);
    const limit = isCreate && status !== 200 && status !== 201 ? MaxErrorBodyBytes : this.maxResponseBytes;
    if (response.body.length > limit)
      return { status, body: empty.body, retryAfterMs, error: 'tooLarge' };
    return { status, body: response.body, retryAfterMs };
  }

  private retryDelay(headers: ProviderResponse['headers']): number {
    const header = headers['retry-after'];
    return parseRetryAfter(Array.isArray(header) ? header[0] ?? '' : header ?? '', this.now());
  }

  /** Send one GET, keeping credential errors terminal and transport errors retryable. */
  async exchange(call: Call, operation: string, path: string, query: URLSearchParams): Promise<DatadogExchange> {
    const credentials = await this.credentialHeaders(call, operation);
    if ('kind' in credentials) return { branch: 'defect', failure: credentials };
    const sortedQuery = [...query.entries()].sort(([left], [right]) => left < right ? -1 : left > right ? 1 : 0);
    const encoded = sortedQuery.map(([key, value]) => `${encodeGoQueryComponent(key)}=${encodeGoQueryComponent(value)}`).join('&');
    let response: ProviderResponse;
    try {
      response = await this.send({
        url: this.baseURL + path + (encoded ? '?' + encoded : ''), method: 'GET',
        headers: credentials,
        timeoutMs: this.timeoutMs, maxResponseBytes: this.maxResponseBytes,
        addressPolicy: this.baseURL === defaultBaseURL ? 'publicHTTPS' : 'privateNetworkHTTP',
        signal: call.context.cancellationSignal,
      });
    } catch (error) {
      if (error instanceof BodyTooLargeError) {
        if (error.status !== undefined && error.status !== 200) {
          return this.classifyStatus(operation, error.status, error.headers ?? {})
            ?? this.failure(operation, 'invalidResponse', 'RESPONSE_TOO_LARGE', 'response exceeded the configured limit');
        }
        return this.failure(operation, 'invalidResponse', 'RESPONSE_TOO_LARGE', 'response exceeded the configured limit');
      }
      return { retry: true, failure: this.failureValue(operation, 'AVAILABILITY', 'Datadog request failed'), retryAfterMs: 0 };
    }
    const statusOutcome = this.classifyStatus(operation, response.status, response.headers);
    return statusOutcome ?? { response };
  }

  private classifyStatus(operation: string, status: number, headers: ProviderResponse['headers']): DatadogExchange | undefined {
    if (status === 429 || status === 408 || status === 409 || status >= 500) {
      const retryAfterMs = this.retryDelay(headers);
      return { retry: true, failure: this.failureValue(operation, status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY', `Datadog returned HTTP ${status}`), retryAfterMs };
    }
    if (status !== 200) {
      const kind: Failure['kind'] = status === 401 ? 'AUTHENTICATION' : status === 403 ? 'AUTHORIZATION' : status === 404 ? 'NOT_FOUND' : status === 400 || status === 422 ? 'VALIDATION' : 'PROVIDER_REJECTION';
      return this.failure(operation, 'providerRejected', kind, `Datadog returned HTTP ${status}`);
    }
    return undefined;
  }

  private failure(operation: string, branch: 'defect' | 'providerRejected' | 'invalidResponse', kind: Failure['kind'], message: string): DatadogExchange {
    return { branch, failure: this.failureValue(operation, kind, message) };
  }

  private failureValue(operation: string, kind: Failure['kind'], message: string): Failure {
    return { kind, provider: 'datadog', operation, message };
  }
}

function encodeGoQueryComponent(value: string): string {
  return encodeURIComponent(value).replace(/[!'()*]/g, character => `%${character.charCodeAt(0).toString(16).toUpperCase()}`).replace(/%20/g, '+');
}

type CredentialHeaders = { 'DD-API-KEY': string; 'DD-APPLICATION-KEY': string; Accept: string };
