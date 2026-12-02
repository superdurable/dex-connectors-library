// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, newQueryBranch, newQueryRetry,
  type Call, type Failure, type Mutation, type MutationAttempt, type MutationDefinition,
  type Query, type QueryAttempt, type QueryDefinition,
} from '@superdurable/connectors-sdk';
import { newFence, type Fence } from '@superdurable/connectors-sdk/singledispatch';
import type { WordPressClient, WordPressExchange } from './client.js';
import {
  UpdatePostDefinition,
  DeletePostDefinition,
  CreatePageDefinition,
  GetPageDefinition,
  ListPagesDefinition,
  UpdatePageDefinition,
  DeletePageDefinition,
  GetUserDefinition,
  ListUsersDefinition,
  UpdateUserDefinition,
} from './generated/definitions.js';
import {
  decodeSignedInteger,
  parseJSONNumberTokens,
  type SignedInteger,
  type CreatePageInput,
  type CreatedPost,
  type DeletePageInput,
  type DeletePostInput,
  type GetPageInput,
  type GetUserInput,
  type ListPagesInput,
  type ListUsersInput,
  type Page,
  type PagePage,
  type UpdatePageInput,
  type UpdatePostInput,
  type UpdateUserInput,
  type User,
  type UserPage,
} from './generated/models.js';


/** Replace the editorial fields of a WordPress post. */
export class UpdatePostOperation implements Mutation<UpdatePostInput, CreatedPost> {
  /** Bind the authenticated client. */
  constructor(private readonly client: WordPressClient) {}

  /** Return the generated operation contract. */
  definition(): MutationDefinition { return UpdatePostDefinition; }
  /** Use the Dex call ID across attempts. */
  idempotencyKey(callId: string): string { return callId; }

  /** Replace the editorial fields of a WordPress post. */
  invoke(call: Call, input: UpdatePostInput): Promise<MutationAttempt<CreatedPost>> {
    return updatePost(this.client, call, input);
  }
}

/** Move a WordPress post to Trash. */
export class DeletePostOperation implements Mutation<DeletePostInput, CreatedPost> {
  /** Bind the authenticated client. */
  constructor(private readonly client: WordPressClient) {}

  /** Return the generated operation contract. */
  definition(): MutationDefinition { return DeletePostDefinition; }
  /** Use the Dex call ID across attempts. */
  idempotencyKey(callId: string): string { return callId; }

  /** Move a WordPress post to Trash. */
  invoke(call: Call, input: DeletePostInput): Promise<MutationAttempt<CreatedPost>> {
    return deletePost(this.client, call, input);
  }
}

/** Create a WordPress page. */
export class CreatePageOperation implements Mutation<CreatePageInput, Page> {
  /** Bind the authenticated client. */
  constructor(private readonly client: WordPressClient) {}

  /** Return the generated operation contract. */
  definition(): MutationDefinition { return CreatePageDefinition; }
  /** Use the Dex call ID across attempts. */
  idempotencyKey(callId: string): string { return callId; }

  /** Create a WordPress page. */
  invoke(call: Call, input: CreatePageInput): Promise<MutationAttempt<Page>> {
    return createPage(this.client, call, input);
  }
}

/** Read one WordPress page by ID. */
export class GetPageOperation implements Query<GetPageInput, Page> {
  /** Bind the authenticated client. */
  constructor(private readonly client: WordPressClient) {}

  /** Return the generated operation contract. */
  definition(): QueryDefinition { return GetPageDefinition; }
  /** Read one WordPress page by ID. */
  invoke(call: Call, input: GetPageInput): Promise<QueryAttempt<Page>> {
    return getPage(this.client, call, input);
  }
}

/** List one WordPress page of pages. */
export class ListPagesOperation implements Query<ListPagesInput, PagePage> {
  /** Bind the authenticated client. */
  constructor(private readonly client: WordPressClient) {}

