// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { BodyTooLargeError, ProviderStalledError, ProviderTransportError, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { ManifestCredentialRefreshDriver } from '@superdurable/connectors-sdk/oauthtoken';
import { ReauthorizationRequiredError, resolveCredential, resolveCredentialAfterRejection, type Call, type Failure, type ReceiptDraft, type TriggerLogger } from '@superdurable/connectors-sdk';
import { MaxChangesPerPage } from '@superdurable/connectors-sdk/pollingtrigger';
import { ConnectionNotSelectedError, CredentialBrokerRejectedError, ObjectNotFoundError } from '@superdurable/connectors-sdk/projectconfig';
import { Authorization, CredentialFields } from './generated/refresh.js';
import { isCredentialMaterialError, type Config, type CredentialSource, type Credentials } from './generated/models.js';
import { GetValuesOperation, FindRowOperation, UpsertRowOperation } from './operations.js';
import { AppendRowOperation, ClearValuesOperation, CreateSheetOperation, CreateSpreadsheetOperation, DeleteSheetOperation, DeleteSpreadsheetOperation, GetSpreadsheetOperation, UpdateRowOperation } from './document_operations.js';

const defaultEndpoint = 'https://sheets.googleapis.com/v4';
const defaultResponseBytes = 4_194_304;
const defaultRows = 10_000;
const defaultPollIntervalMs = 30_000;
const defaultPollPageSize = 100;

/** The largest pollPageSize, which keeps one rowAdded poll page within the poll kit's bound. */
export const MaxRowAddedPollPageSize = MaxChangesPerPage;

/** Caller-owned transport and clock for deterministic provider tests. */
export interface SpreadsheetClientOptions {
  /** HTTP sender; omit for the SDK's bounded transport. */
  send?: (request: ProviderRequest) => Promise<ProviderResponse>;
  /** Clock for receipts. */
  now?: () => Date;
  /** Token endpoint transport for OAuth agreement tests. */
  refreshFetch?: typeof fetch;
  /**
   * Receives the rowAdded runners' records: seeded and committed cursors, failed polls, realigned row
   * positions, and delivery outcomes, with row numbers but never cell values, tab titles, or credentials.
   * Omitted uses defaultTriggerLogger. It also applies to the durable inboxes of newProjectRowAddedTriggerRunner.
   */
  triggerLogger?: TriggerLogger;
}

/** One response or transport classification, preserving status on oversized replies. */
export interface SpreadsheetExchange {
  /** Provider HTTP status; zero when no response arrived. */ status: number;
  /** Provider response headers. */ headers: ProviderResponse['headers'];
  /** Bounded body. */ body: Uint8Array;
  /** Exact safe request identity, when given. */ requestId: string;
  /** Response exceeded the configured bound. */ isTooLarge: boolean;
  /** Request was provably not sent. */ isProvablyNotSent: boolean;
  /** Transport or local error. */ error?: unknown;
}

/** Validated Google Sheets client with host-owned refreshing credentials. */
export class SpreadsheetClient {
  private readonly endpoint: string;
  private readonly driveBaseUrl: string;
  private readonly maxResponseBytes: number;
  readonly maxRows: number;
  /** Delay between rowAdded polls of each binding, in milliseconds; at least 1000. */ readonly pollIntervalMs: number;
  /** Rows after the last processed row that one rowAdded poll reads, from 1 to MaxRowAddedPollPageSize. */ readonly pollPageSize: number;
  /** The rowAdded Trigger logger from the client options, when given. */ readonly triggerLogger: TriggerLogger | undefined;
  private readonly credentials: CredentialSource;
  private readonly send: (request: ProviderRequest) => Promise<ProviderResponse>;
  /** Clock for receipts and rowAdded event times. */ readonly now: () => Date;
  private readonly refreshDriver: ManifestCredentialRefreshDriver<Credentials>;

