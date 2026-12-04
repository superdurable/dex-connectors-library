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
  GetPostDefinition,
  GetUserDefinition,
  SearchRecentPostsDefinition,
} from './generated/definitions.js';
import type {
  Config,
  Credentials,
  PostMetadata,
  GetPostInput,
  GetUserInput,
  UserMetadata,
  PostPage,
  SearchRecentPostsInput,
} from './generated/models.js';

const defaultBaseURL = 'https://api.x.com/2';
const emptyPost = (): PostMetadata => ({ id: '', text: '' });

/** Injectable provider sender for tests and local applications. */
export interface XClientOptions {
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

/** Authenticated X REST API v2 client for post metadata. */
export class XClient {
  private readonly baseURL: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly send: (request: ProviderRequest) => Promise<ProviderResponse>;

  /** Validate provider configuration without contacting X. */
  constructor(
    config: Config,
    private readonly credentials: CredentialProvider<Credentials>,
    options: XClientOptions = {},
  ) {
    if (!config || !credentials) throw new TypeError('X configuration and credentials are required');
    this.baseURL = validateBaseURL(config.baseUrl || defaultBaseURL);
    this.timeoutMs = config.timeoutMs || 15_000;
    this.maxResponseBytes = config.maxResponseBytes || 1_048_576;
    if (
      !Number.isSafeInteger(this.timeoutMs) ||
      this.timeoutMs <= 0 ||
      !Number.isSafeInteger(this.maxResponseBytes) ||
      this.maxResponseBytes <= 0
    )
      throw new TypeError('X request limits must be positive integers');
    this.send = options.send ?? sendProviderRequest;
  }

  /** Bind the getPost Query. */ getPost(): GetPostOperation {
    return new GetPostOperation(this);
  }

  /** Bind a public profile query. */ getUser(): GetUserOperation {
    return new GetUserOperation(this);
  }
  /** Bind the recent Post search. */ searchRecentPosts(): SearchRecentPostsOperation {
    return new SearchRecentPostsOperation(this);
  }

  /** Resolve the token and send one bounded post lookup. */
  async get(call: Call, postID: string): Promise<Exchange> {
    return this.request(call, `/tweets/${encodeURIComponent(postID)}`);
  }

  /** Request public profile metadata for a username. */
  async getProfile(call: Call, username: string): Promise<Exchange> {
    return this.request(call, `/users/by/username/${encodeURIComponent(username)}`);
  }

  /** Request one bounded page with the query and optional cursor. */
  async getSearchPage(call: Call, input: SearchRecentPostsInput): Promise<Exchange> {
    const parameters = new URLSearchParams();
    if (input.maxResults) parameters.set('max_results', String(input.maxResults));
    if (input.nextToken) parameters.set('next_token', input.nextToken);
    parameters.set('query', input.query);
    const query = parameters.toString().replace(/%7E/g, '~').replace(/\*/g, '%2A');
    return this.request(call, `/tweets/search/recent?${query}`);
  }