  /** Return the generated operation contract. */
  definition(): QueryDefinition { return ListPagesDefinition; }
  /** List one WordPress page of pages. */
  invoke(call: Call, input: ListPagesInput): Promise<QueryAttempt<PagePage>> {
    return listPages(this.client, call, input);
  }
}

/** Replace the editorial fields of a WordPress page. */
export class UpdatePageOperation implements Mutation<UpdatePageInput, Page> {
  /** Bind the authenticated client. */
  constructor(private readonly client: WordPressClient) {}

  /** Return the generated operation contract. */
  definition(): MutationDefinition { return UpdatePageDefinition; }
  /** Use the Dex call ID across attempts. */
  idempotencyKey(callId: string): string { return callId; }

  /** Replace the editorial fields of a WordPress page. */
  invoke(call: Call, input: UpdatePageInput): Promise<MutationAttempt<Page>> {
    return updatePage(this.client, call, input);
  }
}

/** Move a WordPress page to Trash. */
export class DeletePageOperation implements Mutation<DeletePageInput, Page> {
  /** Bind the authenticated client. */
  constructor(private readonly client: WordPressClient) {}

  /** Return the generated operation contract. */
  definition(): MutationDefinition { return DeletePageDefinition; }
  /** Use the Dex call ID across attempts. */
  idempotencyKey(callId: string): string { return callId; }

  /** Move a WordPress page to Trash. */
  invoke(call: Call, input: DeletePageInput): Promise<MutationAttempt<Page>> {
    return deletePage(this.client, call, input);
  }
}

/** Read a WordPress user summary. */
export class GetUserOperation implements Query<GetUserInput, User> {
  /** Bind the authenticated client. */
  constructor(private readonly client: WordPressClient) {}

  /** Return the generated operation contract. */
  definition(): QueryDefinition { return GetUserDefinition; }
  /** Read a WordPress user summary. */
  invoke(call: Call, input: GetUserInput): Promise<QueryAttempt<User>> {
    return getUser(this.client, call, input);
  }
}

/** List one page of WordPress user summaries. */
export class ListUsersOperation implements Query<ListUsersInput, UserPage> {
  /** Bind the authenticated client. */
  constructor(private readonly client: WordPressClient) {}

  /** Return the generated operation contract. */
  definition(): QueryDefinition { return ListUsersDefinition; }
  /** List one page of WordPress user summaries. */
  invoke(call: Call, input: ListUsersInput): Promise<QueryAttempt<UserPage>> {
    return listUsers(this.client, call, input);
  }
}

/** Replace the display name of a WordPress user. */
export class UpdateUserOperation implements Mutation<UpdateUserInput, User> {
  /** Bind the authenticated client. */
  constructor(private readonly client: WordPressClient) {}

  /** Return the generated operation contract. */
  definition(): MutationDefinition { return UpdateUserDefinition; }
  /** Use the Dex call ID across attempts. */
  idempotencyKey(callId: string): string { return callId; }

  /** Replace the display name of a WordPress user. */
  invoke(call: Call, input: UpdateUserInput): Promise<MutationAttempt<User>> {
    return updateUser(this.client, call, input);
  }
}

const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);
const posts = '/wp-json/wp/v2/posts';
const pages = '/wp-json/wp/v2/pages';
const users = '/wp-json/wp/v2/users';
const maximumID = (1n << 63n) - 1n;
const emptyPost = (): CreatedPost => ({ id: 0, status: '' });
const emptyPage = (): Page => ({ id: 0, slug: '', status: '', link: '', title: { rendered: '' } });
const emptyUser = (): User => ({ id: 0, name: '', slug: '' });

async function getPage(client: WordPressClient, call: Call, input: GetPageInput): Promise<QueryAttempt<Page>> {
  return readItem(client, call, 'getPage', pages, input.pageId, emptyPage(), decodePage);
}

async function getUser(client: WordPressClient, call: Call, input: GetUserInput): Promise<QueryAttempt<User>> {
  return readItem(client, call, 'getUser', users, input.userId, emptyUser(), decodeUser);
}

