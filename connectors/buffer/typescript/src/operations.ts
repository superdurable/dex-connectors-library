// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, newQueryBranch, newQueryRetry,
  type Call, type CallID, type Failure, type Mutation, type MutationAttempt, type MutationDefinition,
  type Query, type QueryAttempt, type QueryDefinition,
} from '@superdurable/connectors-sdk';
import { newFence } from '@superdurable/connectors-sdk/singledispatch';
import { classifyGraphQLErrors, isValidGraphQLID, type BufferClient, type Exchange } from './client.js';
import * as contract from './generated/definitions.js';
import { decodeSignedInteger } from './generated/models.js';
import type {
  ChannelProfile, ChannelsList, CreateIdeaInput, CreatePostInput, CreateScheduledPostInput, DeletePostInput,
  EditPostInput, GetPostInput, IdeaProfile, IdeasPage, ListChannelsInput, ListIdeasInput, ListOrganizationsInput,
  ListPostsInput, OrganizationIdentity, OrganizationsList, PostAsset, PostDeleteResult, PostProfile,
  PostsList, PublishPostNowInput,
} from './generated/models.js';

const getPostQuery = 'query GetPost($input: PostInput!) { post(input: $input) { id text channelId } }';
const listOrganizationsQuery = 'query ListOrganizations { account { organizations { id name } } }';
const listChannelsQuery = 'query ListChannels($input: ChannelsInput!) { channels(input: $input) { id name service } }';
const listPostsQuery = 'query ListPosts($input: PostsInput!, $first: Int, $after: String) { posts(input: $input, first: $first, after: $after) { pageInfo { endCursor hasNextPage } edges { node { id text channelId } } } }';
const listIdeasQuery = 'query ListIdeas($input: IdeasInput!, $first: Int, $after: String) { ideas(input: $input, first: $first, after: $after) { pageInfo { endCursor hasNextPage } edges { node { id content { title text } } } } }';
const createIdeaMutation = 'mutation CreateIdea($input: CreateIdeaInput!) { createIdea(input: $input) { ... on Idea { id content { title text } } } }';
const createPostMutation = 'mutation CreatePost($input: CreatePostInput!) { createPost(input: $input) { __typename ... on PostActionSuccess { post { id text channelId } } } }';
const editPostMutation = 'mutation EditPost($input: EditPostInput!) { editPost(input: $input) { __typename ... on PostActionSuccess { post { id text channelId } } } }';
const deletePostMutation = 'mutation DeletePost($input: DeletePostInput!) { deletePost(input: $input) { __typename } }';

const emptyPost: PostProfile = { id: '', text: '', channelId: '' };
const emptyIdea: IdeaProfile = { id: '', title: '', text: '' };
type JSONRecord = Record<string, unknown>;

abstract class BufferQuery {
  protected abstract readonly contract: QueryDefinition;
  /** Bind the authenticated Buffer client. */
  constructor(protected readonly client: BufferClient) {}
  /** Return the manifest operation contract. */
  definition(): QueryDefinition { return this.contract; }
}

abstract class BufferMutation {
  protected abstract readonly contract: MutationDefinition;
  /** Bind the authenticated Buffer client. */
  constructor(protected readonly client: BufferClient) {}
  /** Return the manifest operation contract. */
  definition(): MutationDefinition { return this.contract; }
  /** Use the stable Dex call ID across attempts. */
  idempotencyKey(callID: CallID): string { return callID; }
}

/** List organizations accessible to this key. */
export class ListOrganizationsOperation extends BufferQuery implements Query<ListOrganizationsInput, OrganizationsList> {
  protected readonly contract = contract.ListOrganizationsDefinition;
  /** Read organization IDs and names. */
  invoke(call: Call, input: ListOrganizationsInput): Promise<QueryAttempt<OrganizationsList>>;
  async invoke(call: Call): Promise<QueryAttempt<OrganizationsList>> {
    return query<OrganizationsList>(this.client, call, 'listOrganizations', listOrganizationsQuery, {},
      { organizations: [] }, 'listed', data => ({ organizations: records(record(data.account).organizations).map(organization) }));
  }
}

