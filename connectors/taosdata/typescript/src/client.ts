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
import { ListDatabasesDefinition } from './generated/definitions.js';
import type { Config, Credentials, ListDatabasesInput, ListDatabasesOutput } from './generated/models.js';

const metadataSQL = 'select name, ntables, status from information_schema.ins_databases;';
/** Optional sender for local provider tests. */
export interface TaosdataClientOptions {
  /** Sender; omitted uses the SDK HTTP transport. */ send?: (
    request: ProviderRequest,
  ) => Promise<ProviderResponse>;
}

/** Read TDengine Cloud database metadata through one fixed query. */
export class TaosdataClient {
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly send: (request: ProviderRequest) => Promise<ProviderResponse>;
  /** Validate local limits without contacting the cloud instance. */
  constructor(
    config: Config,
    private readonly credentials: CredentialProvider<Credentials>,
    options: TaosdataClientOptions = {},
  ) {
    if (!config || !credentials)
      throw new TypeError('TDengine Cloud configuration and credentials are required');
    this.timeoutMs = config.timeoutMs || 10_000;
    this.maxResponseBytes = config.maxResponseBytes || 1_048_576;
    if (
      !Number.isSafeInteger(this.timeoutMs) ||
      this.timeoutMs <= 0 ||
      !Number.isSafeInteger(this.maxResponseBytes) ||
      this.maxResponseBytes <= 0 ||
      this.maxResponseBytes > 16 << 20
    )
      throw new TypeError('TDengine Cloud request limits are invalid');
    this.send = options.send ?? sendProviderRequest;
  }
  /** Bind the database-list Query. */ listDatabases(): ListDatabasesOperation {
    return new ListDatabasesOperation(this);
  }
  /** Send the fixed metadata query with current connection credentials. */
  async request(call: Call): Promise<{
    response?: ProviderResponse;
    error?: 'credential' | 'transport' | 'tooLarge';
    retryAfterMs: number;
    token: string;
    containsInstanceUrl?: (value: string) => boolean;
  }> {
    let cloudUrl = '',
      token = '';
    try {
      const credentials = await this.credentials.resolve(call, call.context.cancellationSignal);
      cloudUrl = credentials.cloudUrl instanceof SecretString ? credentials.cloudUrl.reveal() : '';
      token = credentials.cloudToken instanceof SecretString ? credentials.cloudToken.reveal() : '';
    } catch {
      return { error: 'credential', retryAfterMs: 0, token };
    }
    if (!validCloudUrl(cloudUrl) || !token || token.length > 1024 || /[^\x21-\x7e]/.test(token))
      return { error: 'credential', retryAfterMs: 0, token: '' };
    const request: ProviderRequest = {
      url: `${cloudUrl}/rest/sql?token=${encodeURIComponent(token).replace(/[!'()*]/g, (character) => '%' + character.charCodeAt(0).toString(16).toUpperCase())}`,
      method: 'POST',
      headers: { 'Content-Type': 'text/plain' },
      body: new TextEncoder().encode(metadataSQL),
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
          retryAfterMs: parseRetryAfter(header(error.headers ?? {}, 'retry-after')),
          token,
        };
      return { error: 'transport', retryAfterMs: 0, token };
    }
    return {
      response,
      error: response.body.length > this.maxResponseBytes ? 'tooLarge' : undefined,
      containsInstanceUrl: (value) => value.includes(cloudUrl),
      retryAfterMs: parseRetryAfter(header(response.headers, 'retry-after')),
      token,
    };
  }
}

