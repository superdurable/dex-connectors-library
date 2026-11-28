// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { z } from 'zod';
import { SecretString, type Call, type ConnectionRef, type CredentialProvider, type Failure, type Query, type QueryAttempt, type QueryDefinition, type QueryResult, type QueryStep, type QueryStepConfig, newQueryBranch, newQueryRetry, defaultConnectorStepExecuteRetryPolicy } from '@superdurable/connectors-sdk';
import type { StepTarget } from '@superdurable/dex';
import { AddressRefusal, BodyTooLargeError, MaxErrorBodyBytes, isHeaderSafeCredential, parseRetryAfter, readErrorTokens, sendProviderRequest, validateBaseURL } from '@superdurable/connectors-sdk/providerhttp';
import type { LoadedProject } from '@superdurable/connectors-sdk/projectconfig';
import type { GetTopHeadlinesInput, ListSourcesInput, SourcesPage, Config, Credentials } from './generated/models.js';
import { GetTopHeadlinesInputSchema, ListSourcesInputSchema } from './generated/models.js';
import { Connection as GeneratedConnection } from './generated/connection.js';
import {
  type GetTopHeadlinesStepConfig as GeneratedHeadlinesConfig, type ListSourcesStepConfig as GeneratedSourcesConfig,
  newGetTopHeadlinesStep as buildHeadlinesStep, newListSourcesStep as buildSourcesStep,
  newSearchArticlesStep as newGeneratedSearchArticlesStep,
} from './generated/steps.js';
import {
  ConnectorID, SearchArticlesBranchSearched, SearchArticlesBranchProviderRejected,
  SearchArticlesBranchInvalidResponse, SearchArticlesBranchDefect,
  GetTopHeadlinesDefinition, ListSourcesDefinition, GetTopHeadlinesBranchFound, ListSourcesBranchListed,
  SearchArticlesDefinition as GeneratedSearchArticlesDefinition,
} from './generated/definitions.js';
export {
  ConnectorID, SearchArticlesBranchSearched, SearchArticlesBranchProviderRejected,
  SearchArticlesBranchInvalidResponse, SearchArticlesBranchDefect, SearchArticlesMetadata,
  GetTopHeadlinesDefinition, ListSourcesDefinition, GetTopHeadlinesBranch, ListSourcesBranch,
  GetTopHeadlinesMetadata, ListSourcesMetadata,
} from './generated/definitions.js';
export type { GetTopHeadlinesInput, ListSourcesInput, SourcesPage, Config, Credentials } from './generated/models.js';

/** Supported NewsAPI article fields. */
export const SearchInFields = ['title', 'description', 'content'] as const;
/** Supported two-letter language codes. */
export const Languages = ['ar', 'de', 'en', 'es', 'fr', 'he', 'it', 'nl', 'no', 'pt', 'ru', 'sv', 'ud', 'zh'] as const;
/** Supported result ordering. */
export const SortOrders = ['publishedAt', 'relevancy', 'popularity'] as const;

export type { NewsSource } from './generated/models.js';
export { SearchArticlesInputSchema, GetTopHeadlinesInputSchema, ListSourcesInputSchema, SourcesPageSchema } from './generated/models.js';

/** One page request to NewsAPI's everything endpoint. */
export interface SearchArticlesInput {
  /** Keyword expression, at most 500 Unicode characters. */ query?: string;
  /** Article fields searched; empty searches all. */ searchIn?: readonly string[];
  /** At most 20 provider source IDs. */ sources?: readonly string[];
  /** Included domain names. */ domains?: readonly string[];
  /** Excluded domain names. */ excludeDomains?: readonly string[];
  /** Oldest date or ISO 8601 time. */ from?: string;
  /** Newest date or ISO 8601 time. */ to?: string;
  /** NewsAPI language code. */ language?: string;
  /** Provider result order. */ sortBy?: string;
  /** Results per page, 1 through 100; zero uses the provider default. */ pageSize?: number;
  /** One-based page; zero selects the first page. */ page?: number;
}