/** List the channels in an organization. */
export class ListChannelsOperation extends BufferQuery implements Query<ListChannelsInput, ChannelsList> {
  protected readonly contract = contract.ListChannelsDefinition;
  /** Read channel IDs, names, and services. */
  async invoke(call: Call, input: ListChannelsInput): Promise<QueryAttempt<ChannelsList>> {
    const empty: ChannelsList = { channels: [] };
    if (!isValidGraphQLID(input.organizationId)) return queryFailure('listChannels', 'defect', empty, 'VALIDATION');
    return query(this.client, call, 'listChannels', listChannelsQuery, { input: { organizationId: input.organizationId } },
      empty, 'listed', data => ({ channels: records(data.channels).map(channel) }));
  }
}

/** Read one Buffer post by ID. */
export class GetPostOperation extends BufferQuery implements Query<GetPostInput, PostProfile> {
  protected readonly contract = contract.GetPostDefinition;
  /** Read the post and validate its identity. */
  async invoke(call: Call, input: GetPostInput): Promise<QueryAttempt<PostProfile>> {
    if (!isValidGraphQLID(input.postId)) return queryFailure('getPost', 'defect', emptyPost, 'VALIDATION');
    return query(this.client, call, 'getPost', getPostQuery, { input: { id: input.postId } }, emptyPost, 'found', data => {
      if (data.post == null) return undefined;
      const result = post(record(data.post));
      if (result.id !== input.postId) throw new TypeError('unexpected post ID');
      return result;
    }, true);
  }
}

/** Read a page of an organization's posts. */
export class ListPostsOperation extends BufferQuery implements Query<ListPostsInput, PostsList> {
  protected readonly contract = contract.ListPostsDefinition;
  /** Read post summaries and their cursor. */
  async invoke(call: Call, input: ListPostsInput): Promise<QueryAttempt<PostsList>> {
    return queryPage(this.client, call, 'listPosts', listPostsQuery, input, { posts: [], hasNextPage: false }, data => {
      const { nodes, ...info } = page(data.posts);
      return { posts: nodes.map(post), ...info };
    });
  }
}

/** Read a page of an organization's ideas. */
export class ListIdeasOperation extends BufferQuery implements Query<ListIdeasInput, IdeasPage> {
  protected readonly contract = contract.ListIdeasDefinition;
  /** Read idea summaries and their cursor. */
  async invoke(call: Call, input: ListIdeasInput): Promise<QueryAttempt<IdeasPage>> {
    return queryPage(this.client, call, 'listIdeas', listIdeasQuery, input, { ideas: [], hasNextPage: false }, data => {
      const { nodes, ...info } = page(data.ideas);
      return { ideas: nodes.map(idea), ...info };
    });
  }
}

/** Create a text idea with bounded sends after ambiguous outcomes. */
export class CreateIdeaOperation extends BufferMutation implements Mutation<CreateIdeaInput, IdeaProfile> {
  protected readonly contract = contract.CreateIdeaDefinition;
  /** Create an idea with the requested title and text. */
  async invoke(call: Call, input: CreateIdeaInput): Promise<MutationAttempt<IdeaProfile>> {
    const operation = 'createIdea';
    if (!isValidGraphQLID(input.organizationId) || !input.title.trim() || !input.text.trim()) {
      return mutationFailure(operation, 'defect', emptyIdea, 'VALIDATION');
    }
    const result = await dispatch(this.client, call, this.contract, operation, createIdeaMutation,
      { organizationId: input.organizationId, content: { title: input.title, text: input.text } }, emptyIdea,
      unconfirmedIdea);
    if ('kind' in result) return result;
    let created: IdeaProfile;
    try {
      const document = envelope(result.body);
      if (errors(document).length) throw new TypeError('GraphQL rejected the idea');
      created = idea(payload(document, operation));
    } catch {
      return mutationFailure(operation, 'providerRejected', emptyIdea, 'PROVIDER_REJECTION');
    }
    if (created.title !== input.title || created.text !== input.text) {
      return mutationFailure(operation, 'providerRejected', emptyIdea, 'PROTOCOL');
    }
    return newMutationBranch('created', created);
  }
}

/** Add one post to a channel's queue. */
export class CreatePostOperation extends BufferMutation implements Mutation<CreatePostInput, PostProfile> {
  protected readonly contract = contract.CreatePostDefinition;
  /** Queue the post with automatic scheduling. */
  async invoke(call: Call, input: CreatePostInput): Promise<MutationAttempt<PostProfile>> {
    return createPost(this.client, call, this.contract, 'createPost', input, 'addToQueue');
  }
}