async function listPages(client: WordPressClient, call: Call, input: ListPagesInput): Promise<QueryAttempt<PagePage>> {
  return readPage(client, call, 'listPages', pages, input, { pages: [] },
    value => ({ pages: list(value).map(decodePage) }));
}

async function listUsers(client: WordPressClient, call: Call, input: ListUsersInput): Promise<QueryAttempt<UserPage>> {
  return readPage(client, call, 'listUsers', users, input, { users: [] },
    value => ({ users: list(value).map(decodeUser) }));
}

async function readItem<Output extends { id: SignedInteger }>(
  client: WordPressClient, call: Call, operation: string, path: string, id: SignedInteger,
  empty: Output, decode: (value: unknown) => Output,
): Promise<QueryAttempt<Output>> {
  const identifier = positiveID(id);
  if (!identifier) return queryBranch(operation, 'defect', empty, 'VALIDATION');
  return read(client, call, operation, path + '/' + identifier, 'found', empty,
    value => requireIdentity(decode(value)));
}

async function readPage<Output>(
  client: WordPressClient, call: Call, operation: string, path: string, input: ListPagesInput | ListUsersInput,
  empty: Output, decode: (value: unknown) => Output,
): Promise<QueryAttempt<Output>> {
  const query = pageParameters(input);
  if (query === undefined) return queryBranch(operation, 'defect', empty, 'VALIDATION');
  return read(client, call, operation, query ? `${path}?${query}` : path, 'listed', empty, decode);
}

function pageParameters({ page = 0, perPage = 0 }: ListPagesInput | ListUsersInput): string | undefined {
  try {
    const pageNumber = integerValue(decodeSignedInteger(page));
    const pageSize = integerValue(decodeSignedInteger(perPage));
    if (pageNumber < 0n || pageSize < 0n || pageSize > 100n) return undefined;
    const query = new URLSearchParams();
    if (pageNumber) query.set('page', pageNumber.toString());
    if (pageSize) query.set('per_page', pageSize.toString());
    return query.toString();
  } catch {
    return undefined;
  }
}

async function read<Output>(
  client: WordPressClient, call: Call, operation: string, path: string,
  branch: string, empty: Output, decode: (value: unknown) => Output,
): Promise<QueryAttempt<Output>> {
  const selected = await client.authorizationWithReason(call);
  if (!('header' in selected)) return selected.isTerminal
    ? queryBranch(operation, 'defect', empty, 'AUTHENTICATION')
    : newQueryRetry(failure(operation, 'AVAILABILITY'));
  const response = await client.exchange(call, 'GET', client.siteUrl + path,
    { Accept: 'application/json', Authorization: selected.header });
  const { status, error, retryAfterMs } = response;
  if (status === 429) return newQueryRetry(failure(operation, 'RATE_LIMIT'), retryAfterMs);
  if (error === 'request' || status === 408 || status === 409 || status >= 500) {
    return newQueryRetry(failure(operation, 'AVAILABILITY'), retryAfterMs);
  }
  if (status === 404) return queryBranch(operation, 'notFound', empty, 'NOT_FOUND');
  if (status !== 200) return queryBranch(operation, 'providerRejected', empty, rejectionKind(status));
  if (error === 'tooLarge') return queryBranch(operation, 'invalidResponse', empty, 'RESPONSE_TOO_LARGE');
  if (error) return newQueryRetry(failure(operation, 'AVAILABILITY'));
  try {
    return newQueryBranch(branch, decode(parseBody(response.body)));
  } catch {
    return queryBranch(operation, 'invalidResponse', empty, 'PROTOCOL');
  }
}

