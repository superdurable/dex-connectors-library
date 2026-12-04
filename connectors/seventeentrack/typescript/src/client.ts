// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { SecretString, newQueryBranch, newQueryRetry, type Call, type CredentialProvider, type Failure, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { ListTrackedShipmentsDefinition } from './generated/definitions.js';
import type { Config, Credentials, ListTrackedShipmentsInput, TrackedShipmentPage, TrackedShipment } from './generated/models.js';

const emptyPage: TrackedShipmentPage = { pageNumber: 0, total: 0, shipments: [] };
const requestPath = '/track/v2.4/gettracklist';

/** Optional transport dependency for provider tests. */
export interface SeventeenTrackClientOptions {
  /** Request sender; production uses the Connector SDK transport. */
  send?: (request: ProviderRequest) => Promise<ProviderResponse>;
}

/** Read existing 17TRACK shipments with bounded provider responses. */
export class SeventeenTrackClient {
  readonly baseURL: string;
  readonly timeoutMs: number;
  readonly maxResponseBytes: number;
  readonly send: (request: ProviderRequest) => Promise<ProviderResponse>;
  /** Validate settings and bind the rotating credential source. */
  constructor(config: Config, readonly credentials: CredentialProvider<Credentials>, options: SeventeenTrackClientOptions = {}) {
    if (!config || !credentials) throw new TypeError('17TRACK configuration and credential source are required');
    this.baseURL = validateBaseURL(config.baseUrl || 'https://api.17track.net').replace(/\/$/, '');
    this.timeoutMs = config.timeoutMs === 0 || config.timeoutMs == null ? 15_000 : config.timeoutMs;
    this.maxResponseBytes = config.maxResponseBytes === 0 || config.maxResponseBytes == null ? 1_048_576 : config.maxResponseBytes;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0 || !Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0 || this.maxResponseBytes > (16 << 20)) throw new TypeError('17TRACK configuration is invalid');
    this.send = options.send ?? sendProviderRequest;
  }
  /** Bind the tracking-list Query. */
  listTrackedShipments(): ListTrackedShipmentsOperation { return new ListTrackedShipmentsOperation(this); }
}

/** Read one page of already registered tracking statuses. */
export class ListTrackedShipmentsOperation implements Query<ListTrackedShipmentsInput, TrackedShipmentPage> {
  /** Bind an authenticated 17TRACK client. */
  constructor(private readonly client: SeventeenTrackClient) {}
  /** Return the stable generated Query contract. */
  definition(): QueryDefinition { return ListTrackedShipmentsDefinition; }
  /** Request and classify one tracking-list page. */
  async invoke(call: Call, input: ListTrackedShipmentsInput): Promise<QueryAttempt<TrackedShipmentPage>> {
    if (!input || !Number.isSafeInteger(input.pageNumber) || input.pageNumber < 0 || input.pageNumber > 100_000) return branch('defect', 'VALIDATION', '17TRACK page number must be between 1 and 100000');
    let credentials: Credentials;
    try { credentials = await this.client.credentials.resolve(call, call.context.cancellationSignal); }
    catch { return branch('defect', 'AUTHENTICATION', '17TRACK API key is unavailable or invalid'); }
    const apiKey = credentials.apiKey instanceof SecretString ? credentials.apiKey.reveal() : '';
    if (!apiKey || apiKey.length > 2048 || !/^[!-~]+$/.test(apiKey)) return branch('defect', 'AUTHENTICATION', '17TRACK API key is unavailable or invalid');
    let response: ProviderResponse;
    try {
      response = await this.client.send({ url: this.client.baseURL + requestPath, method: 'POST', headers: { Accept: 'application/json', 'Content-Type': 'application/json', '17token': apiKey }, body: new TextEncoder().encode(JSON.stringify({ page_no: input.pageNumber || 1 })), timeoutMs: this.client.timeoutMs, maxResponseBytes: this.client.maxResponseBytes, addressPolicy: this.client.baseURL.startsWith('http://') ? 'privateNetworkHTTP' : 'publicHTTPS', signal: call.context.cancellationSignal });
    } catch (error) {
      if (error instanceof BodyTooLargeError) {
        if (error.status === 429 || error.status === 408 || (error.status ?? 0) >= 500) return classifyStatus(error.status!,error.headers ?? {});
        return branch('invalidResponse','RESPONSE_TOO_LARGE','17TRACK response exceeded the configured limit');
      }
      return retry('AVAILABILITY', '17TRACK tracking-list request failed');
    }
    if (response.status === 429 || response.status === 408 || response.status >= 500) return classifyStatus(response.status, response.headers);
    if (response.body.length > this.client.maxResponseBytes)
      return branch('invalidResponse','RESPONSE_TOO_LARGE','17TRACK response exceeded the configured limit');
    if (response.status !== 200) return classifyStatus(response.status,response.headers);
    try { return decodeShipments(response.body); }
    catch { return branch('invalidResponse','PROTOCOL','17TRACK returned an invalid tracking-list response'); }
  }
}

