// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { newQueryBranch, newQueryRetry, zeroReceipt, type Call, type Failure, type Query, type QueryAttempt } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, encodeQueryValues, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { GetLabelDefinition, GetThreadDefinition, ListLabelsDefinition, ListMessagesDefinition, ListThreadsDefinition } from './definitions.js';
import { GmailHTTPClient, gmailRetryAfterMs, statusFailureKind } from './http.js';
import { decodeGmailMessage, GmailMessageResourceSchema } from './message.js';
import { ListLabelsInputSchema } from './models.js';
import type {
  Credentials, GetLabelInput, GetThreadInput, Label, LabelsList, ListLabelsInput,
  ListMessagesInput, ListThreadsInput, MessagesPage, Thread, ThreadsPage,
} from './models.js';

/** Search a page of Gmail message identities. */
export class ListMessagesOperation implements Query<ListMessagesInput, MessagesPage> {
  /** Bind the shared authenticated transport. */
  constructor(private readonly http: GmailHTTPClient) {}
  /** Return the manifest query definition. */
  definition() { return ListMessagesDefinition; }
  /** Return message and thread IDs plus pagination. */
  async invoke(call: Call, input: ListMessagesInput): Promise<QueryAttempt<MessagesPage>> {
    const empty: MessagesPage = { messages: [], resultSizeEstimate: 0 };
    const query = listQuery(input);
    if (query === undefined) return branch('defect', empty, 'VALIDATION', 'Gmail message search input is invalid');
    return read(this.http, call, 'listMessages', '/users/me/messages?' + query, empty, messagesPage);
  }
}

/** Search a page of Gmail conversation identities. */
export class ListThreadsOperation implements Query<ListThreadsInput, ThreadsPage> {
  /** Bind the shared authenticated transport. */
  constructor(private readonly http: GmailHTTPClient) {}
  /** Return the manifest query definition. */
  definition() { return ListThreadsDefinition; }
  /** Return thread IDs and snippets plus pagination. */
  async invoke(call: Call, input: ListThreadsInput): Promise<QueryAttempt<ThreadsPage>> {
    const empty: ThreadsPage = { threads: [], resultSizeEstimate: 0 };
    const query = listQuery(input);
    if (query === undefined) return branch('defect', empty, 'VALIDATION', 'Gmail thread search input is invalid');
    return read(this.http, call, 'listThreads', '/users/me/threads?' + query, empty, threadsPage);
  }
}

/** Read a Gmail conversation and decode its messages. */
export class GetThreadOperation implements Query<GetThreadInput, Thread> {
  /** Bind the shared authenticated transport and observation clock. */
  constructor(private readonly http: GmailHTTPClient, private readonly now: () => Date) {}
  /** Return the manifest query definition. */
  definition() { return GetThreadDefinition; }
  /** Return one conversation in Gmail message order. */
  async invoke(call: Call, input: GetThreadInput): Promise<QueryAttempt<Thread>> {
    const empty: Thread = { id: '', messages: [] };
    if (!validID(input.threadId)) return branch('defect', empty, 'VALIDATION', 'Gmail thread ID is invalid');
    const path = '/users/me/threads/' + pathID(input.threadId) + '?format=full';
    return read(this.http, call, 'getThread', path, empty, thread, { id: input.threadId, now: this.now });
  }
}

/** List visible Gmail system and user labels. */
export class ListLabelsOperation implements Query<ListLabelsInput, LabelsList> {
  /** Bind the shared authenticated transport. */
  constructor(private readonly http: GmailHTTPClient) {}
  /** Return the manifest query definition. */
  definition() { return ListLabelsDefinition; }
  /** Return label metadata without message bodies. */
  async invoke(call: Call, input: ListLabelsInput): Promise<QueryAttempt<LabelsList>> {
    if (!ListLabelsInputSchema.safeParse(input).success) {
      return branch('defect', { labels: [] }, 'VALIDATION', 'Gmail label listing accepts an empty input');
    }
    return read(this.http, call, 'listLabels', '/users/me/labels', { labels: [] }, labels);
  }
}

