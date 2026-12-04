// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  SecretString,
  newQueryBranch,
  newQueryRetry,
  type Call,
  type CredentialProvider,
  type Failure,
  type Query,
  type QueryAttempt,
  type QueryDefinition,
} from '@superdurable/connectors-sdk';
import {
  BodyTooLargeError,
  parseRetryAfter,
  sendProviderRequest,
  validateBaseURL,
  type ProviderRequest,
  type ProviderResponse,
} from '@superdurable/connectors-sdk/providerhttp';
import { decodeSignedInteger, parseJSONNumberTokens } from './generated/models.js';
import { QueryShopDefinition } from './generated/definitions.js';
import type { Config, Credentials, QueryShopInput, ShopResult } from './generated/models.js';

const emptyResult: ShopResult = { shopId: 0, name: '', apiState: 0, endTime: '' };

/** Optional sender for isolated conformance replay. */
export interface EasyapiClientOptions {
  /** Sender; omitted uses the SDK HTTPS transport. */ send?: (
    request: ProviderRequest,
  ) => Promise<ProviderResponse>;
}

/** Read one authorized company's invoicing service metadata. */
export class EasyapiClient {
  private readonly baseUrl: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly send: (request: ProviderRequest) => Promise<ProviderResponse>;

  /** Validate local settings without contacting EasyAPI. */
  constructor(
    config: Config,
    private readonly credentials: CredentialProvider<Credentials>,
    options: EasyapiClientOptions = {},
  ) {
    if (!config || !credentials) throw new TypeError('EasyAPI configuration and credentials are required');
    this.baseUrl = validateBaseURL(config.baseUrl || 'https://fapiao-api.easyapi.com');
    this.timeoutMs = config.timeoutMs || 15_000;
    this.maxResponseBytes = config.maxResponseBytes || 262_144;
    if (
      !Number.isSafeInteger(this.timeoutMs) ||
      this.timeoutMs <= 0 ||
      !Number.isSafeInteger(this.maxResponseBytes) ||
      this.maxResponseBytes <= 0
    )
      throw new TypeError('EasyAPI request limits are invalid');
    this.send = options.send ?? sendProviderRequest;
  }

  /** Bind the company Query. */ queryShop(): QueryShopOperation {
    return new QueryShopOperation(this);
  }

  /** Send one bounded shop query. */
  async readShop(
    call: Call,
    taxNumber: string,
  ): Promise<{
    response?: ProviderResponse;
    error?: 'credential' | 'transport' | 'tooLarge';
    retryAfterMs: number;
    outcome?: QueryAttempt<ShopResult>;
  }> {
    let appKey = '',
      appSecret = '';
    try {
      const credentials = await this.credentials.resolve(call, call.context.cancellationSignal);
      appKey = credentials.appKey instanceof SecretString ? credentials.appKey.reveal() : '';
      appSecret = credentials.appSecret instanceof SecretString ? credentials.appSecret.reveal() : '';
    } catch {
      return { error: 'credential', retryAfterMs: 0 };
    }
    if (!validCredential(appKey) || !validCredential(appSecret))
      return { error: 'credential', retryAfterMs: 0 };
    const query = new URLSearchParams({ appKey, appSecret, taxNumber });
    const request: ProviderRequest = {
      url: this.baseUrl + '/shop/query?' + query.toString(),
      method: 'GET',
      headers: { Accept: 'application/json' },
      timeoutMs: this.timeoutMs,
      maxResponseBytes: this.maxResponseBytes,
      addressPolicy: 'publicHTTPS',
      signal: call.context.cancellationSignal,
    };
    let response: ProviderResponse;
    try {
      response = await this.send(request);
    } catch (error) {
      if (error instanceof BodyTooLargeError && error.status !== undefined)
        return {
          response: { status: error.status, headers: error.headers ?? {}, body: new Uint8Array() },
          error: 'tooLarge',
          retryAfterMs: parseRetryAfter(header(error.headers ?? {}, 'retry-after')),
        };
      return { error: 'transport', retryAfterMs: 0 };
    }
    const outcome =
      response.status === 200 && response.body.length <= this.maxResponseBytes
        ? decodeShop(response.body, [appKey, appSecret, taxNumber])
        : undefined;
    return {
      response,
      outcome,
      error: response.body.length > this.maxResponseBytes ? 'tooLarge' : undefined,
      retryAfterMs: parseRetryAfter(header(response.headers, 'retry-after')),
    };
  }
}