async function createPage(client: WordPressClient, call: Call, input: CreatePageInput): Promise<MutationAttempt<Page>> {
  const operation = 'createPage';
  const status = input.status ?? 'draft';
  if (!validEditorialFields(input.title, status)) return mutationBranch(operation, 'defect', emptyPage(), 'VALIDATION');
  const body = editorialPayload(input.title, input.content, status || 'draft');
  if (body.byteLength > client.maxPostBytes) return mutationBranch(operation, 'defect', emptyPage(), 'VALIDATION');
  let fence: Fence;
  try {
    fence = newFence(call, CreatePageDefinition.stepDefaults.executeMethodTimeoutMs!,
      { maxSends: definitionMaxSends(CreatePageDefinition) });
  } catch {
    return mutationBranch(operation, 'defect', emptyPage(), 'LOCAL_DEFECT');
  }
  const decision = fence.decide();
  if (decision.kind === 'failClosed') return retry(operation, 'AVAILABILITY');
  if (decision.marker?.providerId) return readBackPage(client, call, decision.marker.providerId);
  if (decision.kind === 'readBackRequired') return newMutationUncertain(emptyPage(), failure(operation, 'TRANSPORT'));
  return write(client, call, operation, 'POST', pages, 'created', emptyPage(), decodePage, body,
    { fence, priorSends: decision.priorSendUpperBound ?? 0 });
}

async function updatePost(client: WordPressClient, call: Call, input: UpdatePostInput): Promise<MutationAttempt<CreatedPost>> {
  return updateEditorial(client, call, 'updatePost', posts, input.postId, input,
    emptyPost(), decodePostReceipt);
}

async function updatePage(client: WordPressClient, call: Call, input: UpdatePageInput): Promise<MutationAttempt<Page>> {
  return updateEditorial(client, call, 'updatePage', pages, input.pageId, input,
    emptyPage(), decodePage);
}

async function updateUser(client: WordPressClient, call: Call, input: UpdateUserInput): Promise<MutationAttempt<User>> {
  const operation = 'updateUser';
  const id = positiveID(input.userId);
  if (!id || !input.name.trim()) return mutationBranch(operation, 'defect', emptyUser(), 'VALIDATION');
  return write(client, call, operation, 'POST', users + '/' + id, 'updated', emptyUser(), decodeUser,
    encodePayload({ name: input.name }));
}

async function deletePost(client: WordPressClient, call: Call, input: DeletePostInput): Promise<MutationAttempt<CreatedPost>> {
  return deleteContent(client, call, 'deletePost', posts, input.postId, emptyPost(), decodePostReceipt);
}

async function deletePage(client: WordPressClient, call: Call, input: DeletePageInput): Promise<MutationAttempt<Page>> {
  return deleteContent(client, call, 'deletePage', pages, input.pageId, emptyPage(), decodePage);
}

async function updateEditorial<Output extends { id: SignedInteger }>(
  client: WordPressClient, call: Call, operation: string, path: string, id: SignedInteger,
  input: { title: string; content: string; status: string },
  empty: Output, decode: (value: unknown) => Output,
): Promise<MutationAttempt<Output>> {
  const identifier = positiveID(id);
  if (!identifier || !validEditorialFields(input.title, input.status)) return mutationBranch(operation, 'defect', empty, 'VALIDATION');
  return write(client, call, operation, 'POST', path + '/' + identifier, 'updated', empty, decode,
    editorialPayload(input.title, input.content, input.status));
}

async function deleteContent<Output extends { id: SignedInteger }>(
  client: WordPressClient, call: Call, operation: string, path: string, id: SignedInteger,
  empty: Output, decode: (value: unknown) => Output,
): Promise<MutationAttempt<Output>> {
  const identifier = positiveID(id);
  if (!identifier) return mutationBranch(operation, 'defect', empty, 'VALIDATION');
  return write(client, call, operation, 'DELETE', path + '/' + identifier, 'deleted', empty, decode);
}

interface PageCreation {
  fence: Fence;
  priorSends: number;
}