/** Create one post for a particular scheduled time. */
export class CreateScheduledPostOperation extends BufferMutation implements Mutation<CreateScheduledPostInput, PostProfile> {
  protected readonly contract = contract.CreateScheduledPostDefinition;
  /** Queue one post at the supplied RFC 3339 timestamp. */
  async invoke(call: Call, input: CreateScheduledPostInput): Promise<MutationAttempt<PostProfile>> {
    return createPost(this.client, call, this.contract, 'createScheduledPost', input, 'customScheduled');
  }
}

/** Create one post for immediate publishing. */
export class PublishPostNowOperation extends BufferMutation implements Mutation<PublishPostNowInput, PostProfile> {
  protected readonly contract = contract.PublishPostNowDefinition;
  /** Submit the post for immediate publishing. */
  async invoke(call: Call, input: PublishPostNowInput): Promise<MutationAttempt<PostProfile>> {
    return createPost(this.client, call, this.contract, 'publishPostNow', input, 'shareNow');
  }
}

/** Replace the text and supplied media of one Buffer post. */
export class EditPostOperation extends BufferMutation implements Mutation<EditPostInput, PostProfile> {
  protected readonly contract = contract.EditPostDefinition;
  /** Replace the selected post's content. */
  async invoke(call: Call, input: EditPostInput): Promise<MutationAttempt<PostProfile>> {
    const operation = 'editPost';
    let fields: JSONRecord;
    try { fields = postFields('id', input.postId, input.text, input.assets); }
    catch { return mutationFailure(operation, 'defect', emptyPost, 'VALIDATION'); }
    const response = await this.client.executeGraphQL(call, editPostMutation, { input: fields });
    return writeFailure(call, response, operation, emptyPost) ?? postResult(response, operation, operation, 'updated');
  }
}

/** Remove one post from Buffer. */
export class DeletePostOperation extends BufferMutation implements Mutation<DeletePostInput, PostDeleteResult> {
  protected readonly contract = contract.DeletePostDefinition;
  /** Remove the post and report the confirmed ID. */
  async invoke(call: Call, input: DeletePostInput): Promise<MutationAttempt<PostDeleteResult>> {
    const operation = 'deletePost';
    const empty = { id: '' };
    if (!isValidGraphQLID(input.postId)) return mutationFailure(operation, 'defect', empty, 'VALIDATION');
    const response = await this.client.executeGraphQL(call, deletePostMutation, { input: { id: input.postId } });
    const failure = writeFailure(call, response, operation, empty);
    if (failure) return failure;
    try {
      const document = envelope(response.body);
      if (errors(document).length || payload(document, operation).__typename !== 'DeletePostSuccess') {
        throw new TypeError('unconfirmed delete');
      }
    } catch { return writeRetry(operation, 'PROTOCOL'); }
    return newMutationBranch('deleted', { id: input.postId });
  }
}

async function queryPage<Output>(client: BufferClient, call: Call, operation: string, statement: string,
  input: ListIdeasInput | ListPostsInput, empty: Output, decode: (data: JSONRecord) => Output): Promise<QueryAttempt<Output>> {
  const first = input.first ?? 0;
  const after = input.after ?? '';
  if (!isValidGraphQLID(input.organizationId) || !Number.isInteger(first) || first < 0 || first > 100 || Buffer.byteLength(after) > 512) {
    return queryFailure(operation, 'defect', empty, 'VALIDATION');
  }
  return query(client, call, operation, statement, { input: { organizationId: input.organizationId }, first: first || 20, after },
    empty, 'listed', decode);
}

