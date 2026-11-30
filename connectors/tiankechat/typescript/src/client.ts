// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { createHmac, randomBytes } from 'node:crypto';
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
  ProviderTransportError,
  validateBaseURL,
  parseRetryAfter,
  sendProviderRequest,
  type ProviderRequest,
  type ProviderResponse,
} from '@superdurable/connectors-sdk/providerhttp';
import { ListKnowledgeEntriesDefinition } from './generated/definitions.js';
import { decodeSignedInteger, parseJSONNumberTokens, type SignedInteger } from './generated/models.js';
import type {
  Config,
  Credentials,
  ListKnowledgeEntriesInput,
  ListKnowledgeEntriesOutput,
  KnowledgeEntry,
} from './generated/models.js';

const empty: ListKnowledgeEntriesOutput = { entries: [], total: 0, page: 0, limit: 0 };
/** Inject transport, timestamp, and nonce for deterministic verification. */
export interface TiankeChatClientOptions {
  /** Dispatch requests; production uses the SDK transport. */ send?: (
    request: ProviderRequest,
  ) => Promise<ProviderResponse>;
  /** Supply signing time; production uses the current clock. */ now?: () => Date;
  /** Supply 16 nonce bytes; production uses cryptographic randomness. */ nonce?: () => Uint8Array;
}
/** Read TiankeChat knowledge metadata without returning question content. */
export class TiankeChatClient {
  readonly baseUrl: string;
  readonly timeoutMs: number;
  readonly maxResponseBytes: number;
  readonly send: (request: ProviderRequest) => Promise<ProviderResponse>;
  readonly now: () => Date;
  readonly nonce: () => Uint8Array;
  /** Validate provider settings before contacting TiankeChat. */
  constructor(
    config: Config,
    readonly credentials: CredentialProvider<Credentials>,
    options: TiankeChatClientOptions = {},
  ) {
    if (!config || !credentials)
      throw new TypeError('TiankeChat configuration and credential source are required');
    const url = new URL(validateBaseURL(config.baseUrl || 'https://chat.open-code.cn'));
    if (url.pathname !== '/') throw new TypeError('TiankeChat base URL requires an origin');
    this.baseUrl = url.origin;
    this.timeoutMs = config.timeoutMs === 0 ? 10_000 : (config.timeoutMs ?? 10_000);
    this.maxResponseBytes =
      config.maxResponseBytes === 0 ? 2_097_152 : (config.maxResponseBytes ?? 2_097_152);
    if (
      !Number.isSafeInteger(this.timeoutMs) ||
      this.timeoutMs <= 0 ||
      !Number.isSafeInteger(this.maxResponseBytes) ||
      this.maxResponseBytes <= 0
    )
      throw new TypeError('TiankeChat request limits are invalid');
    this.send = options.send ?? sendProviderRequest;
    this.now = options.now ?? (() => new Date());
    this.nonce = options.nonce ?? (() => randomBytes(16));
  }
  /** Bind the knowledge metadata Query. */ listKnowledgeEntries(): ListKnowledgeEntriesOperation {
    return new ListKnowledgeEntriesOperation(this);
  }
}
/** Classify bounded provider responses and retryable outcomes. */
export class ListKnowledgeEntriesOperation
  implements Query<ListKnowledgeEntriesInput, ListKnowledgeEntriesOutput>
{
  /** Bind one validated client. */ constructor(private readonly client: TiankeChatClient) {}
  /** Return the generated Query definition. */ definition(): QueryDefinition {
    return ListKnowledgeEntriesDefinition;
  }
  /** Read one knowledge page without exposing entry content. */
  async invoke(
    call: Call,
    input: ListKnowledgeEntriesInput,
  ): Promise<QueryAttempt<ListKnowledgeEntriesOutput>> {
    let credentials: Credentials;
    try {
      credentials = await this.client.credentials.resolve(call, call.context.cancellationSignal);
    } catch {
      return branch('defect', 'AUTHENTICATION');
    }
    const appId = credentials.appId;
    const secret = credentials.appSecret instanceof SecretString ? credentials.appSecret.reveal() : '';
    if (
      typeof appId !== 'string' ||
      !/^(ap_|sb_)[!-~]*$/.test(appId) ||
      appId.length > 128 ||
      !secret.startsWith('tks_') ||
      secret.length > 512 ||
      !/^[!-~]+$/.test(secret)
    )
      return branch('defect', 'AUTHENTICATION');
    const page = input?.page === 0 ? 1 : (input?.page ?? 1);
    const limit = input?.limit === 0 ? 20 : (input?.limit ?? 20);
    if (
      !Number.isSafeInteger(page) ||
      page < 1 ||
      page > 1_000_000 ||
      !Number.isSafeInteger(limit) ||
      limit < 1 ||
      limit > 100
    )
      return branch('defect', 'VALIDATION');
    const path = `/api/openapi/knowledge?limit=${limit}&page=${page}`;
    let nonce: string;
    try {
      const bytes = this.client.nonce();
      if (bytes.length !== 16) throw new TypeError('nonce length');
      nonce = Buffer.from(bytes).toString('hex');
    } catch {
      return retry('AVAILABILITY');
    }
    const timestamp = String(Math.floor(this.client.now().getTime() / 1000));
    const signature = createHmac('sha256', secret)
      .update([timestamp, nonce, 'GET', path, ''].join('\n'))
      .digest('hex');
    const request: ProviderRequest = {
      url: `${this.client.baseUrl}${path}`,
      method: 'GET',
      headers: {
        Accept: 'application/json',
        'X-App-Id': appId,
        'X-Timestamp': timestamp,
        'X-Nonce': nonce,
        'X-Signature': signature,
      },
      timeoutMs: this.client.timeoutMs,
      maxResponseBytes: this.client.maxResponseBytes,
      addressPolicy: this.client.baseUrl.startsWith('http://') ? 'privateNetworkHTTP' : 'publicHTTPS',
      signal: call.context.cancellationSignal,
    };
    let response: ProviderResponse;
    try {
      response = await this.client.send(request);
    } catch (error) {
      if (
        (error instanceof BodyTooLargeError || error instanceof ProviderTransportError) &&
        error.status !== undefined
      ) {
        const transient = statusRetry(error.status, error.headers ?? {});
        if (transient) return transient;
        if (error instanceof BodyTooLargeError) return branch('invalidResponse', 'RESPONSE_TOO_LARGE');
      }
      return retry('AVAILABILITY');
    }
    const transient = statusRetry(response.status, response.headers);
    if (transient) return transient;
    if (response.body.length > this.client.maxResponseBytes)
      return branch('invalidResponse', 'RESPONSE_TOO_LARGE');
    if (response.status !== 200)
      return branch(
        'providerRejected',
        response.status === 401
          ? 'AUTHENTICATION'
          : response.status === 403
            ? 'AUTHORIZATION'
            : 'PROVIDER_REJECTION',
      );
    try {
      const wire = providerFields(parseJSONNumberTokens(Buffer.from(response.body).toString('utf8')));
      if (typeof wire.ok !== 'boolean') throw new TypeError('invalid knowledge envelope');
      const total = optionalInteger(wire.total);
      const responsePage = optionalInteger(wire.page);
      const responseLimit = optionalInteger(wire.limit);
      if (wire.items != null && !Array.isArray(wire.items))
        throw new TypeError('invalid knowledge entries');
      const entries: KnowledgeEntry[] = [];
      let validEntries = true;
      for (const value of wire.items ?? []) {
        const item = providerFields(value ?? {});
        const id = optionalInteger(item.id);
        const hits = optionalInteger(item.hit_count);
        const category = item.category ?? '';
        if (typeof category !== 'string' || (item.active != null && typeof item.active !== 'boolean'))
          throw new TypeError('invalid knowledge entry fields');
        if (
          id === undefined ||
          !atLeast(id, 1) ||
          hits === undefined ||
          !atLeast(hits, 0) ||
          typeof item.active !== 'boolean' ||
          Buffer.byteLength(category) > 256
        )
          validEntries = false;
        else entries.push({ id, category, active: item.active, hitCount: hits });
      }
      if (!wire.ok) return branch('providerRejected', 'PROVIDER_REJECTION');
      if (
        total === undefined ||
        !atLeast(total, 0) ||
        responsePage === undefined ||
        !atLeast(responsePage, 1) ||
        responseLimit === undefined ||
        !atLeast(responseLimit, 1) ||
        !Array.isArray(wire.items) ||
        wire.items.length > limit ||
        !validEntries
      )
        throw new TypeError('invalid knowledge page');
      return newQueryBranch('listed', { entries, total, page: responsePage, limit: responseLimit }, {});
    } catch {
      return branch('invalidResponse', 'PROTOCOL');
    }
  }
}
function statusRetry(
  status: number,
  headers: ProviderResponse['headers'],
): QueryAttempt<ListKnowledgeEntriesOutput> | undefined {
  if (status !== 429 && status !== 408 && status < 500) return undefined;
  const header = Object.entries(headers).find(([name]) => name.toLowerCase() === 'retry-after')?.[1];
  return retry(
    status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY',
    parseRetryAfter(Array.isArray(header) ? (header[0] ?? '') : (header ?? '')),
  );
}