async function write<Output extends { id: SignedInteger }>(
  client: WordPressClient, call: Call, operation: string, method: 'POST' | 'DELETE', path: string,
  branch: string, empty: Output, decode: (value: unknown) => Output, body?: Uint8Array,
  creation?: PageCreation,
): Promise<MutationAttempt<Output>> {
  if (body && body.byteLength > client.maxPostBytes) return mutationBranch(operation, 'defect', empty, 'VALIDATION');
  const authorization = await client.authorization(call);
  if (!authorization) {
    if (creation?.priorSends) return retry(operation, 'AUTHENTICATION');
    if (creation) {
      try { await creation.fence.recordNotSent(); }
      catch { return retry(operation, 'AVAILABILITY'); }
    }
    return mutationBranch(operation, 'defect', empty, 'AUTHENTICATION');
  }
  const headers = {
    Accept: 'application/json', Authorization: authorization, ...(body ? { 'Content-Type': 'application/json' } : {}),
  };
  const send = (signal?: AbortSignal) => client.exchange(call, method, client.siteUrl + path, headers, body, signal);
  let response: WordPressExchange;
  try {
    response = await (creation ? creation.fence.dispatch(send) : send());
  } catch {
    return retry(operation, 'AVAILABILITY');
  }
  return classifyWrite(operation, response, branch, empty, decode, creation);
}

