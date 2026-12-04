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
  GetDocumentDefinition,
  SearchDocumentsDefinition,
  ListDocumentsDefinition,
} from './generated/definitions.js';
import type {
  Config,
  Credentials,
  DocumentDetails,
  GetDocumentInput,
  SearchDocumentsInput,
  DocumentMetadata,
  DocumentsPage,
  ListDocumentsInput,
} from './generated/models.js';

const defaultBaseURL = 'https://api.lucid.co/v1';
const emptyPage = (): DocumentsPage => ({ documents: [], nextPageToken: '' });

/** Injectable provider sender for tests and local applications. */
export interface LucidClientOptions {
  /** Provider sender; omitted uses the SDK transport. */ send?: (
    request: ProviderRequest,
  ) => Promise<ProviderResponse>;
}

interface Exchange {
  status: number;
  body: Uint8Array;
  retryAfterMs: number;
  link: string;
  error?: 'credential' | 'request' | 'tooLarge';
}

/** Authenticated Lucid REST API v1 client for document pages. */
export class LucidClient {
  private readonly baseURL: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly send: (request: ProviderRequest) => Promise<ProviderResponse>;

  /** Validate provider configuration without contacting Lucid. */
  constructor(
    config: Config,
    private readonly credentials: CredentialProvider<Credentials>,
    options: LucidClientOptions = {},
  ) {
    if (!config || !credentials) throw new TypeError('Lucid configuration and credentials are required');
    this.baseURL = validateBaseURL(config.baseUrl || defaultBaseURL);
    this.timeoutMs = config.timeoutMs || 15_000;
    this.maxResponseBytes = config.maxResponseBytes || 2_097_152;
    if (
      !Number.isSafeInteger(this.timeoutMs) ||
      this.timeoutMs <= 0 ||
      !Number.isSafeInteger(this.maxResponseBytes) ||
      this.maxResponseBytes <= 0
    )
      throw new TypeError('Lucid request limits must be positive integers');
    this.send = options.send ?? sendProviderRequest;
  }

  /** Bind the listDocuments Query. */ listDocuments(): ListDocumentsOperation {
    return new ListDocumentsOperation(this);
  }

  /** Bind a document metadata lookup. */ getDocument(): GetDocumentOperation {
    return new GetDocumentOperation(this);
  }
  /** Bind a keyword search. */ searchDocuments(): SearchDocumentsOperation {
    return new SearchDocumentsOperation(this);
  }

  /** Search one bounded document page, optionally restricting it to keywords. */
  get(call: Call, pageToken: string, keywords?: string): Promise<Exchange> {
    const url = new URL(this.baseURL + '/documents/search');
    url.searchParams.set('pageSize', '200');
    if (pageToken) url.searchParams.set('pageToken', pageToken);
    const body = JSON.stringify(
      keywords === undefined ? { excludeTrashed: true } : { excludeTrashed: true, keywords },
    );
    return this.request(call, 'POST', url.toString(), body);
  }

  /** Read a document by UUID using the caller's current credential. */
  readDocument(call: Call, id: string): Promise<Exchange> {
    return this.request(call, 'GET', this.baseURL + '/documents/' + encodeURIComponent(id));
  }

