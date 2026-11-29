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
import { GetDatasetDetailsDefinition } from './generated/definitions.js';
import type {
  Config,
  Credentials,
  GetDatasetDetailsInput,
  GetDatasetDetailsOutput,
} from './generated/models.js';

/** Optional provider transport for local tests. */
export interface FastGPTClientOptions {
  /** Sender; omitted uses the SDK HTTP transport. */ send?: (
    request: ProviderRequest,
  ) => Promise<ProviderResponse>;
}

/** Read FastGPT knowledge base metadata with per-call credentials. */
export class FastGPTClient {
  private readonly baseURL: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly send: (request: ProviderRequest) => Promise<ProviderResponse>;

  /** Validate settings without contacting FastGPT. */
  constructor(
    config: Config,
    private readonly credentials: CredentialProvider<Credentials>,
    options: FastGPTClientOptions = {},
  ) {
    if (!config || !credentials) throw new TypeError('FastGPT configuration and credentials are required');
    this.baseURL = validateBaseURL(config.baseUrl || 'https://cloud.fastgpt.cn');
    this.timeoutMs = config.timeoutMs || 10_000;
    this.maxResponseBytes = config.maxResponseBytes || 2_097_152;
    if (
      !Number.isSafeInteger(this.timeoutMs) ||
      this.timeoutMs <= 0 ||
      !Number.isSafeInteger(this.maxResponseBytes) ||
      this.maxResponseBytes <= 0
    )
      throw new TypeError('FastGPT request limits must be positive integers');
    this.send = options.send ?? sendProviderRequest;
  }

  /** Bind the knowledge base detail Query. */ getDatasetDetails(): GetDatasetDetailsOperation {
    return new GetDatasetDetailsOperation(this);
  }