async function query<Output>(client: BufferClient, call: Call, operation: string, statement: string, variables: JSONRecord,
  empty: Output, branch: string, decode: (data: JSONRecord) => Output | undefined, hasNotFound = false): Promise<QueryAttempt<Output>> {
  const response = await client.executeGraphQL(call, statement, variables);
  const { status, error, retryAfterMs } = response;
  if (error === 'credential') return queryFailure(operation, 'defect', empty, 'AUTHENTICATION');
  if (error === 'request') return newQueryRetry(failure(operation, 'TRANSPORT'));
  if (status === 429) return newQueryRetry(failure(operation, 'RATE_LIMIT'), retryAfterMs);
  if (status === 408 || status >= 500) return newQueryRetry(failure(operation, 'AVAILABILITY'), retryAfterMs);
  if (status !== 200) return queryFailure(operation, 'providerRejected', empty, 'PROVIDER_REJECTION');
  if (error === 'tooLarge') return queryFailure(operation, 'invalidResponse', empty, 'RESPONSE_TOO_LARGE');
  if (error) return newQueryRetry(failure(operation, 'TRANSPORT'));
  try {
    const document = envelope(response.body);
    const reported = errors(document);
    if (reported.length) {
      const outcome = classifyGraphQLErrors(reported);
      if (outcome === 'graphQLNotFound' && hasNotFound) return queryFailure(operation, 'notFound', empty, 'NOT_FOUND');
      if (outcome === 'rateLimited') return newQueryRetry(failure(operation, 'RATE_LIMIT'), retryAfterMs);
      if (outcome === 'unavailable') return newQueryRetry(failure(operation, 'AVAILABILITY'), retryAfterMs);
      return queryFailure(operation, 'providerRejected', empty, 'PROVIDER_REJECTION');
    }
    const value = decode(record(document.data));
    if (value === undefined) return queryFailure(operation, 'notFound', empty, 'NOT_FOUND');
    return newQueryBranch(branch, value);
  } catch { return queryFailure(operation, 'invalidResponse', empty, 'PROTOCOL'); }
}

async function createPost(client: BufferClient, call: Call, definition: MutationDefinition, operation: string,
  input: CreatePostInput | CreateScheduledPostInput | PublishPostNowInput, mode: string): Promise<MutationAttempt<PostProfile>> {
  let fields: JSONRecord;
  try {
    fields = postFields('channelId', input.channelId, input.text, input.assets);
    if (mode === 'customScheduled') fields.dueAt = utcTimestamp((input as CreateScheduledPostInput).dueAt);
  } catch { return mutationFailure(operation, 'defect', emptyPost, 'VALIDATION'); }
  const response = await dispatch(client, call, definition, operation, createPostMutation,
    { ...fields, mode, schedulingType: 'automatic' }, emptyPost, unconfirmedPost);
  if ('kind' in response) return response;
  return postResult(response, operation, 'createPost', 'created', input.channelId);
}

async function dispatch<Output>(client: BufferClient, call: Call, definition: MutationDefinition, operation: string,
  statement: string, fields: JSONRecord, empty: Output, unconfirmed: (body: Uint8Array) => boolean): Promise<MutationAttempt<Output> | Exchange> {
  const defaultMaxSends = definitionMaxSends(definition);
  const maxSends = call.maxSendsOverride ?? defaultMaxSends;
  let fence: ReturnType<typeof newFence>;
  try { fence = newFence(call, definition.stepDefaults.executeMethodTimeoutMs!, { maxSends: defaultMaxSends }); }
  catch { return mutationFailure(operation, 'defect', empty, 'LOCAL_DEFECT'); }
  const decision = fence.decide();
  if (decision.kind === 'failClosed') return writeRetry(operation, 'TRANSPORT');
  if (decision.kind === 'readBackRequired') return newMutationUncertain(empty, failure(operation, 'TRANSPORT'));
  let response: Exchange;
  try {
    response = await fence.dispatch(signal => client.executeGraphQL(call, statement, { input: fields }, signal));
  } catch { return writeRetry(operation, 'AVAILABILITY'); }
  const { status, error, retryAfterMs } = response;
  if (status === 429 || status === 503) {
    try { await fence.recordCanResend(); }
    catch { return writeRetry(operation, 'AVAILABILITY'); }
    return writeRetry(operation, status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY', retryAfterMs);
  }
  const priorSends = decision.priorSendUpperBound ?? 0;
  if (error || status === 408 || status >= 500 || status === 200 && unconfirmed(response.body)) {
    return priorSends + 1 >= maxSends ? newMutationUncertain(empty, failure(operation, 'TRANSPORT'))
      : writeRetry(operation, 'TRANSPORT');
  }
  if (definiteRefusal(response)) {
    if (priorSends) return writeRetry(operation, 'TRANSPORT');
    try { await fence.recordCanResend(); }
    catch { return writeRetry(operation, 'AVAILABILITY'); }
  }
  return writeFailure(call, response, operation, empty) ?? response;
}

function writeFailure<Output>(call: Call, response: Exchange, operation: string, empty: Output): MutationAttempt<Output> | undefined {
  const { status, error, retryAfterMs } = response;
  if (error === 'credential') return call.context.attempt > 1 ? writeRetry(operation, 'TRANSPORT')
    : mutationFailure(operation, 'defect', empty, 'AUTHENTICATION');
  if (error === 'request') return writeRetry(operation, 'TRANSPORT');
  if (status === 429) return writeRetry(operation, 'RATE_LIMIT', retryAfterMs);
  if (status === 408 || status >= 500) return writeRetry(operation, 'AVAILABILITY', retryAfterMs);
  if (status !== 200) return call.context.attempt === 1 && definiteRefusal(response)
    ? mutationFailure(operation, 'providerRejected', empty, 'PROVIDER_REJECTION') : writeRetry(operation, 'TRANSPORT');
  if (error) return writeRetry(operation, error === 'tooLarge' ? 'RESPONSE_TOO_LARGE' : 'TRANSPORT');
  return undefined;
}

const definiteStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);

