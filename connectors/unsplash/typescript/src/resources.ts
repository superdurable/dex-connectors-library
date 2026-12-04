// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { newQueryBranch, newQueryRetry, type Call, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { decodePhoto, encodeGoPath, encodeGoQueryValue, failed, goInteger, goString, httpsURL, isObject, nested, rejectionKind, validCount, type Client } from './client.js';
import { ListPhotosDefinition, GetRandomPhotoDefinition, SearchCollectionsDefinition, ListCollectionsDefinition, GetCollectionDefinition, ListCollectionPhotosDefinition, GetUserDefinition, ListUserPhotosDefinition, SearchUsersDefinition, ListTopicsDefinition, GetTopicDefinition, ListTopicPhotosDefinition } from './generated/definitions.js';
import type { Collection, CollectionList, CollectionPage, GetCollectionInput, GetRandomPhotoInput, GetTopicInput, GetUserInput, ListCollectionPhotosInput, ListCollectionsInput, ListPhotosInput, ListTopicPhotosInput, ListTopicsInput, ListUserPhotosInput, Photo, PhotoList, SearchCollectionsInput, SearchUsersInput, Topic, TopicList, User, UserPage } from './generated/models.js';

type PublicOutput = Collection | CollectionList | CollectionPage | Photo | PhotoList | Topic | TopicList | User | UserPage;

class ResourceQuery<Input, Output extends PublicOutput> implements Query<Input, Output> {
  constructor(private readonly client: Client, private readonly contract: QueryDefinition,
    private readonly happy: string, private readonly empty: Output,
    private readonly path: (input: Input) => string, private readonly decode: (wire: unknown) => Output) {}

  /** Return the generated operation contract. */
  definition(): QueryDefinition { return this.contract; }

  /** Validate the input, send one GET, and classify the response. */
  async invoke(call: Call, input: Input): Promise<QueryAttempt<Output>> {
    const operation = this.contract.operation.operationId;
    let path: string;
    try { path = this.path(input); }
    catch { return failed(operation, 'defect', this.empty, 'VALIDATION', 'Unsplash request input is invalid'); }
    const exchange = await this.client.get(call, operation, path);
    if ('retry' in exchange) return newQueryRetry(exchange.failure, exchange.retryAfterMs);
    if ('branch' in exchange) return newQueryBranch(exchange.branch, this.empty, {}, exchange.failure);
    const { status, body } = exchange.response;
    if (status === 404) return failed(operation, 'notFound', this.empty, 'NOT_FOUND', 'Unsplash resource was not found');
    if (status !== 200) return failed(operation, 'providerRejected', this.empty, rejectionKind(status), `Unsplash rejected the request with HTTP ${status}`);
    try {
      const wire: unknown = JSON.parse(new TextDecoder('utf-8', { fatal: true }).decode(body),
        (_key, value: unknown, context?: { source?: string }) => typeof value === 'number' && context?.source
          ? new NumberToken(context.source) : value);
      return newQueryBranch(this.happy, this.decode(wire), {});
    } catch { return failed(operation, 'invalidResponse', this.empty, 'PROTOCOL', 'Unsplash returned an invalid response'); }
  }
}

const emptyPhoto: Photo = { id: '', htmlUrl: '', regularUrl: '', photographerName: '', photographerURL: '' };
const emptyCollection: Collection = { id: '', title: '', htmlUrl: '', totalPhotos: 0 };
const emptyTopic: Topic = { id: '', slug: '', title: '', htmlUrl: '' };
const emptyUser: User = { id: '', username: '', name: '', htmlUrl: '' };

