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
  isHeaderSafeCredential,
  parseRetryAfter,
  sendProviderRequest,
  validateBaseURL,
  type ProviderRequest,
  type ProviderResponse,
} from '@superdurable/connectors-sdk/providerhttp';
import {
  ListColumnsDefinition,
  ListDatabasesDefinition,
  ListTablesDefinition,
} from './generated/definitions.js';
import type {
  Config,
  Credentials,
  DatabasesPage,
  TablesPage,
  ColumnsPage,
  ListDatabasesInput,
  ListTablesInput,
  ListColumnsInput,
  Column,
} from './generated/models.js';

const listTablesSQL =
  'SELECT name FROM system.tables WHERE database = {database:String} ORDER BY name LIMIT 101 FORMAT JSON';
const listDatabasesSQL = 'SELECT name FROM system.databases ORDER BY name LIMIT 101 FORMAT JSON';
const listColumnsSQL =
  'SELECT name, type FROM system.columns WHERE database = {database:String} AND table = {table:String} ORDER BY position LIMIT 101 FORMAT JSON';
const emptyTables = (): TablesPage => ({ database: '', names: [], hasMore: false });

/** Injectable provider sender for tests and local applications. */
export interface ClickHouseClientOptions {
  /** Provider sender; omitted uses the SDK transport. */ send?: (
    request: ProviderRequest,
  ) => Promise<ProviderResponse>;
}

interface Exchange {
  status: number;
  body: Uint8Array;
  retryAfterMs: number;
  error?: 'credential' | 'request' | 'tooLarge';
}

/** Authenticated ClickHouse HTTP client for database, table, and column metadata. */
export class ClickHouseClient {
  private readonly baseURL: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly send: (request: ProviderRequest) => Promise<ProviderResponse>;

  /** Validate provider configuration without contacting ClickHouse. */
  constructor(
    config: Config,
    private readonly credentials: CredentialProvider<Credentials>,
    options: ClickHouseClientOptions = {},
  ) {
    if (!config || !credentials) throw new TypeError('ClickHouse configuration and credentials are required');
    this.baseURL = validateBaseURL(config.baseUrl).replace(/\/$/, '');
    this.timeoutMs = config.timeoutMs ?? 15_000;
    this.maxResponseBytes = config.maxResponseBytes ?? 1_048_576;
    if (
      !Number.isSafeInteger(this.timeoutMs) ||
      this.timeoutMs <= 0 ||
      !Number.isSafeInteger(this.maxResponseBytes) ||
      this.maxResponseBytes <= 0
    )
      throw new TypeError('ClickHouse request limits must be positive integers');
    this.send = options.send ?? sendProviderRequest;
  }

  /** Bind the listTables Query. */ listTables(): ListTablesOperation {
    return new ListTablesOperation(this);
  }

  /** Bind the database catalog Query. */
  listDatabases(): ListDatabasesOperation {
    return new ListDatabasesOperation(this);
  }

  /** Bind the ordered column metadata Query. */
  listColumns(): ListColumnsOperation {
    return new ListColumnsOperation(this);
  }

  /** Resolve credentials and send one bounded database query. */
  getDatabases(call: Call): Promise<Exchange> {
    return this.readMetadata(call, listDatabasesSQL, {});
  }

  /** Resolve credentials and send one bounded column query. */
  getColumns(call: Call, database: string, table: string): Promise<Exchange> {
    return this.readMetadata(call, listColumnsSQL, { param_database: database, param_table: table });
  }

  /** Resolve credentials and send one bounded table query. */
  async get(call: Call, database: string): Promise<Exchange> {
    return this.readMetadata(call, listTablesSQL, { param_database: database });
  }

