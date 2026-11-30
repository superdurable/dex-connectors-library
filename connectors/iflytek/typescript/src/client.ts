// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { SecretString, newQueryBranch, newQueryRetry, type Call, type CredentialProvider, type Failure, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, parseRetryAfter, sendProviderRequest, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { completionResponse } from './completion-response.js';
import { CreateChatCompletionDefinition } from './generated/definitions.js';
import type { ChatCompletion, SignedInteger, Config, CreateChatCompletionInput, Credentials } from './generated/models.js';

const supportedModels = new Set(['lite', 'generalv3', 'pro-128k', '4.0Ultra']);
const emptyCompletion: ChatCompletion = { content: '', model: '', promptTokens: 0, completionTokens: 0, totalTokens: 0 };

/** Send one Spark chat request through a caller-owned transport. */
export type ChatRequestSender = (request: ProviderRequest) => Promise<ProviderResponse>;

/** Optional transport dependency for provider tests. */
export interface IFLYTEKClientOptions {
  /** Request sender; production uses the Connector SDK transport. */
  send?: ChatRequestSender;
}

/** Resolve Spark APIPassword for each bounded chat Query. */
export class IFLYTEKClient {
  readonly baseUrl: string;
  readonly timeoutMs: number;
  readonly maxResponseBytes: number;
  readonly model: string;
  readonly maxOutputTokens: number;
  readonly credentials: CredentialProvider<Credentials>;
  readonly send: ChatRequestSender;

  /** Validate settings without making a provider request. */
  constructor(config: Config, credentials: CredentialProvider<Credentials>, options: IFLYTEKClientOptions = {}) {
    if (!config || !credentials) throw new TypeError('Spark configuration and credential source are required');
    const baseUrl = config.baseUrl ?? 'https://spark-api-open.xf-yun.com';
    let parsed: URL;
    try { parsed = new URL(baseUrl); } catch { throw new TypeError('Spark base URL is invalid'); }
    if (parsed.protocol !== 'https:' || !parsed.hostname || (parsed.pathname !== '/' && parsed.pathname !== '') || parsed.search || parsed.hash || parsed.username || parsed.password) throw new TypeError('Spark base URL must be an HTTPS origin');
    this.baseUrl = parsed.origin;
    this.timeoutMs = config.timeoutMs ?? 45_000;
    this.maxResponseBytes = config.maxResponseBytes ?? 131_072;
    this.model = config.model ?? 'lite';
    this.maxOutputTokens = config.maxOutputTokens ?? 512;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0 || !Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0 || this.maxResponseBytes > (16 << 20) || !supportedModels.has(this.model) || !Number.isSafeInteger(this.maxOutputTokens) || this.maxOutputTokens < 1 || this.maxOutputTokens > 4096) throw new TypeError('Spark configuration is invalid');
    this.credentials = credentials;
    this.send = options.send ?? sendProviderRequest;
  }

  /** Bind the nonstreaming chat Query. */
  createChatCompletion(): CreateChatCompletionOperation { return new CreateChatCompletionOperation(this); }
}

/** Generate one bounded nonstreaming Spark answer. */
export class CreateChatCompletionOperation implements Query<CreateChatCompletionInput, ChatCompletion> {
  /** Bind an authenticated Spark client. */
  constructor(private readonly client: IFLYTEKClient) {}

  /** Return the stable generated Query contract. */
  definition(): QueryDefinition { return CreateChatCompletionDefinition; }