/** NewsAPI publisher identity. */
export interface ArticleSource { /** Source ID or null when absent. */ id: string | null; /** Publisher name. */ name: string }
/** One provider article; nullable fields preserve NewsAPI nulls. */
export interface Article {
  /** Publisher. */ source: ArticleSource;
  /** Byline. */ author: string | null;
  /** Untrusted headline; escape before HTML rendering. */ title: string;
  /** Untrusted summary; escape before HTML rendering. */ description: string | null;
  /** Publisher article URL. */ url: string;
  /** Lead image URL, if supplied. */ urlToImage: string | null;
  /** UTC publication time in RFC 3339 form. */ publishedAt: string;
  /** Untrusted body excerpt; escape before HTML rendering. */ content: string | null;
}
/** One page of matching articles. */
export interface ArticlePage {
  /** Count reported by NewsAPI across all pages. */ totalResults: number;
  /** Articles on this page, possibly empty. */ articles: Article[];
  /** One-based page number. */ page: number;
  /** Whether NewsAPI reports more matches after this page. */ hasMore: boolean;
}

const articleSourceSchema = z.object({ id: z.string().nullable(), name: z.string() });
const articleSchema = z.object({
  source: articleSourceSchema, author: z.string().nullable(), title: z.string(), description: z.string().nullable(),
  url: z.string(), urlToImage: z.string().nullable().optional(), publishedAt: z.iso.datetime({ offset: true }), content: z.string().nullable(),
});
const wireArticleSchema = z.object({
  source: z.object({ id: z.string().nullable().optional(), name: z.string().nullable().optional() }).nullable().optional(),
  author: z.string().nullable().optional(), title: z.string().nullable().optional(),
  description: z.string().nullable().optional(), url: z.string().nullable().optional(),
  urlToImage: z.string().nullable().optional(), publishedAt: z.iso.datetime({ offset: true }).nullable().optional(),
  content: z.string().nullable().optional(),
});
/** Runtime result validator for mock fixtures and provider responses. */
export const ArticlePageSchema: z.ZodType<ArticlePage> = z.object({
  totalResults: z.number().int().nonnegative(), articles: z.array(articleSchema.transform(article => ({ ...article, urlToImage: article.urlToImage ?? null }))),
  page: z.number().int().positive(), hasMore: z.boolean(),
});

/** Manifest-defined operation routes and Dex Execute defaults. */
export const SearchArticlesDefinition: QueryDefinition = {
  ...GeneratedSearchArticlesDefinition,
  stepDefaults: { ...GeneratedSearchArticlesDefinition.stepDefaults, executeRetry: defaultConnectorStepExecuteRetryPolicy() },
};

const emptyPage: ArticlePage = { totalResults: 0, articles: [], page: 0, hasMore: false };
const documentedCodes = new Set(['apiKeyExhausted', 'rateLimited', 'unexpectedError', 'maximumResultsReached', 'apiKeyDisabled', 'apiKeyInvalid', 'apiKeyMissing', 'parameterInvalid', 'parametersMissing', 'sourcesTooMany', 'sourceDoesNotExist']);
const authenticationCodes = new Set(['apiKeyDisabled', 'apiKeyInvalid', 'apiKeyMissing']);
const parameterCodes = new Set(['parameterInvalid', 'parametersMissing', 'sourcesTooMany', 'sourceDoesNotExist']);

function receipt(call: Call) { return { callId: call.id, provider: ConnectorID, observedAt: new Date().toISOString() }; }
class NewsAPIQuery<Input, Output> implements Query<Input, Output> {
  private readonly baseUrl: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;

