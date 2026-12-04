// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { SecretString, newQueryBranch, newQueryRetry, type Call, type CredentialProvider, type Failure, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, parseRetryAfter, sendProviderRequest, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { GetConversationDefinition } from './generated/definitions.js';
import { decodeSignedInteger, parseJSONNumberTokens, type SignedInteger } from './generated/models.js';
import type { Config, Credentials, GetConversationInput, GetConversationOutput } from './generated/models.js';

const endpoint = 'https://api.meiqia.com/v1/conversations/';
const emptyOutput: GetConversationOutput = { conversationID: 0, startedAt: '', endedAt: '', mainChannel: '' };
/** Optional HTTP sender for deterministic provider tests. */
export interface MeiqiaClientOptions { /** Sender; defaults to the Connector SDK transport. */ send?: (request: ProviderRequest) => Promise<ProviderResponse>; }
/** Read the conversation metadata with private credentials resolved per call. */
export class MeiqiaClient {
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly send: (request: ProviderRequest) => Promise<ProviderResponse>;
  /** Validate local settings without contacting Meiqia. */
  constructor(config: Config, private readonly credentials: CredentialProvider<Credentials>, options: MeiqiaClientOptions = {}) {
    if (!config || !credentials) throw new TypeError('Meiqia configuration and credential source are required');
    this.timeoutMs = config.timeoutMs || 10_000;
    this.maxResponseBytes = config.maxResponseBytes || 262_144;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0 || !Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0 || this.maxResponseBytes > (16 << 20)) throw new TypeError('Meiqia request limits are invalid');
    this.send = options.send ?? sendProviderRequest;
  }
  /** Bind the read-only conversation Query. */ getConversation(): GetConversationOperation { return new GetConversationOperation(this); }
  /** Dispatch one bounded provider request. */
  async request(call: Call, input: GetConversationInput): Promise<{ response?: ProviderResponse; value?: GetConversationOutput; error?: 'credential' | 'transport' | 'tooLarge'; retryAfterMs: number }> {
    let credentials: Credentials;
    try { credentials = await this.credentials.resolve(call, call.context.cancellationSignal); }
    catch { return { error: 'credential', retryAfterMs: 0 }; }
    const apiKey = credentials.accessToken instanceof SecretString ? credentials.accessToken.reveal() : '';
    if (!/^[!-~]+$/.test(apiKey) || apiKey.length > 1024) return { error: 'credential', retryAfterMs: 0 };
    const request: ProviderRequest = { url: `${endpoint}${JSON.stringify(input.conversationID)}`, method: 'GET', headers: { Accept: 'application/json', Authorization: `Bearer ${apiKey}` }, timeoutMs: this.timeoutMs, maxResponseBytes: this.maxResponseBytes, addressPolicy: 'publicHTTPS', signal: call.context.cancellationSignal };
    let response: ProviderResponse;
    try { response = await this.send(request); }
    catch (error) {
      if (error instanceof BodyTooLargeError && error.status !== undefined) return { response: { status: error.status, headers: error.headers ?? {}, body: new Uint8Array() }, error: 'tooLarge', retryAfterMs: retryAfter(error.headers ?? {}) };
      return { error: 'transport', retryAfterMs: 0 };
    }
    const projected = readConversationMetadata(response, input.conversationID, this.maxResponseBytes, [apiKey]);
    return { ...projected, retryAfterMs: retryAfter(response.headers) };
  }
}
/** Classify Meiqia conversation results without retaining secrets or metadata. */
export class GetConversationOperation implements Query<GetConversationInput, GetConversationOutput> {
  /** Bind one validated client. */ constructor(private readonly client: MeiqiaClient) {}
  /** Return the generated Query contract. */ definition(): QueryDefinition { return GetConversationDefinition; }
  /** Read and validate the conversation metadata. */
  async invoke(call: Call, input: GetConversationInput): Promise<QueryAttempt<GetConversationOutput>> {
    if (!isPositiveID(input?.conversationID)) return branch('defect', 'VALIDATION');
    const exchange = await this.client.request(call, input);
    if (exchange.error === 'credential') return branch('defect', 'AUTHENTICATION');
    if (exchange.error === 'transport' || !exchange.response) return retry('AVAILABILITY');
    const { status } = exchange.response;
    if (status === 429) return retry('RATE_LIMIT', exchange.retryAfterMs);
    if (status === 408 || status >= 500) return retry('AVAILABILITY', exchange.retryAfterMs);
    if (status === 404) return branch('noData', 'NOT_FOUND');
    if (status !== 200) return branch('providerRejected', status === 401 ? 'AUTHENTICATION' : status === 403 ? 'AUTHORIZATION' : 'PROVIDER_REJECTION');
    if (exchange.error === 'tooLarge') return branch('invalidResponse', 'RESPONSE_TOO_LARGE');
    return exchange.value ? newQueryBranch('found', exchange.value) : branch('invalidResponse', 'PROTOCOL');
  }
}

function failure(kind: Failure['kind']): Failure { return { provider: 'meiqia', operation: 'getConversation', kind, message: 'Meiqia provider request failed' }; }
function branch(name: string, kind: Failure['kind']): QueryAttempt<GetConversationOutput> { return newQueryBranch(name, emptyOutput, {}, failure(kind)); }
function retry(kind: Failure['kind'], delay = 0): QueryAttempt<GetConversationOutput> { return newQueryRetry(failure(kind), delay); }

function isPositiveID(value: unknown): boolean {
  try { return BigInt(JSON.stringify(decodeSignedInteger(value))) > 0n; }
  catch { return false; }
}

function providerFields(value: unknown): Record<string, unknown> {
  if (!value || typeof value !== 'object' || Array.isArray(value)) throw new TypeError('invalid provider object');
  return Object.fromEntries(Object.entries(value).map(([key, field]) => [key.toLowerCase(), field]));
}

function textField(value: unknown, byteLimit: number): string {
  if (value == null) return '';
  if (typeof value !== 'string' || Buffer.byteLength(value) > byteLimit) throw new TypeError('invalid metadata');
  return value;
}
function readConversationMetadata(response: ProviderResponse, id: SignedInteger, limit: number, secrets: readonly string[]):
  {response?: ProviderResponse; value?: GetConversationOutput; error?: 'credential' | 'tooLarge'} {
  if (response.status !== 200) return {response};
  if (response.body.byteLength > limit) return {response, error: 'tooLarge'};
  try {
    const record = providerFields(parseJSONNumberTokens(Buffer.from(response.body).toString('utf8')));
    if (JSON.stringify(decodeSignedInteger(record.conv_id)) !== JSON.stringify(id)) return {response};
    const startedAt = textField(record.conv_start_tm, 64);
    const endedAt = textField(record.conv_end_tm, 64);
    const mainChannel = textField(record.main_channel, 64);
    if (!startedAt) return {response};
    if ([startedAt, endedAt, mainChannel].some(field => secrets.some(secret => field.includes(secret)))) return {error: 'credential'};
    return {response, value: {conversationID: id, startedAt, endedAt, mainChannel}};
  } catch { return {response}; }
}

function retryAfter(headers: ProviderResponse['headers']): number {
  const delay = Object.entries(headers).find(([key]) => key.toLowerCase() === 'retry-after')?.[1];
  return parseRetryAfter(Array.isArray(delay) ? delay[0] ?? '' : delay ?? '');
}