function definiteRefusal(response: Exchange): boolean {
  if (!definiteStatuses.has(response.status)) return false;
  try {
    const document = envelope(response.body);
    if (document.success === true || ['data', 'result', 'results'].some(key => nonempty(document[key]))) return false;
    return ['code', 'message', 'error', 'errors', 'errorInfo'].some(key => document[key] !== '' && nonempty(document[key]));
  } catch { return false; }
}

function nonempty(value: unknown): boolean {
  return value != null && (typeof value !== 'object' || Object.keys(value).length > 0);
}

function postResult(response: Exchange, operation: string, field: string, branch: string, channelID = ''): MutationAttempt<PostProfile> {
  try {
    const document = envelope(response.body);
    if (errors(document).length) throw new TypeError('unconfirmed GraphQL result');
    const result = payload(document, field);
    if (result.__typename !== 'PostActionSuccess') throw new TypeError('unconfirmed post');
    const created = post(record(result.post));
    if (channelID && channelID !== created.channelId) throw new TypeError('unexpected channel ID');
    return newMutationBranch(branch, created);
  } catch { return writeRetry(operation, 'PROTOCOL'); }
}

function unconfirmedPost(body: Uint8Array): boolean {
  try {
    const document = envelope(body);
    if (errors(document).length) return false;
    const result = payload(document, 'createPost');
    if (requiredText(result, '__typename') === 'PostActionSuccess') post(record(result.post));
    return false;
  } catch { return true; }
}

function unconfirmedIdea(body: Uint8Array): boolean {
  try {
    const document = envelope(body);
    if (errors(document).length) return false;
    requiredText(payload(document, 'createIdea'), 'id');
    return false;
  } catch { return true; }
}

function postFields(idField: string, id: string, text: string, assets: PostAsset[] | null | undefined): JSONRecord {
  if (!isValidGraphQLID(id) || !text.trim() && !assets?.length) throw new TypeError('ID and text or assets are required');
  return { [idField]: id, text, ...(assets ? { assets: assets.map(assetInput) } : {}) };
}

function assetInput(asset: PostAsset): JSONRecord {
  const url = mediaURL(asset.url);
  const offset = asset.thumbnailOffsetMs;
  if (asset.type === 'image' && !asset.title && offset == null) {
    return { image: { url, ...(asset.thumbnailUrl ? { thumbnailUrl: mediaURL(asset.thumbnailUrl) } : {}) } };
  }
  if (asset.type === 'video' && !asset.title && !asset.thumbnailUrl) {
    if (offset == null) return { video: { url } };
    const offsetMs = decodeSignedInteger(offset);
    if (BigInt(typeof offsetMs === 'number' ? offsetMs : offsetMs.rawJSON) >= 0n) {
      return { video: { url, metadata: { thumbnailOffset: offsetMs } } };
    }
  }
  if (asset.type === 'document' && asset.title?.trim() && offset == null) {
    return { document: { url, title: asset.title, thumbnailUrl: mediaURL(asset.thumbnailUrl ?? '') } };
  }
  throw new TypeError('invalid media asset fields');
}