  /** Validate local configuration without making a provider request. */
  constructor(
    config: Config, private readonly credentials: CredentialProvider<Credentials>,
    private readonly queryDefinition: QueryDefinition, private readonly path: string,
    private readonly happyBranch: string, private readonly empty: () => Output,
    private readonly encode: (input: Input) => URLSearchParams,
    private readonly decode: (body: Uint8Array, input: Input) => Output,
  ) {
    if (!credentials) throw new TypeError('NewsAPI credential source is required');
    this.baseUrl = validateBaseURL(config.baseUrl || 'https://newsapi.org/v2');
    this.timeoutMs = config.timeoutMs || 15_000;
    this.maxResponseBytes = config.maxResponseBytes || 2_097_152;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs < 0) throw new TypeError('configuration timeout cannot be negative');
    if (!Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes < 0) throw new TypeError('configuration maxResponseBytes cannot be negative');
  }

  /** Return stable operation metadata for generated Step factories. */
  definition(): QueryDefinition { return this.queryDefinition; }

  /** Validate, send once, and classify one provider attempt. */
  async invoke(call: Call, input: Input): Promise<QueryAttempt<Output>> {
    let query: URLSearchParams;
    try { query = this.encode(input); }
    catch (error) { return this.failedBranch(call, SearchArticlesBranchDefect, 'VALIDATION', error instanceof Error ? error.message : 'NewsAPI search input is invalid'); }
    let resolved: Credentials;
    try { resolved = await this.credentials.resolve(call, call.context.cancellationSignal); }
    catch { return this.failedBranch(call, SearchArticlesBranchDefect, 'AUTHENTICATION', 'connection credentials are unavailable'); }
    if (!(resolved.apiKey instanceof SecretString) || !isHeaderSafeCredential(resolved.apiKey.reveal())) {
      return this.failedBranch(call, SearchArticlesBranchDefect, 'AUTHENTICATION', 'connection credentials are invalid');
    }
    try {
      const response = await sendProviderRequest({
        url: `${this.baseUrl}${this.path}${query.size ? '?' + query.toString() : ''}`, method: 'GET',
        headers: { 'X-Api-Key': resolved.apiKey.reveal(), Accept: 'application/json', 'User-Agent': 'superdurable-newsapi/0.21' },
        maxResponseBytes: Math.max(this.maxResponseBytes, MaxErrorBodyBytes), timeoutMs: this.timeoutMs, addressPolicy: 'privateNetworkHTTP',
        signal: call.context.cancellationSignal,
      });
      if (response.status !== 200) return this.classifyErrorResponse(call, response.status, response.body, response.headers['retry-after']);
      if (response.body.length > this.maxResponseBytes) return this.failedBranch(call, SearchArticlesBranchInvalidResponse, 'RESPONSE_TOO_LARGE', 'NewsAPI response exceeded the configured limit');
      let page: Output;
      try { page = this.decode(response.body, input); }
      catch { return this.failedBranch(call, 'invalidResponse', 'PROTOCOL', 'NewsAPI response was malformed'); }
      return newQueryBranch(this.happyBranch, page, receipt(call));
    } catch (error) {
      if (error instanceof BodyTooLargeError) {
        if (error.status !== undefined && error.status !== 200) return this.classifyErrorResponse(call, error.status, new Uint8Array(), error.headers?.['retry-after']);
        return this.failedBranch(call, SearchArticlesBranchInvalidResponse, 'RESPONSE_TOO_LARGE', 'NewsAPI response exceeded the configured limit');
      }
      if (error instanceof AddressRefusal) return this.failedBranch(call, SearchArticlesBranchDefect, 'LOCAL_DEFECT', 'NewsAPI request could not be built');
      return newQueryRetry(this.failure('AVAILABILITY', 'NewsAPI request failed'));
    }
  }

  private failure(kind: Failure['kind'], message: string): Failure {
    return { kind, provider: ConnectorID, operation: this.queryDefinition.operation.operationId, message };
  }

  private failedBranch(call: Call, branch: string, kind: Failure['kind'], message: string): QueryAttempt<Output> {
    return newQueryBranch(branch, this.empty(), receipt(call), this.failure(kind, message));
  }

  private classifyErrorResponse(call: Call, status: number, body: Uint8Array, retryHeader: string | string[] | undefined): QueryAttempt<Output> {
    const code = body.length <= MaxErrorBodyBytes ? readErrorTokens(body, ['/code'])[0] ?? '' : '';
    const describedCode = documentedCodes.has(code) ? code : 'no documented error code';
    const retryAfterMs = parseRetryAfter(Array.isArray(retryHeader) ? retryHeader[0] ?? '' : retryHeader ?? '');
    if (code === 'apiKeyExhausted') return this.failedBranch(call, SearchArticlesBranchProviderRejected, 'QUOTA_EXHAUSTED', `NewsAPI reports the API key's request allowance is exhausted (${describedCode})`);
    if (status === 429) return newQueryRetry(this.failure('RATE_LIMIT', `NewsAPI rate limited the request (${describedCode})`), retryAfterMs);
    if (status === 408 || status >= 500) return newQueryRetry(this.failure('AVAILABILITY', `NewsAPI is temporarily unavailable (${describedCode})`), retryAfterMs);
    if (status === 401 || authenticationCodes.has(code)) return this.failedBranch(call, SearchArticlesBranchProviderRejected, 'AUTHENTICATION', `NewsAPI rejected the API key (${describedCode})`);
    if (status === 426) return this.failedBranch(call, SearchArticlesBranchProviderRejected, 'AUTHORIZATION', `NewsAPI's plan does not permit this request (${describedCode})`);
    if (parameterCodes.has(code)) return this.failedBranch(call, SearchArticlesBranchProviderRejected, 'VALIDATION', `NewsAPI rejected the request parameters (${describedCode})`);
    return this.failedBranch(call, SearchArticlesBranchProviderRejected, 'PROVIDER_REJECTION', `NewsAPI rejected the request with HTTP ${status} (${describedCode})`);
  }
}

