// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { BodyTooLargeError, ProviderTransportError, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { SecretString, type Call, type CredentialProvider, type Failure, newQueryBranch, newQueryRetry, type QueryAttempt } from '@superdurable/connectors-sdk';
import type { Config, Credentials, GetSheetInput, ListSheetsInput, Sheet, SheetPage } from './generated/models.js';
import { GetSheetDefinition, ListSheetsDefinition } from './generated/definitions.js';

import { GetRowOperation, ListColumnsOperation, GetColumnOperation, GetFolderOperation, ListWorkspacesOperation, GetWorkspaceOperation } from './queries.js';

import { AddRowOperation, UpdateRowOperation, DeleteRowOperation, CreateSheetInWorkspaceOperation, CreateSheetInFolderOperation, UpdateSheetOperation, DeleteSheetOperation, AddColumnOperation, UpdateColumnOperation, DeleteColumnOperation, CreateFolderInWorkspaceOperation, CreateFolderInFolderOperation, UpdateFolderOperation, DeleteFolderOperation, CreateWorkspaceOperation, UpdateWorkspaceOperation, DeleteWorkspaceOperation } from './mutations.js';

type Sender = (request: ProviderRequest) => Promise<ProviderResponse>;
/** Bounded provider response metadata. @internal */
export type Exchange = { status: number; headers: ProviderResponse['headers']; body: Uint8Array; tooLarge: boolean; interrupted?: boolean };
const emptyPage: SheetPage = { sheets: [], pageNumber: 0, totalCount: 0 };
const emptySheet: Sheet = { id: 0, name: '', columns: [], rows: [] };

/** Dependencies for a controlled provider transport. */
export interface ClientOptions { /** Provider sender; defaults to the SDK transport. */ send?: Sender }

/** Smartsheet API client with call-time credential resolution. */
export class Client {
  private readonly baseUrl: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly send: Sender;