function mediaURL(value: string): string {
  const url = new URL(value);
  if (!/^https:\/\/[^/]/i.test(value) || !url.host || /^https:\/\/[^/?#]*@/i.test(value) || url.username || url.password || url.search || url.hash || /[\r\n]/.test(value)) {
    throw new TypeError('invalid public media URL');
  }
  return value;
}

function utcTimestamp(value: string): string {
  const parts = /^(\d{4}-\d{2}-\d{2})T(\d{2}:\d{2}:\d{2})(?:[.,](\d+))?(Z|[+-]\d{2}:\d{2})$/.exec(value);
  if (!parts) throw new TypeError('invalid timestamp');
  const local = `${parts[1]}T${parts[2]}`;
  const localTime = new Date(local + 'Z');
  if (Number.isNaN(localTime.valueOf()) || localTime.toISOString().slice(0, 19) !== local) throw new TypeError('invalid date');
  const utc = new Date(local + parts[4]).toISOString().split('.')[0]!;
  const fraction = (parts[3] ?? '').slice(0, 9).replace(/0+$/, '');
  if (utc === '0001-01-01T00:00:00' && !fraction) throw new TypeError('invalid zero timestamp');
  return utc + (fraction ? `.${fraction}` : '') + 'Z';
}

function page(value: unknown): { nodes: JSONRecord[]; endCursor?: string; hasNextPage: boolean } {
  const data = record(value);
  const info = record(data.pageInfo ?? {});
  const end = text(info, 'endCursor');
  const hasNextPage = info.hasNextPage ?? false;
  if (typeof hasNextPage !== 'boolean' || hasNextPage && !end) throw new TypeError('invalid page info');
  return { nodes: records(data.edges).map(edge => record(edge.node)), ...(end ? { endCursor: end } : {}), hasNextPage };
}

function organization(value: JSONRecord): OrganizationIdentity {
  return { id: requiredText(value, 'id'), name: requiredText(value, 'name') };
}
function channel(value: JSONRecord): ChannelProfile {
  return { ...organization(value), service: requiredText(value, 'service') };
}
function post(value: JSONRecord): PostProfile {
  return { id: requiredText(value, 'id'), text: text(value, 'text'), channelId: requiredText(value, 'channelId') };
}
function idea(value: JSONRecord): IdeaProfile {
  const content = record(value.content ?? {});
  return { id: requiredText(value, 'id'), title: text(content, 'title'), text: text(content, 'text') };
}
function envelope(body: Uint8Array): JSONRecord {
  return record(JSON.parse(new TextDecoder('utf-8', { fatal: true }).decode(body)));
}
function payload(document: JSONRecord, field: string): JSONRecord {
  return record(record(document.data)[field]);
}
function errors(document: JSONRecord): unknown[] {
  const values = document.errors ?? [];
  if (!Array.isArray(values)) throw new TypeError('invalid GraphQL errors');
  return values;
}
function record(value: unknown): JSONRecord {
  if (typeof value !== 'object' || value === null || Array.isArray(value)) throw new TypeError('expected an object');
  return value as JSONRecord;
}
function records(value: unknown): JSONRecord[] {
  if (!Array.isArray(value)) throw new TypeError('expected an array');
  return value.map(record);
}
function text(value: JSONRecord, field: string): string {
  const item = value[field] ?? '';
  if (typeof item !== 'string') throw new TypeError('expected text');
  return item;
}
function requiredText(value: JSONRecord, field: string): string {
  const item = text(value, field);
  if (!item) throw new TypeError('required text is empty');
  return item;
}
function failure(operation: string, kind: Failure['kind']): Failure {
  return { provider: 'buffer', operation, kind, message: `Buffer ${operation} failed with ${kind}` };
}
function queryFailure<Output>(operation: string, branch: string, empty: Output, kind: Failure['kind']): QueryAttempt<Output> {
  return newQueryBranch(branch, empty, {}, failure(operation, kind));
}
function mutationFailure<Output>(operation: string, branch: string, empty: Output, kind: Failure['kind']): MutationAttempt<Output> {
  return newMutationBranch(branch, empty, {}, failure(operation, kind));
}
function writeRetry<Output>(operation: string, kind: Failure['kind'], delay = 0): MutationAttempt<Output> {
  return newMutationRetry(failure(operation, kind), delay);
}