  private async readMetadata(call: Call, sql: string, parameters: Record<string, string>): Promise<Exchange> {
    let username: string;
    let password: string;
    try {
      const credentials = await this.credentials.resolve(call, call.context.cancellationSignal);
      username = credentials.username;
      password = credentials.password instanceof SecretString ? credentials.password.reveal() : '';
    } catch {
      return emptyExchange('credential');
    }
    if (!isHeaderSafeCredential(username) || !isHeaderSafeCredential(password))
      return emptyExchange('credential');
    const url = new URL(`${this.baseURL}/`);
    url.searchParams.set('query', sql);
    for (const [name, value] of Object.entries(parameters)) url.searchParams.set(name, value);
    const request: ProviderRequest = {
      url: url.toString(),
      method: 'GET',
      headers: { Accept: 'application/json', 'X-ClickHouse-User': username, 'X-ClickHouse-Key': password },
      maxResponseBytes: this.maxResponseBytes,
      timeoutMs: this.timeoutMs,
      addressPolicy: this.baseURL.startsWith('https://') ? 'publicHTTPS' : 'privateNetworkHTTP',
      signal: call.context.cancellationSignal,
    };
    let response: ProviderResponse;
    let isTooLarge = false;
    try {
      response = await this.send(request);
    } catch (error) {
      if (error instanceof BodyTooLargeError && error.status !== undefined) {
        response = { status: error.status, headers: error.headers ?? {}, body: new Uint8Array() };
        isTooLarge = true;
      } else return emptyExchange('request');
    }
    const retryAfterMs = parseRetryAfter(header(response.headers, 'retry-after'));
    if (isTooLarge || response.body.length > this.maxResponseBytes)
      return { status: response.status, body: new Uint8Array(), retryAfterMs, error: 'tooLarge' };
    return { status: response.status, body: response.body, retryAfterMs };
  }
}

/** Read up to 100 databases from ClickHouse system metadata. */
export class ListDatabasesOperation implements Query<ListDatabasesInput, DatabasesPage> {
  /** Bind the metadata client. */
  constructor(private readonly client: ClickHouseClient) {}
  /** Return the manifest-generated definition. */
  definition(): QueryDefinition {
    return ListDatabasesDefinition;
  }
  /** Read and validate one metadata page. */
  async invoke(call: Call, _input: ListDatabasesInput): Promise<QueryAttempt<DatabasesPage>> {
    void _input;
    const empty: DatabasesPage = { names: [], hasMore: false };
    const exchange = await this.client.getDatabases(call);
    return metadataAttempt(exchange, 'listDatabases', empty, (rows) => {
      return { names: rows.slice(0, 100).map((row) => row.name), hasMore: rows.length > 100 };
    });
  }
}

/** Read up to 100 tables from ClickHouse system metadata. */
export class ListTablesOperation implements Query<ListTablesInput, TablesPage> {
  /** Bind the metadata client. */
  constructor(private readonly client: ClickHouseClient) {}
  /** Return the manifest-generated definition. */
  definition(): QueryDefinition {
    return ListTablesDefinition;
  }
  /** Read and validate one metadata page. */
  async invoke(call: Call, input: ListTablesInput): Promise<QueryAttempt<TablesPage>> {
    const empty: TablesPage = emptyTables();
    if (!isValidDatabase(input?.database))
      return newQueryBranch(
        'defect',
        empty,
        {},
        failure('listTables', 'VALIDATION', 'Invalid ClickHouse metadata identifier'),
      );
    const exchange = await this.client.get(call, input.database);
    return metadataAttempt(exchange, 'listTables', empty, (rows) => {
      return {
        database: input.database,
        names: rows.slice(0, 100).map((row) => row.name),
        hasMore: rows.length > 100,
      };
    });
  }
}

/** Read up to 100 columns from ClickHouse system metadata. */
export class ListColumnsOperation implements Query<ListColumnsInput, ColumnsPage> {
  /** Bind the metadata client. */
  constructor(private readonly client: ClickHouseClient) {}
  /** Return the manifest-generated definition. */
  definition(): QueryDefinition {
    return ListColumnsDefinition;
  }
  /** Read and validate one metadata page. */
  async invoke(call: Call, input: ListColumnsInput): Promise<QueryAttempt<ColumnsPage>> {
    const empty: ColumnsPage = { database: '', table: '', columns: [], hasMore: false };
    if (!isValidDatabase(input?.database) || !isValidDatabase(input?.table))
      return newQueryBranch(
        'defect',
        empty,
        {},
        failure('listColumns', 'VALIDATION', 'Invalid ClickHouse metadata identifier'),
      );
    const exchange = await this.client.getColumns(call, input.database, input.table);
    return metadataAttempt(exchange, 'listColumns', empty, (rows) => {
      const columns: Column[] = [];
      for (const row of rows) {
        if (typeof row.type !== 'string' || !row.type) return undefined;
        if (columns.length < 100) columns.push({ name: row.name, type: row.type });
      }
      return { database: input.database, table: input.table, columns, hasMore: rows.length > 100 };
    });
  }
}