/** Search one page of historical articles. Blank page size uses 100. */
export class SearchArticlesOperation extends NewsAPIQuery<SearchArticlesInput, ArticlePage> {
  constructor(config: Config, credentials: CredentialProvider<Credentials>) {
    super(config, credentials, SearchArticlesDefinition, '/everything', SearchArticlesBranchSearched,
      () => ({ ...emptyPage, articles: [] }), encodeSearchQuery,
      (body, input) => decodeArticlePage(body, input.page || 1, input.pageSize || 100));
  }
}

/** Query current headlines by country, category, source IDs, or keyword. */
export class GetTopHeadlinesOperation extends NewsAPIQuery<GetTopHeadlinesInput, ArticlePage> {
  constructor(config: Config, credentials: CredentialProvider<Credentials>) {
    super(config, credentials, GetTopHeadlinesDefinition, '/top-headlines', GetTopHeadlinesBranchFound,
      () => ({ ...emptyPage, articles: [] }), encodeHeadlineQuery,
      (body, input) => decodeArticlePage(body, input.page || 1, input.pageSize || 20));
  }
}

/** List publishers matching any supplied country, category, and language filters. */
export class ListSourcesOperation extends NewsAPIQuery<ListSourcesInput, SourcesPage> {
  constructor(config: Config, credentials: CredentialProvider<Credentials>) {
    super(config, credentials, ListSourcesDefinition, '/top-headlines/sources', ListSourcesBranchListed,
      () => ({ sources: [] }), encodeSourceQuery, decodeSourcesPage);
  }
}

/** NewsAPI client owning validated settings and a live credential source. */
export class Client {
  /** Read-only search operation used by generated Step factories. */
  readonly searchArticles: SearchArticlesOperation;

  /** Current headline Query. */ readonly getTopHeadlines: GetTopHeadlinesOperation;
  /** Publisher directory Query. */ readonly listSources: ListSourcesOperation;

