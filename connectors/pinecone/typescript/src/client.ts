// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { BodyTooLargeError, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { ReauthorizationRequiredError, SecretString, type Call, type CredentialProvider, type Failure } from '@superdurable/connectors-sdk';
import { ConnectionNotSelectedError, CredentialBrokerRejectedError, ObjectNotFoundError } from '@superdurable/connectors-sdk/projectconfig';
import { isCredentialMaterialError, type Config, type Credentials } from './generated/models.js';
import { QueryVectorsOperation, UpsertVectorsOperation, FetchVectorsOperation, ListVectorIDsOperation, DescribeIndexStatsOperation, UpdateVectorOperation, DeleteVectorsOperation, ClearNamespaceOperation } from './operations.js';

/** A transient credential failure that a later attempt may resolve; nothing was sent. */
class CredentialUnavailableError extends Error {}

/** Report a credential failure that no later attempt resolves without a person. */
function isTerminalCredentialError(error: unknown): boolean {
  return isCredentialMaterialError(error) || error instanceof ReauthorizationRequiredError || error instanceof ObjectNotFoundError ||
    error instanceof ConnectionNotSelectedError || error instanceof CredentialBrokerRejectedError;
}

/** Injectable bounded provider request sender. */
export type PineconeRequestSender = (request: ProviderRequest) => Promise<ProviderResponse>;
/** Optional constructor dependencies for deterministic provider tests. */
export interface PineconeClientOptions {
  /** Override the production provider transport. */
  send?: PineconeRequestSender;
  /** Override the clock used for Retry-After. */
  now?: () => Date;
}
/** One classified failed exchange. */
export interface PineconeExchangeFailure {
  /** Retry or terminal branch. */ disposition: 'retry' | 'providerRejected' | 'invalidResponse' | 'defect';
  /** Secret-safe Dex failure. */ failure: Failure;
  /** Provider-directed retry delay. */ retryAfterMs: number;
  /** HTTP status of a providerRejected answer. */ status?: number;
}
/** Bounded response or classified failure. */
export type PineconeExchange = { body: unknown; rawBody: Uint8Array } | { outcome: PineconeExchangeFailure };

/** Pinecone data-plane client with call-time credential resolution. */
export class PineconeClient {
  private readonly baseUrl: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly credentials: CredentialProvider<Credentials>;
  private readonly send: PineconeRequestSender;
  private readonly now: () => Date;

