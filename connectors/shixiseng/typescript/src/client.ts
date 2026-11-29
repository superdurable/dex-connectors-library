// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { createHash } from 'node:crypto';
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
  type ProviderRequest,
  type ProviderResponse,
} from '@superdurable/connectors-sdk/providerhttp';
import { ListIndustriesDefinition } from './generated/definitions.js';
import type { Config, Credentials, ListIndustriesInput, ListIndustriesOutput } from './generated/models.js';

/** Optional provider sender and signature clock for deterministic tests. */
export interface ShixisengClientOptions {
  /** Send a bounded provider request. */ send?: (request: ProviderRequest) => Promise<ProviderResponse>;
  /** Return the signature timestamp. */ now?: () => Date;
}

/** Read public industry categories with merchant credentials. */
export class ShixisengClient {
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly send: (request: ProviderRequest) => Promise<ProviderResponse>;
  private readonly now: () => Date;
  /** Validate immutable request configuration. */
  constructor(
    config: Config,
    private readonly credentials: CredentialProvider<Credentials>,
    options: ShixisengClientOptions = {},
  ) {
    if (!config || !credentials) throw new TypeError('Shixiseng configuration and credentials are required');
    this.timeoutMs = config.timeoutMs ?? 15_000;
    this.maxResponseBytes = config.maxResponseBytes ?? 1_048_576;
    if (
      !Number.isSafeInteger(this.timeoutMs) ||
      this.timeoutMs <= 0 ||
      !Number.isSafeInteger(this.maxResponseBytes) ||
      this.maxResponseBytes <= 0 ||
      this.maxResponseBytes > 16 << 20
    )
      throw new TypeError('Shixiseng request limits are invalid');
    this.send = options.send ?? sendProviderRequest;
    this.now = options.now ?? (() => new Date());
  }
  /** Bind the industry-list Query. */ listIndustries(): ListIndustriesOperation {
    return new ListIndustriesOperation(this);
  }
  /** Resolve credentials and send one signed industry query. */
  async request(
    call: Call,
  ): Promise<{
    response?: ProviderResponse;
    error?: 'credential' | 'transport' | 'tooLarge';
    retryAfterMs: number;
    outcome?: QueryAttempt<ListIndustriesOutput>;
  }> {
    let credentials: Credentials;
    try {
      credentials = await this.credentials.resolve(call, call.context.cancellationSignal);
    } catch {
      return { error: 'credential', retryAfterMs: 0 };
    }
    const appID = credentials.appID instanceof SecretString ? credentials.appID.reveal() : '';
    const appSecret = credentials.appSecret instanceof SecretString ? credentials.appSecret.reveal() : '';
    if (![appID, appSecret].every(isValidCredential)) return { error: 'credential', retryAfterMs: 0 };
    const timestamp = String(Math.floor(this.now().getTime() / 1000));
    const signature = createHash('md5')
      .update(appID + appSecret + timestamp)
      .digest('hex')
      .toUpperCase();
    const authorization = Buffer.from(`${appID}:${timestamp}`).toString('base64');
    const request: ProviderRequest = {
      url: `https://open.shixiseng.com/industry/list?${new URLSearchParams({ sign: signature })}`,
      method: 'GET',
      headers: { Authorization: authorization, Accept: 'text/html' },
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
          retryAfterMs: retryDelay(error.headers ?? {}),
        };
      return { error: 'transport', retryAfterMs: 0 };
    }
    const retryAfterMs = retryDelay(response.headers);
    const tooLarge = response.body.length > this.maxResponseBytes;
    const outcome =
      response.status === 200 && !tooLarge
        ? decodeIndustries(response.body, retryAfterMs, [appID, appSecret, signature, authorization])
        : undefined;
    return { response, error: tooLarge ? 'tooLarge' : undefined, retryAfterMs, outcome };
  }
}