  /** Construct without making a provider request. */
  constructor(config: Config, credentials: CredentialProvider<Credentials>) {
    this.searchArticles = new SearchArticlesOperation(config, credentials);
    this.getTopHeadlines = new GetTopHeadlinesOperation(config, credentials);
    this.listSources = new ListSourcesOperation(config, credentials);
  }
}

/** Operations accepted by a connection, including scripted implementations. */
export interface Operations {
  /** Optional headline Query for scripted connections. */ getTopHeadlines?: Query<GetTopHeadlinesInput, ArticlePage>;
  /** Optional directory Query for scripted connections. */ listSources?: Query<ListSourcesInput, SourcesPage>;
  /** Search one NewsAPI article page. */ searchArticles: Query<SearchArticlesInput, ArticlePage>;
}

type BoundClient = Pick<Client, 'searchArticles'> & Partial<Pick<Client, 'getTopHeadlines' | 'listSources'>>;

/** Bind a real client or scripted operations to a named logical connection. */
export class Connection {
  /** Search operation invoked by the factory. */ readonly searchArticles: Query<SearchArticlesInput, ArticlePage>;

  /** Construct a connection with its client or scripted operation set. */
  constructor(readonly reference: ConnectionRef, readonly operations: Operations, readonly client?: BoundClient) {
    if (reference.provider !== ConnectorID || !reference.name.trim() || !operations?.searchArticles) throw new TypeError('NewsAPI connection is invalid');
    if (operations.getTopHeadlines && operations.getTopHeadlines.definition().operation.operationId !== GetTopHeadlinesDefinition.operation.operationId) {
      throw new TypeError('NewsAPI headline operation identity differs');
    }
    if (operations.listSources && operations.listSources.definition().operation.operationId !== ListSourcesDefinition.operation.operationId) {
      throw new TypeError('NewsAPI source operation identity differs');
    }
    this.searchArticles = operations.searchArticles;
  }
}

/** Bind a validated NewsAPI client to a named logical connection. */
export function newConnection(client: BoundClient, reference: ConnectionRef): Connection {
  if (!client) throw new TypeError('NewsAPI client is required');
  return new Connection(reference, client, client);
}

/** Bind scripted operations to a named logical connection for tests. */
export function newConnectionWithOperations(operations: Operations, reference: ConnectionRef): Connection {
  return new Connection(reference, operations);
}

/** Step configuration preserving the published NewsAPI input and result types. */
export interface SearchArticlesStepConfig<StepInput> extends Omit<QueryStepConfig<StepInput, SearchArticlesInput, ArticlePage>, 'operation' | 'connection' | 'branches'> {
  /** Named NewsAPI connection. */ connection: Connection;
  /** Name matching the connection. */ connectionName: string;
  /** Successful search destination. */ searched: StepTarget<QueryResult<ArticlePage>>;
  /** Conclusive provider rejection destination. */ providerRejected?: StepTarget<QueryResult<ArticlePage>>;
  /** Malformed response destination. */ invalidResponse?: StepTarget<QueryResult<ArticlePage>>;
  /** Local defect destination. */ defect?: StepTarget<QueryResult<ArticlePage>>;
}

/** Build a NewsAPI Step with the existing connection and result contracts. */
export function newSearchArticlesStep<StepInput>(configuration: SearchArticlesStepConfig<StepInput>): QueryStep<StepInput, SearchArticlesInput, ArticlePage> {
  const { connection, connectionName } = configuration;
  if (connection.reference.name !== connectionName) throw new TypeError('NewsAPI Step connection name differs from the bound connection');
  const generatedConnection = new GeneratedConnection<{ searchArticles(): Query<SearchArticlesInput, ArticlePage> }>(connection.reference, {
    searchArticles: () => connection.operations.searchArticles,
  });
  return newGeneratedSearchArticlesStep<StepInput, SearchArticlesInput, ArticlePage>({ ...configuration, connection: generatedConnection });
}

/** Configure the headline Step and its found route. */
export type GetTopHeadlinesStepConfig<Input> =
  Omit<GeneratedHeadlinesConfig<Input, GetTopHeadlinesInput, ArticlePage>, 'connection'> & { connection: Connection };