  /** Validate configuration without contacting Smartsheet. */
  constructor(config: Config, private readonly credentials: CredentialProvider<Credentials>, options: ClientOptions = {}) {
    if (!credentials) throw new TypeError('Smartsheet credential source is required');
    this.baseUrl = validateBaseURL(config.baseUrl || 'https://api.smartsheet.com/2.0');
    this.timeoutMs = config.timeoutMs || 30_000;
    this.maxResponseBytes = config.maxResponseBytes || 4_194_304;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0) throw new TypeError('Smartsheet timeout must be positive milliseconds');
    if (!Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0) throw new TypeError('Smartsheet maxResponseBytes must be positive');
    this.send = options.send ?? sendProviderRequest;
  }

  /** Bind the listSheets Query. */ listSheets(): ListSheetsOperation { return new ListSheetsOperation(this); }
  /** Bind the getSheet Query. */ getSheet(): GetSheetOperation { return new GetSheetOperation(this); }

  /** Bind the getRow Query. */ getRow(): GetRowOperation { return new GetRowOperation(this); }
  /** Bind the listColumns Query. */ listColumns(): ListColumnsOperation { return new ListColumnsOperation(this); }
  /** Bind the getColumn Query. */ getColumn(): GetColumnOperation { return new GetColumnOperation(this); }
  /** Bind the getFolder Query. */ getFolder(): GetFolderOperation { return new GetFolderOperation(this); }
  /** Bind the listWorkspaces Query. */ listWorkspaces(): ListWorkspacesOperation { return new ListWorkspacesOperation(this); }
  /** Bind the getWorkspace Query. */ getWorkspace(): GetWorkspaceOperation { return new GetWorkspaceOperation(this); }

  /** Bind the addRow Mutation. */ addRow(): AddRowOperation { return new AddRowOperation(this); }
  /** Bind the updateRow Mutation. */ updateRow(): UpdateRowOperation { return new UpdateRowOperation(this); }
  /** Bind the deleteRow Mutation. */ deleteRow(): DeleteRowOperation { return new DeleteRowOperation(this); }
  /** Bind the createSheetInWorkspace Mutation. */ createSheetInWorkspace(): CreateSheetInWorkspaceOperation { return new CreateSheetInWorkspaceOperation(this); }
  /** Bind the createSheetInFolder Mutation. */ createSheetInFolder(): CreateSheetInFolderOperation { return new CreateSheetInFolderOperation(this); }
  /** Bind the updateSheet Mutation. */ updateSheet(): UpdateSheetOperation { return new UpdateSheetOperation(this); }
  /** Bind the deleteSheet Mutation. */ deleteSheet(): DeleteSheetOperation { return new DeleteSheetOperation(this); }
  /** Bind the addColumn Mutation. */ addColumn(): AddColumnOperation { return new AddColumnOperation(this); }
  /** Bind the updateColumn Mutation. */ updateColumn(): UpdateColumnOperation { return new UpdateColumnOperation(this); }
  /** Bind the deleteColumn Mutation. */ deleteColumn(): DeleteColumnOperation { return new DeleteColumnOperation(this); }
  /** Bind the createFolderInWorkspace Mutation. */ createFolderInWorkspace(): CreateFolderInWorkspaceOperation { return new CreateFolderInWorkspaceOperation(this); }
  /** Bind the createFolderInFolder Mutation. */ createFolderInFolder(): CreateFolderInFolderOperation { return new CreateFolderInFolderOperation(this); }
  /** Bind the updateFolder Mutation. */ updateFolder(): UpdateFolderOperation { return new UpdateFolderOperation(this); }
  /** Bind the deleteFolder Mutation. */ deleteFolder(): DeleteFolderOperation { return new DeleteFolderOperation(this); }
  /** Bind the createWorkspace Mutation. */ createWorkspace(): CreateWorkspaceOperation { return new CreateWorkspaceOperation(this); }
  /** Bind the updateWorkspace Mutation. */ updateWorkspace(): UpdateWorkspaceOperation { return new UpdateWorkspaceOperation(this); }
  /** Bind the deleteWorkspace Mutation. */ deleteWorkspace(): DeleteWorkspaceOperation { return new DeleteWorkspaceOperation(this); }

  /** Read and classify a bounded Smartsheet JSON response. @internal */
  async invokeGet<T>(
    call: Call, path: string, empty: T, success: string, notFound: string, decode: (body: Uint8Array) => T,
  ): Promise<QueryAttempt<T>> {
    const exchange = await this.exchange(call, path);
    if ('failure' in exchange) return fromFailure(exchange, empty);
    if (exchange.status !== 200) return classifyStatus(call, exchange, empty, notFound);
    if (exchange.tooLarge) return branch(call, 'invalidResponse', empty, 'RESPONSE_TOO_LARGE', 'provider response exceeded configured limit');
    if (exchange.interrupted) return newQueryRetry(failure(call, 'AVAILABILITY', 'provider response was interrupted'));
    try { return newQueryBranch(success, decode(exchange.body), {}); }
    catch { return branch(call, 'invalidResponse', empty, 'PROTOCOL', 'provider returned unusable JSON'); }
  }

  /** Send one read and retain the status even when the body exceeds the limit. */
  async exchange(call: Call, path: string, method: 'GET' | 'PUT' | 'POST' | 'DELETE' = 'GET', payload?: object, signal = call.context.cancellationSignal): Promise<Exchange | { failure: Failure; branch: string; retryAfterMs: number }> {
    let key: string;
    try {
      const resolved = await this.credentials.resolve(call, signal);
      if (!(resolved.apiKey instanceof SecretString) || !isHeaderSafeCredential(resolved.apiKey.reveal())) throw new TypeError('invalid credential');
      key = resolved.apiKey.reveal();
    } catch {
      return { failure: failure(call, 'AUTHENTICATION', 'connection credentials are invalid'), branch: 'defect', retryAfterMs: 0 };
    }
    try {
      const body = payload === undefined ? undefined : Buffer.from(JSON.stringify(payload));
      const response = await this.send({
        url: this.baseUrl + path, method,
        headers: {
          Accept: 'application/json', Authorization: `Bearer ${key}`,
          ...(body === undefined ? {} : { 'Content-Type': 'application/json', 'Content-Length': String(body.byteLength) }),
        },
        ...(body === undefined ? {} : { body }),
        maxResponseBytes: this.maxResponseBytes, timeoutMs: this.timeoutMs, addressPolicy: 'privateNetworkHTTP', signal,
      });
      return { status: response.status, headers: response.headers, body: response.body, tooLarge: response.body.length > this.maxResponseBytes };
    } catch (error) {
      if (error instanceof BodyTooLargeError && error.status !== undefined) return { status: error.status, headers: error.headers ?? {}, body: new Uint8Array(), tooLarge: true };
      if (error instanceof ProviderTransportError && error.status !== undefined) {
        return { status: error.status, headers: error.headers ?? {}, body: new Uint8Array(), tooLarge: false, interrupted: true };
      }
      return { failure: failure(call, 'AVAILABILITY', 'provider request failed'), branch: 'retry', retryAfterMs: 0 };
    }
  }
}

/** List one page of accessible Smartsheet sheets. */
export class ListSheetsOperation {
  /** Bind a client. */ constructor(private readonly client: Client) {}
  /** Return the manifest definition. */ definition() { return ListSheetsDefinition; }
  /** Validate and classify a list request. */
  async invoke(call: Call, input: ListSheetsInput): Promise<QueryAttempt<SheetPage>> {
    if (!Number.isInteger(input.page ?? 0) || !Number.isInteger(input.pageSize ?? 0) || (input.page ?? 0) < 0 || (input.pageSize ?? 0) < 0 || (input.pageSize ?? 0) > 1000) return branch(call, 'defect', emptyPage, 'VALIDATION', 'page or pageSize is invalid');
    const page = Math.max(input.page ?? 0, 1), size = input.pageSize || 100;
    return this.client.invokeGet(call, `/sheets?page=${page}&pageSize=${size}`, emptyPage, 'listed', 'providerRejected', decodePage);
  }
}