/** List databases without accepting arbitrary SQL. */
export class ListDatabasesOperation implements Query<ListDatabasesInput, ListDatabasesOutput> {
  /** Bind the provider client. */ constructor(private readonly client: TaosdataClient) {}
  /** Return the generated Query contract. */ definition(): QueryDefinition {
    return ListDatabasesDefinition;
  }
  /** Classify one metadata response using the Go connector contract. */
  async invoke(call: Call): Promise<QueryAttempt<ListDatabasesOutput>> {
    const exchange = await this.client.request(call);
    if (exchange.error === 'credential') return branch('defect', 'AUTHENTICATION');
    if (exchange.error === 'transport' || !exchange.response) return retry('AVAILABILITY');
    const { status, body } = exchange.response;
    if (status === 408 || status === 429 || status >= 500)
      return retry('AVAILABILITY', exchange.retryAfterMs);
    if (exchange.error === 'tooLarge') return branch('invalidResponse', 'RESPONSE_TOO_LARGE');
    if (status !== 200)
      return branch(
        'providerRejected',
        status === 401 ? 'AUTHENTICATION' : status === 403 ? 'AUTHORIZATION' : 'PROVIDER_REJECTION',
      );
    let wire: unknown;
    try {
      wire = JSON.parse(
        new TextDecoder('utf-8', { ignoreBOM: true }).decode(body),
        readWireNumber,
      ) as unknown;
    } catch {
      return branch('invalidResponse', 'PROTOCOL');
    }
    if (!isObject(wire)) return branch('invalidResponse', 'PROTOCOL');
    const fields = Object.fromEntries(
      Object.entries(wire).map(([name, value]) => [name.toLowerCase(), value]),
    );
    const code = fields.code ?? 0n,
      count = fields.rows ?? 0n,
      columns = fields.column_meta ?? [],
      data = fields.data ?? [];
    if (
      !isInt64(code) ||
      !isInt64(count) ||
      typeof (fields.desc ?? '') !== 'string' ||
      !isMatrix(columns) ||
      !isMatrix(data)
    )
      return branch('invalidResponse', 'PROTOCOL');
    if (code !== 0n) return branch('providerRejected', 'PROVIDER_REJECTION');
    if (
      columns.length !== 3 ||
      !['name', 'ntables', 'status'].every((name, index) => columns[index]?.[0] === name) ||
      count !== BigInt(data.length)
    )
      return branch('invalidResponse', 'PROTOCOL');
    const databases: ListDatabasesOutput['databases'] = [];
    for (const row of data) {
      if (!row || row.length !== 3) return branch('invalidResponse', 'PROTOCOL');
      const [name, count, status] = row;
      const tables = count ?? 0n;
      if (
        typeof name !== 'string' ||
        typeof status !== 'string' ||
        !isInt64(tables) ||
        tables < 0n ||
        tables > BigInt(Number.MAX_SAFE_INTEGER)
      )
        return branch('invalidResponse', 'PROTOCOL');
      const safeName = Buffer.from(name).toString('utf8'),
        safeStatus = Buffer.from(status).toString('utf8');
      if (
        !safeName ||
        !safeStatus ||
        Buffer.byteLength(safeName) > 256 ||
        Buffer.byteLength(safeStatus) > 64 ||
        safeName.includes(exchange.token) ||
        safeStatus.includes(exchange.token) ||
        exchange.containsInstanceUrl?.(safeName) ||
        exchange.containsInstanceUrl?.(safeStatus)
      )
        return branch('invalidResponse', 'PROTOCOL');
      databases.push({ name: safeName, tableCount: Number(tables), status: safeStatus });
    }
    return newQueryBranch('listed', { databases });
  }
}

function readWireNumber(_key: string, value: unknown, context?: { source?: string }): unknown {
  if (typeof value !== 'number') return value;
  const source = context?.source;
  return source && /^-?[0-9]+$/.test(source) && source.length <= 20 ? BigInt(source) : value;
}
function isInt64(value: unknown): value is bigint {
  return typeof value === 'bigint' && value >= -(1n << 63n) && value < 1n << 63n;
}
function isMatrix(value: unknown): value is (unknown[] | null)[] {
  return Array.isArray(value) && value.every((row) => row === null || Array.isArray(row));
}
function validCloudUrl(value: string): boolean {
  if (!value.startsWith('https://')) return false;
  const host = value.slice(8);
  return (
    host.length <= 253 &&
    (host.endsWith('.cloud.tdengine.com') || host.endsWith('.cloud.taosdata.com')) &&
    host
      .split('.')
      .every(
        (label) =>
          label.length > 0 &&
          label.length <= 63 &&
          !label.startsWith('-') &&
          !label.endsWith('-') &&
          !/[^a-z0-9-]/.test(label),
      )
  );
}
function isObject(value: unknown): value is Record<string, unknown> {
  return typeof value === 'object' && value !== null && !Array.isArray(value);
}
function header(headers: ProviderResponse['headers'], name: string): string {
  const value = Object.entries(headers).find(([key]) => key.toLowerCase() === name)?.[1];
  return Array.isArray(value) ? (value[0] ?? '') : (value ?? '');
}
function failure(kind: Failure['kind']): Failure {
  return {
    provider: 'taosdata',
    operation: 'listDatabases',
    kind,
    message: 'TDengine Cloud database query failed',
  };
}
function branch(name: string, kind: Failure['kind']): QueryAttempt<ListDatabasesOutput> {
  return newQueryBranch(name, { databases: [] }, {}, failure(kind));
}
function retry(kind: Failure['kind'], delay = 0): QueryAttempt<ListDatabasesOutput> {
  return newQueryRetry(failure(kind), delay);
}