  /** Send and classify one Spark chat request. */
  async invoke(call: Call, input: CreateChatCompletionInput): Promise<QueryAttempt<ChatCompletion>> {
    if (!input || typeof input.prompt !== 'string' || /^\p{White_Space}*$/u.test(input.prompt) || /[\uD800-\uDFFF]/u.test(input.prompt) || Array.from(input.prompt).length > 2000) return branch('defect', 'VALIDATION', 'Spark prompt must contain 1 to 2000 UTF-8 characters');
    let credentials: Credentials;
    try { credentials = await this.client.credentials.resolve(call, call.context.cancellationSignal); }
    catch { return branch('defect', 'AUTHENTICATION', 'Spark APIPassword is unavailable or invalid'); }
    const password = credentials.apiPassword instanceof SecretString ? credentials.apiPassword.reveal() : '';
    if (!password || /[\r\n ]/.test(password)) return branch('defect', 'AUTHENTICATION', 'Spark APIPassword is unavailable or invalid');
    const body = new TextEncoder().encode(JSON.stringify({ model: this.client.model, messages: [{ role: 'user', content: input.prompt }], stream: false, max_tokens: this.client.maxOutputTokens }));
    let response: ProviderResponse;
    try {
      response = await this.client.send({ url: `${this.client.baseUrl}/v1/chat/completions`, method: 'POST', headers: { Authorization: `Bearer ${password}`, 'Content-Type': 'application/json', Accept: 'application/json' }, body, timeoutMs: this.client.timeoutMs, maxResponseBytes: this.client.maxResponseBytes, addressPolicy: 'publicHTTPS', signal: call.context.cancellationSignal });
    } catch (error) {
      if (error instanceof BodyTooLargeError && error.status !== undefined) {
        if (error.status === 408 || error.status === 429 || error.status >= 500) return classifyStatus(error.status, error.headers ?? {});
        return branch('invalidResponse', 'RESPONSE_TOO_LARGE', 'Spark response exceeded the configured limit');
      }
      return retry('TRANSPORT', 'Spark request failed');
    }
    if (response.status === 408 || response.status === 429 || response.status >= 500) return classifyStatus(response.status, response.headers);
    if (response.body.length > this.client.maxResponseBytes) return branch('invalidResponse', 'RESPONSE_TOO_LARGE', 'Spark response exceeded the configured limit');
    if (response.status !== 200) return classifyStatus(response.status, response.headers);
    let document: unknown;
    try { document = completionResponse(response.body); }
    catch { return branch('invalidResponse', 'PROTOCOL', 'Spark returned invalid JSON'); }
    if (!isRecord(document) || document.code == null) return branch('invalidResponse', 'PROTOCOL', 'Spark omitted code');
    const code = document.code as SignedInteger;
    if (code === 10007 || code === 11202 || code === 11203) return retry('RATE_LIMIT', `Spark rate limited generation (${code})`, retryAfter(response.headers));
    if (code !== 0) return branch('providerRejected', 'PROVIDER_REJECTION', `Spark rejected generation (${typeof code === 'number' ? code : code.rawJSON})`);
    if (!Array.isArray(document.choices) || document.choices.length !== 1 || !isRecord(document.choices[0]) || !isRecord(document.choices[0].message)) return branch('invalidResponse', 'PROTOCOL', 'Spark returned invalid assistant content');
    const message = document.choices[0].message;
    if (message.role !== 'assistant' || typeof message.content !== 'string' || !message.content || new TextEncoder().encode(message.content).length > 65_536) return branch('invalidResponse', 'PROTOCOL', 'Spark returned invalid assistant content');
    if (!isRecord(document.usage)) return branch('invalidResponse', 'PROTOCOL', 'Spark returned invalid token usage');
    const promptTokens = (document.usage.prompt_tokens ?? 0) as SignedInteger;
    const completionTokens = (document.usage.completion_tokens ?? 0) as SignedInteger;
    const totalTokens = (document.usage.total_tokens ?? 0) as SignedInteger;
    if ([promptTokens, completionTokens, totalTokens].some(token => typeof token === 'number' ? token < 0 : token.rawJSON.startsWith('-'))) return branch('invalidResponse', 'PROTOCOL', 'Spark returned invalid token usage');
    return newQueryBranch('completed', { content: message.content, model: this.client.model, promptTokens, completionTokens, totalTokens });
  }
}

function classifyStatus(status: number, headers: ProviderResponse['headers']): QueryAttempt<ChatCompletion> {
  if (status === 429) return retry('RATE_LIMIT', 'Spark rate limited the request', retryAfter(headers));
  if (status === 408 || status >= 500) return retry('AVAILABILITY', 'Spark is temporarily unavailable', retryAfter(headers));
  return branch('providerRejected', 'PROVIDER_REJECTION', `Spark rejected HTTP ${status}`);
}
function retryAfter(headers: ProviderResponse['headers']): number { const value = headers['retry-after']; return parseRetryAfter(Array.isArray(value) ? value[0] ?? '' : value ?? ''); }
function isRecord(value: unknown): value is Record<string, unknown> { return typeof value === 'object' && value !== null && !Array.isArray(value); }
function failure(kind: Failure['kind'], message: string): Failure { return { provider: 'iflytek', operation: 'createChatCompletion', kind, message }; }
function branch(id: string, kind: Failure['kind'], message: string): QueryAttempt<ChatCompletion> { return newQueryBranch(id, emptyCompletion, {}, failure(kind, message)); }
function retry(kind: Failure['kind'], message: string, delayMs = 0): QueryAttempt<ChatCompletion> { return newQueryRetry(failure(kind, message), delayMs); }