function isValidDatabase(value: unknown): value is string {
  return (
    typeof value === 'string' &&
    value.length > 0 &&
    value.trim() === value &&
    new TextEncoder().encode(value).length <= 128 &&
    [...value].every(
      (character) => character.codePointAt(0)! >= 0x20 && character.codePointAt(0)! !== 0x7f,
    ) &&
    !/(?:[\uD800-\uDBFF](?![\uDC00-\uDFFF])|(?<![\uD800-\uDBFF])[\uDC00-\uDFFF])/.test(value)
  );
}
function emptyExchange(error: NonNullable<Exchange['error']>): Exchange {
  return { status: 0, body: new Uint8Array(), retryAfterMs: 0, error };
}
function failure(operation: string, kind: Failure['kind'], message: string): Failure {
  return { provider: 'clickhouse', operation, kind, message };
}
type MetadataRow = Record<string, unknown> & { name: string };
function metadataAttempt<Page>(
  exchange: Exchange,
  operation: string,
  empty: Page,
  project: (rows: MetadataRow[]) => Page | undefined,
): QueryAttempt<Page> {
  const terminal = (branch: string, kind: Failure['kind'], message: string) =>
    newQueryBranch(branch, empty, {}, failure(operation, kind, message));
  const retry = (kind: Failure['kind'], message: string, delay = 0) =>
    newQueryRetry<Page>(failure(operation, kind, message), delay);
  if (exchange.error === 'credential')
    return terminal('defect', 'AUTHENTICATION', 'ClickHouse credentials are unavailable or invalid');
  if (exchange.error === 'request') return retry('TRANSPORT', 'ClickHouse request failed');
  if (exchange.status === 429)
    return retry('RATE_LIMIT', 'ClickHouse rate limited the request', exchange.retryAfterMs);
  if (exchange.status === 408 || exchange.status >= 500)
    return retry('AVAILABILITY', 'ClickHouse is temporarily unavailable', exchange.retryAfterMs);
  if (exchange.status !== 200)
    return terminal('providerRejected', 'PROVIDER_REJECTION', `ClickHouse rejected HTTP ${exchange.status}`);
  if (exchange.error === 'tooLarge')
    return terminal(
      'invalidResponse',
      'RESPONSE_TOO_LARGE',
      'ClickHouse response exceeded the configured limit',
    );
  const rows = decodeRows(exchange.body);
  const page = rows && project(rows);
  if (!page) return terminal('invalidResponse', 'PROTOCOL', 'ClickHouse returned invalid metadata JSON');
  return newQueryBranch('listed', page);
}
function header(headers: ProviderResponse['headers'], name: string): string {
  const entry = Object.entries(headers).find(([key]) => key.toLowerCase() === name.toLowerCase())?.[1];
  return Array.isArray(entry) ? (entry[0] ?? '') : (entry ?? '');
}
function isObject(value: unknown): value is Record<string, unknown> {
  return typeof value === 'object' && value !== null && !Array.isArray(value);
}
function metadataFields(key: string, value: unknown, context?: { source?: string }): unknown {
  if (
    key.toLowerCase() === 'rows' &&
    typeof value === 'number' &&
    context?.source &&
    !/^-?\d+$/.test(context.source)
  )
    return NaN;
  if (!isObject(value)) return value;
  return Object.fromEntries(Object.entries(value).map(([name, field]) => [name.toLowerCase(), field]));
}
function decodeRows(body: Uint8Array): MetadataRow[] | undefined {
  let raw: unknown;
  try {
    raw = JSON.parse(new TextDecoder().decode(body), metadataFields) as unknown;
  } catch {
    return undefined;
  }
  if (
    !isObject(raw) ||
    !Array.isArray(raw.data) ||
    raw.data.length > 101 ||
    (raw.rows ?? 0) !== raw.data.length
  )
    return undefined;
  const data: unknown[] = raw.data;
  if (
    !data.every(
      (row): row is MetadataRow => isObject(row) && typeof row.name === 'string' && row.name.length > 0,
    )
  )
    return undefined;
  return data;
}
