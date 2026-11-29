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
  type ProviderRequest,
  type ProviderResponse,
} from '@superdurable/connectors-sdk/providerhttp';
import { ListWorksheetsDefinition } from './generated/definitions.js';
import type { Config, Credentials, ListWorksheetsInput, ListWorksheetsOutput } from './generated/models.js';

const endpoint = 'https://api.mingdao.com/v3/app/worksheets/list';
const emptyOutput: ListWorksheetsOutput = { worksheets: [] };
/** Optional HTTP sender for deterministic provider tests. */
export interface MingdaoClientOptions {
  /** Sender; defaults to the Connector SDK transport. */ send?: (
    request: ProviderRequest,
  ) => Promise<ProviderResponse>;
}
/** Read the worksheet metadata with private credentials resolved per call. */
export class MingdaoClient {
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly send: (request: ProviderRequest) => Promise<ProviderResponse>;
  /** Validate local settings without contacting Mingdao. */
  constructor(
    config: Config,
    private readonly credentials: CredentialProvider<Credentials>,
    options: MingdaoClientOptions = {},
  ) {
    if (!config || !credentials)
      throw new TypeError('Mingdao configuration and credential source are required');
    this.timeoutMs = config.timeoutMs === undefined || config.timeoutMs === 0 ? 10_000 : config.timeoutMs;
    this.maxResponseBytes =
      config.maxResponseBytes === undefined || config.maxResponseBytes === 0
        ? 1_048_576
        : config.maxResponseBytes;
    if (
      !Number.isSafeInteger(this.timeoutMs) ||
      this.timeoutMs <= 0 ||
      !Number.isSafeInteger(this.maxResponseBytes) ||
      this.maxResponseBytes <= 0 ||
      this.maxResponseBytes > 16 << 20
    )
      throw new TypeError('Mingdao request limits are invalid');
    this.send = options.send ?? sendProviderRequest;
  }
  /** Bind the read-only worksheet-list Query. */ listWorksheets(): ListWorksheetsOperation {
    return new ListWorksheetsOperation(this);
  }
  /** Dispatch one bounded provider request. */
  async request(call: Call): Promise<{
    response?: ProviderResponse;
    error?: 'credential' | 'transport' | 'tooLarge';
    retryAfterMs: number;
  }> {
    let credentials: Credentials;
    try {
      credentials = await this.credentials.resolve(call, call.context.cancellationSignal);
    } catch {
      return { error: 'credential', retryAfterMs: 0 };
    }
    const appKey = credentials.appKey instanceof SecretString ? credentials.appKey.reveal() : '';
    const sign = credentials.sign instanceof SecretString ? credentials.sign.reveal() : '';
    if (!isValidSecret(appKey) || !isValidSecret(sign)) return { error: 'credential', retryAfterMs: 0 };
    const request: ProviderRequest = {
      url: endpoint,
      method: 'POST',
      headers: {
        Accept: 'application/json',
        'Content-Type': 'application/json',
        'Hap-Appkey': appKey,
        'Hap-Sign': sign,
      },
      body: new TextEncoder().encode('{"responseFormat":"json"}'),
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
          retryAfterMs: 0,
        };
      return { error: 'transport', retryAfterMs: 0 };
    }
    if (response.status === 200 && response.body.length <= this.maxResponseBytes) {
      const bytes = Buffer.from(response.body);
      if (bytes.includes('\\') || bytes.includes(appKey) || bytes.includes(sign)) {
        const attempt = decodePage(response.body);
        if (
          attempt.kind === 'branch' &&
          attempt.branch === 'listed' &&
          attempt.value.worksheets?.some(
            (record) =>
              record.id.includes(appKey) ||
              record.name.includes(appKey) ||
              record.id.includes(sign) ||
              record.name.includes(sign),
          )
        )
          return { error: 'credential', retryAfterMs: 0 };
      }
    }
    const retryAfterValue = Object.entries(response.headers).find(
      ([key]) => key.toLowerCase() === 'retry-after',
    )?.[1];
    return {
      response,
      error: response.body.length > this.maxResponseBytes ? 'tooLarge' : undefined,
      retryAfterMs: parseRetryAfter(
        Array.isArray(retryAfterValue) ? (retryAfterValue[0] ?? '') : (retryAfterValue ?? ''),
      ),
    };
  }
}
/** Classify Mingdao worksheet-list results without retaining secrets or metadata. */
export class ListWorksheetsOperation implements Query<ListWorksheetsInput, ListWorksheetsOutput> {
  /** Bind one validated client. */ constructor(private readonly client: MingdaoClient) {}
  /** Return the generated Query contract. */ definition(): QueryDefinition {
    return ListWorksheetsDefinition;
  }
  /** Read and validate the worksheet metadata. */
  async invoke(call: Call, _input: ListWorksheetsInput): Promise<QueryAttempt<ListWorksheetsOutput>> {
    void _input;
    const exchange = await this.client.request(call);
    if (exchange.error === 'credential') return branch('defect', 'AUTHENTICATION');
    if (exchange.error === 'transport' || !exchange.response) return retry('AVAILABILITY');
    const { status, body } = exchange.response;
    if (status === 429) return retry('RATE_LIMIT', exchange.retryAfterMs);
    if (status === 408 || status >= 500) return retry('AVAILABILITY', exchange.retryAfterMs);
    if (status !== 200)
      return branch(
        'providerRejected',
        status === 401 ? 'AUTHENTICATION' : status === 403 ? 'AUTHORIZATION' : 'PROVIDER_REJECTION',
      );
    if (exchange.error === 'tooLarge') return branch('invalidResponse', 'RESPONSE_TOO_LARGE');
    return decodePage(body);
  }
}
function fields(value: unknown): Record<string, unknown> | undefined {
  if (!value || typeof value !== 'object' || Object.getPrototypeOf(value) !== Object.prototype)
    return undefined;
  return Object.fromEntries(Object.entries(value).map(([name, field]) => [name.toLowerCase(), field]));
}