  /** Bind one named connection without contacting Google. */
  constructor(config: Config, credentials: CredentialSource, options: SpreadsheetClientOptions = {}) {
    if (!credentials) throw new TypeError('Google Sheets credential provider is required');
    const endpoint = config.endpoint || defaultEndpoint;
    let parsed: URL;
    try { parsed = new URL(endpoint); } catch { throw new TypeError('Google Sheets endpoint must be absolute'); }
    const rawAuthority = /^https?:\/\/([^/?#]*)/.exec(endpoint)?.[1] ?? '';
    const rawHostname = rawAuthority.replace(/^.*@/, '').replace(/:[0-9]+$/, '');
    if (!parsed.hostname || (parsed.protocol !== 'https:' && !['localhost', '127.0.0.1'].includes(rawHostname))) throw new TypeError('Google Sheets endpoint must use HTTPS');
    this.endpoint = endpoint.replace(/\/+$/, '');
    this.driveBaseUrl = validateBaseURL(config.driveBaseUrl || 'https://www.googleapis.com').replace(/\/+$/, '');
    this.maxResponseBytes = config.maxResponseBytes || defaultResponseBytes;
    this.maxRows = config.maxRows || defaultRows;
    if (!Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes < 1 || !Number.isSafeInteger(this.maxRows) || this.maxRows < 2) throw new TypeError('Google Sheets response and row limits must be positive');
    this.pollIntervalMs = config.pollIntervalMs || defaultPollIntervalMs;
    this.pollPageSize = config.pollPageSize || defaultPollPageSize;
    if (!Number.isFinite(this.pollIntervalMs) || this.pollIntervalMs < 1000) throw new TypeError('Google Sheets pollInterval must be at least one second');
    if (!Number.isSafeInteger(this.pollPageSize) || this.pollPageSize < 1 || this.pollPageSize > MaxRowAddedPollPageSize) throw new TypeError(`Google Sheets pollPageSize must be from 1 to ${MaxRowAddedPollPageSize}`);
    this.triggerLogger = options.triggerLogger;
    this.credentials = credentials;
    this.send = options.send ?? sendProviderRequest;
    this.now = options.now ?? (() => new Date());
    this.refreshDriver = new ManifestCredentialRefreshDriver<Credentials>({ providerName: 'Google', auth: Authorization, credentialFields: CredentialFields, ...(options.refreshFetch ? { fetch: options.refreshFetch } : {}) });
  }

  /** Bind the bounded range query. */ getValues(): GetValuesOperation { return new GetValuesOperation(this); }
  /** Bind the stable row query. */ findRow(): FindRowOperation { return new FindRowOperation(this); }
  /** Bind the idempotent row upsert. */ upsertRow(): UpsertRowOperation { return new UpsertRowOperation(this); }

  /** Read the title and tab identities of a spreadsheet. */
  getSpreadsheet(): GetSpreadsheetOperation { return new GetSpreadsheetOperation(this); }
  /** Create a spreadsheet with the supplied title. */
  createSpreadsheet(): CreateSpreadsheetOperation { return new CreateSpreadsheetOperation(this); }
  /** Delete an app-accessible spreadsheet. */
  deleteSpreadsheet(): DeleteSpreadsheetOperation { return new DeleteSpreadsheetOperation(this); }
  /** Create a tab with a stable numeric identity. */
  createSheet(): CreateSheetOperation { return new CreateSheetOperation(this); }
  /** Delete a tab by its stable numeric identity. */
  deleteSheet(): DeleteSheetOperation { return new DeleteSheetOperation(this); }
  /** Clear the cell values in one spreadsheet range. */
  clearValues(): ClearValuesOperation { return new ClearValuesOperation(this); }
  /** Append a row of raw cell values. */
  appendRow(): AppendRowOperation { return new AppendRowOperation(this); }
  /** Replace cell values at a known row position. */
  updateRow(): UpdateRowOperation { return new UpdateRowOperation(this); }

  /** Resolve a credential through generated OAuth refresh semantics. */
  async resolve(call: Call): Promise<{ credential?: Credentials; failure?: Failure; reauthorization: boolean }> {
    try {
      const credential = await resolveCredential(this.credentials, call, this.refreshDriver, call.context.cancellationSignal);
      if (!credential.accessToken.reveal()) throw new ReauthorizationRequiredError();
      return { credential, reauthorization: false };
    } catch (error) {
      const reauthorization = isTerminalCredentialError(error);
      return { failure: this.failure(call.operation.operationId, reauthorization ? 'AUTHENTICATION' : 'AVAILABILITY', reauthorization ? 'connection credentials are unavailable; reconnect the connection' : 'credential resolution is temporarily unavailable'), reauthorization };
    }
  }

  /** Refresh once after a rejected access token, retaining the generated provider's persistence contract. */
  async refreshAfterRejection(call: Call, rejected: Credentials, allowUnchanged = false): Promise<{ credential?: Credentials; reauthorization: boolean }> {
    if (!('resolveAfterRejection' in this.credentials)) return { reauthorization: true };
    try {
      const credential = await resolveCredentialAfterRejection(this.credentials, call, this.refreshDriver, call.context.cancellationSignal);
      if (!credential.accessToken.reveal() || (!allowUnchanged && credential.accessToken.reveal() === rejected.accessToken.reveal())) return { reauthorization: true };
      return { credential, reauthorization: false };
    } catch (error) { return { reauthorization: isTerminalCredentialError(error) }; }
  }

  /** Make one request, refreshing once on 401 for reads. */
  async request(call: Call, credential: Credentials, method: string, spreadsheetId: string, suffix: string, query: Readonly<Record<string, string | readonly string[]>>, body?: unknown, write = false, signal?: AbortSignal, timeoutMs = 25_000): Promise<{ exchange: SpreadsheetExchange; credential: Credentials }> {
    const target = `${this.endpoint}/spreadsheets/${goPathEscape(spreadsheetId)}${suffix}`;
    return this.requestURL(call, credential, method, target, query, body, write, signal, timeoutMs);
  }

  /** Issue a single fenced create request against the configured Sheets endpoint. */
  async createSpreadsheetRequest(call: Call, credential: Credentials, title: string, signal: AbortSignal) {
    return this.requestURL(call, credential, 'POST', `${this.endpoint}/spreadsheets`, {}, { properties: { title } }, true, signal);
  }

  /** Delete one file through the configured Google Drive endpoint. */
  async deleteSpreadsheetRequest(call: Call, credential: Credentials, spreadsheetId: string) {
    return this.requestURL(call, credential, 'DELETE', `${this.driveBaseUrl}/drive/v3/files/${goPathEscape(spreadsheetId)}`, {});
  }

  private async requestURL(
    call: Call, credential: Credentials, method: string, target: string,
    query: Readonly<Record<string, string | readonly string[]>>, body?: unknown,
    write = false, signal?: AbortSignal, timeoutMs = 25_000,
  ): Promise<{ exchange: SpreadsheetExchange; credential: Credentials }> {
    const encodedQuery = goQueryEncode(query);
    const url = encodedQuery ? `${target}?${encodedQuery}` : target;
    const payload = body === undefined ? undefined : Buffer.from(JSON.stringify(body));
    for (let attempt = 0; attempt < (write ? 1 : 2); attempt++) {
      const headers: Record<string, string> = { Authorization: `Bearer ${credential.accessToken.reveal()}` };
      if (payload) headers['Content-Type'] = 'application/json';
      if (write) headers['X-Idempotency-Key'] = call.idempotencyKey ?? '';
      const request: ProviderRequest = {
        url, method, headers, ...(payload ? { body: payload } : {}),
        maxResponseBytes: this.maxResponseBytes,
        addressPolicy: 'unrestricted', timeoutMs,
        signal: signal ?? call.context.cancellationSignal,
      };
      let exchange: SpreadsheetExchange;
      let observedStatus = 0;
      let observedHeaders: ProviderResponse['headers'] = {};
      request.onResponseChunk = (_chunk, status, headers) => { observedStatus = status; observedHeaders = headers; };
      try {
        const response = await this.send(request);
        exchange = { status: response.status, headers: response.headers, body: response.body, requestId: header(response.headers, 'x-goog-request-id') || header(response.headers, 'x-request-id'), isTooLarge: false, isProvablyNotSent: false };
      } catch (error) {
        if (error instanceof BodyTooLargeError) {
          const headers = error.headers ?? {};
          exchange = { status: error.status ?? 0, headers, body: new Uint8Array(), requestId: header(headers, 'x-goog-request-id') || header(headers, 'x-request-id'), isTooLarge: true, isProvablyNotSent: false, error };
        } else {
          // A failure after the response headers keeps their status, so a 2xx write is known accepted.
          if (!observedStatus && (error instanceof ProviderTransportError || error instanceof ProviderStalledError) && error.status) {
            observedStatus = error.status;
            observedHeaders = error.headers ?? {};
          }
          exchange = { status: observedStatus, headers: observedHeaders, body: new Uint8Array(), requestId: header(observedHeaders, 'x-goog-request-id') || header(observedHeaders, 'x-request-id'), isTooLarge: false, isProvablyNotSent: error instanceof ProviderTransportError && error.isProvablyNotSent, error };
        }
      }
      if (write || exchange.status !== 401 || attempt !== 0 || !('resolveAfterRejection' in this.credentials)) return { exchange, credential };
      const replacement = await this.refreshAfterRejection(call, credential, true);
      if (!replacement.credential) return { exchange, credential };
      credential = replacement.credential;
    }
    throw new TypeError('Google Sheets authenticated request retry was exhausted');
  }

  /** Decode a bounded Sheets values response and retain Go's scalar formatting. */
  decodeValues(exchange: SpreadsheetExchange, operation: string): { value?: { range: string; majorDimension: string; values: string[][] }; failure?: Failure } {
    let data: unknown;
    try { data = JSON.parse(Buffer.from(exchange.body).toString('utf8')); } catch { return { failure: this.failure(operation, 'PROTOCOL', 'provider response is invalid') }; }
    if (!data || typeof data !== 'object' || Array.isArray(data)) return { failure: this.failure(operation, 'PROTOCOL', 'provider response is invalid') };
    const fields = data as Record<string, unknown>;
    if (fields.range != null && typeof fields.range !== 'string' || fields.majorDimension != null && typeof fields.majorDimension !== 'string' || fields.values != null && (!Array.isArray(fields.values) || fields.values.some(row => row !== null && !Array.isArray(row)))) return { failure: this.failure(operation, 'PROTOCOL', 'provider response is invalid') };
    const rows = (fields.values ?? []) as Array<Array<unknown> | null>;
    if (rows.length > this.maxRows) return { failure: this.failure(operation, 'RESPONSE_TOO_LARGE', 'provider response exceeds configured row limit') };
    return { value: { range: fields.range as string ?? '', majorDimension: fields.majorDimension as string ?? '', values: rows.map(row => (row ?? []).map(goFormatValue)) } };
  }

  /** Return provider-safe request correlation. */
  receipt(call: Call, exchange?: SpreadsheetExchange, objectId = ''): ReceiptDraft {
    return { callId: call.id, provider: 'google-sheets', ...(call.idempotencyKey ? { idempotencyKey: call.idempotencyKey } : {}), ...(objectId ? { providerObjectId: objectId } : {}), ...(exchange?.requestId ? { providerRequestId: exchange.requestId } : {}), observedAt: this.now().toISOString() };
  }

  /** Construct a provider-safe Go-compatible failure. */
  failure(operation: string, kind: Failure['kind'], message: string): Failure { return { provider: 'google-sheets', operation, kind, message }; }
}

/** Escape a path component with Go url.PathEscape's safe set. */
export function goPathEscape(value: string): string { return Array.from(Buffer.from(value)).map(byte => /[A-Za-z0-9._~$&+=:@-]/.test(String.fromCharCode(byte)) ? String.fromCharCode(byte) : `%${byte.toString(16).toUpperCase().padStart(2, '0')}`).join(''); }

/** Report a resolve failure that only reconnection repairs; any other one is transient. */
function isTerminalCredentialError(error: unknown): boolean {
  return error instanceof ReauthorizationRequiredError || error instanceof ObjectNotFoundError ||
    error instanceof ConnectionNotSelectedError || error instanceof CredentialBrokerRejectedError || isCredentialMaterialError(error);
}

function header(headers: ProviderResponse['headers'], name: string): string { const value = headers[name]; return Array.isArray(value) ? value[0] ?? '' : value ?? ''; }
/** Format one decoded cell value as Go fmt.Sprint formats it. */
export function goFormatValue(value: unknown): string {
  if (value === null) return '<nil>';
  if (typeof value === 'string') return value;
  if (typeof value === 'number') return formatGoFloat(value);
  if (typeof value === 'boolean') return String(value);
  if (Array.isArray(value)) return `[${value.map(goFormatValue).join(' ')}]`;
  if (typeof value === 'object') return `map[${Object.entries(value).sort(([a], [b]) => a.localeCompare(b)).map(([key, field]) => `${key}:${goFormatValue(field)}`).join(' ')}]`;
  return '<nil>';
}

function formatGoFloat(value: number): string {
  if (Object.is(value, -0)) return '-0';
  const magnitude = Math.abs(value);
  if (magnitude !== 0 && (magnitude < 1e-4 || magnitude >= 1e6))
    return value.toExponential().replace(/e([+-])(\d)$/, (_match, sign: string, exponent: string) => `e${sign}0${exponent}`);
  return String(value);
}

/** Encode query keys in Go byte order and values in insertion order. */
export function goQueryEncode(values: Readonly<Record<string, string | readonly string[]>>): string { return Object.keys(values).sort((left, right) => Buffer.compare(Buffer.from(left), Buffer.from(right))).flatMap(key => { const entry = values[key]!; return (typeof entry === 'string' ? [entry] : entry).map(value => `${goQueryEscape(key)}=${goQueryEscape(value)}`); }).join('&'); }
function goQueryEscape(value: string): string { return encodeURIComponent(value).replace(/[!'()*]/g, character => `%${character.charCodeAt(0).toString(16).toUpperCase()}`).replace(/%20/g, '+'); }