function providerFields(value: unknown): Record<string, unknown> {
  if (value == null) return {};
  if (!isRecord(value)) throw new TypeError('invalid 17TRACK object');
  return Object.fromEntries(Object.entries(value).map(([name, field]) => [name.toLowerCase(), field]));
}
function shipmentInteger(value: unknown): number {
  if (value == null) return 0;
  if (typeof value !== 'number' || !Number.isSafeInteger(value))
    throw new TypeError('invalid 17TRACK integer');
  return value;
}
function shipmentText(value: unknown): string {
  if (value == null) return '';
  if (typeof value !== 'string') throw new TypeError('invalid 17TRACK text');
  return value;
}
function decodeShipments(body: Uint8Array): QueryAttempt<TrackedShipmentPage> {
  const wire = providerFields(
    JSON.parse(
      new TextDecoder('utf-8', { ignoreBOM: true }).decode(body),
      (_name: string, value: unknown, context?: { source?: string }) =>
        typeof value === 'number' && context?.source && !/^-?[0-9]+$/.test(context.source) ? NaN : value,
    ),
  );
  if (wire.code == null) throw new TypeError('missing 17TRACK result code');
  const code = shipmentInteger(wire.code);
  const page = providerFields(wire.page);
  const pageNumber = shipmentInteger(page.page_no);
  const total = shipmentInteger(page.data_total);
  const size = shipmentInteger(page.page_size);
  const data = providerFields(wire.data);
  const { accepted, errors } = data;
  if ((accepted != null && !Array.isArray(accepted)) || (errors != null && !Array.isArray(errors)))
    throw new TypeError('invalid 17TRACK collection');
  const shipments: TrackedShipment[] = (accepted ?? []).map((item: unknown) => {
    const row = providerFields(item);
    return {
      number: shipmentText(row.number),
      carrier: shipmentInteger(row.carrier),
      packageStatus: shipmentText(row.package_status),
      trackingStatus: shipmentText(row.tracking_status),
    };
  });
  if (code !== 0 || errors?.length)
    return branch('providerRejected', 'PROVIDER_REJECTION', '17TRACK rejected tracking-list query');
  if (
    wire.page == null ||
    accepted == null ||
    pageNumber < 0 ||
    total < 0 ||
    size > 40 ||
    shipments.length > 40 ||
    shipments.some((row) => !row.number || row.carrier <= 0)
  )
    throw new TypeError('invalid tracking-list page');
  return newQueryBranch('listed', { pageNumber, total, shipments });
}

function classifyStatus(status: number, headers: ProviderResponse['headers']): QueryAttempt<TrackedShipmentPage> {
  const retryAfterHeader = headers['retry-after'];
  const retryAfterMs = parseRetryAfter(Array.isArray(retryAfterHeader) ? retryAfterHeader[0] ?? '' : retryAfterHeader ?? '');
  if (status === 429) return retry('RATE_LIMIT', '17TRACK rate limited tracking-list query', retryAfterMs);
  if (status === 408 || status >= 500) return retry('AVAILABILITY', '17TRACK tracking API is temporarily unavailable', retryAfterMs);
  const kind: Failure['kind'] = status === 401 ? 'AUTHENTICATION' : status === 403 ? 'AUTHORIZATION' : [400, 404, 412].includes(status) ? 'VALIDATION' : 'PROVIDER_REJECTION';
  return branch('providerRejected', kind, `17TRACK rejected tracking-list query with HTTP ${status}`);
}
function isRecord(value: unknown): value is Record<string, unknown> { return typeof value === 'object' && value !== null && !Array.isArray(value); }
function failure(kind: Failure['kind'], message: string): Failure { return { provider: 'seventeentrack', operation: 'listTrackedShipments', kind, message }; }
function branch(id: string, kind: Failure['kind'], message: string): QueryAttempt<TrackedShipmentPage> { return newQueryBranch(id, emptyPage, {}, failure(kind, message)); }
function retry(kind: Failure['kind'], message: string, delayMs = 0): QueryAttempt<TrackedShipmentPage> { return newQueryRetry(failure(kind, message), delayMs); }