  /** Send one bounded detail request. */
  async get(
    call: Call,
    id: string,
  ): Promise<{
    response?: ProviderResponse;
    error?: 'credential' | 'validation' | 'transport' | 'tooLarge';
    retryAfterMs: number;
  }> {
    let apiKey = '';
    try {
      const credentials = await this.credentials.resolve(call, call.context.cancellationSignal);
      apiKey = credentials.apiKey instanceof SecretString ? credentials.apiKey.reveal() : '';
    } catch {
      return { error: 'credential', retryAfterMs: 0 };
    }
    if (!apiKey || apiKey.length > 512 || /[^\x21-\x7e]/.test(apiKey))
      return { error: 'credential', retryAfterMs: 0 };
    if (
      typeof id !== 'string' ||
      !id ||
      Buffer.byteLength(id) > 128 ||
      /^\p{White_Space}|\p{White_Space}$/u.test(id) ||
      /[/?#&]/.test(id)
    )
      return { error: 'validation', retryAfterMs: 0 };
    const request: ProviderRequest = {
      url: `${this.baseURL}/api/core/dataset/detail?${new URLSearchParams({ id }).toString().replace(/\*/g, '%2A').replace(/%7E/g, '~')}`,
      method: 'GET',
      headers: { Accept: 'application/json', Authorization: `Bearer ${apiKey}` },
      timeoutMs: this.timeoutMs,
      maxResponseBytes: this.maxResponseBytes,
      addressPolicy: this.baseURL.startsWith('https://') ? 'publicHTTPS' : 'privateNetworkHTTP',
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
    return {
      response,
      error: response.body.length > this.maxResponseBytes ? 'tooLarge' : undefined,
      retryAfterMs: parseRetryAfter(header(response.headers, 'retry-after')),
    };
  }
}

/** Return one FastGPT knowledge base's metadata. */
export class GetDatasetDetailsOperation implements Query<GetDatasetDetailsInput, GetDatasetDetailsOutput> {
  /** Bind the provider client. */ constructor(private readonly client: FastGPTClient) {}
  /** Return the generated Query definition. */ definition(): QueryDefinition {
    return GetDatasetDetailsDefinition;
  }
  /** Classify one provider result using the Go contract. */
  async invoke(call: Call, input: GetDatasetDetailsInput): Promise<QueryAttempt<GetDatasetDetailsOutput>> {
    const id = input?.id;

    const exchange = await this.client.get(call, id);
    if (exchange.error === 'validation') return branch('defect', 'VALIDATION');
    if (exchange.error === 'credential') return branch('defect', 'AUTHENTICATION');
    if (exchange.error === 'transport' || !exchange.response) return retry('AVAILABILITY');
    const { status, body } = exchange.response;
    if (status === 429) return retry('RATE_LIMIT', exchange.retryAfterMs);
    if (status === 408 || status >= 500) return retry('AVAILABILITY', exchange.retryAfterMs);
    if (exchange.error === 'tooLarge') return branch('invalidResponse', 'RESPONSE_TOO_LARGE');
    if (status !== 200)
      return branch(
        'providerRejected',
        status === 401 ? 'AUTHENTICATION' : status === 403 ? 'AUTHORIZATION' : 'PROVIDER_REJECTION',
      );
    const wire = providerRecord(body);
    if (!wire || typeof wire.code !== 'bigint') return branch('invalidResponse', 'PROTOCOL');
    const detail = wire.data;
    if (
      detail != null &&
      (!isObject(detail) ||
        ['_id', 'name', 'type', 'status'].some((k) => detail[k] != null && typeof detail[k] !== 'string'))
    )
      return branch('invalidResponse', 'PROTOCOL');
    if (wire.code === 429n) return retry('RATE_LIMIT', exchange.retryAfterMs);
    if (wire.code >= 500n) return retry('AVAILABILITY', exchange.retryAfterMs);
    if (wire.code !== 200n)
      return branch(
        'providerRejected',
        wire.code === 401n ? 'AUTHENTICATION' : wire.code === 403n ? 'AUTHORIZATION' : 'PROVIDER_REJECTION',
      );
    if (
      !isObject(detail) ||
      detail._id !== id ||
      !valid(detail.name, 512) ||
      !valid(detail.type, 128) ||
      !valid(detail.status, 128)
    )
      return branch('invalidResponse', 'PROTOCOL');
    return newQueryBranch('found', { id, name: detail.name, type: detail.type, status: detail.status });
  }
}

function valid(value: unknown, max: number): value is string {
  return typeof value === 'string' && value.length > 0 && Buffer.byteLength(value) <= max;
}
function isObject(value: unknown): value is Record<string, unknown> {
  return typeof value === 'object' && value !== null && !Array.isArray(value);
}
function header(headers: ProviderResponse['headers'], name: string): string {
  const value = Object.entries(headers).find(([key]) => key.toLowerCase() === name)?.[1];
  return Array.isArray(value) ? (value[0] ?? '') : (value ?? '');
}
function failure(kind: Failure['kind']): Failure {
  return {
    provider: 'fastgpt',
    operation: 'getDatasetDetails',
    kind,
    message: 'FastGPT knowledge base query failed',
  };
}
function branch(name: string, kind: Failure['kind']): QueryAttempt<GetDatasetDetailsOutput> {
  return newQueryBranch(name, { id: '', name: '', type: '', status: '' }, {}, failure(kind));
}
function retry(kind: Failure['kind'], delay = 0): QueryAttempt<GetDatasetDetailsOutput> {
  return newQueryRetry(failure(kind), delay);
}

// Provider integer status fields use Go's signed 64-bit JSON syntax.
function providerRecord(body: Uint8Array): Record<string, unknown> | undefined {
  try {
    const wire: unknown = JSON.parse(
      new TextDecoder().decode(body),
      (_key: string, value: unknown, context?: { source?: string }) => {
        if (typeof value === 'number') {
          const token = context?.source;
          if (!token || token.length > 20 || !/^-?(?:0|[1-9][0-9]*)$/.test(token)) return value;
          const integer = BigInt(token);
          return integer >= -(1n << 63n) && integer < 1n << 63n ? integer : value;
        }
        if (isObject(value))
          return Object.fromEntries(
            Object.entries(value).map(([key, field]) => [key.toLowerCase().replace(/ſ/g, 's'), field]),
          );
        return value;
      },
    );
    return isObject(wire) ? wire : undefined;
  } catch {
    return undefined;
  }
}