/** Route one current headline page through the named NewsAPI connection. */
export function newGetTopHeadlinesStep<Input>(configuration: GetTopHeadlinesStepConfig<Input>): QueryStep<Input, GetTopHeadlinesInput, ArticlePage> {
  const { reference, operations } = configuration.connection;
  const headlines = operations.getTopHeadlines;
  if (!headlines) throw new TypeError('getTopHeadlines is not bound to this NewsAPI connection');
  return buildHeadlinesStep({ ...configuration, connection: new GeneratedConnection(reference, { getTopHeadlines: () => headlines }) });
}

/** Configure the publisher directory Step and its listed route. */
export type ListSourcesStepConfig<Input> =
  Omit<GeneratedSourcesConfig<Input>, 'connection'> & { connection: Connection };

/** Route the filtered publisher directory through the named NewsAPI connection. */
export function newListSourcesStep<Input>(configuration: ListSourcesStepConfig<Input>): QueryStep<Input, ListSourcesInput, SourcesPage> {
  const { reference, operations } = configuration.connection;
  const sources = operations.listSources;
  if (!sources) throw new TypeError('listSources is not bound to this NewsAPI connection');
  return buildSourcesStep({ ...configuration, connection: new GeneratedConnection(reference, { listSources: () => sources }) });
}

/** Open a declared Dex Web connection; private credentials are resolved at each call. */
export function newProjectConnection(project: LoadedProject, connectionName: string): Connection {
  if (!project || !connectionName.trim()) throw new TypeError('NewsAPI project connection is required');
  const configured = project.configuration.connections.find(entry => entry.connectorId === ConnectorID && entry.connectionName === connectionName);
  if (!configured) throw new TypeError('NewsAPI project connection is not configured');
  const fields = z.strictObject({ baseUrl: z.string().optional(), timeout: z.union([z.string(), z.number().int()]).optional(), maxResponseBytes: z.number().int().optional() }).parse(configured.configuration);
  const timeoutMs = typeof fields.timeout === 'number' ? Math.ceil(fields.timeout / 1_000_000) : fields.timeout ? parseDurationMilliseconds(fields.timeout) : undefined;
  const config: Config = {
    ...(fields.baseUrl !== undefined ? { baseUrl: fields.baseUrl } : {}),
    ...(timeoutMs !== undefined ? { timeoutMs } : {}),
    ...(fields.maxResponseBytes !== undefined ? { maxResponseBytes: fields.maxResponseBytes } : {}),
  };
  const credentials: CredentialProvider<Credentials> = {
    async resolve(_call, signal) {
      const privateFields = await project.resolveCredential(ConnectorID, connectionName, signal);
      if (typeof privateFields.api_key !== 'string') throw new TypeError('NewsAPI API key is unavailable');
      return { apiKey: new SecretString(privateFields.api_key) };
    },
  };
  return newConnection(new Client(config, credentials), { provider: ConnectorID, name: connectionName });
}

function parseDurationMilliseconds(value: string): number {
  let remaining = value;
  let totalMilliseconds = 0;
  const unitMilliseconds: Record<string, number> = { ns: 0.000001, us: 0.001, 'µs': 0.001, ms: 1, s: 1000, m: 60_000, h: 3_600_000 };
  while (remaining) {
    const component = /^(\d+(?:\.\d+)?)(ns|us|µs|ms|s|m|h)/.exec(remaining);
    if (!component) throw new TypeError('NewsAPI timeout must be a positive Go duration');
    totalMilliseconds += Number(component[1]) * (unitMilliseconds[component[2] ?? ''] ?? NaN);
    remaining = remaining.slice(component[0].length);
  }
  if (!Number.isSafeInteger(totalMilliseconds) || totalMilliseconds <= 0) throw new TypeError('NewsAPI timeout must resolve to positive whole milliseconds');
  return totalMilliseconds;
}