/** Read one Smartsheet sheet by numeric ID. */
export class GetSheetOperation {
  /** Bind a client. */ constructor(private readonly client: Client) {}
  /** Return the manifest definition. */ definition() { return GetSheetDefinition; }
  /** Validate and classify one sheet request. */
  async invoke(call: Call, input: GetSheetInput): Promise<QueryAttempt<Sheet>> {
    if (!Number.isSafeInteger(input.sheetId) || input.sheetId <= 0) return branch(call, 'defect', emptySheet, 'VALIDATION', 'sheetId must be positive');
    return this.client.invokeGet(call, `/sheets/${input.sheetId}`, emptySheet, 'found', 'notFound', decodeSheet);
  }
}

function failure(call: Call, kind: Failure['kind'], message: string): Failure { return { kind, provider: 'smartsheet', operation: call.operation.operationId, message }; }
/** Common Smartsheet response handling. @internal */
export function branch<T>(call: Call, branchId: string, value: T, kind: Failure['kind'], message: string): QueryAttempt<T> { return newQueryBranch(branchId, value, {}, failure(call, kind, message)); }
function fromFailure<T>(result: { failure: Failure; branch: string; retryAfterMs: number }, zero: T): QueryAttempt<T> { return result.branch === 'retry' ? newQueryRetry(result.failure, result.retryAfterMs) : newQueryBranch(result.branch, zero, {}, result.failure); }
function classifyStatus<T>(call: Call, result: Exchange, zero: T, notFoundBranch: string): QueryAttempt<T> {
  const status = result.status;
  const retryAfterMs = responseRetryAfter(result);
  if (status === 429) return newQueryRetry(failure(call, 'RATE_LIMIT', 'provider rate limit'), retryAfterMs);
  if (status === 408 || status === 409 || status >= 500) return newQueryRetry(failure(call, 'AVAILABILITY', 'provider temporarily unavailable'), retryAfterMs);
  if (status === 404 && notFoundBranch !== 'providerRejected') return branch(call, notFoundBranch, zero, 'NOT_FOUND', 'provider resource was not found');
  if (status === 401) return branch(call, 'providerRejected', zero, 'AUTHENTICATION', 'provider rejected the API key');
  if (status === 403) return branch(call, 'providerRejected', zero, 'AUTHORIZATION', 'provider denied the request');
  return branch(call, 'providerRejected', zero, 'PROVIDER_REJECTION', `provider rejected HTTP ${status}`);
}
/** Parse a provider Retry-After header as milliseconds. @internal */
export function responseRetryAfter(result: Exchange): number {
  const header = Object.entries(result.headers).find(([key]) => key.toLowerCase() === 'retry-after')?.[1];
  return parseRetryAfter(Array.isArray(header) ? header[0] ?? '' : header ?? '');
}
/** Common Smartsheet response handling. @internal */
export function object(value: unknown): Record<string, unknown> { if (!value || typeof value !== 'object' || Array.isArray(value)) throw new TypeError('object expected'); return value as Record<string, unknown>; }
function integer(value: unknown): number { if (value === undefined || value === null) return 0; if (typeof value !== 'number' || !Number.isSafeInteger(value)) throw new TypeError('integer expected'); return value; }
/** Common Smartsheet response handling. @internal */
export function string(value: unknown): string { if (value === undefined || value === null) return ''; if (typeof value !== 'string') throw new TypeError('string expected'); return value; }
/** Common Smartsheet response handling. @internal */
export function array(value: unknown): unknown[] | null { if (value === undefined || value === null) return null; if (!Array.isArray(value)) throw new TypeError('array expected'); return value; }
/** Common Smartsheet response handling. @internal */
export function parseProviderJSON(value: string): unknown {
  const rawJSON = (JSON as typeof JSON & { rawJSON(text: string): unknown }).rawJSON;
  return JSON.parse(value, (_key, parsedValue: unknown, context?: { source?: string }) =>
    typeof parsedValue === 'number' && context?.source ? rawJSON(context.source) : parsedValue) as unknown;
}
function decodePage(body: Uint8Array): SheetPage {
  const wire = object(JSON.parse(Buffer.from(body).toString('utf8')) as unknown);
  const entries = array(wire.data);
  const pageNumber = integer(wire.pageNumber), totalCount = integer(wire.totalCount);
  if (!entries || pageNumber < 1 || totalCount < 0) throw new TypeError('incomplete sheet page');
  return { sheets: entries.map(entry => { const item = object(entry); return { id: integer(item.id), name: string(item.name) }; }), pageNumber, totalCount };
}
function decodeSheet(body: Uint8Array): Sheet {
  const responseJSON = Buffer.from(body).toString('utf8');
  const wire = object(JSON.parse(responseJSON) as unknown);
  const rawRows = array(object(parseProviderJSON(responseJSON)).rows);
  const id = integer(wire.id), name = string(wire.name), columns = array(wire.columns), rows = array(wire.rows);
  if (id <= 0 || !name || !columns || !rows || !rawRows || rows.length !== rawRows.length) throw new TypeError('incomplete sheet');
  return { id, name, columns: columns.map(column => { const item = object(column); return { id: integer(item.id), title: string(item.title) }; }), rows: rows.map((row, index) => { const item = object(row); return { id: integer(item.id), cells: array(object(rawRows[index]).cells) ?? [] }; }) };
}
