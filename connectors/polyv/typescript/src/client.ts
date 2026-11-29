// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { createHash } from 'node:crypto';
import { SecretString, newQueryBranch, newQueryRetry, type Call, type CredentialProvider, type Failure, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, parseRetryAfter, sendProviderRequest, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { ListChannelsDefinition } from './generated/definitions.js';
import type { Config, Credentials, ListChannelsInput, ListChannelsOutput } from './generated/models.js';

const emptyOutput: ListChannelsOutput = { channelIds: [] };
/** Optional Polyv transport and signing clock for deterministic tests. */
export interface PolyvClientOptions {
  /** Provider HTTP sender. */ send?: (request: ProviderRequest) => Promise<ProviderResponse>;
  /** Clock used for the signed request timestamp. */ now?: () => Date;
}
/** Read signed Polyv live channel IDs. */
export class PolyvClient {
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly send: (request: ProviderRequest) => Promise<ProviderResponse>;
  private readonly now: () => Date;
  /** Validate Polyv connection settings without provider I/O. */
  constructor(config: Config, private readonly credentials: CredentialProvider<Credentials>, options: PolyvClientOptions = {}) {
    if (!config || !credentials) throw new TypeError('Polyv configuration and credential source are required');
    this.timeoutMs = config.timeoutMs === 0 ? 10_000 : config.timeoutMs ?? 10_000;
    this.maxResponseBytes = config.maxResponseBytes === 0 ? 2_097_152 : config.maxResponseBytes ?? 2_097_152;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0 || !Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0) throw new TypeError('Polyv request limits are invalid');
    this.send = options.send ?? sendProviderRequest;
    this.now = options.now ?? (() => new Date());
  }
  /** Bind the channel-list Query. */ listChannels(): ListChannelsOperation { return new ListChannelsOperation(this); }
  /** Resolve credentials and dispatch one signed request. */
  async request(call: Call): Promise<{ response?: ProviderResponse; attempt?: QueryAttempt<ListChannelsOutput>; error?: 'credential' | 'transport' | 'tooLarge'; retryAfterMs: number }> {
    let credentials: Credentials;
    try { credentials = await this.credentials.resolve(call, call.context.cancellationSignal); } catch { return { error: 'credential', retryAfterMs: 0 }; }
    const appId = credentials.appId;
    const secret = credentials.appSecret instanceof SecretString ? credentials.appSecret.reveal() : '';
    if (typeof appId !== 'string' || ![appId, secret].every(value => !!value && value.length <= 512 && /^[!-~]+$/.test(value))) return { error: 'credential', retryAfterMs: 0 };
    const timestamp = this.now().getTime().toString();
    const signature = createHash('md5').update(secret + 'appId' + appId + 'timestamp' + timestamp + secret).digest('hex').toUpperCase();
    const url = `https://api.polyv.net/live/v3/user/channels?${new URLSearchParams({ appId, sign: signature, timestamp }).toString().replace(/\*/g, '%2A').replace(/%7E/g, '~')}`;
    const request: ProviderRequest = { url, method: 'GET', headers: { Accept: 'application/json' }, timeoutMs: this.timeoutMs, maxResponseBytes: this.maxResponseBytes, addressPolicy: 'publicHTTPS', signal: call.context.cancellationSignal };
    let response: ProviderResponse;
    try { response = await this.send(request); } catch (error) {
      if (error instanceof BodyTooLargeError && error.status !== undefined) return { response: { status: error.status, headers: error.headers ?? {}, body: new Uint8Array() }, error: 'tooLarge', retryAfterMs: 0 };
      return { error: 'transport', retryAfterMs: 0 };
    }
    const retryAfterValue = Object.entries(response.headers).find(([key]) => key.toLowerCase() === 'retry-after')?.[1];
    const retryAfterMs = parseRetryAfter(Array.isArray(retryAfterValue) ? retryAfterValue[0] ?? '' : retryAfterValue ?? '');
    if (response.body.length > this.maxResponseBytes) return { response, error: 'tooLarge', retryAfterMs };
    if (response.status !== 200) return { response, retryAfterMs };
    const attempt = classifyChannelList(response.body, retryAfterMs, secret);
    if (attempt.kind === 'branch' && attempt.branch === 'defect') return { error: 'credential', retryAfterMs };
    return { response, retryAfterMs, attempt };
  }
}
/** Classify the Polyv channel-list response. */
export class ListChannelsOperation implements Query<ListChannelsInput, ListChannelsOutput> {
  /** Bind a validated client. */ constructor(private readonly client: PolyvClient) {}
  /** Return the generated Query definition. */ definition(): QueryDefinition { return ListChannelsDefinition; }
  /** Read only channel identifiers, never channel configuration. */
  async invoke(call: Call, _input: ListChannelsInput): Promise<QueryAttempt<ListChannelsOutput>> {
    void _input;
    const exchange = await this.client.request(call);
    if (exchange.error === 'credential') return branch('defect', 'AUTHENTICATION');
    if (exchange.error === 'transport' || !exchange.response) return retry('AVAILABILITY');
    const { status, body } = exchange.response;
    if (status === 429) return retry('RATE_LIMIT', exchange.retryAfterMs);
    if (status === 408 || status >= 500) return retry('AVAILABILITY', exchange.retryAfterMs);
    if (exchange.error === 'tooLarge') return branch('invalidResponse', 'RESPONSE_TOO_LARGE');
    if (status !== 200) return branch('providerRejected', status === 401 ? 'AUTHENTICATION' : status === 403 ? 'AUTHORIZATION' : 'PROVIDER_REJECTION');
    return exchange.attempt ?? classifyChannelList(body, exchange.retryAfterMs);
  }
}