function encodeSearchQuery(input: SearchArticlesInput): URLSearchParams {
  const query = new URLSearchParams();
  if ([...input.query ?? ''].length > 500) throw new TypeError('query must be at most 500 characters');
  if (!(input.query ?? '').trim() && !input.sources?.length && !input.domains?.length) throw new TypeError('query, sources, or domains must be set');
  if ((input.query ?? '').trim()) query.set('q', input.query ?? '');
  if (input.searchIn?.some(value => !(SearchInFields as readonly string[]).includes(value))) throw new TypeError('searchIn accepts only title, description, and content');
  if (input.searchIn?.length) query.set('searchIn', input.searchIn.join(','));
  if ((input.sources?.length ?? 0) > 20) throw new TypeError('sources accepts at most 20 source IDs');
  for (const [name, values, pattern] of [
    ['sources', input.sources, /^[a-z0-9][a-z0-9-]{0,99}$/],
    ['domains', input.domains, /^[A-Za-z0-9]([A-Za-z0-9.-]{0,251}[A-Za-z0-9])?$/],
    ['excludeDomains', input.excludeDomains, /^[A-Za-z0-9]([A-Za-z0-9.-]{0,251}[A-Za-z0-9])?$/],
  ] as const) {
    if (values?.some(value => !pattern.test(value))) throw new TypeError(`${name} contains an invalid entry`);
    if (values?.length) query.set(name, values.join(','));
  }
  const from = setTime(query, 'from', input.from);
  const to = setTime(query, 'to', input.to);
  if (from !== undefined && to !== undefined && from > to) throw new TypeError('from must not be after to');
  if (input.language) {
    if (!(Languages as readonly string[]).includes(input.language)) throw new TypeError(`language must be one of ${Languages.join(', ')}`);
    query.set('language', input.language);
  }
  if (input.sortBy) {
    if (!(SortOrders as readonly string[]).includes(input.sortBy)) throw new TypeError('sortBy must be publishedAt, relevancy, or popularity');
    query.set('sortBy', input.sortBy);
  }
  if (input.pageSize !== undefined && (!Number.isSafeInteger(input.pageSize) || input.pageSize < 0 || input.pageSize > 100)) throw new TypeError('pageSize must be from 1 through 100, or zero for NewsAPI\'s default');
  if (input.pageSize) query.set('pageSize', String(input.pageSize));
  if (input.page !== undefined && (!Number.isSafeInteger(input.page) || input.page < 0)) throw new TypeError('page must be positive, or zero for the first page');
  if (input.page) query.set('page', String(input.page));
  return query;
}

function setTime(query: URLSearchParams, name: string, value: string | undefined): number | undefined {
  if (!value) return undefined;
  if (!/^\d{4}-\d{2}-\d{2}(?:T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})?)?$/.test(value)) throw new TypeError(`${name} must be a date such as 2026-01-05 or an ISO 8601 time`);
  const year = Number(value.slice(0, 4));
  const month = Number(value.slice(5, 7));
  const day = Number(value.slice(8, 10));
  const dateProbe = new Date(0);
  dateProbe.setUTCFullYear(year, month - 1, day);
  if (dateProbe.toISOString().slice(0, 10) !== value.slice(0, 10)) throw new TypeError(`${name} must be a date such as 2026-01-05 or an ISO 8601 time`);
  const timestamp = Date.parse(value.endsWith('Z') || /[+-]\d{2}:\d{2}$/.test(value) ? value : `${value}${value.length === 10 ? 'T00:00:00Z' : 'Z'}`);
  if (Number.isNaN(timestamp)) throw new TypeError(`${name} must be a date such as 2026-01-05 or an ISO 8601 time`);
  query.set(name, value);
  return timestamp;
}

const headlineCategories = new Set(['business', 'entertainment', 'general', 'health', 'science', 'sports', 'technology']);