export function resourceID(value: string): string {
  if (!value || value.trim() !== value || /[/?&#]/.test(value)) throw new Error('invalid resource identity');
  return encodeGoPath(value);
}

function paging(page: number | undefined, perPage: number | undefined): Record<string, string> {
  if (!validCount(page, 0, Infinity) || !validCount(perPage, 0, 30)) throw new Error('invalid pagination');
  return { ...(page ? { page: String(page) } : {}), ...(perPage ? { per_page: String(perPage) } : {}) };
}

function withQuery(path: string, parameters: Record<string, string>): string {
  const search = Object.keys(parameters).sort().map(name => name + '=' + encodeGoQueryValue(parameters[name]!)).join('&');
  return search ? path + '?' + search : path;
}

function searchPath(path: string, query: string, page?: number, perPage?: number): string {
  if (!query.trim()) throw new Error('search phrase is required');
  return withQuery(path, { ...paging(page, perPage), query });
}

function orderedPhotoPath(input: ListPhotosInput): string {
  const order = input.orderBy ?? '';
  if (!['', 'latest', 'oldest', 'popular'].includes(order)) throw new Error('invalid photo order');
  return withQuery('/photos', { ...paging(input.page, input.perPage), ...(order ? { order_by: order } : {}) });
}

function randomPhotoPath(input: GetRandomPhotoInput): string {
  const orientation = input.orientation ?? '';
  if (!['', 'landscape', 'portrait', 'squarish'].includes(orientation)) throw new Error('invalid orientation');
  return withQuery('/photos/random', { ...(orientation ? { orientation } : {}), ...(input.query ? { query: input.query } : {}) });
}

function items<Output>(value: unknown, decode: (entry: unknown) => Output): Output[] {
  if (!Array.isArray(value)) throw new Error('expected a list');
  return value.map(decode);
}

function object(value: unknown): Record<string, unknown> {
  if (!isObject(value)) throw new Error('expected an object');
  return value;
}

function htmlURL(value: Record<string, unknown>): string {
  const url = goString(nested(value.links).html);
  if (!httpsURL(url)) throw new Error('invalid attribution URL');
  return url;
}

class NumberToken {
  constructor(readonly source: string) {}
  toJSON(): string { return this.source; }
}

function wireInteger(value: unknown): number {
  return goInteger(value instanceof NumberToken && /^-?\d+$/.test(value.source) ? Number(value.source) : value);
}

function collection(value: unknown): Collection {
  const wire = object(value);
  const id = wire.id instanceof NumberToken ? wire.id.source
    : typeof wire.id === 'string' ? wire.id
    : JSON.stringify(wire.id) ?? '';
  const title = goString(wire.title);
  const totalPhotos = wireInteger(wire.total_photos);
  if (!id || !title || totalPhotos < 0) throw new Error('invalid collection');
  const description = wire.description == null ? undefined : goString(wire.description);
  return { id, title, totalPhotos, htmlUrl: htmlURL(wire), ...(description === undefined ? {} : { description }) };
}

function counts(wire: Record<string, unknown>): { total: number; totalPages: number } {
  const total = wireInteger(wire.total);
  const totalPages = wireInteger(wire.total_pages);
  if (total < 0 || totalPages < 0) throw new Error('invalid search counts');
  return { total, totalPages };
}

function user(value: unknown): User {
  const wire = object(value);
  const id = goString(wire.id), username = goString(wire.username), name = goString(wire.name);
  if (!id || !username || !name) throw new Error('invalid profile');
  return { id, username, name, htmlUrl: htmlURL(wire) };
}

function topic(value: unknown): Topic {
  const wire = object(value);
  const id = goString(wire.id), slug = goString(wire.slug), title = goString(wire.title);
  if (!id || !slug || !title) throw new Error('invalid topic');
  return { id, slug, title, htmlUrl: htmlURL(wire) };
}

function collectionPage(value: unknown): CollectionPage {
  const wire = object(value);
  return { ...counts(wire), collections: items(wire.results, collection) };
}

function userPage(value: unknown): UserPage {
  const wire = object(value);
  return { ...counts(wire), users: items(wire.results, user) };
}

/** List photos from the public editorial feed. */
export class ListPhotosOperation extends ResourceQuery<ListPhotosInput, PhotoList> {
  /** Bind the operation to an authenticated client. */
  constructor(client: Client) {
    super(client, ListPhotosDefinition, 'listed', { photos: [] },
      orderedPhotoPath, value => ({ photos: items(value, decodePhoto) }));
  }
}

/** Read one randomly selected public photo. */
export class GetRandomPhotoOperation extends ResourceQuery<GetRandomPhotoInput, Photo> {
  /** Bind the operation to an authenticated client. */
  constructor(client: Client) {
    super(client, GetRandomPhotoDefinition, 'found', emptyPhoto,
      randomPhotoPath, decodePhoto);
  }
}

/** Search public photo collections. */
export class SearchCollectionsOperation extends ResourceQuery<SearchCollectionsInput, CollectionPage> {
  /** Bind the operation to an authenticated client. */
  constructor(client: Client) {
    super(client, SearchCollectionsDefinition, 'searched', { total: 0, totalPages: 0, collections: [] },
      input => searchPath('/search/collections', input.query, input.page, input.perPage), collectionPage);
  }
}

/** List public photo collections. */
export class ListCollectionsOperation extends ResourceQuery<ListCollectionsInput, CollectionList> {
  /** Bind the operation to an authenticated client. */
  constructor(client: Client) {
    super(client, ListCollectionsDefinition, 'listed', { collections: [] },
      input => withQuery('/collections', paging(input.page, input.perPage)), value => ({ collections: items(value, collection) }));
  }
}

/** Read one public photo collection. */
export class GetCollectionOperation extends ResourceQuery<GetCollectionInput, Collection> {
  /** Bind the operation to an authenticated client. */
  constructor(client: Client) {
    super(client, GetCollectionDefinition, 'found', emptyCollection,
      input => `/collections/${resourceID(input.id)}`, collection);
  }
}

/** List photos in a public collection. */
export class ListCollectionPhotosOperation extends ResourceQuery<ListCollectionPhotosInput, PhotoList> {
  /** Bind the operation to an authenticated client. */
  constructor(client: Client) {
    super(client, ListCollectionPhotosDefinition, 'listed', { photos: [] },
      input => withQuery(`/collections/${resourceID(input.id)}/photos`, paging(input.page, input.perPage)), value => ({ photos: items(value, decodePhoto) }));
  }
}

/** Read a public photographer profile. */
export class GetUserOperation extends ResourceQuery<GetUserInput, User> {
  /** Bind the operation to an authenticated client. */
  constructor(client: Client) {
    super(client, GetUserDefinition, 'found', emptyUser,
      input => `/users/${resourceID(input.username)}`, user);
  }
}

/** List a photographer's public photos. */
export class ListUserPhotosOperation extends ResourceQuery<ListUserPhotosInput, PhotoList> {
  /** Bind the operation to an authenticated client. */
  constructor(client: Client) {
    super(client, ListUserPhotosDefinition, 'listed', { photos: [] },
      input => withQuery(`/users/${resourceID(input.username)}/photos`, paging(input.page, input.perPage)), value => ({ photos: items(value, decodePhoto) }));
  }
}

/** Search public photographer profiles. */
export class SearchUsersOperation extends ResourceQuery<SearchUsersInput, UserPage> {
  /** Bind the operation to an authenticated client. */
  constructor(client: Client) {
    super(client, SearchUsersDefinition, 'searched', { total: 0, totalPages: 0, users: [] },
      input => searchPath('/search/users', input.query, input.page, input.perPage), userPage);
  }
}

/** List public Unsplash topics. */
export class ListTopicsOperation extends ResourceQuery<ListTopicsInput, TopicList> {
  /** Bind the operation to an authenticated client. */
  constructor(client: Client) {
    super(client, ListTopicsDefinition, 'listed', { topics: [] },
      input => withQuery('/topics', paging(input.page, input.perPage)), value => ({ topics: items(value, topic) }));
  }
}

/** Read a public topic by its ID or slug. */
export class GetTopicOperation extends ResourceQuery<GetTopicInput, Topic> {
  /** Bind the operation to an authenticated client. */
  constructor(client: Client) {
    super(client, GetTopicDefinition, 'found', emptyTopic,
      input => `/topics/${resourceID(input.id)}`, topic);
  }
}

/** List public photos for one topic. */
export class ListTopicPhotosOperation extends ResourceQuery<ListTopicPhotosInput, PhotoList> {
  /** Bind the operation to an authenticated client. */
  constructor(client: Client) {
    super(client, ListTopicPhotosDefinition, 'listed', { photos: [] },
      input => withQuery(`/topics/${resourceID(input.id)}/photos`, paging(input.page, input.perPage)), value => ({ photos: items(value, decodePhoto) }));
  }
}
