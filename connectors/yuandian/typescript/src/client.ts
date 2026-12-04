// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { SecretString, newQueryBranch, newQueryRetry, type Call, type CredentialProvider, type Failure, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, parseRetryAfter, sendProviderRequest, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { GetCompanyProfileDefinition } from './generated/definitions.js';
import type { Config, Credentials, GetCompanyProfileInput, GetCompanyProfileOutput } from './generated/models.js';

const endpoint = 'https://open.chineselaw.com/open/rh_company_detail';
const emptyOutput: GetCompanyProfileOutput = { companyID: '', name: '', creditCode: '', registrationStatus: '', industry: '', companyType: '' };

/** Optional provider sender for deterministic tests. */
export interface YuandianClientOptions { send?: (request: ProviderRequest) => Promise<ProviderResponse>; }

/** Resolve the API Key for each read-only company profile Query. */
export class YuandianClient {
  readonly timeoutMs: number;
  readonly maxResponseBytes: number;
  readonly send: (request: ProviderRequest) => Promise<ProviderResponse>;
  /** Validate request limits without contacting the provider. */
  constructor(config: Config, readonly credentials: CredentialProvider<Credentials>, options: YuandianClientOptions = {}) {
    if (!config || !credentials) throw new TypeError('Yuandian configuration and credentials are required');
    this.timeoutMs = config.timeoutMs ?? 10_000;
    this.maxResponseBytes = config.maxResponseBytes ?? 1_048_576;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0 || !Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0 || this.maxResponseBytes > (16 << 20)) throw new TypeError('Yuandian request limits are invalid');
    this.send = options.send ?? sendProviderRequest;
  }
  /** Bind the company profile Query. */
  getCompanyProfile(): GetCompanyProfileOperation { return new GetCompanyProfileOperation(this); }
}

/** Read selected registration facts by unified social credit code. */
export class GetCompanyProfileOperation implements Query<GetCompanyProfileInput, GetCompanyProfileOutput> {
  /** Bind a validated provider client. */ constructor(private readonly client: YuandianClient) {}
  /** Return the generated Query contract. */ definition(): QueryDefinition { return GetCompanyProfileDefinition; }
  /** Classify one provider attempt and retain only selected facts. */
  async invoke(call: Call, input: GetCompanyProfileInput): Promise<QueryAttempt<GetCompanyProfileOutput>> {
    if (!input || typeof input.creditCode !== 'string' || !/^[0-9A-Z]{18}$/.test(input.creditCode)) return branch('defect', 'VALIDATION');
    let apiKey = '';
    try { const fields = await this.client.credentials.resolve(call, call.context.cancellationSignal); apiKey = fields.apiKey instanceof SecretString ? fields.apiKey.reveal() : ''; }
    catch { return branch('defect', 'AUTHENTICATION'); }
    if (!apiKey || apiKey.length > 1024 || !/^[!-~]+$/.test(apiKey)) return branch('defect', 'AUTHENTICATION');
    const url = new URL(endpoint); url.searchParams.set('tyshxydm', input.creditCode);
    let response: ProviderResponse; let tooLarge = false;
    try {
      response = await this.client.send({ url: url.toString(), method: 'GET', headers: { 'X-API-Key': apiKey, Accept: 'application/json' }, timeoutMs: this.client.timeoutMs, maxResponseBytes: this.client.maxResponseBytes, addressPolicy: 'publicHTTPS', signal: call.context.cancellationSignal });
    } catch (error) {
      if (!(error instanceof BodyTooLargeError) || error.status === undefined) return retry('AVAILABILITY');
      response = { status: error.status, headers: error.headers ?? {}, body: new Uint8Array() }; tooLarge = true;
    }
    const retryAfterValue = Object.entries(response.headers).find(([key]) => key.toLowerCase() === 'retry-after')?.[1];
    const retryAfterMs = parseRetryAfter(Array.isArray(retryAfterValue) ? retryAfterValue[0] ?? '' : retryAfterValue ?? '');
    if (response.status === 429) return retry('RATE_LIMIT', retryAfterMs);
    if (response.status === 408 || response.status >= 500) return retry('AVAILABILITY', retryAfterMs);
    if (response.status !== 200) return branch('providerRejected', response.status === 401 ? 'AUTHENTICATION' : response.status === 403 ? 'AUTHORIZATION' : 'PROVIDER_REJECTION');
    if (tooLarge || response.body.length > this.client.maxResponseBytes) return branch('invalidResponse', 'RESPONSE_TOO_LARGE');
    try {
      const document: unknown = JSON.parse(new TextDecoder().decode(response.body), (_key, value: unknown) =>
        isRecord(value) ? Object.fromEntries(Object.entries(value).map(([key, field]) => [key.toLowerCase(), field])) : value);
      if (!isRecord(document) || typeof document.code !== 'number' || !Number.isSafeInteger(document.code)) return branch('invalidResponse', 'PROTOCOL');
      const code = document.code;
      const data = document.data;
      if (data != null && !isRecord(data)) return branch('invalidResponse', 'PROTOCOL');
      const message = textField(document, 'message');
      const profile: GetCompanyProfileOutput | undefined = data == null ? undefined : {
        name: textField(data, '企业名称'),
        creditCode: textField(data, '统一社会信用代码'),
        registrationStatus: textField(data, '经营状态'),
        industry: textField(data, '行业'),
        companyType: textField(data, '企业类型'),
        companyID: textField(data, '企业id'),
      };
      if (code === 429) return retry('RATE_LIMIT', retryAfterMs);
      if (code >= 500) return retry('AVAILABILITY', retryAfterMs);
      if (code !== 200) return branch('providerRejected', code === 401 ? 'AUTHENTICATION' : code === 403 ? 'AUTHORIZATION' : 'PROVIDER_REJECTION');
      if (!profile && message.includes('未查询到')) return branch('noData', 'NOT_FOUND');
      if (!profile || !profile.name || !profile.companyID || profile.creditCode !== input.creditCode ||
          Buffer.byteLength(profile.name) > 255 ||
          Buffer.byteLength(profile.registrationStatus) > 100 ||
          Buffer.byteLength(profile.industry) > 255 ||
          Buffer.byteLength(profile.companyType) > 255 ||
          Buffer.byteLength(profile.companyID) > 255) return branch('invalidResponse', 'PROTOCOL');
      return newQueryBranch('found', profile);
    } catch { return branch('invalidResponse', 'PROTOCOL'); }
  }
}

function textField(fields: Record<string, unknown>, name: string): string {
  const value = fields[name];
  if (value == null) return '';
  if (typeof value !== 'string') throw new TypeError('Invalid company registration field');
  return value;
}
function isRecord(value: unknown): value is Record<string, unknown> { return typeof value === 'object' && value !== null && !Array.isArray(value); }
function failure(kind: Failure['kind']): Failure { return { provider: 'yuandian', operation: 'getCompanyProfile', kind, message: 'Yuandian company profile failed' }; }
function branch(name: string, kind: Failure['kind']): QueryAttempt<GetCompanyProfileOutput> { return newQueryBranch(name, emptyOutput, {}, failure(kind)); }
function retry(kind: Failure['kind'], delay = 0): QueryAttempt<GetCompanyProfileOutput> { return newQueryRetry(failure(kind), delay); }
