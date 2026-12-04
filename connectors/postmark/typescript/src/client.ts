// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { SecretString, type Call, type CredentialProvider, type Failure, type QueryAttempt } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, ProviderTransportError, ProviderStalledError, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { decodeSignedInteger, parseJSONNumberTokens, type Config, type Credentials } from './generated/models.js';
import { SendEmailOperation, ListTemplatesOperation, GetTemplateOperation, CreateTemplateOperation, UpdateTemplateOperation, DeleteTemplateOperation, ListBouncesOperation, GetBounceOperation, ActivateBounceOperation, ListSuppressionsOperation, CreateSuppressionOperation, DeleteSuppressionOperation, SendEmailWithTemplateOperation, ListInboundMessagesOperation, GetInboundMessageDetailsOperation, BypassInboundMessageOperation, RetryInboundMessageOperation } from './management.js';
import { GetMessageDetailsOperation, ListOutboundMessagesOperation } from './operations.js';

const defaultBaseURL = 'https://api.postmarkapp.com';
const defaultMaxResponseBytes = 2_097_152;
const defaultTimeoutMs = 15_000;

/** Injected Postmark transport for deterministic provider tests. */
export type PostmarkRequestSender = (request: ProviderRequest) => Promise<ProviderResponse>;

/** Optional dependencies owned by a Postmark client. */
export interface PostmarkClientOptions {
  /** Provider sender; omitted in production. */
  send?: PostmarkRequestSender;
  /** Clock used for Retry-After dates. */
  now?: () => Date;
}

/** Validated Postmark HTTP client with call-time credentials. */
export class PostmarkClient {
  private readonly baseURL: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly credentials: CredentialProvider<Credentials>;
  private readonly send: PostmarkRequestSender;
  private readonly now: () => Date;