function providerFields(value: unknown): Record<string, unknown> {
  if (
    typeof value !== 'object' ||
    value === null ||
    Array.isArray(value) ||
    (JSON as typeof JSON & { isRawJSON(v: unknown): boolean }).isRawJSON(value)
  )
    throw new TypeError('expected provider object');
  return Object.fromEntries(Object.entries(value).map(([field, item]) => [field.toLowerCase(), item]));
}

function optionalInteger(value: unknown): SignedInteger | undefined {
  return value == null ? undefined : decodeSignedInteger(value);
}
function atLeast(value: SignedInteger, minimum: number): boolean {
  return typeof value === 'number' ? value >= minimum : BigInt(value.rawJSON) >= BigInt(minimum);
}
function failure(kind: Failure['kind']): Failure {
  return {
    provider: 'tiankechat',
    operation: 'listKnowledgeEntries',
    kind,
    message: 'TiankeChat knowledge query failed',
  };
}
function branch(name: string, kind: Failure['kind']): QueryAttempt<ListKnowledgeEntriesOutput> {
  return newQueryBranch(name, empty, {}, failure(kind));
}
function retry(kind: Failure['kind'], delay = 0): QueryAttempt<ListKnowledgeEntriesOutput> {
  return newQueryRetry(failure(kind), delay);
}
