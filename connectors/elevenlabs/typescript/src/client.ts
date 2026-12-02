// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { BodyTooLargeError, ProviderTransportError, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { SecretString, type Call, type CredentialProvider, type Failure, type MutationAttempt, type QueryAttempt, newMutationBranch, newMutationRetry, newQueryBranch, newQueryRetry } from '@superdurable/connectors-sdk';
import type { Config, Credentials } from './generated/models.js';
import { CreateSpeechOperation, ListVoicesOperation, ListModelsOperation, ListHistoryItemsOperation, GetHistoryItemOperation, DeleteHistoryItemOperation, GetVoiceOperation, EditVoiceMetadataOperation, DeleteVoiceOperation, UpdateVoiceSettingsOperation } from './operations.js';

/** HTTP sender used by ElevenLabs, replaceable by a deterministic provider fixture. */
export type ElevenLabsRequestSender = (request: ProviderRequest) => Promise<ProviderResponse>;

/** Injectable dependencies for provider tests. */
export interface ElevenLabsClientOptions {
  /** HTTP sender; production uses the SDK's bounded, no-redirect transport. */
  send?: ElevenLabsRequestSender;
  /** Clock used to interpret HTTP Retry-After dates. */
  now?: () => Date;
}

interface Exchange {
  status: number;
  body: Uint8Array;
  retryAfterMs: number;
  error?: 'credential' | 'request' | 'tooLarge' | 'interrupted';
}

interface WriteRequest {
  method: 'POST' | 'DELETE';
  path: string;
  body?: Uint8Array;
  contentType?: string;
  absentIsSuccess?: boolean;
}

export const elevenLabsWrite = Symbol('ElevenLabs write dispatch');

/** Immutable provider settings with credentials resolved for every invocation. */
export class ElevenLabsClient {
  private readonly baseUrl: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly credentials: CredentialProvider<Credentials>;
  private readonly send: ElevenLabsRequestSender;
  private readonly now: () => Date;