function discoveryFilters(country = '', category = ''): URLSearchParams {
  const parameters = new URLSearchParams();
  if (country !== '') {
    if (Buffer.byteLength(country) !== 2 || country.toLowerCase() !== country) throw new TypeError('invalid country');
    parameters.set('country', country);
  }
  if (category !== '') {
    if (!headlineCategories.has(category)) throw new TypeError('invalid category');
    parameters.set('category', category);
  }
  return parameters;
}

function encodeSourceQuery(input: ListSourcesInput): URLSearchParams {
  if (!ListSourcesInputSchema.safeParse(input).success) throw new TypeError('invalid publisher filters');
  const parameters = discoveryFilters(input.country, input.category);
  if (input.language) {
    if (!(Languages as readonly string[]).includes(input.language)) throw new TypeError('invalid language');
    parameters.set('language', input.language);
  }
  return parameters;
}

function encodeHeadlineQuery(input: GetTopHeadlinesInput): URLSearchParams {
  if (!GetTopHeadlinesInputSchema.safeParse(input).success) throw new TypeError('invalid headline filters');
  const parameters = discoveryFilters(input.country, input.category);
  if (input.sources?.length) {
    if (parameters.size || input.sources.length > 20) throw new TypeError('sources cannot accompany country or category and accepts at most 20 IDs');
    if (input.sources.some(source => typeof source !== 'string' || !/^[a-z0-9][a-z0-9-]{0,99}$/.test(source))) throw new TypeError('sources contains an invalid ID');
    parameters.set('sources', input.sources.join(','));
  }
  const query = input.query ?? '';
  if (Buffer.byteLength(query) > 500) throw new TypeError('query exceeds 500 characters');
  if (!parameters.size && !query.trim()) throw new TypeError('country, category, sources, or query is required');
  if (query) parameters.set('q', query);
  const pageSize = input.pageSize ?? 0;
  const page = input.page ?? 0;
  if (!Number.isSafeInteger(pageSize) || pageSize < 0 || pageSize > 100 || !Number.isSafeInteger(page) || page < 0) {
    throw new TypeError('pageSize must be 1 to 100 and page must be positive');
  }
  if (pageSize) parameters.set('pageSize', String(pageSize));
  if (page) parameters.set('page', String(page));
  return parameters;
}

const sourceText = z.string().nullish().transform(value => value ?? '');
const sourceSchema = z.object({
  id: sourceText, name: sourceText, description: sourceText, url: sourceText,
  category: sourceText, language: sourceText, country: sourceText,
});
const sourceDirectorySchema = z.object({ status: z.literal('ok'), sources: z.array(z.preprocess(
  value => value === null ? {} : value, sourceSchema,
)) });

function decodeSourcesPage(body: Uint8Array): SourcesPage {
  const { sources } = sourceDirectorySchema.parse(JSON.parse(Buffer.from(body).toString('utf8')));
  return { sources };
}

function decodeArticlePage(body: Uint8Array, page: number, pageSize: number): ArticlePage {
  const document: unknown = JSON.parse(Buffer.from(body).toString('utf8'));
  const parsed = z.object({ status: z.literal('ok'), totalResults: z.number().int().nonnegative(), articles: z.array(wireArticleSchema) }).parse(document);
  if (parsed.articles.length > pageSize) throw new TypeError('NewsAPI returned more articles than the page size');
  const articles: Article[] = parsed.articles.map(article => ({
    source: { id: article.source?.id ?? null, name: article.source?.name ?? '' },
    author: article.author ?? null, title: article.title ?? '', description: article.description ?? null,
    url: article.url ?? '', urlToImage: article.urlToImage ?? null,
    publishedAt: article.publishedAt ? new Date(article.publishedAt).toISOString().replace('.000Z', 'Z') : '0001-01-01T00:00:00Z',
    content: article.content ?? null,
  }));
  return { totalResults: parsed.totalResults, articles, page, hasMore: page * pageSize < parsed.totalResults };
}