function decodePage(body: Uint8Array): QueryAttempt<ListWorksheetsOutput> {
  let document: Record<string, unknown> | undefined;
  try {
    document = fields(
      JSON.parse(Buffer.from(body).toString('utf8'), (key, value: unknown, context?: { source?: string }) => {
        if (key.toLowerCase() !== 'error_code' || typeof value !== 'number') return value;
        const token = context?.source;
        if (!token || token.length > 20 || !/^-?(?:0|[1-9][0-9]*)$/.test(token)) return NaN;
        const code = BigInt(token);
        return code >= -(1n << 63n) && code < 1n << 63n ? code : NaN;
      }),
    );
  } catch {
    return branch('invalidResponse', 'PROTOCOL');
  }
  if (!document || typeof document.success !== 'boolean') return branch('invalidResponse', 'PROTOCOL');
  const code = document.error_code;
  if (code != null && typeof code !== 'bigint') return branch('invalidResponse', 'PROTOCOL');
  const rows = document.data;
  if (rows != null && !Array.isArray(rows)) return branch('invalidResponse', 'PROTOCOL');
  const worksheets: Array<{ id: string; name: string }> = [];
  if (Array.isArray(rows)) {
    for (const row of rows) {
      const record = fields(row);
      if (row != null && !record) return branch('invalidResponse', 'PROTOCOL');
      const id = record?.id ?? '',
        name = record?.name ?? '';
      if (typeof id !== 'string' || typeof name !== 'string') return branch('invalidResponse', 'PROTOCOL');
      worksheets.push({ id, name });
    }
  }
  if (!document.success) {
    if (code === 51n || code === 90000n) return retry('RATE_LIMIT');
    if (code === 99999n) return retry('AVAILABILITY');
    return branch('providerRejected', 'PROVIDER_REJECTION');
  }
  if ((code != null && code !== 1n) || !Array.isArray(rows) || worksheets.some((row) => !row.id || !row.name))
    return branch('invalidResponse', 'PROTOCOL');
  return newQueryBranch('listed', { worksheets });
}

function isValidSecret(value: string): boolean {
  return value.length > 0 && value.length <= 1024 && /^[!-~]+$/.test(value);
}
function failure(kind: Failure['kind']): Failure {
  return {
    provider: 'mingdao',
    operation: 'listWorksheets',
    kind,
    message: 'Mingdao provider request failed',
  };
}
function branch(name: string, kind: Failure['kind']): QueryAttempt<ListWorksheetsOutput> {
  return newQueryBranch(name, emptyOutput, {}, failure(kind));
}
function retry(kind: Failure['kind'], delay = 0): QueryAttempt<ListWorksheetsOutput> {
  return newQueryRetry(failure(kind), delay);
}