  /** Validate settings without contacting the provider. */
  constructor(config: Config, credentials: CredentialProvider<Credentials>, options: ElevenLabsClientOptions = {}) {
    if (!credentials) throw new TypeError('ElevenLabs credential source is required');
    this.baseUrl = validateBaseURL(config.baseUrl || 'https://api.elevenlabs.io');
    this.timeoutMs = config.timeoutMs || 120_000;
    this.maxResponseBytes = config.maxResponseBytes || 2_097_152;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs < 0) throw new TypeError('ElevenLabs timeout must be nonnegative');
    if (!Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes < 0) throw new TypeError('ElevenLabs response limit must be nonnegative');
    this.credentials = credentials;
    this.send = options.send ?? sendProviderRequest;
    this.now = options.now ?? (() => new Date());
  }

  /** Bind the voice-list query. */
  listVoices(): ListVoicesOperation { return new ListVoicesOperation(this); }
  /** Bind the speech-generation query. */
  createSpeech(): CreateSpeechOperation { return new CreateSpeechOperation(this); }

  /** List available ElevenLabs speech models and input limits. */
  listModels(): ListModelsOperation { return new ListModelsOperation(this); }
  /** List operational metadata for generated history items. */
  listHistoryItems(): ListHistoryItemsOperation { return new ListHistoryItemsOperation(this); }
  /** Read one history item's operational metadata. */
  getHistoryItem(): GetHistoryItemOperation { return new GetHistoryItemOperation(this); }
  /** Permanently delete one generated history item. */
  deleteHistoryItem(): DeleteHistoryItemOperation { return new DeleteHistoryItemOperation(this); }
  /** Read one ElevenLabs voice ID and name. */
  getVoice(): GetVoiceOperation { return new GetVoiceOperation(this); }
  /** Replace a voice name and optionally its description. */
  editVoiceMetadata(): EditVoiceMetadataOperation { return new EditVoiceMetadataOperation(this); }
  /** Permanently delete one ElevenLabs voice. */
  deleteVoice(): DeleteVoiceOperation { return new DeleteVoiceOperation(this); }
  /** Replace the five generation settings for one voice. */
  updateVoiceSettings(): UpdateVoiceSettingsOperation { return new UpdateVoiceSettingsOperation(this); }

  /** Send one request and classify its status before decoding its body. */
  async invokeQuery<Output>(call: Call, operation: string, success: string, method: string, path: string, query: URLSearchParams, body: Uint8Array | undefined, empty: Output, decode: (body: Uint8Array) => Output, hasNotFoundBranch = false): Promise<QueryAttempt<Output>> {
    const response = await this.exchange(call, method, path, query, body);
    if (response.error === 'credential') return failed(operation, 'defect', empty, 'AUTHENTICATION', 'connection credentials are unavailable or invalid');
    if (response.error === 'request') return newQueryRetry(failure(operation, 'AVAILABILITY', 'provider request failed'));
    const transient = transientStatus(response.status);
    if (transient) return newQueryRetry(failure(operation, ...transient), response.retryAfterMs);
    if (response.status === 404 && hasNotFoundBranch) return failed(operation, 'notFound', empty, 'NOT_FOUND', 'provider did not find the resource');
    if (response.status !== 200) return failed(operation, 'providerRejected', empty, 'PROVIDER_REJECTION', `provider rejected the request with HTTP ${response.status}`);
    if (response.error === 'tooLarge') return failed(operation, 'invalidResponse', empty, 'RESPONSE_TOO_LARGE', 'provider response exceeded the configured limit');
    if (response.error) return newQueryRetry(failure(operation, 'AVAILABILITY', 'provider response was interrupted'));
    try { return newQueryBranch(success, decode(response.body), {}); }
    catch { return failed(operation, 'invalidResponse', empty, 'PROTOCOL', 'provider returned an invalid response'); }
  }

  async [elevenLabsWrite]<Output>(call: Call, operation: string, branch: string, request: WriteRequest, empty: Output, value: Output): Promise<MutationAttempt<Output>> {
    const response = await this.exchange(call, request.method, request.path, new URLSearchParams(), request.body, request.contentType);
    const transportKind = operation === 'updateVoiceSettings' ? 'AVAILABILITY' : 'TRANSPORT';
    if (response.error === 'credential') return failedWrite(operation, 'defect', empty, 'AUTHENTICATION', 'connection credentials are unavailable or invalid');
    if (response.error === 'request') return newMutationRetry(failure(operation, transportKind, 'provider request failed'));
    const transient = transientStatus(response.status);
    if (transient) return newMutationRetry(failure(operation, ...transient), response.retryAfterMs);
    if (response.status === 404 && request.absentIsSuccess) return newMutationBranch(branch, value);
    if (response.status !== 200) {
      if (isDefiniteRefusal(response)) {
        if (response.status === 404) return failedWrite(operation, 'notFound', empty, 'NOT_FOUND', 'provider did not find the voice');
        return failedWrite(operation, 'providerRejected', empty, 'PROVIDER_REJECTION', `ElevenLabs rejected HTTP ${response.status}`);
      }
      return newMutationRetry(failure(operation, 'AVAILABILITY', 'provider write outcome is unknown'), response.retryAfterMs);
    }
    const confirmationDelay = operation === 'updateVoiceSettings' ? 0 : response.retryAfterMs;
    if (response.error === 'tooLarge') return newMutationRetry(failure(operation, 'RESPONSE_TOO_LARGE', 'provider confirmation exceeded the configured limit'), confirmationDelay);
    if (response.error) return newMutationRetry(failure(operation, transportKind, 'provider response was interrupted'));
    try {
      if (field(parseObject(response.body), 'status') !== 'ok') throw new TypeError('provider confirmation missing');
    } catch { return newMutationRetry(failure(operation, 'PROTOCOL', 'provider confirmation was unusable'), confirmationDelay); }
    return newMutationBranch(branch, value);
  }

  private async exchange(call: Call, method: string, path: string, query: URLSearchParams, body?: Uint8Array, contentType = 'application/json'): Promise<Exchange> {
    let key: string;
    try {
      const resolved = await this.credentials.resolve(call, call.context.cancellationSignal);
      if (!(resolved.apiKey instanceof SecretString)) throw new TypeError('API key is invalid');
      key = resolved.apiKey.reveal();
      if (!isHeaderSafeCredential(key)) throw new TypeError('API key is invalid');
    } catch { return { status: 0, body: new Uint8Array(), retryAfterMs: 0, error: 'credential' }; }
    const encodedQuery = query.toString();
    const request: ProviderRequest = {
      url: `${this.baseUrl}${path}${encodedQuery ? `?${encodedQuery}` : ''}`,
      method, headers: { 'xi-api-key': key, Accept: path.startsWith('/v1/text-to-speech/') ? 'audio/mpeg' : 'application/json', ...(body ? { 'Content-Type': contentType } : {}) },
      ...(body ? { body } : {}), maxResponseBytes: this.maxResponseBytes,
      addressPolicy: this.baseUrl.startsWith('http://') ? 'privateNetworkHTTP' : 'publicHTTPS',
      timeoutMs: this.timeoutMs, signal: call.context.cancellationSignal,
    };
    try {
      const response = await this.send(request);
      const retryAfterMs = parseRetryAfter(header(response, 'retry-after'), this.now());
      if (response.body.length > this.maxResponseBytes) {
        return { status: response.status, body: new Uint8Array(), retryAfterMs, error: 'tooLarge' };
      }
      return { status: response.status, body: response.body, retryAfterMs };
    } catch (error) {
      if ((error instanceof BodyTooLargeError || error instanceof ProviderTransportError) && error.status !== undefined) {
        return {
          status: error.status, body: new Uint8Array(),
          retryAfterMs: parseRetryAfter(header({ headers: error.headers ?? {} }, 'retry-after'), this.now()),
          error: error instanceof BodyTooLargeError ? 'tooLarge' : 'interrupted',
        };
      }
      return { status: 0, body: new Uint8Array(), retryAfterMs: 0, error: 'request' };
    }
  }

}