class NumberToken {
  constructor(readonly source: string) {}
}

function classifyChannelList(body: Uint8Array, delay: number, secret?: string): QueryAttempt<ListChannelsOutput> {
  let wire: unknown;
  try {
    wire = JSON.parse(new TextDecoder().decode(body), (_key, value: unknown, context?: { source?: string }) => {
      if (typeof value === 'number') return new NumberToken(context?.source ?? '');
      if (isRecord(value)) return Object.fromEntries(Object.entries(value).map(([key, item]) => [key.toLowerCase(), item]));
      return value;
    });
  } catch { return branch('invalidResponse', 'PROTOCOL'); }
  if (!isRecord(wire) || !(wire.code instanceof NumberToken) || !/^-?[0-9]{1,19}$/.test(wire.code.source)) return branch('invalidResponse', 'PROTOCOL');
  const code = BigInt(wire.code.source);
  if (BigInt.asIntN(64, code) !== code || (wire.message != null && typeof wire.message !== 'string')) return branch('invalidResponse', 'PROTOCOL');
  if (code !== 200n) {
    if (wire.message === 'qps exceeds number of calls') return retry('RATE_LIMIT', delay);
    return branch('providerRejected', wire.message === 'invalid signature.' || wire.message === 'need to login' ? 'AUTHENTICATION' : wire.message === 'access forbidden' ? 'AUTHORIZATION' : 'PROVIDER_REJECTION');
  }
  if (!isRecord(wire.data) || !Array.isArray(wire.data.channels)) return branch('invalidResponse', 'PROTOCOL');
  const channelIds: string[] = [];
  for (const item of wire.data.channels) {
    const id = item instanceof NumberToken ? item.source : item;
    if (typeof id !== 'string' || !id.length || id.length > 64 || /[^0-9]/u.test(id)) return branch('invalidResponse', 'PROTOCOL');
    if (secret && id.includes(secret)) return branch('defect', 'AUTHENTICATION');
    channelIds.push(id);
  }
  return newQueryBranch('listed', { channelIds });
}
function isRecord(value: unknown): value is Record<string, unknown> { return typeof value === 'object' && value !== null && !Array.isArray(value); }
function failure(kind: Failure['kind']): Failure { return { provider: 'polyv', operation: 'listChannels', kind, message: 'Polyv provider request failed' }; }
function branch(name: string, kind: Failure['kind']): QueryAttempt<ListChannelsOutput> { return newQueryBranch(name, emptyOutput, {}, failure(kind)); }
function retry(kind: Failure['kind'], delay = 0): QueryAttempt<ListChannelsOutput> { return newQueryRetry(failure(kind), delay); }
