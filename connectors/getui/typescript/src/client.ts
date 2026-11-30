// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { tokenReply, reportReply } from './report-reply.js';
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
import { GetDailyPushReportDefinition } from './generated/definitions.js';
import type {
  Config,
  Credentials,
  GetDailyPushReportInput,
  GetDailyPushReportOutput,
} from './generated/models.js';

/** Test seams for the token exchange and clock. */
export interface GetuiClientOptions {
  send?: (request: ProviderRequest) => Promise<ProviderResponse>;
  now?: () => Date;
}
const emptyReport: GetDailyPushReportOutput = {
  date: '',
  requestCount: 0,
  eligibleMessageCount: 0,
  sentCount: 0,
  receivedCount: 0,
  displayedCount: 0,
  clickedCount: 0,
};
type Exchange = { response?: ProviderResponse; error?: 'transport' | 'tooLarge'; retryAfterMs: number };

/** Cache short-lived Getui tokens in Worker memory, scoped to credentials. */
export class GetuiClient {
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly send: (request: ProviderRequest) => Promise<ProviderResponse>;
  private readonly now: () => Date;
  private readonly tokens = new Map<string, { value: string; expiresAt: bigint }>();
  private readonly pending = new Map<
    string,
    Promise<{ token?: string; attempt?: QueryAttempt<GetDailyPushReportOutput> }>
  >();
  /** Validate local limits without contacting Getui. */
  constructor(
    config: Config,
    private readonly credentials: CredentialProvider<Credentials>,
    options: GetuiClientOptions = {},
  ) {
    if (!config || !credentials) throw new TypeError('Getui configuration and credentials are required');
    this.timeoutMs = config.timeoutMs || 10_000;
    this.maxResponseBytes = config.maxResponseBytes || 1_048_576;
    if (
      !Number.isSafeInteger(this.timeoutMs) ||
      this.timeoutMs <= 0 ||
      !Number.isSafeInteger(this.maxResponseBytes) ||
      this.maxResponseBytes <= 0 ||
      this.maxResponseBytes > 16 << 20
    )
      throw new TypeError('Getui request limits are invalid');
    this.send = options.send ?? sendProviderRequest;
    this.now = options.now ?? (() => new Date());
  }
  /** Bind the historical daily report Query. */ getDailyPushReport(): GetDailyPushReportOperation {
    return new GetDailyPushReportOperation(this);
  }
  /** Return the current wall clock for report-date validation. */ currentTime(): Date {
    return this.now();
  }
  /** Resolve current credentials for a single report attempt. */
  async resolveCredentials(
    call: Call,
  ): Promise<{ appId: string; appKey: string; masterSecret: string } | undefined> {
    try {
      const credentials = await this.credentials.resolve(call, call.context.cancellationSignal);
      const appId = credentials.appId;
      const appKey = credentials.appKey instanceof SecretString ? credentials.appKey.reveal() : '';
      const masterSecret =
        credentials.masterSecret instanceof SecretString ? credentials.masterSecret.reveal() : '';
      if (!/^[A-Za-z0-9_-]{1,128}$/.test(appId) || !validOpaque(appKey) || !validOpaque(masterSecret))
        return undefined;
      return { appId, appKey, masterSecret };
    } catch {
      return undefined;
    }
  }
  /** Exchange credentials for a token or reuse a valid in-memory token. */
  async tokenFor(
    call: Call,
    credentials: { appId: string; appKey: string; masterSecret: string },
  ): Promise<{ token?: string; attempt?: QueryAttempt<GetDailyPushReportOutput> }> {
    const cacheKey = createHash('sha256')
      .update(`${credentials.appId}\0${credentials.appKey}\0${credentials.masterSecret}`)
      .digest('hex');
    const cached = this.tokens.get(cacheKey);
    if (cached && BigInt(this.now().getTime()) + 60_000n < cached.expiresAt) return { token: cached.value };
    const pending = this.pending.get(cacheKey);
    if (pending) return pending;
    const exchange = this.acquireToken(call, credentials, cacheKey);
    this.pending.set(cacheKey, exchange);
    try {
      return await exchange;
    } finally {
      this.pending.delete(cacheKey);
    }
  }
  private async acquireToken(
    call: Call,
    credentials: { appId: string; appKey: string; masterSecret: string },
    cacheKey: string,
  ): Promise<{ token?: string; attempt?: QueryAttempt<GetDailyPushReportOutput> }> {
    const timestamp = String(this.now().getTime());
    const signature = createHash('sha256')
      .update(credentials.appKey + timestamp + credentials.masterSecret)
      .digest('hex');
    const request = this.request(
      call,
      `https://restapi.getui.com/v2/${credentials.appId}/auth`,
      'POST',
      { Accept: 'application/json', 'Content-Type': 'application/json;charset=utf-8' },
      JSON.stringify({ sign: signature, timestamp, appkey: credentials.appKey }),
    );
    const exchange = await this.exchange(request);
    const classified = classifyExchange(exchange);
    if (classified) return { attempt: classified };
    let reply: ReturnType<typeof tokenReply>;
    try {
      reply = tokenReply(exchange.response?.body);
    } catch {
      return { attempt: branch('invalidResponse', 'PROTOCOL') };
    }
    if (reply.code !== 0) return { attempt: branch('providerRejected', 'AUTHENTICATION') };
    const { token, expiry } = reply;
    if (!validOpaque(token) || !/^[+-]?[0-9]+$/.test(expiry) || expiry.trim() !== expiry)
      return { attempt: branch('invalidResponse', 'PROTOCOL') };
    const expiresAt = BigInt(expiry);
    if (expiresAt >= 1n << 63n || BigInt(this.now().getTime()) + 60_000n >= expiresAt)
      return { attempt: branch('invalidResponse', 'PROTOCOL') };
    this.tokens.set(cacheKey, { value: token, expiresAt });
    return { token };
  }
  /** Forget a token after the provider reports expiration. */ forgetToken(
    credentials: { appId: string; appKey: string; masterSecret: string },
    token?: string,
  ): void {
    const fingerprint = createHash('sha256')
      .update(`${credentials.appId}\0${credentials.appKey}\0${credentials.masterSecret}`)
      .digest('hex');
    if (!token || this.tokens.get(fingerprint)?.value === token) this.tokens.delete(fingerprint);
  }
  /** Request a daily report with an acquired token. */
  async report(call: Call, appId: string, date: string, token: string): Promise<Exchange> {
    return this.exchange(
      this.request(call, `https://restapi.getui.com/v2/${appId}/report/push/date/${date}`, 'GET', {
        Accept: 'application/json',
        token,
      }),
    );
  }
  private request(
    call: Call,
    url: string,
    method: string,
    headers: Record<string, string>,
    body?: string,
  ): ProviderRequest {
    return {
      url,
      method,
      headers,
      ...(body === undefined ? {} : { body: new TextEncoder().encode(body) }),
      timeoutMs: this.timeoutMs,
      maxResponseBytes: this.maxResponseBytes,
      addressPolicy: 'publicHTTPS',
      signal: call.context.cancellationSignal,
    };
  }
  private async exchange(request: ProviderRequest): Promise<Exchange> {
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

/** Classify Getui auth and report responses with the Go Query contract. */
export class GetDailyPushReportOperation implements Query<GetDailyPushReportInput, GetDailyPushReportOutput> {
  /** Bind the provider client. */ constructor(private readonly client: GetuiClient) {}
  /** Return the generated Query definition. */ definition(): QueryDefinition {
    return GetDailyPushReportDefinition;
  }
  /** Read totals for one prior calendar day in China time. */
  async invoke(call: Call, input: GetDailyPushReportInput): Promise<QueryAttempt<GetDailyPushReportOutput>> {
    const date = input?.date;
    const today = new Intl.DateTimeFormat('sv-SE', {
      timeZone: 'Asia/Shanghai',
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
    }).format(this.client.currentTime());
    if (
      typeof date !== 'string' ||
      !/^\d{4}-\d{2}-\d{2}$/.test(date) ||
      Number.isNaN(Date.parse(date)) ||
      new Date(date).toISOString().slice(0, 10) !== date ||
      date >= today
    )
      return branch('defect', 'VALIDATION');
    const credentials = await this.client.resolveCredentials(call);
    if (!credentials) return branch('defect', 'AUTHENTICATION');
    const tokenResult = await this.client.tokenFor(call, credentials);
    if (tokenResult.attempt) return tokenResult.attempt;
    const exchange = await this.client.report(call, credentials.appId, date, tokenResult.token ?? '');
    const classified = classifyExchange(exchange);
    if (classified) return classified;
    let reply: ReturnType<typeof reportReply>;
    try {
      reply = reportReply(exchange.response?.body, date);
    } catch {
      return branch('invalidResponse', 'PROTOCOL');
    }
    if (reply.code === 10001) {
      this.client.forgetToken(credentials, tokenResult.token);
      return retry('AUTHENTICATION');
    }
    if (reply.code !== 0) return branch('providerRejected', 'PROVIDER_REJECTION');
    return reply.output ? newQueryBranch('found', reply.output) : branch('invalidResponse', 'PROTOCOL');
  }
}
function classifyExchange(exchange: Exchange): QueryAttempt<GetDailyPushReportOutput> | undefined {
  if (exchange.error === 'transport' || !exchange.response) return retry('AVAILABILITY');
  const status = exchange.response.status;
  if (status === 429) return retry('RATE_LIMIT', exchange.retryAfterMs);
  if (status === 408 || status >= 500) return retry('AVAILABILITY', exchange.retryAfterMs);
  if (status !== 200)
    return branch(
      'providerRejected',
      status === 401 ? 'AUTHENTICATION' : status === 403 ? 'AUTHORIZATION' : 'PROVIDER_REJECTION',
    );
  if (exchange.error === 'tooLarge') return branch('invalidResponse', 'RESPONSE_TOO_LARGE');
  return undefined;
}
function validOpaque(value: unknown): value is string {
  return (
    typeof value === 'string' &&
    !!value &&
    value.length <= 1024 &&
    value.trim() === value &&
    [...value].every((character) => character.charCodeAt(0) > 32 && character.charCodeAt(0) < 127)
  );
}
function header(headers: ProviderResponse['headers'], name: string): string {
  const value = Object.entries(headers).find(([key]) => key.toLowerCase() === name)?.[1];
  return Array.isArray(value) ? (value[0] ?? '') : (value ?? '');
}
function failure(kind: Failure['kind']): Failure {
  return {
    provider: 'getui',
    operation: 'getDailyPushReport',
    kind,
    message: 'Getui daily report query failed',
  };
}
function branch(name: string, kind: Failure['kind']): QueryAttempt<GetDailyPushReportOutput> {
  return newQueryBranch(name, emptyReport, {}, failure(kind));
}
function retry(kind: Failure['kind'], delay = 0): QueryAttempt<GetDailyPushReportOutput> {
  return newQueryRetry(failure(kind), delay);
}