  /** Validate local configuration without contacting Pinecone. */
  constructor(config: Config, credentials: CredentialProvider<Credentials>, options: PineconeClientOptions = {}) {
    if (!credentials) throw new TypeError('Pinecone credential provider is required');
    this.baseUrl = validateBaseURL(config.baseUrl).replace(/\/+$/, '');
    this.timeoutMs = config.timeoutMs || 15_000;
    this.maxResponseBytes = config.maxResponseBytes || 2_097_152;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0) throw new TypeError('Pinecone timeoutMs must be positive');
    if (!Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0) throw new TypeError('Pinecone maxResponseBytes must be positive');
    this.credentials = credentials;
    this.send = options.send ?? sendProviderRequest;
    this.now = options.now ?? (() => new Date());
  }

  /** Bind the upsert mutation. */ upsertVectors(): UpsertVectorsOperation { return new UpsertVectorsOperation(this); }
  /** Bind the vector query. */ queryVectors(): QueryVectorsOperation { return new QueryVectorsOperation(this); }

  /** Bind the fetch vectors operation. */
  fetchVectors(): FetchVectorsOperation { return new FetchVectorsOperation(this); }
  /** Bind the list vector ids operation. */
  listVectorIDs(): ListVectorIDsOperation { return new ListVectorIDsOperation(this); }
  /** Bind the describe index stats operation. */
  describeIndexStats(): DescribeIndexStatsOperation { return new DescribeIndexStatsOperation(this); }
  /** Bind the update vector operation. */
  updateVector(): UpdateVectorOperation { return new UpdateVectorOperation(this); }
  /** Bind the delete vectors operation. */
  deleteVectors(): DeleteVectorsOperation { return new DeleteVectorsOperation(this); }
  /** Bind the clear namespace operation. */
  clearNamespace(): ClearNamespaceOperation { return new ClearNamespaceOperation(this); }

  /** Send one Pinecone request and classify its bounded response. */
  async exchange(call: Call, operation: string, path: string, input: unknown, method: "POST" | "GET" = "POST"): Promise<PineconeExchange> {
    let token: string;
    try {
      const credentials = await this.credentials.resolve(call, call.context.cancellationSignal).catch((error: unknown) => {
        throw isTerminalCredentialError(error) ? error : new CredentialUnavailableError();
      });
      if (!(credentials.apiKey instanceof SecretString)) throw new TypeError('invalid Pinecone credential');
      token = credentials.apiKey.reveal();
    } catch (error) {
      if (error instanceof CredentialUnavailableError) return { outcome: this.failure('retry', operation, 'AVAILABILITY', 'connection credentials are temporarily unavailable; nothing was sent') };
      return { outcome: this.failure('defect', operation, 'AUTHENTICATION', 'connection credentials are unavailable') };
    }
    if (!token || !isHeaderSafeCredential(token)) return { outcome: this.failure('defect', operation, 'AUTHENTICATION', 'connection credential is invalid') };
    let body: Uint8Array | undefined;
    try { if (input !== undefined) body = Buffer.from(JSON.stringify(input), 'utf8'); }
    catch { return { outcome: this.failure('defect', operation, 'LOCAL_DEFECT', 'request could not be built') }; }
    let response: ProviderResponse;
    try {
      response = await this.send({
        url: this.baseUrl + path, method,
        headers: { Accept: 'application/json', 'User-Agent': 'superdurable-pinecone/0.1', 'Api-Key': token, 'X-Pinecone-Api-Version': '2025-04', ...(body ? { 'Content-Type': 'application/json' } : {}) },
        ...(body ? { body } : {}), maxResponseBytes: this.maxResponseBytes, timeoutMs: this.timeoutMs,
        addressPolicy: 'privateNetworkHTTP',
        signal: call.context.cancellationSignal,
      });
    } catch (error) {
      if (error instanceof BodyTooLargeError) {
        if (error.status === undefined || error.status === 200 || mutationOperations.has(operation) &&
          error.status !== 429 && error.status !== 408 && error.status !== 409 && error.status < 500) return { outcome: this.failure('invalidResponse', operation, 'RESPONSE_TOO_LARGE', 'provider response exceeded the configured limit') };
        response = { status: error.status, headers: error.headers ?? {}, body: new Uint8Array() };
      } else return { outcome: this.failure('retry', operation, 'AVAILABILITY', 'provider request failed') };
    }
    const status = response.status;
    if (status === 429 || status === 408 || status === 409 || status >= 500) {
      const kind = status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY';
      const retryAfterMs = parseRetryAfter(this.header(response, 'retry-after'), this.now());
      return { outcome: this.failure('retry', operation, kind, 'provider is temporarily unavailable', retryAfterMs) };
    }
    const isMutation = mutationOperations.has(operation);
    if (status !== 200 && !isMutation) return { outcome: this.rejection(operation, status) };
    if (response.body.byteLength > this.maxResponseBytes)
      return { outcome: this.failure('invalidResponse', operation, 'RESPONSE_TOO_LARGE', 'provider response exceeded the configured limit') };
    let decoded: unknown;
    try { decoded = JSON.parse(Buffer.from(response.body).toString('utf8')) as unknown; }
    catch { return { outcome: this.failure('invalidResponse', operation, 'PROTOCOL', 'provider returned malformed JSON') }; }
    if (status !== 200) {
      if (!definiteRefusal(status, decoded)) return { outcome: this.failure('retry', operation, 'TRANSPORT', 'provider outcome is unknown') };
      return { outcome: this.rejection(operation, status) };
    }
    return { body: decoded, rawBody: response.body };
  }

  private rejection(operation: string, status: number): PineconeExchangeFailure {
    const kind = status === 401 ? 'AUTHENTICATION' : status === 403 ? 'AUTHORIZATION' :
      status === 400 || status === 422 ? 'VALIDATION' : 'PROVIDER_REJECTION';
    return { ...this.failure('providerRejected', operation, kind, `provider rejected the request with HTTP ${status}`), status };
  }

  private header(response: ProviderResponse, name: string): string {
    const value = response.headers[name];
    return Array.isArray(value) ? (value[0] ?? '') : (value ?? '');
  }

  private failure(disposition: PineconeExchangeFailure['disposition'], operation: string, kind: Failure['kind'], message: string, retryAfterMs = 0): PineconeExchangeFailure {
    return { disposition, failure: { kind, provider: 'pinecone', operation, message }, retryAfterMs };
  }
}

const mutationOperations = new Set(['upsertVectors', 'updateVector', 'deleteVectors', 'clearNamespace']);
const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);

function definiteRefusal(status: number, body: unknown): boolean {
  if (!refusalStatuses.has(status) || body === null || typeof body !== 'object' || Array.isArray(body)) return false;
  let message = '';
  for (const [key, value] of Object.entries(body)) {
    switch (key.toLowerCase()) {
      case 'vectors': case 'upsertedcount': return false;
      case 'message':
        if (value === null) break;
        if (typeof value !== 'string') return false;
        message = value;
    }
  }
  return !!message.trim();
}
