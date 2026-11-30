// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { createHmac } from 'node:crypto';
import { SecretString, newQueryBranch, newQueryRetry, type Call, type CredentialProvider, type Failure, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, parseRetryAfter, validateBaseURL, sendProviderRequest, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { DescribeZonesDefinition } from './generated/definitions.js';
import { parseJSONNumberTokens, decodeSignedInteger, type Config, type Credentials, type DescribeZonesInput, type ZonesPage, type Zone } from './generated/models.js';

const empty: ZonesPage = { zones: [], totalCount: 0 };
/** Provider transport and timestamp dependencies for deterministic testing. */
export interface QingcloudClientOptions {
  /** Dispatch the provider request; production uses the SDK transport. */ send?: (request: ProviderRequest) => Promise<ProviderResponse>;
  /** Supply signing time; production uses the current clock. */ now?: () => Date;
}
/** List accessible QingCloud zones through a signed read-only Query. */
export class QingcloudClient {
  readonly baseUrl: string;
  readonly timeoutMs: number;
  readonly maxResponseBytes: number;
  readonly send: (request: ProviderRequest) => Promise<ProviderResponse>;
  readonly now: () => Date;
  /** Validate connection settings before any provider request. */
  constructor(config: Config, readonly credentials: CredentialProvider<Credentials>, options: QingcloudClientOptions = {}) {
    if (!config || !credentials) throw new TypeError('QingCloud configuration and credential source are required');
    this.baseUrl = validateBaseURL(config.baseUrl ?? 'https://api.qingcloud.com');
    if (new URL(this.baseUrl).pathname !== '/') throw new TypeError('QingCloud API URL must be a host root');
    this.timeoutMs = config.timeoutMs ?? 15_000;
    this.maxResponseBytes = config.maxResponseBytes ?? 65_536;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0 || !Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0) throw new TypeError('QingCloud limits are invalid');
    this.send = options.send ?? sendProviderRequest;
    this.now = options.now ?? (() => new Date());
  }
  /** Bind the zone listing Query. */ describeZones(): DescribeZonesOperation { return new DescribeZonesOperation(this); }
}
/** Classify zone listing responses and preserve only zone metadata. */
export class DescribeZonesOperation implements Query<DescribeZonesInput, ZonesPage> {
  /** Bind one validated client. */ constructor(private readonly client: QingcloudClient) {}
  /** Return the generated Query contract. */ definition(): QueryDefinition { return DescribeZonesDefinition; }
  /** Read and validate one bounded provider response. */
  async invoke(call: Call, input: DescribeZonesInput): Promise<QueryAttempt<ZonesPage>> {
    void input;
    let credentials: Credentials;
    try { credentials = await this.client.credentials.resolve(call, call.context.cancellationSignal); } catch { return branch('defect', 'AUTHENTICATION'); }
    const key = credentials.accessKeyId;
    const secret = credentials.secretAccessKey instanceof SecretString ? credentials.secretAccessKey.reveal() : '';
    if (typeof key !== 'string' || !key || key.length > 128 || !/^[!-~]+$/.test(key) || !secret) return branch('defect', 'AUTHENTICATION');
    const timestamp = this.client.now().toISOString().slice(0, 19) + 'Z';
    const url = new URL('/iaas/', this.client.baseUrl);
    const values = { access_key_id: key, action: 'DescribeZones', limit: '100', signature_method: 'HmacSHA256', signature_version: '1', time_stamp: timestamp, version: '1' };
    const canonical = new URLSearchParams(values).toString().replaceAll('*','%2A').replaceAll('%7E','~');
    const signature = createHmac('sha256', secret).update(`GET\n/iaas/\n${canonical}`).digest('base64');
    const signed = new URLSearchParams({...values, signature});
    signed.sort();
    url.search = signed.toString().replaceAll('*','%2A').replaceAll('%7E','~');
    const request: ProviderRequest = { url: url.toString(), method: 'GET', headers: { Accept: 'application/json' }, timeoutMs: this.client.timeoutMs, maxResponseBytes: this.client.maxResponseBytes, addressPolicy: this.client.baseUrl.startsWith('http://') ? 'privateNetworkHTTP' : 'publicHTTPS', signal: call.context.cancellationSignal };
    let response: ProviderResponse;
    try { response = await this.client.send(request); }
    catch (error) {
      if (error instanceof BodyTooLargeError && error.status !== undefined) {
        return httpRetry(error.status, error.headers ?? {}, this.client.now()) ?? branch('invalidResponse', 'RESPONSE_TOO_LARGE');
      }
      return retry('TRANSPORT');
    }
    const now = this.client.now();
    const retryResponse = httpRetry(response.status, response.headers, now);
    if (retryResponse) return retryResponse;
    if (response.body.length > this.client.maxResponseBytes) return branch('invalidResponse', 'RESPONSE_TOO_LARGE');
    if (response.status !== 200) return branch('providerRejected', 'PROVIDER_REJECTION');
    try {
      const envelope = providerFields(parseJSONNumberTokens(new TextDecoder().decode(response.body)));
      const code = decodeSignedInteger(envelope.ret_code);
      if (envelope.action != null && typeof envelope.action !== 'string') throw new TypeError('invalid action');
      const totalCount = envelope.total_count == null ? undefined : decodeSignedInteger(envelope.total_count);
      const entries: unknown = envelope.zone_set ?? [];
      if (!Array.isArray(entries)) throw new TypeError('expected zone array');
      const zones: Zone[] = [];
      for (const item of entries) {
        const row = providerFields(item ?? {});
        const zoneId = row.zone_id, status = row.status;
        if ((zoneId != null && typeof zoneId !== 'string') || (status != null && typeof status !== 'string')) {
          throw new TypeError('invalid zone field');
        }
        if (code !== 0) continue;
        if (typeof zoneId !== 'string' || !zoneId || (status !== 'active' && status !== 'faulty' && status !== 'defunct')) {
          throw new TypeError('invalid zone');
        }
        zones.push({zoneId, status});
      }
      if (code === 5000 || code === 5100 || code === 5200 || code === 5300) return retry('AVAILABILITY', retryDelay(response.headers, now));
      if (code !== 0) return branch('providerRejected', 'PROVIDER_REJECTION');
      if (envelope.action !== 'DescribeZonesResponse' || totalCount === undefined || zones.length > 100 ||
          BigInt(typeof totalCount === 'number' ? totalCount : totalCount.rawJSON) < BigInt(zones.length)) return branch('invalidResponse','PROTOCOL');
      return newQueryBranch('listed',{zones,totalCount});
    } catch { return branch('invalidResponse','PROTOCOL'); }
  }
}
function providerFields(value: unknown): Record<string,unknown> {
  if (!isRecord(value) || Object.getPrototypeOf(value) === null) throw new TypeError('expected provider object');
  return Object.fromEntries(Object.entries(value).map(([key,field])=>[key.replaceAll('ſ','s').toLowerCase(),field]));
}
function retryDelay(headers:ProviderResponse['headers'], now:Date):number {
  const header = Object.entries(headers).find(([name]) => name.toLowerCase() === 'retry-after')?.[1];
  return parseRetryAfter(Array.isArray(header) ? header[0] ?? '' : header ?? '', now);
}
function httpRetry(status:number, headers:ProviderResponse['headers'], now:Date):QueryAttempt<ZonesPage> | undefined {
  if(status===429) return retry('RATE_LIMIT',retryDelay(headers,now));
  if(status===408 || status>=500) return retry('AVAILABILITY',retryDelay(headers,now));
  return undefined;
}
function isRecord(value: unknown): value is Record<string, unknown> { return typeof value === 'object' && value !== null && !Array.isArray(value); }
function failure(kind: Failure['kind']): Failure { return { provider: 'qingcloud', operation: 'describeZones', kind, message: 'QingCloud zone query failed' }; }
function branch(name: string, kind: Failure['kind']): QueryAttempt<ZonesPage> { return newQueryBranch(name, empty, {}, failure(kind)); }
function retry(kind: Failure['kind'], delay = 0): QueryAttempt<ZonesPage> { return newQueryRetry(failure(kind), delay); }
