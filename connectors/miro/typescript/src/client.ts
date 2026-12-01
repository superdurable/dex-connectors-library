// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { SecretString, newQueryBranch, newQueryRetry, type Call, type CredentialProvider, type Failure, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import {
  GetBoardDefinition, GetBoardItemDefinition, ListBoardItemsDefinition,
  ListBoardMembersDefinition, ListBoardsDefinition,
} from './generated/definitions.js';
import type {
  Config, Credentials, BoardItemMetadata, BoardItemsPage, BoardMember, BoardMembersPage,
  BoardMetadata, BoardsPage, GetBoardInput, GetBoardItemInput, ListBoardItemsInput,
  ListBoardMembersInput, ListBoardsInput,
} from './generated/models.js';

const defaultBaseURL = 'https://api.miro.com/v2';
const requestRead = Symbol('requestRead');

/** Injectable provider sender for tests and local applications. */
export interface MiroClientOptions {
  /** Provider sender; omitted uses the SDK transport. */ send?: (request: ProviderRequest) => Promise<ProviderResponse>;
}

interface Exchange {
  status: number;
  body: Uint8Array;
  retryAfterMs: number;
  error?: 'credential' | 'request' | 'tooLarge' | 'protocol';
  document?: unknown;
}

/** Authenticated Miro REST API v2 client for boards, items, and members. */
export class MiroClient {
  private readonly baseURL: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly send: (request: ProviderRequest) => Promise<ProviderResponse>;

  /** Validate provider configuration without contacting Miro. */
  constructor(config: Config, private readonly credentials: CredentialProvider<Credentials>, options: MiroClientOptions = {}) {
    if (!config || !credentials) throw new TypeError('Miro configuration and credentials are required');
    this.baseURL = validateBaseURL(config.baseUrl || defaultBaseURL);
    this.timeoutMs = config.timeoutMs || 15_000;
    this.maxResponseBytes = config.maxResponseBytes || 1_048_576;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0 ||
      !Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0)
      throw new TypeError('Miro request limits must be positive integers');
    this.send = options.send ?? sendProviderRequest;
  }

  /** Bind the getBoard Query. */ getBoard(): GetBoardOperation { return new GetBoardOperation(this); }

  /** Bind the listBoards Query. */ listBoards(): ListBoardsOperation { return new ListBoardsOperation(this); }
  /** Bind the listBoardItems Query. */ listBoardItems(): ListBoardItemsOperation { return new ListBoardItemsOperation(this); }
  /** Bind the getBoardItem Query. */ getBoardItem(): GetBoardItemOperation { return new GetBoardItemOperation(this); }
  /** Bind the listBoardMembers Query. */ listBoardMembers(): ListBoardMembersOperation { return new ListBoardMembersOperation(this); }

  /** Resolve the token and send one bounded board lookup. */
  async get(call: Call, boardID: string): Promise<Exchange> {
    return this[requestRead](call, boardPath(boardID));
  }

  /** @internal Dispatch a validated, connector-owned read path. */
  async [requestRead](call: Call, path: string): Promise<Exchange> {
    let token: string;
    try {
      const credentials = await this.credentials.resolve(call, call.context.cancellationSignal);
      token = credentials.accessToken instanceof SecretString ? credentials.accessToken.reveal() : '';
    } catch { return emptyExchange('credential'); }
    if (!token || !isHeaderSafeCredential(token)) return emptyExchange('credential');
    const request: ProviderRequest = {
      url: `${this.baseURL}${path}`, method: 'GET',
      headers: { Accept: 'application/json', Authorization: `Bearer ${token}` },
      maxResponseBytes: this.maxResponseBytes, timeoutMs: this.timeoutMs,
      addressPolicy: this.baseURL.startsWith('https://') ? 'publicHTTPS' : 'privateNetworkHTTP',
      signal: call.context.cancellationSignal,
    };
    let response: ProviderResponse;
    try { response = await this.send(request); }
    catch (error) {
      if (error instanceof BodyTooLargeError && error.status !== undefined) {
        return { status: error.status, body: new Uint8Array(),
          retryAfterMs: parseRetryAfter(header(error.headers ?? {}, 'retry-after')),
          error: 'tooLarge' };
      }
      return emptyExchange('request');
    }
    const { status, body } = response;
    const retryAfterMs = parseRetryAfter(header(response.headers, 'retry-after'));
    if (body.length > this.maxResponseBytes)
      return { status, body: new Uint8Array(), retryAfterMs, error: 'tooLarge' };
    if (status !== 200) return { status, body, retryAfterMs };
    try {
      const wire = new TextDecoder('utf-8', { fatal: true }).decode(body);
      const document: unknown = JSON.parse(wire);
      if (wire.includes(token) || reflectsToken(document, token)) return { ...emptyExchange('protocol'), status };
      return { status, body, retryAfterMs, document };
    } catch {
      return { ...emptyExchange('protocol'), status };
    }
  }
}