async function classifyWrite<Output extends { id: SignedInteger }>(
  operation: string, response: WordPressExchange, branch: string, empty: Output,
  decode: (value: unknown) => Output, creation?: PageCreation,
): Promise<MutationAttempt<Output>> {
  const { status, error, retryAfterMs } = response;
  if (status === 429 || status === 503) {
    if (creation && !await recordCanResend(creation.fence)) return retry(operation, 'AVAILABILITY');
    return retry(operation, status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY', retryAfterMs);
  }
  if (status < 200 || status >= 300) {
    if (creation?.priorSends || !definiteRefusal(response)) return retry(operation, 'AVAILABILITY');
    if (creation && !await recordCanResend(creation.fence)) return retry(operation, 'AVAILABILITY');
    if (status === 404) return mutationBranch(operation, 'notFound', empty, 'NOT_FOUND');
    return mutationBranch(operation, 'providerRejected', empty, rejectionKind(status));
  }
  if (error) return retry(operation, 'RESPONSE_TOO_LARGE');
  let value: Output;
  try {
    value = requireIdentity(decode(parseBody(response.body)));
  } catch {
    return retry(operation, 'PROTOCOL');
  }
  if (creation) {
    try { await creation.fence.recordProviderId(integerValue(value.id).toString()); }
    catch { return retry(operation, 'AVAILABILITY'); }
  }
  return newMutationBranch(branch, value);
}

async function readBackPage(client: WordPressClient, call: Call, id: string): Promise<MutationAttempt<Page>> {
  const operation = 'createPage';
  if (!/^\+?[0-9]{1,19}$/.test(id) || BigInt(id) <= 0n || BigInt(id) > maximumID) return retry(operation, 'PROTOCOL');
  const authorization = await client.authorization(call);
  if (!authorization) return retry(operation, 'AVAILABILITY');
  const response = await client.exchange(call, 'GET', `${client.siteUrl}${pages}/${id}`, { Authorization: authorization });
  if (response.status === 429 || response.status >= 500 || response.error === 'request') return retry(operation, 'AVAILABILITY');
  if (response.status !== 200) return retry(operation, 'PROTOCOL');
  if (response.error) return retry(operation, 'AVAILABILITY');
  try {
    const value = decodePage(parseBody(response.body));
    return integerValue(value.id) === BigInt(id) ? newMutationBranch('created', value) : retry(operation, 'PROTOCOL');
  } catch {
    return retry(operation, 'PROTOCOL');
  }
}

async function recordCanResend(fence: Fence): Promise<boolean> {
  try {
    await fence.recordCanResend();
    return true;
  } catch {
    return false;
  }
}

function definiteRefusal(response: WordPressExchange): boolean {
  if (response.error || !refusalStatuses.has(response.status)) return false;
  try {
    const document = record(parseBody(response.body));
    if (Object.keys(document).some(key => !['code', 'message', 'data'].includes(key)) ||
        !text(document.code).trim() || !text(document.message).trim()) return false;
    if (!Object.hasOwn(document, 'data')) return true;
    const data = record(document.data);
    return !Object.keys(data).some(key => !['status', 'params', 'details'].includes(key)) &&
      integerValue(decodeSignedInteger(data.status)) === BigInt(response.status);
  } catch {
    return false;
  }
}

function decodePage(value: unknown): Page {
  const document = record(value);
  return {
    id: integer(document.id), slug: text(document.slug), status: text(document.status), link: text(document.link),
    title: { rendered: text(record(document.title).rendered) },
  };
}

function decodeUser(value: unknown): User {
  const document = record(value);
  return { id: integer(document.id), name: text(document.name), slug: text(document.slug) };
}

function decodePostReceipt(value: unknown): CreatedPost {
  const document = record(value);
  return { id: integer(document.id), status: text(document.status) };
}

function requireIdentity<Output extends { id: SignedInteger }>(value: Output): Output {
  if (!positiveID(value.id)) throw new TypeError('WordPress resource identity is missing');
  return value;
}

function positiveID(value: unknown): string | undefined {
  try {
    const id = integerValue(decodeSignedInteger(value));
    return id > 0n ? id.toString() : undefined;
  } catch {
    return undefined;
  }
}

function integer(value: unknown): SignedInteger {
  return value == null ? 0 : decodeSignedInteger(value);
}

function integerValue(value: SignedInteger): bigint {
  return BigInt(typeof value === 'number' ? value : value.rawJSON);
}

function text(value: unknown): string {
  if (value == null) return '';
  if (typeof value === 'string') return value;
  throw new TypeError('WordPress returned a non-text field');
}

function record(value: unknown): Record<string, unknown> {
  if (value == null) return {};
  if (typeof value === 'object' && !Array.isArray(value)) return value as Record<string, unknown>;
  throw new TypeError('WordPress response is not an object');
}

function list(value: unknown): unknown[] {
  if (Array.isArray(value)) return value;
  throw new TypeError('WordPress page is not an array');
}

function parseBody(body: Uint8Array): unknown {
  return parseJSONNumberTokens(Buffer.from(body).toString('utf8'));
}

function validEditorialFields(title: string, status: string): boolean {
  return Boolean(title.trim()) && ['', 'draft', 'publish'].includes(status);
}

function editorialPayload(title: string, content: string, status: string): Uint8Array {
  return encodePayload({ title, content, status });
}

function encodePayload(value: Record<string, string>): Uint8Array {
  return Buffer.from(JSON.stringify(value).replace(/[<>&\u2028\u2029]/g,
    character => '\\u' + character.charCodeAt(0).toString(16).padStart(4, '0')));
}

function rejectionKind(status: number): Failure['kind'] {
  return status === 401 ? 'AUTHENTICATION' : status === 403 ? 'AUTHORIZATION' : 'PROVIDER_REJECTION';
}

function failure(operation: string, kind: Failure['kind']): Failure {
  return { provider: 'wordpress', operation, kind, message: `WordPress ${operation}: ${kind.toLowerCase().replaceAll('_', ' ')}` };
}

function queryBranch<Output>(operation: string, branch: string, empty: Output, kind: Failure['kind']): QueryAttempt<Output> {
  return newQueryBranch(branch, empty, {}, failure(operation, kind));
}

function mutationBranch<Output>(operation: string, branch: string, empty: Output, kind: Failure['kind']): MutationAttempt<Output> {
  return newMutationBranch(branch, empty, {}, failure(operation, kind));
}

function retry<Output>(operation: string, kind: Failure['kind'], after = 0): MutationAttempt<Output> {
  return newMutationRetry(failure(operation, kind), after);
}