/** Read a Gmail label and its counts. */
export class GetLabelOperation implements Query<GetLabelInput, Label> {
  /** Bind the shared authenticated transport and observation clock. */
  constructor(private readonly http: GmailHTTPClient, private readonly now: () => Date) {}
  /** Return the manifest query definition. */
  definition() { return GetLabelDefinition; }
  /** Return one label with its totals and unread counts. */
  async invoke(call: Call, input: GetLabelInput): Promise<QueryAttempt<Label>> {
    const empty = { id: '', name: '' };
    if (!validID(input.labelId)) return branch('defect', empty, 'VALIDATION', 'Gmail label ID is invalid');
    const path = '/users/me/labels/' + pathID(input.labelId);
    return read(this.http, call, 'getLabel', path, empty, label, { id: input.labelId, now: this.now });
  }
}

async function read<Output>(http: GmailHTTPClient, call: Call, operation: string, path: string, empty: Output,
  decode: (document: Record<string, unknown>) => Output, resource?: { id: string; now: () => Date }): Promise<QueryAttempt<Output>> {
  const signal = call.context.cancellationSignal;
  let credentials: Credentials;
  try { credentials = await http.resolveCredentials(call, signal); }
  catch { return branch('defect', empty, 'AUTHENTICATION', 'Gmail credentials are unavailable'); }
  let response: ProviderResponse;
  try { ({ response } = await http.request(call, credentials, 'GET', path, undefined, signal, 64 << 10)); }
  catch (error) {
    if (error instanceof BodyTooLargeError && error.status !== undefined) {
      if (error.status >= 200 && error.status < 300) {
        return branch('invalidResponse', empty, 'RESPONSE_TOO_LARGE', 'Gmail response exceeded the limit');
      }
      response = { status: error.status, headers: error.headers ?? {}, body: new Uint8Array() };
    } else {
      return newQueryRetry(failure('mailboxRead', 'TRANSPORT', 'Gmail read failed'));
    }
  }
  const { status, headers, body } = response;
  if (status === 408 || status === 429 || status >= 500) {
    let delay = 0;
    try { delay = gmailRetryAfterMs(headers); }
    catch { /* A malformed delay does not change the retryable HTTP status. */ }
    return newQueryRetry(failure(operation, status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY', 'Gmail read is temporarily unavailable'), delay);
  }
  if (resource && status === 404) return branch('notFound', empty, 'NOT_FOUND', 'Gmail resource was not found');
  if (status !== 200) return branch('providerRejected', empty, statusFailureKind(status), `Gmail rejected HTTP ${status}`);
  if (body.byteLength > http.settings().maxResponseBytes) return branch('invalidResponse', empty, 'RESPONSE_TOO_LARGE', 'Gmail response exceeded the limit');
  let result: Output;
  try {
    const document = object(JSON.parse(Buffer.from(body).toString('utf8')));
    if (resource && document.id !== resource.id) throw new TypeError('Gmail resource identity changed');
    result = decode(document);
  } catch { return branch('invalidResponse', empty, 'PROTOCOL', 'Gmail returned invalid mailbox JSON'); }
  if (resource) return newQueryBranch('found', result, { provider: 'gmail', providerObjectId: resource.id, observedAt: resource.now().toISOString() });
  return newQueryBranch('listed', result);
}

function failure(operation: string, kind: Failure['kind'], message: string): Failure {
  return { provider: 'gmail', operation, kind, message };
}

function branch<Output>(id: string, value: Output, kind: Failure['kind'], message: string): QueryAttempt<Output> {
  return newQueryBranch(id, value, zeroReceipt(), failure('mailboxRead', kind, message));
}

function listQuery(input: ListMessagesInput | ListThreadsInput): string | undefined {
  const { query = '', labelIds, maxResults = 0, pageToken = '', includeSpamTrash } = input;
  if (!validToken(query) || !validToken(pageToken) || !Number.isSafeInteger(maxResults) || maxResults < 0 || maxResults > 500 ||
      (labelIds && !labelIds.every(validID))) return undefined;
  return encodeQueryValues({
    q: query ? [query] : [], labelIds: labelIds ?? [], maxResults: maxResults ? [String(maxResults)] : [],
    pageToken: pageToken ? [pageToken] : [], includeSpamTrash: includeSpamTrash ? ['true'] : [],
  });
}

function validToken(value: unknown, limit = 4096): value is string {
  return typeof value === 'string' && Buffer.byteLength(value) <= limit && !/[\r\n\uD800-\uDFFF]/u.test(value);
}

function validID(value: unknown): value is string {
  return validToken(value, 256) && !!value && value !== '.' && value !== '..' && !value.includes('/');
}

function pathID(value: string): string {
  return encodeURIComponent(value).replace(/[!'()*]/g, char => `%${char.charCodeAt(0).toString(16).toUpperCase()}`)
    .replace(/%24/g, '$').replace(/%26/g, '&').replace(/%2B/g, '+').replace(/%3A/g, ':').replace(/%3D/g, '=').replace(/%40/g, '@');
}

function object(value: unknown): Record<string, unknown> {
  if (!value || typeof value !== 'object' || Array.isArray(value)) throw new TypeError('expected JSON object');
  return value as Record<string, unknown>;
}

function array(data: Record<string, unknown>, key: string): unknown[] {
  const value = data[key] ?? [];
  if (!Array.isArray(value)) throw new TypeError('expected JSON array');
  return value as unknown[];
}

function text(data: Record<string, unknown>, key: string): string {
  const value = data[key] ?? '';
  if (typeof value !== 'string') throw new TypeError('expected JSON string');
  return value;
}

function integer(data: Record<string, unknown>, key: string): number {
  const value = data[key] ?? 0;
  if (typeof value !== 'number' || !Number.isSafeInteger(value)) throw new TypeError('expected JSON integer');
  return value;
}

function identity(data: Record<string, unknown>, key: string): string {
  const value = data[key];
  if (!validID(value)) throw new TypeError('invalid Gmail identity');
  return value;
}

function pageInfo(data: Record<string, unknown>): { nextPageToken?: string; resultSizeEstimate: number } {
  const token = text(data, 'nextPageToken');
  const resultSizeEstimate = integer(data, 'resultSizeEstimate');
  if (!validToken(token) || resultSizeEstimate < 0) throw new TypeError('invalid Gmail pagination');
  return { ...(token ? { nextPageToken: token } : {}), resultSizeEstimate };
}

function messagesPage(data: Record<string, unknown>): MessagesPage {
  const messages = array(data, 'messages').map(value => {
    const item = object(value);
    return { id: identity(item, 'id'), threadId: identity(item, 'threadId') };
  });
  return { messages, ...pageInfo(data) };
}

function threadsPage(data: Record<string, unknown>): ThreadsPage {
  const threads = array(data, 'threads').map(value => {
    const item = object(value);
    const snippet = text(item, 'snippet');
    return { id: identity(item, 'id'), ...(snippet ? { snippet } : {}) };
  });
  return { threads, ...pageInfo(data) };
}

function thread(data: Record<string, unknown>): Thread {
  const id = identity(data, 'id');
  const messages = array(data, 'messages').map(value => decodeGmailMessage(GmailMessageResourceSchema.parse(value)));
  if (!messages.length || messages.some(message => message.threadId !== id)) throw new TypeError('invalid Gmail thread messages');
  const snippet = text(data, 'snippet');
  return { id, messages, ...(snippet ? { snippet } : {}) };
}

function label(data: Record<string, unknown>): Label {
  const id = identity(data, 'id');
  const name = text(data, 'name');
  if (!name) throw new TypeError('Gmail label name is missing');
  const type = text(data, 'type');
  const result: Label = { id, name, ...(type ? { type } : {}) };
  for (const key of ['messagesTotal', 'messagesUnread', 'threadsTotal', 'threadsUnread'] as const) {
    const count = integer(data, key);
    if (count) result[key] = count;
  }
  return result;
}

function labels(data: Record<string, unknown>): LabelsList {
  return { labels: array(data, 'labels').map(value => label(object(value))) };
}