abstract class MiroRead<Input, Output> implements Query<Input, Output> {
  protected abstract readonly contract: QueryDefinition;
  protected readonly successBranch: string = 'listed';
  protected readonly hasNotFound: boolean = true;

  /** Bind the provider client used for credentials and provider requests. */
  constructor(private readonly client: MiroClient) {}

  /** Return the manifest-generated Query contract. */
  definition(): QueryDefinition { return this.contract; }

  /** Run one bounded provider read and classify its outcome. */
  async invoke(call: Call, input: Input): Promise<QueryAttempt<Output>> {
    let path: string;
    try { path = this.path(input); }
    catch { return this.terminal('defect', 'VALIDATION', 'Invalid Miro query input'); }
    const exchange = await this.client[requestRead](call, path);
    if (exchange.error === 'credential') return this.terminal('defect', 'AUTHENTICATION', 'Miro credentials are unavailable or invalid');
    if (exchange.error === 'request') return this.retry('TRANSPORT', 'Miro request failed');
    if (exchange.status === 429) return this.retry('RATE_LIMIT', 'Miro rate limited the request', exchange.retryAfterMs);
    if (exchange.status === 408 || exchange.status >= 500) return this.retry('AVAILABILITY', 'Miro is temporarily unavailable', exchange.retryAfterMs);
    if (exchange.status === 404 && this.hasNotFound) return this.terminal('notFound', 'NOT_FOUND', 'Miro did not expose the resource');
    if (exchange.status !== 200) return this.terminal('providerRejected', 'PROVIDER_REJECTION', `Miro rejected HTTP ${exchange.status}`);
    if (exchange.error === 'tooLarge') return this.terminal('invalidResponse', 'RESPONSE_TOO_LARGE', 'Miro response exceeded the configured limit');
    try {
      return newQueryBranch(this.successBranch, this.decode(asObject(exchange.document), input));
    } catch {
      return this.terminal('invalidResponse', 'PROTOCOL', 'Miro returned invalid JSON');
    }
  }

  protected abstract path(input: Input): string;
  protected abstract decode(document: Record<string, unknown>, input: Input): Output;
  protected abstract emptyOutput(): Output;

  private failure(kind: Failure['kind'], message: string): Failure {
    return { provider: 'miro', operation: this.contract.operation.operationId, kind, message };
  }
  private terminal(branch: string, kind: Failure['kind'], message: string): QueryAttempt<Output> {
    return newQueryBranch(branch, this.emptyOutput(), {}, this.failure(kind, message));
  }
  private retry(kind: Failure['kind'], message: string, delay = 0): QueryAttempt<Output> {
    return newQueryRetry(this.failure(kind, message), delay);
  }
}

/** Read one board's ID and name. */
export class GetBoardOperation extends MiroRead<GetBoardInput, BoardMetadata> {
  protected readonly contract = GetBoardDefinition;
  protected readonly successBranch = 'found';