function header(response: Pick<ProviderResponse, 'headers'>, name: string): string {
  const value = Object.entries(response.headers).find(([key]) => key.toLowerCase() === name)?.[1];
  return Array.isArray(value) ? (value[0] ?? '') : (value ?? '');
}

function failure(operation: string, kind: Failure['kind'], message: string): Failure {
  return { kind, provider: 'elevenlabs', operation, message };
}

function failed<Output>(operation: string, branch: string, empty: Output, kind: Failure['kind'], message: string): QueryAttempt<Output> {
  return newQueryBranch(branch, empty, {}, failure(operation, kind, message));
}

function failedWrite<Output>(operation: string, branch: string, empty: Output, kind: Failure['kind'], message: string): MutationAttempt<Output> {
  return newMutationBranch(branch, empty, {}, failure(operation, kind, message));
}

function transientStatus(status: number): [Failure['kind'], string] | undefined {
  if (status === 429) return ['RATE_LIMIT', 'provider rate limited the request'];
  if (status === 408 || status >= 500) return ['AVAILABILITY', 'provider is temporarily unavailable'];
  return undefined;
}

const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);

function isDefiniteRefusal(response: Exchange): boolean {
  if (response.error || !refusalStatuses.has(response.status)) return false;
  try {
    const document = parseObject(response.body);
    const status = field(document, 'status');
    if (status === 'ok' || (status != null && typeof status !== 'string')) return false;
    const detail = field(document, 'detail');
    if (typeof detail === 'string') return !!detail.trim();
    if (!isObject(detail)) return false;
    const detailStatus = field(detail, 'status'), message = field(detail, 'message');
    return typeof detailStatus === 'string' && !!detailStatus && typeof message === 'string' && !!message;
  } catch { return false; }
}

function parseObject(bytes: Uint8Array): Record<string, unknown> {
  const value: unknown = JSON.parse(Buffer.from(bytes).toString('utf8'));
  if (!isObject(value)) throw new TypeError('ElevenLabs response object missing');
  return value;
}

function isObject(value: unknown): value is Record<string, unknown> {
  return typeof value === 'object' && value !== null && !Array.isArray(value);
}

function field(document: Record<string, unknown>, name: string): unknown {
  const key = Object.keys(document).reverse().find(candidate => candidate.toLowerCase() === name);
  return key === undefined ? undefined : document[key];
}