  private async request(call: Call, path: string): Promise<Exchange> {
    let token: string;
    try {
      const credentials = await this.credentials.resolve(call, call.context.cancellationSignal);
      token = credentials.accessToken instanceof SecretString ? credentials.accessToken.reveal() : '';
    } catch {
      return emptyExchange('credential');
    }
    if (!token || !isHeaderSafeCredential(token)) return emptyExchange('credential');
    const request: ProviderRequest = {
      url: `${this.baseURL}${path}`,
      method: 'GET',
      headers: { Accept: 'application/json', Authorization: `Bearer ${token}` },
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
    if (Buffer.from(response.body).includes(token))
      return { ...emptyExchange('credential'), status: response.status, retryAfterMs };
    return { status: response.status, body: response.body, retryAfterMs };
  }
}

/** Read one Post's ID and text. */
export class GetPostOperation implements Query<GetPostInput, PostMetadata> {
  /** Bind the provider client. */ constructor(private readonly client: XClient) {}
  /** Return the generated Query contract. */ definition(): QueryDefinition {
    return GetPostDefinition;
  }
  /** Classify provider outcomes consistently with the Go implementation. */
  async invoke(call: Call, input: GetPostInput): Promise<QueryAttempt<PostMetadata>> {
    if (!isValidPostID(input?.postId))
      return terminal('getPost', emptyPost(), 'defect', 'VALIDATION', 'Post ID must be 1–20 decimal digits');
    const exchange = await this.client.get(call, input.postId);
    const outcome = httpOutcome(exchange, 'getPost', emptyPost());
    if (outcome) return outcome;
    const post = decodePost(exchange.body, input.postId);
    if (post === 'notFound')
      return terminal('getPost', emptyPost(), 'notFound', 'NOT_FOUND', 'X did not expose the Post');
    if (post === 'providerRejected')
      return terminal(
        'getPost',
        emptyPost(),
        'providerRejected',
        'PROVIDER_REJECTION',
        'X denied access to the Post',
      );
    if (!post)
      return terminal('getPost', emptyPost(), 'invalidResponse', 'PROTOCOL', 'X returned invalid Post JSON');
    return newQueryBranch('found', post);
  }
}

function isValidPostID(value: unknown): value is string {
  return typeof value === 'string' && /^[1-9][0-9]{0,19}$/.test(value);
}
function emptyExchange(error: NonNullable<Exchange['error']>): Exchange {
  return { status: 0, body: new Uint8Array(), retryAfterMs: 0, error };
}
function failure(operation: string, kind: Failure['kind'], message: string): Failure {
  return { provider: 'x-twitter', operation, kind, message };
}
function terminal<O>(
  operation: string,
  empty: O,
  branch: string,
  kind: Failure['kind'],
  message: string,
): QueryAttempt<O> {
  return newQueryBranch(branch, empty, {}, failure(operation, kind, message));
}
function httpOutcome<O>(exchange: Exchange, operation: string, empty: O): QueryAttempt<O> | undefined {
  if (exchange.error === 'credential')
    return terminal(operation, empty, 'defect', 'AUTHENTICATION', 'X credentials are unavailable or invalid');
  if (exchange.error === 'request') return newQueryRetry(failure(operation, 'TRANSPORT', 'X request failed'));
  if (exchange.status === 429)
    return newQueryRetry(
      failure(operation, 'RATE_LIMIT', 'X rate limited the request'),
      exchange.retryAfterMs,
    );
  if (exchange.status === 408 || exchange.status >= 500)
    return newQueryRetry(
      failure(operation, 'AVAILABILITY', 'X is temporarily unavailable'),
      exchange.retryAfterMs,
    );
  if (exchange.status === 404 && operation !== 'searchRecentPosts')
    return terminal(operation, empty, 'notFound', 'NOT_FOUND', 'X did not expose the requested resource');
  if (exchange.status !== 200)
    return terminal(
      operation,
      empty,
      'providerRejected',
      'PROVIDER_REJECTION',
      `X rejected HTTP ${exchange.status}`,
    );
  if (exchange.error === 'tooLarge')
    return terminal(
      operation,
      empty,
      'invalidResponse',
      'RESPONSE_TOO_LARGE',
      'X response exceeded the configured limit',
    );
  return undefined;
}
function header(headers: ProviderResponse['headers'], name: string): string {
  const entry = Object.entries(headers).find(([key]) => key.toLowerCase() === name.toLowerCase())?.[1];
  return Array.isArray(entry) ? (entry[0] ?? '') : (entry ?? '');
}
function isObject(value: unknown): value is Record<string, unknown> {
  return typeof value === 'object' && value !== null && !Array.isArray(value);
}
type PostProblem = 'notFound' | 'providerRejected';
const problemTypePrefixes = ['https://api.x.com/2/problems/', 'https://api.twitter.com/2/problems/'];
/** Return the final segment of an api.x.com or legacy api.twitter.com problem type. */
function problemType(value: string): string {
  const prefix = problemTypePrefixes.find((candidate) => value.startsWith(candidate));
  return prefix ? value.slice(prefix.length) : '';
}
function fields(value: unknown): Record<string, unknown> {
  if (value == null) return {};
  if (!isObject(value)) throw new TypeError('X response object expected');
  return Object.fromEntries(Object.entries(value).map(([name, field]) => [name.toLowerCase(), field]));
}
function textField(value: unknown): string {
  if (value == null) return '';
  if (typeof value !== 'string') throw new TypeError('X string expected');
  return value;
}
function lookupData(body: Uint8Array, user: boolean): Record<string, unknown> | PostProblem | undefined {
  const raw = fields(JSON.parse(Buffer.from(body).toString('utf8')));
  const errors: unknown = raw.errors ?? [];
  if (!Array.isArray(errors)) return undefined;
  const problems = errors.map((entry) => problemType(textField(fields(entry).type)));
  if (raw.data != null) return fields(raw.data);
  let denied = false;
  for (const problem of problems) {
    if (problem === 'resource-not-found') return 'notFound';
    if (problem === 'not-authorized-for-resource' || problem === 'client-forbidden') {
      if (user) return 'providerRejected';
      denied = true;
    }
  }
  return denied ? 'providerRejected' : undefined;
}
function decodePost(body: Uint8Array, postID: string): PostMetadata | PostProblem | undefined {
  try {
    const data = lookupData(body, false);
    if (!isObject(data)) return data;
    const text = textField(data.text);
    if (data.id === postID && /[^\p{White_Space}]/u.test(text)) return { id: postID, text };
  } catch {
    return undefined;
  }
  return undefined;
}
function decodeUser(body: Uint8Array, username: string): UserMetadata | PostProblem | undefined {
  try {
    const data = lookupData(body, true);
    if (!isObject(data)) return data;
    const name = textField(data.name);
    const handle = textField(data.username);
    if (
      !isValidPostID(data.id) ||
      !/[^\p{White_Space}]/u.test(name) ||
      handle.length !== username.length ||
      handle.toLowerCase().replace(/ſ/g, 's') !== username.toLowerCase()
    )
      return undefined;
    return { id: data.id, name, username: handle };
  } catch {
    return undefined;
  }
}
function decodePage(body: Uint8Array): PostPage | undefined {
  try {
    const document = fields(
      JSON.parse(
        Buffer.from(body).toString('utf8'),
        (key: string, value: unknown, context?: { source?: string }) => {
          if (
            key.toLowerCase() === 'result_count' &&
            typeof value === 'number' &&
            context?.source &&
            !/^-?[0-9]+$/.test(context.source)
          )
            return NaN;
          return value;
        },
      ),
    );
    if (document.meta == null) return undefined;
    const meta = fields(document.meta);
    const items: unknown = document.data ?? [];
    if (!Array.isArray(items) || items.length !== (meta.result_count ?? 0)) return undefined;
    const data: PostMetadata[] = [];
    for (const item of items) {
      const row = fields(item);
      const text = textField(row.text);
      if (!isValidPostID(row.id) || !/[^\p{White_Space}]/u.test(text)) return undefined;
      data.push({ id: row.id, text });
    }
    const nextToken = textField(meta.next_token);
    return nextToken ? { data, nextToken } : { data };
  } catch {
    return undefined;
  }
}

/** Fetch a public X user profile by handle. */
export class GetUserOperation implements Query<GetUserInput, UserMetadata> {
  /** Bind the provider client. */ constructor(private readonly client: XClient) {}
  /** Return the generated lookup definition. */ definition(): QueryDefinition {
    return GetUserDefinition;
  }
  /** Return a public profile or the provider's missing or restricted outcome. */
  async invoke(call: Call, input: GetUserInput): Promise<QueryAttempt<UserMetadata>> {
    const empty: UserMetadata = { id: '', name: '', username: '' };
    if (
      typeof input?.username !== 'string' ||
      input.username.length < 1 ||
      input.username.length > 15 ||
      /[^A-Za-z0-9_]/.test(input.username)
    )
      return terminal('getUser', empty, 'defect', 'VALIDATION', 'X username is invalid');
    const exchange = await this.client.getProfile(call, input.username);
    const outcome = httpOutcome(exchange, 'getUser', empty);
    if (outcome) return outcome;
    const user = decodeUser(exchange.body, input.username);
    if (!user)
      return terminal('getUser', empty, 'invalidResponse', 'PROTOCOL', 'X returned invalid user JSON');
    if (typeof user === 'string')
      return terminal(
        'getUser',
        empty,
        user,
        user === 'notFound' ? 'NOT_FOUND' : 'PROVIDER_REJECTION',
        'X did not expose the user',
      );
    return newQueryBranch('found', user);
  }
}

/** Search public Posts from the last seven days. */
export class SearchRecentPostsOperation implements Query<SearchRecentPostsInput, PostPage> {
  /** Bind the provider client. */ constructor(private readonly client: XClient) {}
  /** Return the generated search definition. */ definition(): QueryDefinition {
    return SearchRecentPostsDefinition;
  }
  /** Return one ordered page and an optional continuation token. */
  async invoke(call: Call, input: SearchRecentPostsInput): Promise<QueryAttempt<PostPage>> {
    const empty: PostPage = { data: [] };
    const limit = input?.maxResults ?? 0;
    const token = input?.nextToken ?? '';
    if (
      typeof input?.query !== 'string' ||
      !/[^\p{White_Space}]/u.test(input.query) ||
      Buffer.byteLength(input.query) > 4096 ||
      !Number.isInteger(limit) ||
      (limit !== 0 && (limit < 10 || limit > 100)) ||
      typeof token !== 'string' ||
      Buffer.byteLength(token) > 2048
    )
      return terminal(
        'searchRecentPosts',
        empty,
        'defect',
        'VALIDATION',
        'X search query or pagination is invalid',
      );
    const exchange = await this.client.getSearchPage(call, input);
    const outcome = httpOutcome(exchange, 'searchRecentPosts', empty);
    if (outcome) return outcome;
    const result = decodePage(exchange.body);
    if (!result)
      return terminal(
        'searchRecentPosts',
        empty,
        'invalidResponse',
        'PROTOCOL',
        'X returned invalid search JSON',
      );
    return newQueryBranch('found', result);
  }
}