  protected path(input: GetBoardInput): string { return boardPath(input.boardId); }
  protected emptyOutput(): BoardMetadata { return { id: '', name: '' }; }
  protected decode(document: Record<string, unknown>, input: GetBoardInput): BoardMetadata {
    const board = decodeBoard(document);
    if (board.id !== input.boardId || document.type !== 'board') throw new TypeError('Miro returned a mismatched board');
    return board;
  }
}

/** Read one offset page of accessible boards with an optional search. */
export class ListBoardsOperation extends MiroRead<ListBoardsInput, BoardsPage> {
  protected readonly contract = ListBoardsDefinition;
  protected readonly hasNotFound = false;

  protected path(input: ListBoardsInput): string {
    const query = pageQuery(input.offset, input.limit);
    validateText(input.query, 500);
    if (input.query) query.query = input.query;
    return '/boards?' + encodeQuery(query);
  }
  protected emptyOutput(): BoardsPage { return { boards: [], offset: 0, total: 0 }; }
  protected decode(document: Record<string, unknown>, input: ListBoardsInput): BoardsPage {
    const total = pageTotal(document, input.offset);
    return { boards: rows(document).map(decodeBoard), offset: input.offset, total };
  }
}

/** Read one cursor page of items on a board. */
export class ListBoardItemsOperation extends MiroRead<ListBoardItemsInput, BoardItemsPage> {
  protected readonly contract = ListBoardItemsDefinition;

  protected path(input: ListBoardItemsInput): string {
    validateText(input.cursor, 1024);
    if (!Number.isSafeInteger(input.limit) || input.limit < 10 || input.limit > 50)
      throw new TypeError('Invalid Miro item page limit');
    const query: Record<string, string> = { limit: String(input.limit) };
    if (input.cursor) query.cursor = input.cursor;
    return boardPath(input.boardId) + '/items?' + encodeQuery(query);
  }
  protected emptyOutput(): BoardItemsPage { return { cursor: '', items: [] }; }
  protected decode(document: Record<string, unknown>): BoardItemsPage {
    const cursor = optionalText(document.cursor);
    if (Buffer.byteLength(cursor, 'utf8') > 1024) throw new TypeError('Miro returned an invalid item page cursor');
    return { cursor, items: rows(document).map(decodeItem) };
  }
}

/** Read the identity, type, and available text of one board item. */
export class GetBoardItemOperation extends MiroRead<GetBoardItemInput, BoardItemMetadata> {
  protected readonly contract = GetBoardItemDefinition;
  protected readonly successBranch = 'found';

  protected path(input: GetBoardItemInput): string {
    return boardPath(input.boardId) + '/items/' + pathSegment(input.itemId);
  }
  protected emptyOutput(): BoardItemMetadata { return { id: '', type: '' }; }
  protected decode(document: Record<string, unknown>, input: GetBoardItemInput): BoardItemMetadata {
    const item = decodeItem(document);
    if (item.id !== input.itemId) throw new TypeError('Miro returned a mismatched item');
    return item;
  }
}

/** Read one offset page of members shown on a board. */
export class ListBoardMembersOperation extends MiroRead<ListBoardMembersInput, BoardMembersPage> {
  protected readonly contract = ListBoardMembersDefinition;

  protected path(input: ListBoardMembersInput): string {
    return boardPath(input.boardId) + '/members?' + encodeQuery(pageQuery(input.offset, input.limit));
  }
  protected emptyOutput(): BoardMembersPage { return { members: [], offset: 0, total: 0 }; }
  protected decode(document: Record<string, unknown>, input: ListBoardMembersInput): BoardMembersPage {
    const total = pageTotal(document, input.offset);
    const members = rows(document).map((row): BoardMember => ({ id: requiredText(row.id), role: requiredText(row.role) }));
    return { members, offset: input.offset, total };
  }
}