/** Classify signed industry-list outcomes. */
export class ListIndustriesOperation implements Query<ListIndustriesInput, ListIndustriesOutput> {
  /** Bind the validated client. */ constructor(private readonly client: ShixisengClient) {}
  /** Return the generated Query definition. */ definition(): QueryDefinition {
    return ListIndustriesDefinition;
  }
  /** Return public category names or a retry decision. */
  async invoke(call: Call, input: ListIndustriesInput): Promise<QueryAttempt<ListIndustriesOutput>> {
    void input;
    const exchange = await this.client.request(call);
    if (exchange.error === 'credential') return branch('defect', 'AUTHENTICATION');
    if (exchange.error === 'transport' || !exchange.response) return retry('AVAILABILITY');
    const { status } = exchange.response;
    if (status === 429) return retry('RATE_LIMIT', exchange.retryAfterMs);
    if (status === 408 || status >= 500) return retry('AVAILABILITY', exchange.retryAfterMs);
    if (status !== 200) return branch('providerRejected', 'PROVIDER_REJECTION');
    if (exchange.error === 'tooLarge') return branch('invalidResponse', 'RESPONSE_TOO_LARGE');
    return exchange.outcome ?? branch('invalidResponse', 'PROTOCOL');
  }
}

function retryDelay(headers: ProviderResponse['headers']): number {
  const value = Object.entries(headers).find(([name]) => name.toLowerCase() === 'retry-after')?.[1];
  return parseRetryAfter(Array.isArray(value) ? (value[0] ?? '') : (value ?? ''));
}

function field(record: unknown, name: string): unknown {
  if (typeof record !== 'object' || record === null || Array.isArray(record)) return undefined;
  return Object.entries(record)
    .reverse()
    .find(([key]) => key.toLowerCase() === name)?.[1];
}

function decodeIndustries(
  body: Uint8Array,
  retryAfterMs: number,
  privateValues: string[],
): QueryAttempt<ListIndustriesOutput> {
  let wire: unknown;
  try {
    wire = JSON.parse(
      new TextDecoder('utf-8', { ignoreBOM: true }).decode(body),
      (_key: string, value: unknown, context?: { source?: string }) => {
        if (typeof value !== 'number') return value;
        const token = context?.source ?? '';
        return /^-?\d{1,19}$/.test(token) ? BigInt(token) : null;
      },
    ) as unknown;
  } catch {
    return branch('invalidResponse', 'PROTOCOL');
  }
  const code = field(wire, 'code');
  if (typeof code !== 'bigint' || code < -(1n << 63n) || code >= 1n << 63n)
    return branch('invalidResponse', 'PROTOCOL');
  if (code === 300n) return retry('AVAILABILITY', retryAfterMs);
  if (code !== 100n) return branch('providerRejected', 'PROVIDER_REJECTION');
  const labels = field(field(wire, 'msg'), 'industry_list');
  if (
    !Array.isArray(labels) ||
    labels.length < 1 ||
    labels.length > 256 ||
    !labels.every(
      (label): label is string =>
        typeof label === 'string' &&
        label.length > 0 &&
        Buffer.byteLength(label) <= 256 &&
        !edgeSpace.test(label) &&
        !privateValues.some((value) => label.includes(value)),
    )
  )
    return branch('invalidResponse', 'PROTOCOL');
  return newQueryBranch('found', { industries: labels });
}

const edgeSpace = /^\p{White_Space}|\p{White_Space}$/u;
function isValidCredential(value: string): boolean {
  return (
    !!value &&
    Buffer.byteLength(value) <= 1024 &&
    !edgeSpace.test(value) &&
    ![...value].some((character) => character.charCodeAt(0) < 32 || character.charCodeAt(0) === 127)
  );
}
function failure(kind: Failure['kind']): Failure {
  return {
    provider: 'shixiseng',
    operation: 'listIndustries',
    kind,
    message: 'Shixiseng industry query failed',
  };
}
function branch(name: string, kind: Failure['kind']): QueryAttempt<ListIndustriesOutput> {
  return newQueryBranch(name, { industries: [] }, {}, failure(kind));
}
function retry(kind: Failure['kind'], delay = 0): QueryAttempt<ListIndustriesOutput> {
  return newQueryRetry(failure(kind), delay);
}