  /** Validate configuration without contacting Postmark. */
  constructor(config: Config, credentials: CredentialProvider<Credentials>, options: PostmarkClientOptions = {}) {
    if (!config || !credentials) throw new TypeError('Postmark configuration and credentials are required');
    this.baseURL = validateBaseURL(config.baseUrl || defaultBaseURL);
    this.timeoutMs = config.timeoutMs || defaultTimeoutMs;
    this.maxResponseBytes = config.maxResponseBytes || defaultMaxResponseBytes;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs < 0 || !Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes < 0) {
      throw new TypeError('Postmark timeout and response size must be nonnegative integers');
    }
    this.credentials = credentials;
    this.send = options.send ?? sendProviderRequest;
    this.now = options.now ?? (() => new Date());
  }

  /** Bind the outbound page query. */
  listOutboundMessages(): ListOutboundMessagesOperation { return new ListOutboundMessagesOperation(this); }

  /** Bind the outbound detail query. */
  getMessageDetails(): GetMessageDetailsOperation { return new GetMessageDetailsOperation(this); }

  /** Send one transactional email with a durable dispatch fence and call-specific read-back marker. */
  sendEmail(): SendEmailOperation { return new SendEmailOperation(this); }

  /** ListTemplates through the Postmark server-token Templates API. */
  listTemplates(): ListTemplatesOperation { return new ListTemplatesOperation(this); }

  /** GetTemplate through the Postmark server-token Templates API. */
  getTemplate(): GetTemplateOperation { return new GetTemplateOperation(this); }

  /** CreateTemplate through the Postmark server-token Templates API. */
  createTemplate(): CreateTemplateOperation { return new CreateTemplateOperation(this); }

  /** UpdateTemplate through the Postmark server-token Templates API. */
  updateTemplate(): UpdateTemplateOperation { return new UpdateTemplateOperation(this); }

  /** DeleteTemplate through the Postmark server-token Templates API. */
  deleteTemplate(): DeleteTemplateOperation { return new DeleteTemplateOperation(this); }

  /** ListBounces through the Postmark server-token Bounce API. */
  listBounces(): ListBouncesOperation { return new ListBouncesOperation(this); }

  /** GetBounce through the Postmark server-token Bounce API. */
  getBounce(): GetBounceOperation { return new GetBounceOperation(this); }

  /** ActivateBounce through the Postmark server-token Bounce API. */
  activateBounce(): ActivateBounceOperation { return new ActivateBounceOperation(this); }

  /** ListSuppressions through the Postmark server-token Suppressions API. */
  listSuppressions(): ListSuppressionsOperation { return new ListSuppressionsOperation(this); }

  /** CreateSuppression through the Postmark server-token Suppressions API. */
  createSuppression(): CreateSuppressionOperation { return new CreateSuppressionOperation(this); }

  /** DeleteSuppression through the Postmark server-token Suppressions API. */
  deleteSuppression(): DeleteSuppressionOperation { return new DeleteSuppressionOperation(this); }

  /** Send one transactional email using a Postmark template alias and model. */
  sendEmailWithTemplate(): SendEmailWithTemplateOperation { return new SendEmailWithTemplateOperation(this); }

  /** ListInboundMessages through the Postmark server-token Messages API. */
  listInboundMessages(): ListInboundMessagesOperation { return new ListInboundMessagesOperation(this); }

  /** GetInboundMessageDetails through the Postmark server-token Messages API. */
  getInboundMessageDetails(): GetInboundMessageDetailsOperation { return new GetInboundMessageDetailsOperation(this); }

  /** BypassInboundMessage through the Postmark server-token Messages API. */
  bypassInboundMessage(): BypassInboundMessageOperation { return new BypassInboundMessageOperation(this); }

  /** RetryInboundMessage through the Postmark server-token Messages API. */
  retryInboundMessage(): RetryInboundMessageOperation { return new RetryInboundMessageOperation(this); }

  /** Resolve credentials and send one GET; no secret enters a returned failure. */
  async request(call: Call, path: string): Promise<PostmarkResponse> {
    const request = await this.prepare(call, 'GET', path);
    return request === undefined ? { kind: 'credentials' } : this.sendPrepared(request);
  }

  /** Resolve call-time credentials and construct a bounded request. */
  async prepare(call: Call, method: string, path: string, body?: Uint8Array): Promise<ProviderRequest | undefined> {
    let token: string;
    try {
      const credentials = await this.credentials.resolve(call, call.context.cancellationSignal);
      if (!(credentials.apiKey instanceof SecretString)) return undefined;
      token = credentials.apiKey.reveal();
      if (!token.trim() || !isHeaderSafeCredential(token)) return undefined;
    } catch { return undefined; }
    return {
      url: this.baseURL + path, method,
      headers: { 'X-Postmark-Server-Token': token, Accept: 'application/json', 'User-Agent': 'superdurable-postmark/0.1',
        ...(body === undefined ? {} : { 'Content-Type': 'application/json' }) },
      ...(body === undefined ? {} : { body }),
      maxResponseBytes: Math.max(this.maxResponseBytes, 65_536),
      addressPolicy: this.baseURL === defaultBaseURL ? 'publicHTTPS' : 'privateNetworkHTTP',
      timeoutMs: this.timeoutMs, signal: call.context.cancellationSignal,
    };
  }

  /** Dispatch a prepared request and retain headers when reading the body fails. */
  async sendPrepared(request: ProviderRequest, signal = request.signal): Promise<PostmarkResponse> {
    try {
      return { kind: 'response', response: await this.send(signal === undefined ? request : { ...request, signal }) };
    } catch (error) {
      if (error instanceof BodyTooLargeError)
        return { kind: 'oversized', status: error.status ?? 200, headers: error.headers ?? {} };
      if ((error instanceof ProviderTransportError || error instanceof ProviderStalledError) && error.status !== undefined)
        return { kind: 'interrupted', status: error.status, headers: error.headers ?? {} };
      return { kind: 'transport' };
    }
  }

  /** Check the configured limit for successful and refusal payloads. */
  isBodyTooLarge(body: Uint8Array): boolean { return body.length > this.maxResponseBytes; }

  /** Parse a provider-directed retry delay. */
  retryAfter(headers: ProviderResponse['headers']): number {
    return parseRetryAfter(postmarkHeader(headers, 'retry-after'), this.now());
  }

  /** Classify a GET response like the Go connector, preserving only safe metadata. */
  classify<Output>(operation: string, received: PostmarkResponse, zero: Output, successBranch: string, notFoundBranch: string, decode: (body: Uint8Array) => Output): QueryAttempt<Output> {
    const failure = (kind: Failure['kind'], message: string): Failure => ({ kind, provider: 'postmark', operation, message });
    const branch = (id: string, kind: Failure['kind'], message: string): QueryAttempt<Output> => ({ kind: 'branch', branch: id, value: zero, receipt: {}, failure: failure(kind, message) });
    if (received.kind === 'credentials') return branch('defect', 'AUTHENTICATION', 'connection credentials or request are invalid');
    if (received.kind === 'transport') return { kind: 'retry', failure: failure('AVAILABILITY', 'provider request failed'), retryAfterMs: 0 };
    const status = received.kind === 'response' ? received.response.status : received.status;
    const headers = received.kind === 'response' ? received.response.headers : received.headers;
    if (status === 429) return { kind: 'retry', failure: failure('RATE_LIMIT', 'provider rate limited the request'), retryAfterMs: this.retryAfter(headers) };
    if (status === 408 || status >= 500) return { kind: 'retry', failure: failure('AVAILABILITY', 'provider is temporarily unavailable'), retryAfterMs: this.retryAfter(headers) };
    if ((operation === 'getMessageDetails' || operation === 'getInboundMessageDetails') && status === 422) {
      const isMissing = received.kind === 'response' && hasMissingMessageCode(received.response.body);
      if (postmarkHeader(headers, 'x-pm-apierrorcode') === '701' || isMissing) return branch(notFoundBranch, 'NOT_FOUND', 'Postmark message was not found');
      return branch('providerRejected', 'PROVIDER_REJECTION', 'Postmark rejected the message request');
    }
    if (status === 404 && notFoundBranch) return branch(notFoundBranch, 'NOT_FOUND', 'provider resource was not found');
    if (status !== 200) return branch('providerRejected', 'PROVIDER_REJECTION', `provider rejected the request with HTTP ${status}`);
    if (received.kind === 'interrupted') return { kind: 'retry', failure: failure('AVAILABILITY', 'provider response was interrupted'), retryAfterMs: 0 };
    if (received.kind !== 'response' || received.response.body.length > this.maxResponseBytes) return branch('invalidResponse', 'RESPONSE_TOO_LARGE', 'provider response exceeded the configured limit');
    try { return { kind: 'branch', branch: successBranch, value: decode(received.response.body), receipt: {} }; }
    catch { return branch('invalidResponse', 'PROTOCOL', 'provider response is incomplete or malformed'); }
  }
}

/** A bounded request outcome with status preserved after headers arrive. */
export type PostmarkResponse = { kind: 'credentials' } | { kind: 'transport' } | { kind: 'response'; response: ProviderResponse } | { kind: 'oversized' | 'interrupted'; status: number; headers: ProviderResponse['headers'] };

/** Read a case-insensitive provider response header. */
export function postmarkHeader(headers: ProviderResponse['headers'], name: string): string {
  const value = Object.entries(headers).find(([key]) => key.toLowerCase() === name.toLowerCase())?.[1];
  return Array.isArray(value) ? value[0] ?? '' : value ?? '';
}

function hasMissingMessageCode(body: Uint8Array): boolean {
  if (body.length > 65_536) return false;
  try {
    const result = parseJSONNumberTokens(Buffer.from(body).toString('utf8'));
    if (!result || typeof result !== 'object') return false;
    const code = Object.entries(result).find(([key]) => key.toLowerCase() === 'errorcode')?.[1];
    return decodeSignedInteger(code) === 701;
  } catch { return false; }
}