  private async request(call: Call, method: 'GET' | 'POST', url: string, body?: string): Promise<Exchange> {
    let token: string;
    try {
      const credentials = await this.credentials.resolve(call, call.context.cancellationSignal);
      token = credentials.apiKey instanceof SecretString ? credentials.apiKey.reveal() : '';
    } catch {
      return emptyExchange('credential');
    }
    if (!token || !isHeaderSafeCredential(token)) return emptyExchange('credential');
    const request: ProviderRequest = {
      url,
      method,
      headers: {
        Accept: 'application/json',
        ...(body === undefined ? {} : { 'Content-Type': 'application/json' }),
        Authorization: `Bearer ${token}`,
        'Lucid-Api-Version': '1',
      },
      ...(body === undefined ? {} : { body: new TextEncoder().encode(body) }),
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
      return {
        status: response.status,
        body: new Uint8Array(),
        retryAfterMs,
        link: header(response.headers, 'link'),
        error: 'tooLarge',
      };
    return {
      status: response.status,
      body: response.body,
      retryAfterMs,
      link: header(response.headers, 'link'),
    };
  }
}

/** Read one document page with IDs, names, and the next opaque cursor. */
export class ListDocumentsOperation implements Query<ListDocumentsInput, DocumentsPage> {
  /** Bind the provider client. */ constructor(private readonly client: LucidClient) {}
  /** Return the generated Query contract. */ definition(): QueryDefinition {
    return ListDocumentsDefinition;
  }
  /** Classify provider outcomes consistently with the Go implementation. */
  async invoke(call: Call, input: ListDocumentsInput): Promise<QueryAttempt<DocumentsPage>> {
    const pageToken = input?.pageToken ?? '';
    if (!input || !isValidCursor(pageToken))
      return terminal('listDocuments', emptyPage(), 'defect', 'VALIDATION', 'Lucid page token is invalid');
    return readPage('listDocuments', await this.client.get(call, pageToken));
  }
}

/** Read one page of non-trashed documents matching up to 400 Unicode characters. */
export class SearchDocumentsOperation implements Query<SearchDocumentsInput, DocumentsPage> {
  /** Bind the provider client. */ constructor(private readonly client: LucidClient) {}
  /** Return the generated search Query definition. */ definition(): QueryDefinition {
    return SearchDocumentsDefinition;
  }
  /** Validate the keywords and cursor before dispatch. */
  async invoke(call: Call, input: SearchDocumentsInput): Promise<QueryAttempt<DocumentsPage>> {
    const keywords = typeof input?.keywords === 'string' ? trimProviderSpace(input.keywords) : '';
    const pageToken = input?.pageToken ?? '';
    if (!keywords || [...keywords].length > 400 || !isValidCursor(pageToken))
      return terminal(
        'searchDocuments',
        emptyPage(),
        'defect',
        'VALIDATION',
        'Lucid keywords or page token are invalid',
      );
    return readPage('searchDocuments', await this.client.get(call, pageToken, keywords));
  }
}

/** Read selected Lucid metadata for one document UUID. */
export class GetDocumentOperation implements Query<GetDocumentInput, DocumentDetails> {
  /** Bind the provider client. */ constructor(private readonly client: LucidClient) {}
  /** Return the generated lookup definition. */ definition(): QueryDefinition {
    return GetDocumentDefinition;
  }
  /** Verify the provider identity and return the document's metadata. */
  async invoke(call: Call, input: GetDocumentInput): Promise<QueryAttempt<DocumentDetails>> {
    const empty: DocumentDetails = {
      id: '',
      title: '',
      product: '',
      version: 0,
      pageCount: 0,
      canEdit: false,
    };
    if (
      typeof input?.id !== 'string' ||
      input.id.length !== 36 ||
      !/^[a-fA-F0-9]{8}(?:-[a-fA-F0-9]{4}){3}-[a-fA-F0-9]{12}$/.test(input.id)
    )
      return terminal('getDocument', empty, 'defect', 'VALIDATION', 'Document ID must be a UUID');
    const exchange = await this.client.readDocument(call, input.id);
    const failure = exchangeFailure('getDocument', empty, exchange);
    if (failure) return failure;
    const doc = parseDocumentJSON(exchange.body);
    if (isObject(doc)) {
      const version = doc.version ?? 0n,
        pageCount = doc.pagecount ?? 0n,
        canEdit = doc.canedit ?? false;
      if (
        typeof doc.documentid === 'string' &&
        doc.documentid.toLowerCase() === input.id.toLowerCase() &&
        typeof doc.title === 'string' &&
        trimProviderSpace(doc.title) &&
        typeof doc.product === 'string' &&
        ['lucidchart', 'lucidspark', 'lucidscale'].includes(doc.product) &&
        isDocumentCount(version) &&
        isDocumentCount(pageCount) &&
        typeof canEdit === 'boolean'
      )
        return newQueryBranch('found', {
          id: doc.documentid,
          title: doc.title,
          product: doc.product,
          version: Number(version),
          pageCount: Number(pageCount),
          canEdit,
        });
    }
    return terminal(
      'getDocument',
      empty,
      'invalidResponse',
      'PROTOCOL',
      'Lucid returned invalid document metadata',
    );
  }
}

function isDocumentCount(value: unknown): value is bigint {
  return typeof value === 'bigint' && value >= 0n && value <= BigInt(Number.MAX_SAFE_INTEGER);
}
function trimProviderSpace(text: string): string {
  return text.replace(/^\p{White_Space}+|\p{White_Space}+$/gu, '');
}
function parseDocumentJSON(body: Uint8Array): unknown {
  try {
    return JSON.parse(
      Buffer.from(body).toString('utf8'),
      (key: string, value: unknown, context?: { source?: string }) => {
        if (isObject(value))
          return Object.fromEntries(
            Object.entries(value).map(([name, field]) => [name.toLowerCase(), field]),
          );
        if (
          typeof value === 'number' &&
          ['version', 'pagecount'].includes(key.toLowerCase()) &&
          context?.source &&
          /^-?\d{1,19}$/.test(context.source)
        )
          return BigInt(context.source);
        return value;
      },
    ) as unknown;
  } catch {
    return undefined;
  }
}
function readPage(operation: string, exchange: Exchange): QueryAttempt<DocumentsPage> {
  const failure = exchangeFailure(operation, emptyPage(), exchange);
  if (failure) return failure;
  const page = decodePage(exchange.body, exchange.link);
  return page
    ? newQueryBranch('listed', page)
    : terminal(
        operation,
        emptyPage(),
        'invalidResponse',
        'PROTOCOL',
        'Lucid returned invalid document JSON or pagination',
      );
}
function exchangeFailure<T>(operation: string, empty: T, exchange: Exchange): QueryAttempt<T> | undefined {
  if (exchange.error === 'credential')
    return terminal(
      operation,
      empty,
      'defect',
      'AUTHENTICATION',
      'Lucid credentials are unavailable or invalid',
    );
  if (exchange.error === 'request')
    return newQueryRetry(
      { provider: 'lucid', operation, kind: 'TRANSPORT', message: 'Lucid request failed' },
      0,
    );
  if (exchange.status === 429 || exchange.status === 408 || exchange.status >= 500)
    return newQueryRetry(
      {
        provider: 'lucid',
        operation,
        kind: exchange.status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY',
        message: 'Lucid is temporarily unavailable',
      },
      exchange.retryAfterMs,
    );
  if (exchange.status !== 200)
    return terminal(
      operation,
      empty,
      operation === 'getDocument' && exchange.status === 404 ? 'notFound' : 'providerRejected',
      'PROVIDER_REJECTION',
      `Lucid rejected HTTP ${exchange.status}`,
    );
  if (exchange.error === 'tooLarge')
    return terminal(
      operation,
      empty,
      'invalidResponse',
      'RESPONSE_TOO_LARGE',
      'Lucid response exceeded the configured limit',
    );
  return undefined;
}
function terminal<T>(
  operation: string,
  empty: T,
  branch: string,
  kind: Failure['kind'],
  message: string,
): QueryAttempt<T> {
  return newQueryBranch(branch, empty, {}, { provider: 'lucid', operation, kind, message });
}

function isValidCursor(value: unknown): value is string {
  if (typeof value !== 'string' || Buffer.byteLength(value, 'utf8') > 2048) return false;
  for (const character of value) {
    const codePoint = character.codePointAt(0) ?? 0;
    if (codePoint < 32 || (codePoint >= 127 && codePoint <= 159)) return false;
  }
  return true;
}
function emptyExchange(error: NonNullable<Exchange['error']>): Exchange {
  return { status: 0, body: new Uint8Array(), retryAfterMs: 0, link: '', error };
}
function header(headers: ProviderResponse['headers'], name: string): string {
  const entry = Object.entries(headers).find(([key]) => key.toLowerCase() === name.toLowerCase())?.[1];
  return Array.isArray(entry) ? (entry[0] ?? '') : (entry ?? '');
}
function isObject(value: unknown): value is Record<string, unknown> {
  return typeof value === 'object' && value !== null && !Array.isArray(value);
}
function nextPageToken(link: string): string | undefined {
  if (!link) return '';
  for (const segment of link.split(',')) {
    const parts = segment.split(';').map((part) => part.trim());
    if (parts.length < 2) return undefined;
    if (!parts.slice(1).some((part) => part === 'rel="next"' || part === 'rel=next')) continue;
    const rawURL = parts[0] ?? '';
    if (!rawURL.startsWith('<') || !rawURL.endsWith('>')) return undefined;
    const target = rawURL.slice(1, -1);
    if (Array.from(target).some((ch) => ch.charCodeAt(0) < 32 || ch.charCodeAt(0) === 127)) return undefined;
    const partsOfURL = /^https:\/\/([^/?#]+)([^?#]*)(?:\?([^#]*))?(?:#.*)?$/i.exec(target);
    if (!partsOfURL || partsOfURL[1]!.split('@').pop() !== 'api.lucid.co') return undefined;
    const tokens: string[] = [];
    try {
      if (!['/documents/search', '/v1/documents/search'].includes(decodeURIComponent(partsOfURL[2]!)))
        return undefined;
      for (const pair of (partsOfURL[3] ?? '').split('&')) {
        if (pair.includes(';') || /%(?![0-9a-f]{2})/i.test(pair)) continue;
        const equals = pair.indexOf('=');
        const key = equals < 0 ? pair : pair.slice(0, equals);
        if (new URLSearchParams('key=' + key).get('key') === 'pageToken') {
          tokens.push(decodeURIComponent((equals < 0 ? '' : pair.slice(equals + 1)).replace(/\+/g, ' ')));
        }
      }
    } catch {
      return undefined;
    }
    if (tokens.length !== 1 || !tokens[0] || !isValidCursor(tokens[0])) return undefined;
    return tokens[0];
  }
  return '';
}
function decodePage(body: Uint8Array, link: string): DocumentsPage | undefined {
  const raw = parseDocumentJSON(body);
  if (!Array.isArray(raw)) return undefined;
  const documents: DocumentMetadata[] = [];
  for (const document of raw) {
    if (
      !isObject(document) ||
      typeof document.documentid !== 'string' ||
      !document.documentid ||
      typeof document.title !== 'string' ||
      !trimProviderSpace(document.title)
    )
      return undefined;
    documents.push({ id: document.documentid, title: document.title });
  }
  const token = nextPageToken(link);
  if (token === undefined) return undefined;
  return { documents, nextPageToken: token };
}