/** Read one company's non-sensitive service configuration. */
export class QueryShopOperation implements Query<QueryShopInput, ShopResult> {
  /** Bind the provider client. */ constructor(private readonly client: EasyapiClient) {}
  /** Return the generated Query definition. */ definition(): QueryDefinition {
    return QueryShopDefinition;
  }
  /** Classify one company read according to the Go connector contract. */
  async invoke(call: Call, input: QueryShopInput): Promise<QueryAttempt<ShopResult>> {
    const taxNumber = input?.taxNumber;
    if (
      typeof taxNumber !== 'string' ||
      ![15, 17, 18, 19, 20].includes(taxNumber.length) ||
      /[^0-9A-Z]/.test(taxNumber)
    )
      return branch('defect', 'VALIDATION');
    const exchange = await this.client.readShop(call, taxNumber);
    if (exchange.error === 'credential') return branch('defect', 'AUTHENTICATION');
    if (exchange.error === 'transport' || !exchange.response) return retry('AVAILABILITY');
    const { status } = exchange.response;
    if (status === 429) return retry('RATE_LIMIT', exchange.retryAfterMs);
    if (status === 408 || status >= 500) return retry('AVAILABILITY', exchange.retryAfterMs);
    if (exchange.error === 'tooLarge') return branch('invalidResponse', 'RESPONSE_TOO_LARGE');
    if (status !== 200)
      return branch(
        'providerRejected',
        status === 401
          ? 'AUTHENTICATION'
          : status === 403
            ? 'AUTHORIZATION'
            : [400, 404, 412].includes(status)
              ? 'VALIDATION'
              : 'PROVIDER_REJECTION',
      );
    return exchange.outcome ?? branch('invalidResponse', 'PROTOCOL');
  }
}

function decodeShop(body: Uint8Array, privateValues: readonly string[]): QueryAttempt<ShopResult> {
  try {
    const envelope = record(
      parseJSONNumberTokens(new TextDecoder('utf-8', { ignoreBOM: true }).decode(body)),
    );
    const code = decodeSignedInteger(envelope.code);
    const content = record(envelope.content ?? {});
    const id = decodeSignedInteger(content.shopid ?? 0);
    const state = decodeSignedInteger(content.apistate ?? 0);
    const name = content.name ?? '',
      endTime = content.endtime ?? '';
    if (typeof name !== 'string' || typeof endTime !== 'string') throw new Error('invalid company fields');
    if (code !== 1) return branch('providerRejected', 'PROVIDER_REJECTION');
    const positiveId = typeof id === 'number' ? id > 0 : BigInt(id.rawJSON) > 0n;
    if (
      !positiveId ||
      !name ||
      Buffer.byteLength(name) > 256 ||
      Buffer.byteLength(endTime) > 32 ||
      content.apistate == null ||
      (state !== -1 && state !== 0 && state !== 1) ||
      privateValues.some((value) => name.includes(value) || endTime.includes(value))
    )
      throw new Error('invalid company fields');
    return newQueryBranch('found', { shopId: id, name, apiState: state, endTime }, {});
  } catch {
    return branch('invalidResponse', 'PROTOCOL');
  }
}

function record(value: unknown): Record<string, unknown> {
  if (
    value === null ||
    typeof value !== 'object' ||
    Array.isArray(value) ||
    (JSON as typeof JSON & { isRawJSON(value: unknown): boolean }).isRawJSON(value)
  )
    throw new Error('invalid response object');
  return Object.fromEntries(Object.entries(value).map(([key, item]) => [key.toLowerCase(), item]));
}
function validCredential(value: string): boolean {
  return !!value && Buffer.byteLength(value) <= 2048 && !/^\p{White_Space}|\p{White_Space}$/u.test(value);
}
function header(headers: Record<string, string | string[] | undefined>, name: string): string {
  const value = Object.entries(headers).find(([key]) => key.toLowerCase() === name)?.[1];
  return Array.isArray(value) ? (value[0] ?? '') : (value ?? '');
}
function failure(kind: Failure['kind']): Failure {
  return { provider: 'easyapi', operation: 'queryShop', kind, message: 'EasyAPI company query failed' };
}
function branch(name: string, kind: Failure['kind']): QueryAttempt<ShopResult> {
  return newQueryBranch(name, emptyResult, {}, failure(kind));
}
function retry(kind: Failure['kind'], delay = 0): QueryAttempt<ShopResult> {
  return newQueryRetry(failure(kind), delay);
}