function pathSegment(value: string): string {
  if (typeof value !== 'string' || !value || value === '.' || value === '..' ||
    Buffer.byteLength(value, 'utf8') > 256) throw new TypeError('Invalid Miro identifier');
  for (const character of value) {
    const codePoint = character.codePointAt(0) ?? 0;
    if (codePoint < 32 || (codePoint >= 127 && codePoint <= 159) || '/?#'.includes(character))
      throw new TypeError('Invalid Miro identifier');
  }
  return encodeComponent(value).replace(/%(24|26|2B|3A|3D|40)/g,
    escape => String.fromCharCode(Number.parseInt(escape.slice(1), 16)));
}

function boardPath(boardId: string): string { return '/boards/' + pathSegment(boardId); }

function validateText(value: string | undefined, byteLimit: number): void {
  if (value === undefined) return;
  if (typeof value !== 'string' || Buffer.byteLength(value, 'utf8') > byteLimit || value.includes('\r') || value.includes('\n'))
    throw new TypeError('Invalid Miro query or cursor');
}

function encodeComponent(value: string): string {
  return encodeURIComponent(value).replace(/[!'()*]/g,
    character => '%' + character.charCodeAt(0).toString(16).toUpperCase());
}

function encodeQuery(fields: Record<string, string>): string {
  return Object.keys(fields).sort().map(key =>
    key + '=' + encodeComponent(fields[key] ?? '').replace(/%20/g, '+')).join('&');
}

function pageQuery(offset: number, limit: number): Record<string, string> {
  if (!Number.isSafeInteger(offset) || offset < 0 || !Number.isSafeInteger(limit) || limit < 1 || limit > 50)
    throw new TypeError('Invalid Miro page bounds');
  return { offset: String(offset), limit: String(limit) };
}

function pageTotal(document: Record<string, unknown>, offset: number): number {
  const total = document.total;
  if (document.offset !== offset || typeof total !== 'number' || !Number.isSafeInteger(total) || total < 0)
    throw new TypeError('Miro returned invalid page bounds');
  return total;
}

function emptyExchange(error: NonNullable<Exchange['error']>): Exchange {
  return { status: 0, body: new Uint8Array(), retryAfterMs: 0, error };
}

function header(headers: ProviderResponse['headers'], name: string): string {
  const entry = Object.entries(headers).find(([key]) => key.toLowerCase() === name)?.[1];
  return Array.isArray(entry) ? entry[0] ?? '' : entry ?? '';
}

function isObject(value: unknown): value is Record<string, unknown> {
  return typeof value === 'object' && value !== null && !Array.isArray(value);
}

function asObject(value: unknown): Record<string, unknown> {
  if (!isObject(value)) throw new TypeError('Miro returned an invalid object');
  return value;
}

function rows(document: Record<string, unknown>): Record<string, unknown>[] {
  if (!Array.isArray(document.data)) throw new TypeError('Miro returned invalid page data');
  return document.data.map(asObject);
}

function requiredText(value: unknown): string {
  if (typeof value !== 'string' || !value) throw new TypeError('Miro omitted a required text field');
  return value;
}

function optionalText(value: unknown): string {
  if (value === undefined || value === null) return '';
  if (typeof value !== 'string') throw new TypeError('Miro returned invalid text');
  return value;
}

function decodeBoard(document: Record<string, unknown>): BoardMetadata {
  const name = requiredText(document.name);
  if (!name.trim()) throw new TypeError('Miro returned a board without a name');
  return { id: requiredText(document.id), name };
}

function decodeItem(document: Record<string, unknown>): BoardItemMetadata {
  const content = document.data === undefined || document.data === null
    ? '' : optionalText(asObject(document.data).content);
  return { id: requiredText(document.id), type: requiredText(document.type), ...(content ? { content } : {}) };
}

function reflectsToken(value: unknown, token: string): boolean {
  if (typeof value === 'string') return value.includes(token);
  if (Array.isArray(value)) return value.some(item => reflectsToken(item, token));
  if (isObject(value)) return Object.values(value).some(item => reflectsToken(item, token));
  return false;
}
